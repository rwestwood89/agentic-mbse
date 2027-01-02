"""Local archives preserve origin, content and the copy already in the project."""

import hashlib
from zipfile import ZipFile

import pytest

from agentic_mbse.research import LocalZipSource, load_manifest_rows, register
from tests.test_research.test_register_pdf_chain import METADATA


def test_local_zip(tmp_path, knowledge_tree):
    paths = knowledge_tree.paths
    path = tmp_path / "tables.zip"
    source = LocalZipSource(path)
    with ZipFile(path, "w") as z:
        z.writestr("table.csv", "a,b")
    original = path.read_bytes()
    result = register(source, METADATA, paths=paths)
    assert result.outcome == "registered", result.reason
    (row,) = load_manifest_rows(paths)
    assert row["source_kind"] == "local_zip" and row["origin_path"] == str(path)
    assert row["source_id"] == row["raw_artifact_sha256"] == hashlib.sha256(original).hexdigest()
    assert "table.csv" in (result.path / "output.md").read_text()
    assert register(source, METADATA, paths=paths).outcome == "duplicate"
    with ZipFile(path, "w") as z:
        z.writestr("table.csv", "new")
    refusal = register(source, METADATA, paths=paths)
    assert refusal.outcome == "precondition_failed" and "already exists" in refusal.reason
    assert (paths.raw / path.name).read_bytes() == original
    assert list(load_manifest_rows(paths)) == [row]


@pytest.mark.parametrize("name", ["archive", "archive.zip"])
def test_unreadable_zip(name, tmp_path, knowledge_tree):
    path = tmp_path / name
    path.write_bytes(b"invalid")
    outcome = register(LocalZipSource(path), METADATA, paths=knowledge_tree.paths)
    assert outcome.outcome == ("capture_failed" if name.endswith(".zip") else "precondition_failed")
    assert not knowledge_tree.manifest.exists()
