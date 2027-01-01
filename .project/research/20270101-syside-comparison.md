# Retain SysIDE 0.8.4 for the shared toolchain

Version 0.11.0 rejects some models that the existing tests inspect after loading. It also changes an identity assumption used in the exact-reference tests. Migrate the affected inputs and verify identity before changing the shared pin. The live generator trial in sysml-codegen cffc7704 independently found five newly rejected source trees.

## Reproduction and scope

The [test names and level counts](20270101-syside-comparison.json) compare isolated Python processes using licensed Linux wheels, the same agentic-mbse sources and the same selected tests. Use the normal project environment with each wheel in turn first on the import path. Check the loaded module path and version in that process. For the first run use the original examples and fixture. For the second use the edited examples. For the last run also update the constructor fixture in test_text_fallback.py. Between the first run at 440cb43c and the next run based on 07ed14b9, the installer update moved an unchanged README example from line 214 to 228. Matching its two test names across this move gives the same 1,492 test identities.

```sh
uv run --no-sync --env-file .env python -m pytest tests/learning tests/test_sysml tests/test_validation tests/test_sysml_quality_checks.py -m 'not slow and not corpus' -p no:cacheprovider --junitxml="$report"
uv run --no-sync --env-file .env python -m agentic_mbse validate "$models" --complete --execution-target generated --json-report "$validation"
```

The documentation checks use the selected parser in the test process. The generator subprocess still uses its installed pin. The separate generator trial used a matched reader and standard library in an isolated checkout.

| Tests selected each time | 0.8.4 passes | 0.11.0 passes | Candidate failures | Candidate setup errors |
|---|---:|---:|---:|---:|
| Original 1,492 | 1,491 | 1,470 | 18 | 3 |
| Four corrected examples | 1,491 | 1,478 | 10 | 3 |
| Examples and constructor fixture | 1,491 | 1,481 | 10 | 0 |

Both runs skip one test requiring external CATF models and deselect three. Each of four examples has two consumers. Use distinct calculation output names, avoid two declarations of temperature in the same scope and explicitly redefine the inherited heat-transfer area. The fixture now constructs a value of an attribute definition, with metadata held by a reference item. It still exercises constructor fallback, casts, type tests and failure to reconstruct metadata.

## Remaining changes

- Eight input-redefinition tests and one native positional-binding test encounter a new namespace error. For example, a mixed input named b shadows the inherited input b. Some of these tests intentionally examine malformed source. Preserve the reason for rejection and decide which diagnostics must coexist before updating those assertions.
- The identity test expects version 4 UUIDs on redefinition relationships. The new reader supplies version 5 in a checked case. Compare endpoints and relationships across fresh loads and changed file roots before deciding what to persist.
- The candidate's last run emitted 241,423 warnings. Repeated indexing of SysIDE collections is deprecated. Count distinct call sites before treating repeated warnings as distinct compatibility problems.

In dc3 at 8009680 both parsers passed all six validation levels. The candidate warned on eight inherited server supply inputs. The row named accepted refers to the isolated dc3 variant that explicitly redefines both the typed and the generic inherited port on each supply. Both parsers pass all six levels without those warnings. For fusion-tea 3c90c5f53 both report 340 issues at level 2 and 319 at level 6. Equal counts alone do not establish equivalence of individual diagnostics.
