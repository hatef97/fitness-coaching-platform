"""Record an explicitly supplied, secret-free verification command and output."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.stderr.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parents[1]


def source_snapshot():
    """Identify public source/locks/contract bytes; never read private runtime state."""
    excluded = {".git", ".local", "node_modules", ".venv", ".next", ".next-prod", "__pycache__",
                ".pytest_cache", "test-results", ".mypy_cache", ".ruff_cache"}
    paths = []
    for source in ("backend", "frontend", "infra", "scripts", "tests"):
        for directory, folders, names in os.walk(ROOT / source):
            folders[:] = [name for name in folders if name not in excluded and not (Path(directory) / name).is_symlink()]
            for name in names:
                path = Path(directory) / name
                if not path.is_symlink() and not name.startswith(".env") and path.suffix not in {".pyc", ".pyo", ".tsbuildinfo"}:
                    paths.append(path)
    for name in ("AGENTS.md", "docs/PROJECT_RULES.md", "docs/specifications/phase-1-specification.md",
                 "docs/specifications/phase-1-acceptance-checklist.md", "docs/specifications/phase-1-technical-plan.md",
                 "docs/specifications/phase-1-amendment-01-phone-ui-proposal.md"):
        path = ROOT / name
        if path.is_file():
            paths.append(path)
    files = [{"path": path.relative_to(ROOT).as_posix(), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
             for path in sorted(paths)]
    digest = hashlib.sha256(json.dumps(files, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    location = ROOT / "docs/verification/source-identities" / (digest + ".json")
    manifest = {"sha256": digest, "files": files}
    location.parent.mkdir(parents=True, exist_ok=True)
    if not location.exists():
        descriptor, temporary_name = tempfile.mkstemp(prefix=".source-", suffix=".tmp", dir=location.parent)
        try:
            with os.fdopen(descriptor, "w", encoding="utf-8") as output:
                json.dump(manifest, output, indent=2)
                output.flush()
                os.fsync(output.fileno())
            try:
                # Publish complete bytes atomically without replacing another
                # recorder's immutable identity. Both paths are on one volume.
                os.link(temporary_name, location)
            except FileExistsError:
                pass
        finally:
            Path(temporary_name).unlink()
    if json.loads(location.read_text(encoding="utf-8")) != manifest:
        raise RuntimeError("Existing source identity differs; preserve and investigate it.")
    return {"sha256": digest, "manifest": location.relative_to(ROOT).as_posix(), "files": len(files)}

parser = argparse.ArgumentParser()
parser.add_argument("record")
parser.add_argument("--cwd", default=".")
parser.add_argument("command", nargs=argparse.REMAINDER)
args = parser.parse_args()
command = args.command
if command and command[0] == "--":
    command = command[1:]
started = datetime.now(timezone.utc).isoformat()
before_source = source_snapshot()
try:
    result = subprocess.run(command, cwd=args.cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
except OSError as error:
    record = {"started_utc": started, "finished_utc": datetime.now(timezone.utc).isoformat(),
              "cwd": str(Path(args.cwd).resolve()), "command": command, "exit_code": None,
              "execution_status": "not-started", "runner_error": type(error).__name__,
              "source_identity": {"before": before_source, "after": None, "changed_during_command": None}}
    path = Path(args.record)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Verification executable could not start; no test outcome is claimed.", file=sys.stderr)
    sys.exit(1)
after_source = source_snapshot()
record = {"started_utc": started, "finished_utc": datetime.now(timezone.utc).isoformat(),
          "cwd": str(Path(args.cwd).resolve()), "command": command,
          "exit_code": result.returncode, "stdout": result.stdout, "stderr": result.stderr,
          "source_identity": {"before": before_source, "after": after_source,
                              "changed_during_command": before_source["sha256"] != after_source["sha256"]}}
path = Path(args.record)
path.parent.mkdir(parents=True, exist_ok=True)
path.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(result.stdout)
print(result.stderr, file=sys.stderr)
sys.exit(result.returncode)
