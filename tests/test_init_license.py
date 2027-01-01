"""The SysIDE setup hint is public. The owner controls the local credentials."""

import os
import stat
import subprocess

import pytest

from tests.helpers.l6_projects import run_cli


def initialize(folder, *flags):
    code, text = run_cli("init", "--assistant", "claude", *flags, str(folder))
    assert code == 0
    assert "SYSIDE_LICENSE_KEY" in text
    assert "test-marker" not in text
    return text


@pytest.mark.parametrize("flags", [(), ("--execution-target", "generated")])
def test_fresh_license_setup(tmp_path, monkeypatch, flags):
    monkeypatch.setenv("SYSIDE_LICENSE_KEY", "test-marker")
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    initialize(tmp_path, *flags)
    env = tmp_path / ".env"
    assert env.is_file() and not env.is_symlink()
    assert env.stat().st_size > 0
    if os.name == "posix":
        assert stat.S_IMODE(env.stat().st_mode) & 0o077 == 0
    subprocess.run(["git", "check-ignore", "-q", ".env"], cwd=tmp_path, check=True)
    readme = (tmp_path / "README.md").read_text()
    assert "SYSIDE_LICENSE_KEY" in readme and "--env-file .env" in readme
    assert "test-marker" not in readme
    assert "test-marker" not in (tmp_path / ".agentic-mbse/install.json").read_text()
    assert not any(
        "test-marker" in line or not line.startswith("#") for line in env.read_text().splitlines()
    )


@pytest.mark.parametrize("force", [False, True])
@pytest.mark.parametrize("kind", ["existing", "link", "broken", "directory"])
def test_license_file_is_never_replaced(tmp_path, force, kind):
    env = tmp_path / ".env"
    owner = tmp_path / "owner"
    if kind == "directory":
        env.mkdir()
    elif kind == "existing":
        env.write_text("test-marker")
    else:
        env.symlink_to(owner)
        if kind == "link":
            owner.write_text("test-marker")
    before = env.lstat()
    initialize(tmp_path, *(["--force"] if force else []))
    after = env.lstat()
    assert (after.st_ino, after.st_mtime_ns, after.st_size) == (
        before.st_ino,
        before.st_mtime_ns,
        before.st_size,
    )
    if kind == "link":
        assert owner.read_text() == "test-marker"
    elif kind == "broken":
        assert not owner.exists()
