"""The artifact-verification interface must reject changed extracted caches."""
from pathlib import Path
import runpy
import zipfile

import pytest


@pytest.mark.parametrize("tamper", ["changed", "additional"])
def test_verified_archive_rejects_modified_cached_source(tmp_path, tamper):
    tools = runpy.run_path(str(Path(__file__).parents[2] / "scripts/build-phase2-storage.py"))
    archive = tmp_path / "source.zip"
    with zipfile.ZipFile(archive, "w") as bundle:
        bundle.writestr("source/main.go", "approved source")
    extracted = tmp_path / "extracted"
    with zipfile.ZipFile(archive) as bundle:
        bundle.extractall(extracted)
    tools["verify_archive_tree"](archive, extracted)
    if tamper == "changed":
        (extracted / "source/main.go").write_text("unapproved edit")
    else:
        (extracted / "source/unapproved.go").write_text("additional input")
    with pytest.raises(RuntimeError, match="cache|source|archive"):
        tools["verify_archive_tree"](archive, extracted)


def test_build_environment_ignores_ambient_executable_selectors(tmp_path, monkeypatch):
    tools = runpy.run_path(str(Path(__file__).parents[2] / "scripts/build-phase2-storage.py"))
    monkeypatch.setenv("GOROOT", "untrusted-compiler")
    monkeypatch.setenv("GOCACHEPROG", "untrusted-program")
    monkeypatch.setenv("GOTOOLCHAIN", "auto")
    monkeypatch.setenv("GOFLAGS", "-toolexec=untrusted-program")
    environment = tools["build_environment"](tmp_path, tmp_path / "toolchain")
    assert environment["GOROOT"] == str(tmp_path / "toolchain/go")
    assert environment["GOCACHEPROG"] == ""
    assert environment["GOTOOLCHAIN"] == "local"
    assert environment["GOFLAGS"] == ""
