# Accept a text label and keep it out of arithmetic

Engineering decision for the dc3 U3 reproduction, 2 January 2027.

The parser exposes an explicit attribute redefinition as AttributeUsage and the short form as ReferenceUsage. Both inherit ScalarValues::String in the U3 example. Level 6 checks completeness on AttributeUsage only. It called the numeric evaluator on a quoted label and reported a float conversion failure. Quoted digits could pass as a numeric default or even enter a sibling formula.

## Acceptance

Check real design files using declared and inherited standard String types. Count checked attributes as before. Accept a literal label as complete even if empty. Leave the short spelling to its current native checks. A missing String value must still be reported. A text literal on a numeric attribute, including quoted digits, must fail numeric evaluation. Arithmetic cannot obtain a number from a label. Preserve ordinary static values and errors on invalid formulas. Recheck the dc3 validation, U3 labels and both generator warnings. Generation remains a separate question.

## Results

Both new tests failed on e9440931. The parser exposed the inherited type of each label as ScalarValues::String alongside Base::Anything and Base::DataValue. The [completeness check](../../src/agentic_mbse/validation/level6_architecture.py) accepts a literal with that sole remaining resolved type. The numeric evaluator refuses a LiteralString before conversion, including in nested arithmetic. Independent Level 6 validation now detects quoted numbers assigned to Real even when the caller did not run syntax validation. SysIDE already reports a type error on such a model during a full load.

With the definition in library and the two redefinitions in designs, the label example passed all six checks. The full dc3 models also passed. Sysml-codegen e37e9b60 named both omissions in U3, warned on the standalone serial "021" and refused both an invalid assignment and multiplication. All 105 focused checks passed. The unpaid suite passed 3,744 tests with three skips, 17 exclusions and six existing process warnings. Ruff passed. Mypy checked both changed source files with silent follow-imports.
