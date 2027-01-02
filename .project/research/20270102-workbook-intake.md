# Inventory an Excel data release

The California Energy Commission sends the [solar and battery inverter lists](https://solarequipment.energy.ca.gov/Home/InverterSolarList) in one macro-enabled Excel workbook with a generic binary response type. The previous dc3 attempt recorded only the web listing. The original file includes the data dictionary and both equipment tables.

## Acceptance checks

Keep the URL and local ZIP registry kinds. Preserve the original bytes and distinguish XLSX from XLSM using the package’s workbook content type. For a generic binary response require a recognized workbook. Reject a local suffix or explicit Excel media type that disagrees with the file. Keep plain ZIP behavior.

List sheet names, states and internal worksheet paths with member digests. Read only bounded metadata and refuse document types, ambiguous names and missing, duplicate or external worksheet targets. Keep the archive guard in force for both paths. Do not execute macros, evaluate formulas, extract files or follow links. A successful inventory says which tables are present and leaves interpretation to the caller.

Check both formats and plain ZIPs, invalid binary data, guard refusal, URL and local registration, original digests, and the real three-sheet public release. Use unpaid tests only.

## Result on 2 January 2027

The December 21 CEC release arrived with a generic binary media type. The local registry stored the original XLSM file with SHA-256 a0fbeeb20b0ee006f03de49b2d1f03acf109510b229383cc4650bcde315798e8. The inventory located Solar_Inverters, Battery_Inverters and Data_Key. dc3 WI-176 compared every member against the original before reading 2,251 solar and 1,183 battery records.

The [reader](../../src/agentic_mbse/extraction/workbook.py) accepts conventional transitional OOXML worksheet paths. Each of the three XML metadata parts is limited to 2 MiB. A vendor workbook with other sheet kinds or a different package layout may be refused. The [tests](../../tests/test_research/test_workbook.py) cover both recognized formats and URL and local paths. An opaque generic binary that lacks the expected workbook metadata stays unsupported.

The first full run identified a mismatch between the guide and the distributed source table. After updating the skill the full unpaid suite passed 3,742 tests with three skips, 17 slow or corpus exclusions and six existing process warnings. Ruff passed on the edited Python files and mypy passed the six source modules with silent follow-imports.
