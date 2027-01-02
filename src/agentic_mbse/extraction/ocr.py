"""Opt-in local English text recognition for scanned PDF pages."""

from __future__ import annotations

import re
from collections.abc import Callable
from pathlib import Path

import pymupdf

from agentic_mbse.extraction.types import PageResult

# PyMuPDF4LLM saves standalone links for the page image. Keep the actual links
# and exclude their paths when comparing the amount of text on the page.
_IMAGE = re.compile(r"^\s*!\[[^\]\n]*\]\(.*\)\s*$", re.MULTILINE)


def scanned(page: pymupdf.Page) -> bool:
    """A large raster and no painted text. PDF render mode 3 is invisible text."""
    rect = page.rect
    # Image rectangles are reported in unrotated coordinates.
    rect = rect * page.derotation_matrix
    if not any(
        (pymupdf.Rect(img["bbox"]) & rect).get_area() >= 0.8 * rect.get_area()
        for img in page.get_image_info()
    ):
        return False
    return not any(
        span["type"] != 3 and span["opacity"] > 0 and span["chars"] for span in page.get_texttrace()
    )


def reader() -> Callable[[Path, int], str]:
    """Initialize one optional converter per document. Docling uses 1-based ranges."""
    import easyocr  # noqa: F401
    from docling.datamodel.base_models import InputFormat
    from docling.datamodel.pipeline_options import EasyOcrOptions, PdfPipelineOptions
    from docling.document_converter import DocumentConverter, PdfFormatOption

    options = PdfPipelineOptions(
        do_ocr=True,
        do_table_structure=False,
        ocr_options=EasyOcrOptions(lang=["en"], force_full_page_ocr=True),
    )
    converter = DocumentConverter(
        format_options={InputFormat.PDF: PdfFormatOption(pipeline_options=options)}
    )
    converter.initialize_pipeline(InputFormat.PDF)

    def read(path: Path, page: int) -> str:
        from docling.datamodel.base_models import ConversionStatus

        result = converter.convert(path, page_range=(page, page))
        if result.status != ConversionStatus.SUCCESS:
            raise ValueError("incomplete scan conversion")
        return result.document.export_to_markdown(image_placeholder="")

    return read


def recover(path: Path, pages: list[PageResult], warnings: list[str]) -> dict[int, str]:
    """Update the base extraction before quality assessment. Isolate failures per page."""
    status: dict[int, str] = {}
    try:
        with pymupdf.open(path) as doc:
            candidates = []
            for p in pages:
                try:
                    if scanned(doc[p.page_num]):
                        candidates.append(p)
                except Exception as exc:
                    status[p.page_num] = "failed"
                    warnings.append(
                        f"Cannot inspect page {p.page_num + 1} for OCR ({type(exc).__name__}). Kept PDF text."
                    )
    except Exception as exc:
        warnings.append(f"Cannot inspect pages for OCR ({type(exc).__name__}). Kept PDF text.")
        return status
    if not candidates:
        return status
    try:
        read = reader()
    except Exception as exc:
        warnings.append(
            f"EasyOCR unavailable ({type(exc).__name__}). Check docling, easyocr and their "
            "model files. Kept PDF text."
        )
        return status | {p.page_num: "unavailable" for p in candidates}

    for page in candidates:
        n = page.page_num
        try:
            text = read(path, n + 1).strip()
            base = _IMAGE.sub("", page.markdown)
            old = sum(c.isalnum() for c in base)
            new = sum(c.isalnum() for c in text)
            if new < 3 or new * 2 < old:
                status[n] = "kept"
                if old:
                    warnings.append(f"Too little OCR text on page {n + 1}. Kept PDF text.")
                continue
            links = [s.strip() for s in _IMAGE.findall(page.markdown)]
            page.markdown = "\n\n".join([text, *links])
            status[n] = "easyocr"
        except Exception as exc:
            warnings.append(f"OCR failed on page {n + 1} ({type(exc).__name__}). Kept PDF text.")
            status[n] = "failed"
    return status


def single_lines(pages: list[PageResult], status: dict[int, str]) -> tuple[str, ...]:
    """Repeated readings can be the entire text of a scanned page."""
    body = (
        _IMAGE.sub("", p.markdown).strip() for p in pages if status.get(p.page_num) == "easyocr"
    )
    return tuple(line for line in body if line and "\n" not in line)
