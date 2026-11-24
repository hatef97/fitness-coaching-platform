import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time


def test_command_evidence_identifies_the_source_it_actually_executed(tmp_path):
    root = Path(__file__).resolve().parents[2]
    record = tmp_path / "observed.json"
    result = subprocess.run([sys.executable, str(root / "scripts/record-verification.py"), str(record),
        "--", sys.executable, "-c", "print('observable-result')"], capture_output=True, text=True)
    assert result.returncode == 0
    observed = json.loads(record.read_text(encoding="utf-8"))
    identity = observed["source_identity"]
    manifest = json.loads((root / identity["before"]["manifest"]).read_text(encoding="utf-8"))
    assert not identity["changed_during_command"]
    assert manifest["sha256"] == identity["before"]["sha256"] == identity["after"]["sha256"]
    paths = {item["path"] for item in manifest["files"]}
    assert "scripts/record-verification.py" in paths and "backend/apps/accounts/models.py" in paths
    assert not any(".local" in Path(path).parts or "node_modules" in Path(path).parts for path in paths)
    expected = hashlib.sha256(json.dumps(manifest["files"], sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    assert expected == manifest["sha256"]


def test_concurrent_recorders_never_observe_a_partially_published_source_manifest(tmp_path):
    root = Path(__file__).resolve().parents[2]
    isolated = tmp_path / "isolated"
    (isolated / "scripts").mkdir(parents=True)
    recorder = isolated / "scripts/record-verification.py"
    recorder.write_bytes((root / "scripts/record-verification.py").read_bytes())
    marker = isolated / "boundary-ready"
    wrapper = tmp_path / "delayed-filesystem.py"
    wrapper.write_text('''import os, runpy, sys, time
from pathlib import Path
marker = Path(sys.argv.pop(1))
script = sys.argv.pop(1)
original_open, original_link = Path.open, os.link
def wait_at_publication():
    marker.write_text("ready")
    time.sleep(1)
def delayed_open(path, mode="r", *args, **kwargs):
    handle = original_open(path, mode, *args, **kwargs)
    if mode == "x" and path.parent.name == "source-identities":
        wait_at_publication()
    return handle
def delayed_link(source, destination, *args, **kwargs):
    if Path(destination).parent.name == "source-identities":
        wait_at_publication()
    return original_link(source, destination, *args, **kwargs)
Path.open, os.link = delayed_open, delayed_link
sys.argv[0] = script
runpy.run_path(script, run_name="__main__")
''', encoding="utf-8")
    writer_record, reader_record = tmp_path / "writer.json", tmp_path / "reader.json"
    command = ["--", sys.executable, "-c", "print('observed')"]
    writer = subprocess.Popen([sys.executable, str(wrapper), str(marker), str(recorder), str(writer_record), *command],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    try:
        deadline = time.monotonic() + 10
        while not marker.exists() and time.monotonic() < deadline and writer.poll() is None:
            time.sleep(0.01)
        assert marker.exists(), "Writer must reach the real filesystem publication boundary"
        reader = subprocess.run([sys.executable, str(recorder), str(reader_record), *command],
            capture_output=True, text=True, timeout=10)
        assert reader.returncode == 0, reader.stderr
        _, writer_error = writer.communicate(timeout=10)
        assert writer.returncode == 0, writer_error
        first, second = [json.loads(p.read_text(encoding="utf-8")) for p in [writer_record, reader_record]]
        assert first["source_identity"]["before"] == second["source_identity"]["before"]
        assert not first["source_identity"]["changed_during_command"]
        assert not second["source_identity"]["changed_during_command"]
    finally:
        if writer.poll() is None:
            writer.terminate()
            writer.communicate(timeout=5)
