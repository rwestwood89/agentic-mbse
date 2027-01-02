# Reading constraint inputs with two SysIDE versions

Keep the runtime pin at 0.8.4. On 2 January, 0.11.0 passed the reader and validation tests after we made its different diagnostics and identity behavior explicit. The [earlier comparison](20270101-syside-comparison.md) records why a separate generator trial and snapshot review are needed.

## What failed and what stayed the same

The candidate initially failed ten tests. Nine involve parameter names that shadow inherited names. Require the additional `namespace-distinguishability` error on the candidate. For rejected models, inspect the parser’s recovery tree as a separate observation. This preserves all existing checks of the actual targets and all earlier errors. For example, supplying an implicit b before an explicit redefinition of a still puts both inputs on a. Native subtraction still reports a missing value on the recovery tree. A normal load on the candidate must reject this spelling.

The remaining test records a change to the identifier of the redefinition relationship itself. I loaded a library and design twice, moved the files and then reversed their order. For each of two explicit and one implied redefinitions, 0.8.4 returned four distinct version 4 UUIDs. The candidate returned one repeatable version 5 UUID. All named endpoints kept the same identities. Continue to compare the endpoints.

## Effect on extraction

The first candidate run without generator subprocesses raised 242,906 warnings. Iterating a native collection can use a deprecated lookup for each successive index. Use its bulk read and propagate any exception. Keep ordinary Python iterables intact.

The extractor also used to visit all attribute usages once per context and again for the inputs on each definition. Group them once by the exact owner object. Retain owners only for the current extraction. The regression fixture required 12 attribute scans before the change. It now requires one for each new extraction.

| Loaded model | Constraint usages | Contexts | CPU seconds on 0.8.4 before / after | CPU seconds on 0.11.0 before / after |
|---|---:|---:|---:|---:|
| dc3 | 216 | 162 | 0.842 / 0.124 | 0.966 / 0.181 |
| fusion-tea | 345 | 259 | 8.838 / 0.494 | 7.243 / 0.434 |

These are single process CPU measurements of extraction after model loading. Compare against agentic-mbse c215b52f, dc3 b86993b and fusion-tea 136171125. Each model’s canonical facts and sorted JSON of the full identified facts matched byte for byte before and after, and between the readers. The comparison used `extract_identified_constraint_facts(model)`, `serialize(result.facts)` and `json.dumps(dataclasses.asdict(result), sort_keys=True, default=str, allow_nan=False)` with the same absolute model paths.

## Repeat the compatibility checks

Use separate licensed processes. Select the trial wheel on the Python import path in a disposable environment and check its version before starting. Point SYSML_CODEGEN at an isolated command using the installed generator and pinned reader. The example tests invoke that command in a subprocess.

```sh
uv run --no-sync --env-file .env python -m pytest tests/learning tests/test_sysml tests/test_validation tests/test_sysml_quality_checks.py tests/test_adapter.py -m 'not slow and not corpus' -W error::DeprecationWarning
```

The candidate passed 1,534 tests with deprecations treated as errors. One test required an external CATF checkout and three were deselected. The calculation examples used the pinned generator for the subprocess checks. No production dependency changed.

The broader 0.8.4 run passed 3,777 tests with three skipped and 14 deselected. I excluded the corpus directory and corpus integration file and selected neither slow nor corpus tests. The suite needed the local Pandoc binary on PATH and loopback permission for test servers. Six warnings remain in this broader run. Ruff passed on all edited Python files.
