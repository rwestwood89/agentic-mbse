"""Describe authored design assignments without evaluating or judging sizing policy."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any
from urllib.parse import unquote

from agentic_mbse.errors import SemanticEvidenceError
from agentic_mbse.sysml.expression import is_literal_node
from agentic_mbse.sysml.reference_use import materialize_operands
from agentic_mbse.sysml.syside_adapter import SysideAdapter as Adapter


def form(expr: Any) -> str:
    """Classify syntax. In particular, 1 + 2 is still a calculation."""
    if expr is None:
        return "unspecified"
    if Adapter.is_instance(expr, "NullExpression"):
        return "null"
    if is_literal_node(expr):
        return "literal"
    if Adapter.is_instance(expr, "FeatureReferenceExpression") or Adapter.is_instance(
        expr, "FeatureChainExpression"
    ):
        return "reference"
    if Adapter.is_instance(expr, "OperatorExpression"):
        op = str(expr.operator)
        if op in ("+", "-", "["):
            args = materialize_operands(expr)
            if len(args) == 1 and op in ("+", "-") and form(args[0]) == "literal":
                return "literal"
            if len(args) == 2 and op == "[" and form(args[0]) == "literal":
                # Describe the magnitude only. The bracket can contain a compound unit.
                return "quantity"
    return "expression"


def inventory(root: Path, scope: Path | None = None) -> list[dict[str, Any]]:
    root = root.resolve(strict=True)
    if not root.is_dir():
        raise ValueError("provide the directory containing the model and its library")
    folder = (root / (scope or Path("designs"))).resolve(strict=True)
    if not folder.is_relative_to(root):
        raise ValueError("design scope must be inside the model root")
    model, diagnostics = Adapter.load_model([root])
    errors = list(diagnostics.errors)
    if errors:
        raise ValueError(f"{len(errors)} model errors. Run agentic-mbse validate on {root} first.")
    rows = []
    for kind in ("AttributeUsage", "ReferenceUsage", "BindingConnectorAsUsage"):
        for element in Adapter.elements_of_type(model, kind):
            owner = element.owner
            if not owner or not any(
                Adapter.is_instance(owner, cls)
                for cls in ("PartDefinition", "PartUsage", "Package")
            ):
                continue
            source = Adapter.get_source_location(element)
            if source is None:
                raise ValueError("missing design source location")
            file, line = source
            path = Path(unquote(file)).resolve()
            if not path.is_relative_to(folder):
                continue
            if not line:
                raise ValueError(f"missing source line for {kind} in {path}")
            assignment = ""
            if kind == "BindingConnectorAsUsage":
                # A bind statement has no direction. Keep its two sides together.
                target = owner.qualified_name
                category = "bind"
                value = Adapter.authored_text(element)
            else:
                target = element.qualified_name
                expr = element.feature_value_expression
                if expr is not None:
                    membership = expr.owning_relationship
                    if not Adapter.is_instance(membership, "FeatureValue"):
                        raise ValueError(f"missing feature value for {target} in {path}")
                    assignment = ("default " if membership.is_default else "") + (
                        ":=" if membership.is_initial else "="
                    )
                category = form(expr)
                value = Adapter.authored_text(expr) if expr is not None else None
            rows.append(
                dict(
                    file=path.relative_to(root).as_posix(),
                    line=line,
                    target=str(target) if target else None,
                    kind=kind,
                    form=category,
                    assignment=assignment,
                    value=value,
                )
            )
    if not rows:
        raise ValueError(f"no explicit design values or declarations found in {folder}")
    return sorted(rows, key=lambda r: (r["file"], r["target"] or "", r["kind"], r["line"]))


def command(args: argparse.Namespace) -> int:
    try:
        rows = inventory(args.root, args.scope)
    except (OSError, ValueError, SemanticEvidenceError) as err:
        print(f"design-values: {err}", file=sys.stderr)
        return 1
    if args.json:
        print(json.dumps(rows, indent=2, ensure_ascii=False))
    else:
        # Omit line numbers in the text view so a new line does not change later rows.
        print("file\ttarget\tform\tassignment\tvalue")
        for row in rows:
            value = json.dumps(row["value"], ensure_ascii=False) if row["value"] is not None else ""
            print(
                row["file"],
                row["target"] or "<unnamed>",
                row["form"],
                row["assignment"],
                value,
                sep="\t",
            )
    return 0


def register(subparsers: Any) -> None:
    parser = subparsers.add_parser(
        "design-values",
        help="List authored design values, expressions and bindings for review",
        description="Read explicit attributes, references and bind statements directly in design packages and parts. This does not evaluate inherited values or decide whether equipment was sized correctly.",
    )
    parser.add_argument("root", type=Path, help="Model directory including its libraries")
    parser.add_argument(
        "--scope", type=Path, help="File or subtree relative to the model root (default designs/)"
    )
    parser.add_argument(
        "--json", action="store_true", help="Include source lines and SysML element kinds"
    )
    parser.set_defaults(func=command)
