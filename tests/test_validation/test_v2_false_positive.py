"""Regression for calc-output arithmetic on the live validation route."""

from pathlib import Path

from agentic_mbse.sysml.syside_adapter import get_syside
from agentic_mbse.sysml.types import ValidationCode
from agentic_mbse.validation.adr002 import check_static_expressions


class TestV2FalsePositiveIntegration:
    """Integration tests verifying false positives are prevented in real checks."""

    def test_v2_still_flags_actual_calc_output_refs(self):
        """Regression: V2 check still flags actual calc output references.

        Uses fixtures: library/simple_calc.sysml + v2_dynamic_expression.sysml
        The v2_dynamic_expression.sysml file has a real V2 violation where
        derived_value = my_calc.output_val * 0.95 references a calc output.
        """
        # Load library calc def and the violation file
        library_files = list(Path("tests/fixtures/adr002_violations/library").glob("*.sysml"))
        design_files = [Path("tests/fixtures/adr002_violations/v2_dynamic_expression.sysml")]
        files = library_files + design_files
        model, _ = get_syside().try_load_model([str(f) for f in files])

        # Run V2 check
        issues = check_static_expressions(model)
        v2_issues = [i for i in issues if i.code == ValidationCode.V2_DYNAMIC_EXPRESSION]

        # Should still detect the violation for derived_value
        assert len(v2_issues) >= 1, (
            f"Expected at least 1 V2 violation for actual calc output reference, "
            f"but got {len(v2_issues)}"
        )

        # Verify it's the expected violation
        derived_issues = [i for i in v2_issues if "derived_value" in i.element_name]
        assert len(derived_issues) >= 1, (
            f"Expected violation for 'derived_value', but got: "
            f"{[i.element_name for i in v2_issues]}"
        )
