# Reading scans in the PDF pipeline

## EPIC-PDFV4-002, Item 5

[INHERITED] Provide optional English text recognition through Docling and EasyOCR. Preserve born-digital output and the default command. Recover usable text from the first ten pages of Schulte (1978).

[AGENT] Run after the arXiv shortcut and the PyMuPDF page split, before quality decisions. Select pages with one scan covering at least 80% of the page and no visible text. Include invisible text layers because all seven nonblank pages of the DOE report have this kind of text. Do not replace ordinary pages that have visible text, even on top of a full-page image. Retain image references. Record which pages changed. Keep the base output on failed, failed-to-load or nearly empty recognition. Keep both optional packages out of the default environment.

The old Zotero fixture is absent. Use pages 1 through 10 of [the DOE copy of PNL-2648](https://www.osti.gov/servlets/purl/6635206) as specified in the original preparation plan. Its full 117-page PDF has SHA-256 `114f7ac06825df8ab44b11ef4a85957b74d62264e0213406220fb6bc2a695720`. The source ID is [OSTI 6635206](https://www.osti.gov/biblio/6635206). Compare with plain extraction, plus separate synthetic digital, scanned and mixed pages. Disable Claude throughout. Keep the report, weights and temporary extraction outputs outside git.

## Checks

All seven new tests failed before implementation. A subsequent CLI test caught the header filter dropping three identical single-line readings. Preserve those readings when they are the entire recovered text on a page. All 96 OCR and cleanup checks passed. The unpaid suite with generator checks passed 3,772, and both sibling citations passed separately using the identical register and tests in the main checkout. One external CATF model is absent. The 17 slow or corpus tests were excluded.

For the local command checks, use Docling 2.133.0 with EasyOCR 1.7.2 and English weights, no Claude, no table or equation detection and no arXiv shortcut. With the project’s PyMuPDF 1.26.7 and pymupdf4llm 0.2.9 the digital page stayed byte-identical. The second page of a mixed file recovered the expected 12,500 MWh and 180 MWh readings and retained its scan link. A newer pymupdf4llm 1.28.2 installation also recovered both values. The newer reader supplied no image link in either mode, so the test expecting the old image filename failed in that environment. A control confirmed the version difference.

The full offline CLI run took 913.6 seconds on this busy CPU host. It replaced the base text on pages 1, 3, 5, 7, 9 and 10, left pages 4, 6 and 8 blank apart from their image links and kept all ten page images. The title, author names, foreword, abstract and contents are readable with occasional transcription errors. The page 2 notice is still garbled. The independent page conversion produced just 21 characters there. The pipeline kept the original searchable layer and saved a warning in metrics.json. Output length including the ten image links was 7,688 characters. This run provides no evidence for the historical 50,000-character claim.

[AGENT] Keep the recognition threshold in Docling and the page-level fallback. A low-confidence reading of a short numeric value could otherwise erase a page of existing text. Recognition aids navigation. Check any input to a calculation against the corresponding scan.
