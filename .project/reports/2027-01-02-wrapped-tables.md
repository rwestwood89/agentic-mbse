# Preserve wrapped rows when no replacement table is available

The [REopt Web Tool User Manual](https://reopt.nlr.gov/tool/reopt-user-manual.pdf#page=178) contains an off-grid generator replacement assumption in Table 49. At revision c1b2610d the searchable text skipped the row. The initial reader returned the values, but marked line wraps in cells with `<br>`. The second reader rejected a detected table because its cells averaged 149 characters, above the 80-character prose cutoff. The final merge then deleted the initial rows.

The [reader](../../src/agentic_mbse/extraction/quality_gate.py) retains the first extraction when wrapping is the issue and no replacement passed the filters. It records the decision for review. The separate filter for diagram labels such as `Col1` now checks the first row and removes only the matching block. An equally named cell in the body of a separate table no longer removes that table. The historical action name remains readable in older reports.

## Reproduction

Use a local copy of the 213-page manual with SHA-256 `600aa8989bd2ae00983a76fcdaf26879c8b0f0ea9ad68ac8aa29b1155280d3a0`. Run `uv run agentic-mbse extract reopt.pdf --budget 0 --output /tmp/reopt-check`. Inspect the generator entry on PDF page 178, printed page 179. The project that registered it has retained its original capture.

| Test | Original | With fallback |
|---|---:|---:|
| PDF pages 177–179 alone, characters | 88 | 9,168 |
| PDF pages 177–179 alone, table rows | 0 | 26 |
| Full manual, characters in metrics | 482,437 | 574,123 |
| Full manual, table rows | 856 | 1,239 |

On the full document 37 pages changed from removal to retention. The other 126 retained pages and 50 replacement decisions kept their routes. Both versions reported 253 headings and 140 images. The three new routing and pipeline cases failed on the old implementation. A fourth test covers label-like content in data rows.

A retained table can contain split words and misaligned columns. Review the original page before using a model input. This change does not assess tables already replaced by another reader.
