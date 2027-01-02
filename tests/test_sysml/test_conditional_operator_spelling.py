"""Keep both lazy branches visible to the reference walk and expression IR."""

from __future__ import annotations

from pathlib import Path

import pytest

from agentic_mbse.errors import SemanticEvidenceCode, SemanticEvidenceError
from agentic_mbse.sysml.constraint_extraction import extract_expression_ir
from agentic_mbse.sysml.expression import reconstruct_expression
from agentic_mbse.sysml.reference_use import inspect_reference_uses, operand_bearing_operands
from agentic_mbse.sysml.syside_adapter import SysideAdapter

MODEL = """package fx {
    private import ScalarValues::*;
    calc def Min2 { in a : Real; in b : Real; return r : Real = if a < b ? a else b; }
    part def Site {
        attribute x : Real = 1.0;
        attribute y : Real = 2.0;
        calc m : Min2 { in a = x; in b = y; }
    }
    part site : Site;
}
"""


def test_a_conditional_is_an_if_operator_expression_with_three_operands(tmp_path: Path) -> None:
    path = tmp_path / "conditional.sysml"
    path.write_text(MODEL, encoding="utf-8")
    model, diagnostics = SysideAdapter.load_model([path])
    assert not diagnostics.contains_errors()
    (result,) = [
        f
        for f in SysideAdapter.elements_of_type(model, "Feature", include_subtypes=True)
        if str(getattr(f, "qualified_name", None)) == "fx::Min2::r"
    ]
    expression = result.feature_value_expression
    assert SysideAdapter.is_instance(expression, "OperatorExpression")
    assert str(expression.operator) == "if"
    condition, then_branch, else_branch = operand_bearing_operands(expression)
    assert str(condition.operator) == "<"
    assert SysideAdapter.is_instance(then_branch, "FeatureReferenceExpression")
    assert SysideAdapter.is_instance(else_branch, "FeatureReferenceExpression")
    assert [r.path.leaf.qualified_name for r in inspect_reference_uses(expression)] == [
        "fx::Min2::a",
        "fx::Min2::b",
        "fx::Min2::a",
        "fx::Min2::b",
    ]
    ir = extract_expression_ir(expression)
    assert ir.operator == "if"
    assert ir.operands[0].operator == "<"
    assert [op.reference.source_name for op in ir.operands[1:]] == ["a", "b"]


def test_nested_arithmetic_chain_and_reparsed_text(tmp_path: Path):
    body = "if x > 0.0 ? (cell.energy / x) else (if x < 0.0 ? -x else 0.0)"
    for n in range(2):
        path = tmp_path / f"nested{n}.sysml"
        path.write_text(
            """package Test {
            private import ScalarValues::*;
            part p {
                part cell { attribute energy : Real = 18.0; }
                attribute x : Real = 0.0;
                attribute result : Real = """
            + body
            + """;
            }
        }"""
        )
        model, diagnostics = SysideAdapter.load_model([path])
        assert not diagnostics.contains_errors()
        (result,) = [
            x for x in SysideAdapter.elements_of_type(model, "AttributeUsage") if x.name == "result"
        ]
        expr = result.feature_value_expression
        assert [r.path.leaf.qualified_name for r in inspect_reference_uses(expr)] == [
            "Test::p::x",
            "Test::p::cell::energy",
            "Test::p::x",
            "Test::p::x",
            "Test::p::x",
        ]
        ir = extract_expression_ir(expr)
        assert [node.operator for node in ir.operands] == [">", "/", "if"]
        assert [x.kind for x in ir.operands[2].operands] == ["operator", "operator", "literal"]
        text = reconstruct_expression(expr)
        if n:
            assert text == body
        body = text


@pytest.mark.parametrize("count", [0, 2, 3, 4])
def test_never_follow_an_unowned_branch(count):
    class FeatureReferenceExpression:
        pass

    class OperatorExpression:
        operator = "if"

    op = OperatorExpression()
    branch = FeatureReferenceExpression()
    branch.referent = FeatureReferenceExpression()
    branch.referent.owner = FeatureReferenceExpression()
    op.operands = [branch] * count
    with pytest.raises(SemanticEvidenceError) as raised:
        operand_bearing_operands(op)
    assert raised.value.code is SemanticEvidenceCode.EXPRESSION_KIND_UNSUPPORTED
