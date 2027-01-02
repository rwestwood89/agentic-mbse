"""The optional example must work from the public documentation resolver."""

from pathlib import Path

import pytest

from agentic_mbse.cli import get_docs_dir
from agentic_mbse.sysml.syside_adapter import get_syside

ROOT = get_docs_dir() / "patterns"
EXAMPLE = ROOT / "ac-storage"


def test_guide_and_files():
    assert "(ac-storage.md)" in (ROOT / "README.md").read_text()
    doc = (ROOT / "ac-storage.md").read_text()
    paths = sorted(p.relative_to(ROOT).as_posix() for p in EXAMPLE.rglob("*.sysml"))
    assert paths == ["ac-storage/designs/offers.sysml", "ac-storage/library/offer.sysml"]
    for name in paths:
        assert f"({name})" in doc


def native(folder: Path):
    syside = get_syside()
    model, diagnostics = syside.load_model([str(p) for p in sorted(folder.rglob("*.sysml"))])
    assert not list(diagnostics.errors)
    compiler = syside.Compiler()
    outputs = {}
    for offer in model.elements(syside.PartUsage):
        if not str(offer.qualified_name).startswith("ac_offers::"):
            continue
        row = {}
        for key in (
            "full_charge_h",
            "priced_year",
            "hourly_retention",
            "taper_mwh",
            "capital_cost",
            "fixed_om_cost",
        ):
            (feature,) = [f for f in offer.inherited_features.collect() if f.name == key]
            value, report = compiler.evaluate_feature(feature, scope=offer, stdlib=model.lib)
            assert not list(report.diagnostics)
            row[key] = value
        outputs[offer.name] = row
    return outputs


def test_synthetic_offers():
    rows = native(EXAMPLE)
    assert set(rows) == {"short_store", "long_store"}
    assert rows["short_store"] == pytest.approx(
        dict(
            full_charge_h=2.5,
            priced_year=2025,
            hourly_retention=1,
            taper_mwh=0,
            capital_cost=1200000,
            fixed_om_cost=0,
        )
    )
    assert rows["long_store"] == pytest.approx(
        dict(
            full_charge_h=10,
            priced_year=2025,
            hourly_retention=0.96 ** (1 / 24),
            taper_mwh=3,
            capital_cost=-1,
            fixed_om_cost=15000,
        )
    )


def test_inputs_belong_to_each_usage(tmp_path):
    import shutil

    trial = tmp_path / "isolated"
    shutil.copytree(EXAMPLE, trial)
    path = trial / "designs" / "offers.sysml"
    text = path.read_text()
    path.write_text(text.replace("output_mwh = 8.0;", "output_mwh = 16.0;"))
    rows = native(trial)
    assert rows["short_store"]["full_charge_h"] == 5
    assert rows["short_store"]["capital_cost"] == 2400000
    assert rows["long_store"]["full_charge_h"] == 10


def test_capital_still_known_when_maintenance_unpriced(tmp_path):
    import shutil

    folder = tmp_path / "unquoted"
    shutil.copytree(EXAMPLE, folder)
    path = folder / "designs" / "offers.sysml"
    text = path.read_text()
    path.write_text(text.replace("fixed_om_available = 1;", "fixed_om_available = 0;", 1))
    rows = native(folder)
    assert rows["short_store"]["fixed_om_cost"] == -1
    assert rows["short_store"]["capital_cost"] == 1200000
    assert rows["long_store"]["fixed_om_cost"] == 15000


@pytest.mark.syside
def test_distributed_model_validates(tmp_path):
    """This example spans two files. Keep the same checks as the fenced examples."""
    import json

    from agentic_mbse.cli import main

    report = tmp_path / "report.json"
    main(
        [
            "validate",
            "--complete",
            "--execution-target=generated",
            f"--json-report={report}",
            str(EXAMPLE),
        ]
    )
    levels = json.loads(report.read_text())["levels"]
    assert {row["level"] for row in levels} == set(range(1, 7))
    assert all(row["status"] == "passed" for row in levels), levels


@pytest.mark.syside
def test_distributed_model_generates():
    import os
    import shutil
    import subprocess

    tool = os.environ.get("SYSML_CODEGEN") or shutil.which("sysml-codegen")
    if tool is None:
        pytest.skip("sysml-codegen not found (set SYSML_CODEGEN or put it on PATH)")
    run = subprocess.run([tool, "check", "--models", str(EXAMPLE)], capture_output=True, text=True)
    output = run.stdout + run.stderr
    assert run.returncode == 0, output
    assert "manual stub" not in output and "nothing to generate" not in output.lower(), output
