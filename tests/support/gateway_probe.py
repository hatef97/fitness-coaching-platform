"""Real HTTP probe from an edge-only network peer. Output excludes secrets."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import http.client
import json
from pathlib import Path
import socket
import sys
import time
import uuid


def post(purpose, email, forged=()):
    connection = http.client.HTTPConnection("gateway", 8080, timeout=15)
    connection.request("GET", "/api/v1/auth/csrf/", headers={"Host": "localhost:8083"})
    response = connection.getresponse()
    cookie = response.getheader("Set-Cookie").split(";", 1)[0]
    token = json.loads(response.read())["csrfToken"]
    payload = {"email": email}
    if purpose == "registration":
        payload["role"] = "ATHLETE"
    body = json.dumps(payload).encode()
    connection.putrequest("POST", f"/api/v1/auth/{purpose}/request/", skip_host=True)
    for name, value in [("Host", "localhost:8083"), ("Content-Type", "application/json"),
                        ("Content-Length", str(len(body))), ("Cookie", cookie), ("X-CSRFToken", token), *forged]:
        connection.putheader(name, value)
    start = time.perf_counter()
    connection.endheaders(body)
    response = connection.getresponse()
    value = json.loads(response.read())
    elapsed = (time.perf_counter() - start) * 1000
    connection.close()
    return {"status": response.status, "elapsed_ms": elapsed,
            "fields": sorted(value), "message": value.get("message"),
            "code": value.get("code")}


mode, output = sys.argv[1:3]
records = []
if mode.startswith("matrix-"):
    _, peer, condition = mode.split("-")
    fixtures = json.loads(Path("/fixtures/identities.json").read_text())
    selected = [row for index, row in enumerate(fixtures)
                if index % 2 == (0 if peer == "a" else 1)
                and (row["sample"] == 0 if condition == "baseline" else row["sample"] > 0)]
    # Alternating fixtures interleave account states rather than batching by role.
    for row in selected:
        result = post(row["purpose"], row["email"])
        records.append({"state": row["state"], "sample": row["sample"], "purpose": row["purpose"],
                        "smtp_condition": condition, **result})
    assert all(row["status"] == 202 for row in records)
    assert len({row["message"] for row in records}) == 1
    assert all(row["fields"] == ["challenge_id", "expires_in", "message"] for row in records)
elif mode == "concurrent-forgery":
    def request(index):
        return post("registration", f"burst-{uuid.uuid4().hex}@example.test",
                    [("X-Forwarded-For", f"203.0.113.{index+1}"), ("X-FCP-Client-IP", f"198.51.100.{index+1}")])
    with ThreadPoolExecutor(max_workers=30) as executor:
        records = list(executor.map(request, range(30)))
    assert sum(row["status"] == 202 for row in records) == 20
    assert sum(row["status"] == 429 for row in records) == 10
    for forged in [
        [("Forwarded", "for=203.0.113.1")], [("X-Real-IP", "203.0.113.2")],
        [("X-Forwarded-For", "203.0.113.3"), ("X-Forwarded-For", "203.0.113.4")],
        [("X-FCP-Client-IP", "garbage"), ("X-FCP-Client-IP", "::1")],
        [("Forwarded", 'for="[2001:db8::1]"'), ("X-Forwarded-For", "::ffff:192.0.2.1")],
        [("X-Forwarded-Proto", "https,http"), ("X-Real-IP", "203.0.113.5")],
    ]:
        result = post("registration", f"forged-{uuid.uuid4().hex}@example.test", forged)
        assert result["status"] == 429
        records.append({"forged_header_names": [name for name, _ in forged], **result})
elif mode == "independent-peer":
    records = [post("registration", f"independent-{uuid.uuid4().hex}@example.test")]
    assert records[0]["status"] == 202
    # Edge-only peers cannot resolve/connect to the private backend.
    try:
        with socket.create_connection(("backend", 8000), timeout=2):
            raise AssertionError("Backend is directly reachable from the edge peer")
    except (socket.gaierror, TimeoutError, ConnectionRefusedError):
        pass
else:
    raise ValueError("Unknown probe mode")

Path(output).write_text(json.dumps({"executed_utc": datetime.now(timezone.utc).isoformat(),
                                   "mode": mode, "records": records}, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({"mode": mode, "checks": len(records), "statuses": {str(status): sum(row["status"] == status for row in records) for status in {row["status"] for row in records}}}))
