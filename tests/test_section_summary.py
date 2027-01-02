"""Guard section summaries without invoking the external CLI."""

import subprocess
from unittest.mock import patch

import pytest

from agentic_mbse.extraction.index import generate_index, generate_summary, parse_index_sections

TITLE = "The measured voltage at the bus and its change during an outage"


@pytest.mark.parametrize(
    "body",
    [
        "",
        " \n\t ",
        "x" * 49,
        "x" + " " * 85 + "y",
        TITLE,
        "2. " + TITLE,
        "## **2. " + TITLE + "**",
        "### 2.1 " + TITLE,
        "![" + TITLE + "](images/diagram.png)",
        "-" * 80,
        "\n" * 500 + "body " * 20,
        "x" * 40 + "\n" * 501,
    ],
)
def test_no_process_for_minimal_body(body):
    with patch("agentic_mbse.extraction.index.subprocess.run") as call:
        assert generate_summary(TITLE, body, "2") == ""
        call.assert_not_called()


def test_exact_boundary_and_truncation():
    body = "x" * 50 + "\n" * 500 + "omitted"
    with patch(
        "agentic_mbse.extraction.index.subprocess.run",
        return_value=subprocess.CompletedProcess([], 0, stdout="Measured\n voltage."),
    ) as call:
        assert generate_summary(TITLE, body, "2") == "Measured voltage."
        prompt = call.call_args.args[0][2]
        assert "x" * 50 in prompt and "omitted" not in prompt and "truncated" in prompt


@pytest.mark.parametrize(
    ("parent", "child"), [("## 1 Methods", "### 1.1 Equipment"), ("## Methods", "### Equipment")]
)
def test_keep_navigation_and_real_section(tmp_path, parent, child):
    doc = tmp_path / "full_document.md"
    body = "The data cover the first 22 complete years of hourly measurements."
    doc.write_text(f"{parent}\n\n{child}\n{body}\n")
    with patch(
        "agentic_mbse.extraction.index.subprocess.run",
        return_value=subprocess.CompletedProcess([], 0, stdout="Meter coverage."),
    ) as call:
        path = generate_index(doc, summarize=True)
        text = path.read_text()
        call.assert_called_once()
        assert body in call.call_args.args[0][2]
        assert text.count("Meter coverage.") == 1
        assert "**Subsections:** 1.1" in text
        assert set(parse_index_sections(text)) == {"1", "1.1"}
        assert generate_index(doc, summarize=True) is None
