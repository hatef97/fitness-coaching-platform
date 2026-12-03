# Application grant logging boundary

Ordinary pinned-Caddy integration reference, inspected2026-12-03:

- [Official runtime log configuration](https://caddyserver.com/docs/caddyfile/options#log).
- [Official filter encoder and delete field syntax](https://caddyserver.com/docs/caddyfile/directives/log#filter).

The Phase2 shared-origin gateway removes request URI and request headers from runtime log encoding, including upstream error records. It does not enable access logging or log credentials. Backend Uvicorn access logs remain disabled. Business access audit retains only approved actor/resource/revision metadata, never the grant, object key or medical body. The frontend never navigates to the signed query URI; its existing authenticated request client fetches bytes and initiates a generated-name download.

Test failure tracebacks can include request expressions. The P2-018 evidence runner sanitizes ephemeral grant query values before writing JSON/JUnit; two early failed attempts were sanitized for the same reason, with outcomes unchanged. Original project documents, prior evidence and application behavior were not rewritten. This is normal credential-safe logging, not specialized dependency security research. Actual configuration/operational checks are recorded separately; documentation inspection alone is not an executed log-redaction test.
