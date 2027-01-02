"""Use real image and text layers. Keep optional OCR dependencies outside the suite."""

import argparse
import json
from unittest.mock import patch

import pymupdf
import pytest

from agentic_mbse.cli.extract_cli import cmd_extract, register_extract_subcommand
from agentic_mbse.extraction import pipeline

RECOVERED = "Annual production reached 12500 MWh during the test year."
DIGITAL = "Annual sales from the original text layer"


@pytest.fixture
def source(tmp_path):
    pdf = tmp_path / "mixed.pdf"
    with pymupdf.open() as doc:
        page = doc.new_page()
        page.insert_text((70, 125), DIGITAL)
        image = page.get_pixmap().tobytes("png")
        for kind in ("scan", "hidden", "visible", "small", "blank", "last"):
            page = doc.new_page()
            if kind != "blank":
                rect = pymupdf.Rect(0, 0, 120, 150) if kind == "small" else page.rect
                page.insert_image(rect, stream=image)
            if kind in ("hidden", "visible"):
                page.insert_text(
                    (70, 150), "existing layer", render_mode=3 if kind == "hidden" else 0
                )
        doc.save(pdf)
    return pdf


def process(source, **kw):
    cfg = pipeline.PipelineConfig(
        arxiv_shortcut=False,
        enable_tables=False,
        enable_equations=False,
        enable_claude=False,
        claude_budget_usd=0,
        **kw,
    )
    return pipeline.extract_pdf(source, cfg)


def test_unchanged_by_default(source):
    with patch("agentic_mbse.extraction.ocr.reader") as reader:
        result = process(source)
    assert not pipeline.PipelineConfig().enable_ocr
    reader.assert_not_called()
    assert DIGITAL in result.markdown and not result.warnings
    assert all("ocr" not in d.details for d in result.decisions)


def test_pages_and_saved_images(source, tmp_path):
    images = tmp_path / "images"
    images.mkdir()
    with patch("agentic_mbse.extraction.ocr.reader") as reader:
        reader.return_value.side_effect = [RECOVERED, "Second scan with a usable reading.", ""]
        result = process(source, enable_ocr=True, extracted_images_dir=images)
    reader.assert_called_once_with()
    assert [c.args for c in reader.return_value.call_args_list] == [
        (source, 2),
        (source, 3),
        (source, 7),
    ]
    assert result.markdown.count(RECOVERED) == 1
    assert DIGITAL in result.markdown and "Second scan" in result.markdown
    assert result.markdown.count("existing layer") == 1
    assert "mixed.pdf-1-full.png" in result.markdown
    assert result.total_cost_usd == 0 and not result.cost
    assert [d.page_num for d in result.decisions if d.details.get("ocr") == "easyocr"] == [1, 2]
    assert result.decisions[6].details["ocr"] == "kept"
    assert all("ocr" not in result.decisions[i].details for i in (0, 3, 4, 5))


def test_only_digital_never_loads_models(source, tmp_path):
    path = tmp_path / "digital.pdf"
    with pymupdf.open(source) as doc:
        doc.select([0, 3, 4, 5])
        doc.save(path)
    with patch("agentic_mbse.extraction.ocr.reader") as reader:
        original = process(path)
        result = process(path, enable_ocr=True)
    reader.assert_not_called()
    assert result.markdown == original.markdown and result.decisions == original.decisions
    assert not result.warnings


@pytest.mark.parametrize("error", [ImportError, RuntimeError])
def test_missing_dependency_or_initialization_error(source, error):
    original = process(source)
    with patch("agentic_mbse.extraction.ocr.reader", side_effect=error) as reader:
        result = process(source, enable_ocr=True)
    reader.assert_called_once_with()
    assert not result.error and result.markdown == original.markdown
    assert len(result.warnings) == 1 and "EasyOCR" in result.warnings[0]


def test_failed_and_sparse_pages_keep_input_and_continue(source):
    with patch("agentic_mbse.extraction.ocr.reader") as reader:
        reader.return_value.side_effect = [RuntimeError("failed"), "a", RECOVERED]
        result = process(source, enable_ocr=True)
    assert "existing layer" in result.markdown and RECOVERED in result.markdown
    assert any("page 2" in w for w in result.warnings)
    assert [d.details.get("ocr") for d in result.decisions] == [
        None,
        "failed",
        "kept",
        None,
        None,
        None,
        "easyocr",
    ]


def test_offline_cli_flag(source, tmp_path):
    cli = argparse.ArgumentParser()
    register_extract_subcommand(cli.add_subparsers())
    out = tmp_path / "out"
    args = cli.parse_args(
        [
            "extract",
            str(source),
            "--output",
            str(out),
            "--ocr",
            "--budget",
            "0",
            "--no-tables",
            "--no-equations",
            "--no-arxiv-shortcut",
        ]
    )
    with patch("agentic_mbse.extraction.ocr.reader") as reader:
        reader.return_value.return_value = RECOVERED
        assert cmd_extract(args) == 0
    result = next(out.rglob("output.md"))
    assert RECOVERED in result.read_text()
    decisions = json.loads(result.with_name("decisions.json").read_text())
    assert decisions[1]["details"]["ocr"] == "easyocr"
