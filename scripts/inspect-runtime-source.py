"""Hash only application Python sources inside a selected local runtime."""
import hashlib
import json
from pathlib import Path
import sys

root = Path("/app").resolve()
rows = []
for relative in sys.argv[1:]:
    path = (root / relative).resolve()
    if (not path.is_relative_to(root) or not relative.startswith(("apps/", "shared/", "config/"))
            or path.suffix != ".py"):
        raise RuntimeError("Only application Python source hashes are permitted.")
    rows.append({"path": relative, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()})
if not rows:
    raise RuntimeError("No source paths supplied.")
print(json.dumps(rows))
