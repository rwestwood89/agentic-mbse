# Current Work

Updated 2 January 2027.

## Shipped

- The optional [AC storage example](../docs/patterns/ac-storage.md) supplies a reusable definition and two synthetic purchases through the documentation resolver. A fresh project receives the guide entry and keeps its model tree free of example equipment. [Checks](reports/2027-01-02-storage-example.md)

- [Constraint extraction](research/20270102-reader-collections.md) scans attributes once per model read. Both SysIDE versions returned identical constraint records for dc3 and fusion-tea. The runtime stays on 0.8.4.

- [Wrapped table cells](reports/2027-01-02-wrapped-tables.md) keep their original rows when a replacement is unavailable. The three-page REopt check restored all 26 rows and the generator overhaul range.

- [Local PDF recognition](reports/2027-01-02-scanned-pdfs.md) uses optional Docling and EasyOCR on scanned pages with no visible text. The [command](../docs/extraction.md#read-a-scanned-english-pdf) leaves normal digital pages alone. The old report’s notice remains garbled.

- [Section summaries](reports/2027-01-02-section-summaries.md) skip excerpts under 50 characters of body text. All 151 headings in six sample documents remain navigable.

- [Conditional operands](research/20270102-conditional-operands.md) now expose the references and arithmetic in both branches. Pair this reader with sysml-codegen 387875cc or a successor for generated scalar values.

- [Text labels](research/20270102-string-labels.md) are complete when a literal supplies a standard String attribute. Numeric evaluation now rejects quoted digits, including inside formulas.

- [Excel releases](research/20270102-workbook-intake.md) now retain original XLSX and XLSM files and a worksheet inventory. The reader identifies sheets through bounded XML metadata and leaves cell interpretation to the consumer.

- [Data archives](research/20270102-archive-capture.md) now have URL and local ZIP registration with a per-file inventory. A local filename collision leaves the existing copy intact. The calculation examples now distinguish native specialization from the generator refusal.

- `pm close-item` now reads and prepares every existing spec, design and plan before writing any. A broken header or duplicate YAML key returns a failure and leaves the item active. The [close tests](../tests/test_pm_operations.py) also cover multiline metadata. This check cannot undo an interrupted filesystem write.

- [Review design values](../docs/patterns/design-choices.md#find-changed-assignments) with `agentic-mbse design-values models`. The comparison separates a pump capacity supplied in the design from one bound to a sizing result. Both examples still pass all six validation levels.

- Both direct wheels and wheels built from the source archive ship all 340 versioned SysIDE references alongside the compatibility paths. The [packaging tests](../tests/test_packaged_guidance_contract.py) now check both trees byte for byte and verify the Model reference used by the SysIDE role.

- The SysIDE adapter exposes item definitions alongside item usages. A generator can now identify a rack declared inside a shipping item before treating the rack as a package root. See the [ownership test](../tests/test_adapter.py).

- [Licensed SysIDE comparison](research/20270101-syside-comparison.md) keeps 0.8.4 pinned. Four corrected examples and a valid constructor fixture remove eleven problems under 0.11.0. The [follow-up](research/20270102-reader-collections.md) accounts for all ten remaining failures.

- Initialization creates a private, commented SysIDE license placeholder when absent and explains how to run validation. Even forced initialization leaves an existing .env path alone. The license stays out of installation records. See [setup tests](../tests/test_init_license.py).

- The [adapter](research/20261231-validator-correctness.md) exposes PortUsage and ItemUsage. A live connector test distinguishes a nested port from a scalar inside the port.

- The SysIDE adapter exposes explicit binding connectors, states and actions. With SysIDE 0.8.4, querying BindingConnector including subtypes missed both modeled SysML bindings in a two-connector probe. Query BindingConnectorAsUsage separately. The live regression in tests/test_adapter.py checks the binding ends and distinguishes an ordinary calculation from a state and action.

- [Validator results](research/20261231-validator-correctness.md) cover native diagnostics, renamed inputs, sibling arithmetic, the file filter and reporting. Complete fusion-tea validation took 7.239 seconds after indexing inherited constraints, down from 213.457. All 345 constraint records matched byte for byte. Fusion-tea retains 659 findings. The dc3 baseline passed every level.

- The reference walk admits only the pinned RealFunctions declarations for sqrt, floor, min and max at their scalar arities. Only NumericalFunctions::sum expands collections. This enables the paired sysml-codegen scalar renderers. The constraint profile remains separate. SysIDE 0.8.4 reported max as unavailable for native model evaluation in a live probe. Use arithmetic where native parity is required. The unpaid suite passed 3,593 tests, with 65 skips, one expected failure and 17 deselections.

- URL extraction and research registration now preserve JSON, plain text and CSV response bytes. This lets a study pin the exact hourly input series. Two loopback registration tests cover text and JSON. The default suite passed 3,592 tests with 65 skips, one expected failure and 17 deselections. Excluded slow and corpus tests.

- Updated calculation binding, count overrides, dotted expressions and explicit membership guidance for sysml-codegen 88201310. Use explicit named redefinitions when parameter order differs. Two script tests now locate this checkout. The development group includes Pillow for equation tests. With local Pandoc, 3,584 tests passed, 65 skipped, one expected failure and 17 deselected. Excluded corpus and slow tests.

- PR #36 (`4e734845`) merged validation and guidance. The validator emits `validate-report/v3`. [ADR 0006](adr/0006-each-check-lives-in-one-repo.md) assigns generator acceptance to sysml-codegen. Its guidance changes landed at `a3429411`.
- PR #37 (`eecfac3f`) clarified value overrides. PR #38 (`b719f14d`) updated rollups and named members. The [rollup audit](active/rollup-guidance/audit.md) still says Needs Work. Later fixes include `a2808cb9`, `9e30a53c` and `0e5441e1`. Keep the record active pending a passing review or a separate close decision.
- The [split between toolkits](backlog/epic_wrap-split.md) shipped Items 1, 2, 3 and 5. Item 4’s documentation read-through remains unchecked. The [executable subset work](backlog/epic_executable-subset-contract.md) closed Item 5 as guidance only at `470dcfb2`. Item 6 scope 1 shipped. Scopes 2–6 remain unscheduled.

## Next work and open decisions

Available P1 work in the [backlog](backlog/BACKLOG.md) includes reviewing the pre-v4 Docling deployment proposal against the PDF CLI. The [December review](reports/2026-12-30-lane6.md) lists the eight archived records and nine retired proposals.

- The paired generator decisions on calculation coverage and String metadata are recorded in sysml-codegen at bea90956. Fusion-tea b33a0c5ec explicitly binds the 125 inputs. Recheck any remaining legacy pins against that model before extending the list.
- PR #29 (`51d20e07`) shipped arXiv extraction. The shortcut defaults to true in `pandoc_convert.py`. The owner can still change that default.
- The [renamed-input check](research/20261231-validator-correctness.md) now follows explicit redefinitions at L2. Running the examples through the generator requires `SYSML_CODEGEN` and a loaded licence.

The previous checkout notes and environment-specific test failures are recorded at `5446aa12:.project/CURRENT_WORK.md`.
