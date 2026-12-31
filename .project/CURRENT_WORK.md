# Current Work

Updated 31 December 2026.

## Shipped

- Updated calculation binding, count overrides, dotted expressions and explicit membership guidance for sysml-codegen 88201310. Use explicit named redefinitions when parameter order differs. Two script tests now locate this checkout. The development group includes Pillow for equation tests. With local Pandoc, 3,584 tests passed, 65 skipped, one expected failure and 17 deselected. Excluded corpus and slow tests.

- PR #36 (`4e734845`) merged validation and guidance. The validator emits `validate-report/v3`. [ADR 0006](adr/0006-each-check-lives-in-one-repo.md) assigns generator acceptance to sysml-codegen. Its guidance changes landed at `a3429411`.
- PR #37 (`eecfac3f`) clarified value overrides. PR #38 (`b719f14d`) updated rollups and named members. The [rollup audit](active/rollup-guidance/audit.md) still says Needs Work. Later fixes include `a2808cb9`, `9e30a53c` and `0e5441e1`. Keep the record active pending a passing review or a separate close decision.
- The [split between toolkits](backlog/epic_wrap-split.md) shipped Items 1, 2, 3 and 5. Item 4’s documentation read-through remains unchecked. The [executable subset work](backlog/epic_executable-subset-contract.md) closed Item 5 as guidance only at `470dcfb2`. Item 6 scope 1 shipped. Scopes 2–6 remain unscheduled.

## Next work and open decisions

The [backlog](backlog/BACKLOG.md) retains the P0 request to explain licence setup at initialization. Available P1 work includes PDF extraction Items 5 and 6 on OCR and inaccurate summaries. The [December review](reports/2026-12-30-lane6.md) lists the eight archived records and nine retired proposals.

- The generator owner still has RG-1 on acceptance and refusal behavior and RG-2 on String metadata. R4-3 concerns fusion-tea adopting its 125-entry positional pin list.
- PR #29 (`51d20e07`) shipped arXiv extraction. The shortcut defaults to true in `pandoc_convert.py`. The owner can still change that default.
- The rename in `docs/patterns/semantic-hazards.md` still triggers `UNBOUND_INPUT`. Keep the pinned case in `tests/test_validation/test_tool_examples.py` and the boundary checks in `test_no_generator_copies.py`. Running the examples through the generator requires `SYSML_CODEGEN` and a loaded licence.

The previous checkout notes and environment-specific test failures are recorded at `5446aa12:.project/CURRENT_WORK.md`.
