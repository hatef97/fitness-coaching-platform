"""Read-only probes against the exact isolated local phone-demo networks."""
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
DESTINATION = ROOT / "docs/verification/cp1-01/registration/real-network-boundary.json"
if DESTINATION.exists():
    raise RuntimeError("Keep existing evidence; select a reviewed new record for a repeat.")

PROGRAM = r'''
import json,sys
from urllib.request import Request,urlopen
from urllib.error import HTTPError
target=sys.argv[1]
headers={'Host':'localhost:8087','X-FCP-Client-IP':'127.0.0.1','X-Forwarded-For':'127.0.0.1',
         'X-Forwarded-Proto':'http','Forwarded':'for=127.0.0.1'}
try:
    with urlopen(Request(target+'/api/v1/auth/csrf/',headers=headers),timeout=10) as r:
        status=r.status
except HTTPError as r:
    status=r.code
print(json.dumps({'status':status,'forged_loopback_headers':True,'body_or_cookie_values_recorded':False}))
'''

observations = []
for network, target, expected in [
    ("fcp-p1001-phone-demo_edge", "http://gateway:8080", 403),
    ("fcp-p1001-phone-demo_private", "http://backend:8000", 400),
]:
    result = subprocess.run(["docker", "run", "--rm", "--network", network,
        "python:3.14.10-slim-bookworm", "python", "-c", PROGRAM, target],
        capture_output=True, text=True, encoding="utf-8", check=True)
    actual = json.loads(result.stdout)
    assert actual["status"] == expected, "Untrusted network access was not denied"
    observations.append({"network": network, "target": target, **actual})

with urlopen("http://localhost:8087/api/v1/auth/csrf/", timeout=10) as response:
    assert response.status == 200
    loopback = {"status": response.status, "cache_control": response.headers.get("Cache-Control"),
                "body_or_cookie_values_recorded": False}
names = [f"fcp-p1001-phone-demo-{name}-1" for name in ("gateway", "backend", "postgres", "redis", "mailpit")]
inspected = json.loads(subprocess.check_output(["docker", "inspect", *names], text=True, encoding="utf-8"))
bindings = {item["Name"].lstrip("/"): item["HostConfig"]["PortBindings"] or {} for item in inspected}
assert bindings[names[0]] == {"8080/tcp": [{"HostIp": "127.0.0.1", "HostPort": "8087"}]}
assert all(not bindings[name] for name in names[1:])
result = {"observed_utc": datetime.now(timezone.utc).isoformat(), "untrusted_peer_probes": observations,
    "real_host_loopback": loopback, "published_ports": bindings,
    "limits": "Controlled local networks/loopback only; not a public deployment or proof against a hostile host/root"}
DESTINATION.write_text(json.dumps(result, indent=2), encoding="utf-8")
print(json.dumps({"untrusted_peer_probes_denied": len(observations), "real_loopback_status": 200,
    "gateway_published_loopback_only": True, "backend_and_data_ports_unpublished": True, "OTP_requests_or_disclosures": 0}))
