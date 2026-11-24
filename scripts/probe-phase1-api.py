"""Observe documented local API rejection/bootstrap behavior without retaining secrets."""
import http.cookiejar
import argparse
import json
from pathlib import Path
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--origin", choices=["http://localhost:8084", "http://localhost:8086", "http://localhost:8087"], default="http://localhost:8084")
    origin = parser.parse_args().origin
    jar = http.cookiejar.CookieJar()
    client = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
    results = []

    def call(method, path, expected, body=None, csrf=None):
        headers = {"Accept": "application/json", "Origin": origin}
        if csrf:
            headers["X-CSRFToken"] = csrf
        data = json.dumps(body).encode() if body is not None else None
        if data is not None:
            headers["Content-Type"] = "application/json"
        request = urllib.request.Request(origin + path, data=data, method=method, headers=headers)
        try:
            response = client.open(request, timeout=20)
        except urllib.error.HTTPError as error:
            response = error
        raw = response.read()
        content_type = response.headers.get("Content-Type", "")
        payload = json.loads(raw) if "json" in content_type else {}
        results.append({"method": method, "path": path, "expected": expected, "status": response.status,
                        "error_code": payload.get("code"),
                        "no_store": "no-store" in response.headers.get("Cache-Control", ""),
                        "bearer_challenge": response.headers.get("WWW-Authenticate") == "Bearer"})
        assert response.status == expected, "Unexpected status for " + path
        return payload

    bootstrap = call("GET", "/api/v1/auth/csrf/", 200)
    assert isinstance(bootstrap.get("csrfToken"), str)
    csrf = bootstrap["csrfToken"]
    assert any(c.name == "fcp_csrf" and c.path == "/" and c.has_nonstandard_attr("HttpOnly")
               and c.get_nonstandard_attr("SameSite") == "Strict" for c in jar)
    call("GET", "/api/v1/me/", 401)
    call("GET", "/api/v1/dashboards/athlete/", 401)
    call("GET", "/api/v1/dashboards/coach/", 401)
    call("POST", "/api/v1/auth/session/refresh/", 403, {})
    call("POST", "/api/v1/auth/session/refresh/", 401, {}, csrf)
    call("POST", "/api/v1/auth/session/logout/", 403, {})
    identity = {"phone": "invalid-number"} if origin.endswith(":8087") else {"email": "invalid-address"}
    call("POST", "/api/v1/auth/registration/request/", 400, {**identity, "role": "ATHLETE"}, csrf)
    call("POST", "/api/v1/auth/login/request/", 400, identity, csrf)
    call("GET", "/api/v1/auth/registration/verify/", 404)
    call("GET", "/api/v1/auth/login/verify/", 404)
    call("GET", "/admin/accounts/user/", 403)
    assert all(r["no_store"] for r in results[:7])
    assert results[1]["bearer_challenge"]
    print(json.dumps({"origin": origin, "checks": results,
                      "csrf_cookie_attributes_observed": True,
                      "limits": "Unauthenticated/bootstrap/invalid-syntax representative calls only; no successful auth or timing claim"}))


if __name__ == "__main__":
    main()
