"""Register workbook metadata with neither formula execution nor external requests."""

import hashlib
import io
import json
from unittest.mock import patch
from zipfile import ZipFile

import pytest

from agentic_mbse.extraction import workbook
from agentic_mbse.extraction.http import FetchResult
from agentic_mbse.extraction.web_backend import extract_web_content
from agentic_mbse.research import LocalZipSource, load_manifest_rows, register
from tests.test_research.conftest import assert_nothing_written
from tests.test_research.test_register_pdf_chain import METADATA


def release(
    kind="xlsx", *, target="worksheets/list.xml", mode="Internal", extra="", dtd="", include=True
):
    doc = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
    content = (
        "application/vnd.ms-excel.sheet.macroEnabled.main+xml"
        if kind == "xlsm"
        else "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"
    )
    stream = io.BytesIO()
    with ZipFile(stream, "w") as archive:
        archive.writestr(
            "[Content_Types].xml",
            f'''<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
        <Override PartName="/xl/workbook.xml" ContentType="{content}"/>
        <Override PartName="/xl/worksheets/list.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>
        </Types>''',
        )
        archive.writestr(
            "xl/workbook.xml",
            f'''{dtd}<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="{doc}">
        <sheets><sheet name="List```" sheetId="1" state="hidden" r:id="r1"/>{extra}</sheets></workbook>''',
        )
        archive.writestr(
            "xl/_rels/workbook.xml.rels",
            f'''<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
        <Relationship Id="r1" Type="{doc}/worksheet" TargetMode="{mode}" Target="{target}"/></Relationships>''',
        )
        if include:
            archive.writestr(
                "xl/worksheets/list.xml", "<worksheet><f>NEVER_EVALUATE()</f></worksheet>"
            )
        if kind == "xlsm":
            archive.writestr("xl/vbaProject.bin", b"NEVER_EXECUTE")
    return stream.getvalue()


@pytest.mark.parametrize(
    "kind,mime",
    [
        ("xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"),
        ("xlsm", "application/vnd.ms-excel.sheet.macroenabled.12"),
        ("xlsx", "application/octet-stream"),
        ("xlsm", "application/octet-stream"),
    ],
)
def test_web_workbook(tmp_path, kind, mime):
    raw = release(kind, target="/xl/worksheets/list.xml")
    f = FetchResult(raw, "https://example.invalid/list", mime)
    with patch("agentic_mbse.extraction.web_backend.fetch_url", return_value=f):
        result = extract_web_content(f.final_url, output_dir=tmp_path, save_source=True)
    assert result.success and result.backend_used == "workbook-inventory"
    assert (tmp_path / f"raw.{kind}").read_bytes() == raw
    text = result.markdown_path.read_text()
    assert "NEVER_" not in text
    data = json.loads(text.split("````json\n")[1].split("\n````")[0])
    assert data["sheets"] == [dict(name="List```", path="xl/worksheets/list.xml", state="hidden")]


@pytest.mark.parametrize(
    "raw,expected",
    [
        (b"binary\xff", "workbook"),
        (release(), "xlsm"),
        (release("xlsm"), "xlsx"),
        (release(mode="External"), "workbook"),
        (release(target="https://example.invalid"), "workbook"),
        (release(extra='<sheet name="second" r:id="r1"/>'), "workbook"),
        (release(include=False), "workbook"),
        (release(dtd='<!DOCTYPE workbook [<!ENTITY title "input">]>'), "workbook"),
    ],
)
def test_invalid_metadata(raw, expected):
    with pytest.raises(ValueError):
        workbook.document(raw, expected)


def test_bounded_metadata(monkeypatch):
    monkeypatch.setattr(workbook, "MAX_METADATA", 10)
    with pytest.raises(ValueError, match="metadata limit"):
        workbook.document(release(), "xlsx")


@pytest.mark.parametrize("guarded", [False, True])
@pytest.mark.parametrize("kind", ["xlsx", "xlsm"])
def test_local_workbook(tmp_path, knowledge_tree, kind, guarded):
    class Guard:
        def check_input_path(self, path):
            return None

        def scan_terms(self, text):
            return ()

        def scan_file(self, path):
            return ()

    path = tmp_path / ("public." + kind)
    path.write_bytes(release(kind))
    result = register(
        LocalZipSource(path),
        METADATA,
        paths=knowledge_tree.paths,
        guard=Guard() if guarded else None,
    )
    if guarded:
        assert result.outcome == "precondition_failed" and "ZIP" in result.reason
        assert_nothing_written(knowledge_tree)
        return
    assert result.outcome == "registered", result.reason
    (row,) = load_manifest_rows(knowledge_tree.paths)
    assert (
        row["source_id"]
        == row["raw_artifact_sha256"]
        == hashlib.sha256(path.read_bytes()).hexdigest()
    )
    assert (knowledge_tree.paths.raw / path.name).read_bytes() == path.read_bytes()
    assert "List```" in (result.path / "output.md").read_text()
