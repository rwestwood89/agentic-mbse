# What changed in validation on 31 December

The live dc3 model passed all six levels. On fusion-tea 3c90c5f53 complete validation dropped from 213.457 to 7.239 seconds in one before and after run using SysIDE 0.8.4. Both still fail L2 and L6.

## Constraint extraction

Invert the inheritance query once per model load. Keep each live constraint in memory and match its Python identity exactly as before. Ignore the owning context, count each constraint once per candidate context and sort the retained names. Avoid repeated scans of all features on all contexts.

One separate extraction of all 345 fusion-tea constraints took 206.713 seconds before the change and 4.406 after. Serializing the neutral facts with dataclasses.asdict and json.dumps using sorted keys and default=str gave identical 1,379,354 bytes with SHA-256 75a1badfb59fbc479000d18cb01f4903abe607ed16edcb08b631b289c5a21247. The regression test uses distinct equal objects, a repeated feature and counted feature accesses.

## Findings and scope

- L1 includes parser, semantic and validation diagnostics. A native error fails the level. Preserve native codes, location and phase. To inspect downstream checks on an invalid model use --complete.
- L2 matches a renamed explicit binding to the exact definition input. An implied positional redefinition cannot exempt a mismatched name. Keep the positional pin policy. L2 still fails fusion-tea on 331 literal bindings and nine unused definitions.
- L6 accepts inline numeric formulas whose direct sibling inputs evaluate through the arithmetic grammar. Reject unassigned, self-referential, cyclic and zero-denominator cases. An alias starting with a sibling part or calculation may have several segments. Its head and owner establish placement only. A dot in arithmetic already falls under V2. A calculation input binding lies outside the static operator check.
- Report an unmatched design directory as a warning. Keep the configured filter so a flat library does not suddenly have to supply design values. Remove the obsolete output-name helper and its tests, retaining the live control for arithmetic over a calculation result.
- Of 748 prior findings on fusion-tea, 85 duplicate V4 operator reports and four L6 formula reports disappeared. The latter were edge_density in two plasma parts, absent_boundary_exchange_mw and turn_current. No new findings by level, code, element and message. L6 retains 119 incomplete attributes, 104 unextractable expressions and 96 dynamic expressions.
- Give each sump-pump variant a separate package namespace. Ten complete loads of the combined directory gave identical results and passed. Keep the individual checks too.

The unpaid suite passed 3,650 checks including the paired generator examples, with one skip, one expected failure and 17 deselections. Ruff passed on changed Python. See tests/test_validation/test_validation_boundaries.py for the new live and isolated controls.

## Port and item types on 1 January 2027

Expose PortUsage and ItemUsage through SysideAdapter. A binding of the whole electrical interface in dc3 has no scalar field to solve. An equality involving watts on that same interface can change a number. A dotted endpoint is a synthetic Feature, so inspect its final chain member. The parent part name and the presence of a port earlier in the chain cannot distinguish these cases. The live test in tests/test_adapter.py loads both equalities together. Filtering the port contents and deciding whether to generate code belong to sysml-codegen.
