"""Review supplied values with a live model, independently of validation scores."""

import json
from pathlib import Path

import pytest

from agentic_mbse.cli import main
from agentic_mbse.cli.design_values import inventory

FIXTURE = Path(__file__).parent / "fixtures/sump_pump"


@pytest.mark.parametrize(
    ("tree", "form", "value"),
    [
        ("right", "quantity", "0.25 [m^3/s]"),
        ("wrong", "reference", "sizing.capacity"),
    ],
)
def test_review_pump_capacity(tree, form, value, capsys):
    root = FIXTURE / tree / "models"
    assert main(["design-values", str(root), "--json"]) == 0
    rows = json.loads(capsys.readouterr().out)
    assert all(r["file"] == "designs/station/station.sysml" for r in rows)
    (pump,) = [r for r in rows if r["target"].endswith("::pump::installed_flow_capacity")]
    assert (pump["kind"], pump["form"], pump["value"], pump["assignment"]) == (
        "ReferenceUsage",
        form,
        value,
        "=",
    )
    assert value in (root / pump["file"]).read_text().splitlines()[pump["line"] - 1]
    assert not any("::demand::" in r["target"] for r in rows)
    assert inventory(root, Path(pump["file"])) == rows


def example(tmp_path):
    directory = tmp_path / "two designs"
    directory.mkdir()
    source = directory / "choice.sysml"
    source.write_text("""package Values {
        private import ScalarValues::*;
        part def 'Test pump' {
            attribute limit : Real default = 4.0;
            attribute required : Real;
        }
        part pump : 'Test pump' {
            :>> limit = 3.0;
            attribute offset : Real = -1.0;
            attribute computed : Real = 1.0 + 2.0;
            attribute referral : Real = limit;
            attribute pending : Real;
            bind pending = computed;
        }
    }""")
    return source


def test_local_declarations_defaults_and_binds(tmp_path):
    source = example(tmp_path)
    rows = inventory(tmp_path, source.relative_to(tmp_path))
    values = {r["target"]: r for r in rows}
    assert len(rows) == 8
    assert values["Values::'Test pump'::limit"]["assignment"] == "default ="
    assert values["Values::pump::limit"]["assignment"] == "="
    assert values["Values::pump::computed"]["form"] == "expression"
    assert values["Values::pump::offset"]["form"] == "literal"
    assert values["Values::pump::referral"]["form"] == "reference"
    assert values["Values::pump::pending"]["form"] == "unspecified"
    assert values["Values::pump"]["form"] == "bind"
    assert "pending = computed" in values["Values::pump"]["value"]


def test_text_diff_ignores_line_shifts_and_keeps_qualified_names(tmp_path, capsys):
    source = example(tmp_path)
    argv = ["design-values", str(tmp_path), "--scope", "two designs"]
    assert main(argv) == 0
    first = capsys.readouterr().out
    assert "Values::pump::computed\texpression\t=\t" in first
    source.write_text("\n" + source.read_text())
    assert main(argv) == 0
    assert capsys.readouterr().out == first


@pytest.mark.parametrize("failure", ["empty", "parse", "scope", "outside"])
def test_reject_incomplete_report(tmp_path, capsys, failure):
    directory = tmp_path / "designs"
    directory.mkdir()
    path = directory / "site.sysml"
    path.write_text("package Empty;" if failure != "parse" else "package { attribute a = ;")
    argv = ["design-values", str(tmp_path), "--json"]
    if failure in ("scope", "outside"):
        argv.extend(["--scope", "missing" if failure == "scope" else ".."])
    assert main(argv) == 1
    result = capsys.readouterr()
    assert not result.out and "design-values" in result.err
