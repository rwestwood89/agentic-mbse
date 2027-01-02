# Recover the operands of a conditional expression

Engineering decision for the dc3 generator probe U4, 2 January 2027.

With SysIDE 0.8.4 the first operand of an if operator is the condition. Each of the other two is a feature reference to a nested anonymous expression owned by that reference. Reading a wrapper as a variable loses the real operands and raises a missing target diagnostic. For example, an inventory divided by a discharge limit needs an explicit zero-power case. The two operands of a ratio are still model dependencies even if the zero branch is selected for one design.

## Acceptance

Use the adapter’s mapped types, the owner relation and the existing operand reader. Never infer a target from text. Keep both branch expressions in the neutral tree and inspect their references in order. Check literals, arithmetic, repeated references, chains and nesting. Reject an incomplete or wrong-owner branch. Keep the reference count and source text stable outside this shape. Reconstruct a valid, parenthesized conditional for display. Preserve serialization and unsupported-operator coverage. No new executable constraint or Level 6 operator policy. Verify refusal behavior in the paired generator before integrating and record any changed answers explicitly.

## Verification

The full unpaid suite against the conditional generator passed 3,750 tests. Three skipped and 17 slow or corpus tests were deselected. All six checks of the three examples in the conditionals guide passed. The temperature example now gives its input an explicit local value. The former example accidentally referenced the library quantity.

With sysml-codegen 387875cc the two named calculation examples and five computed attribute examples generate. Unsupported bindings and constraints still stop at their own policy checks. All 208 real execution tests passed, including guarded division in live and snapshot packages. Upgrade both packages together. An older generator may join the newly exposed operands in the wrong order.
