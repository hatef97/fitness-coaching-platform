# Bounded Docker recovery assessment — 2026-11-23

Owner authorized non-destructive diagnosis and continuation only after environment checks. No Docker Desktop/Engine/Windows/WSL restart, context/settings change, prune, volume/database/secret recreation, force removal or unrelated-service operation was performed.

## Observed recovery and cause limits

`initial-assessment.json`: Docker Engine20.10.17/Desktop4.11.1 returned version successfully in0.14s. Default local named-pipe endpoint is correct; no DOCKER_HOST/CONTEXT/API/TLS override. Desktop uses Hyper-V, WSL engine disabled and WSL executable absent. Windows had about1.87GiB available physical memory and15.34GiB freeC:; Docker VM is limited to2GiB/4CPU/1GiBswap. First diagnostic harness stopped at the absent WSL executable before persisting results; the corrected harness handles absent executables and writes each probe incrementally. No success is inferred from that incomplete attempt.

No recovery mutation was needed: connectivity had returned before new probes. Previously pending19-app stop request completed; `service-state.json` confirms all19stopped. All fitness data containers healthy, no observed OOM/restart count. Gateways depending on stopped apps are not claimed healthy. Unrelated MySQL is running but records OOMKilled=true/restart_count18; it was not changed or repaired here.

`kernel-memory-events.json` records a global VM OOM event at the host-log timestamp19:12:39Z, killing mysqld; embedded guest timestamp differs, so do not silently assume synchronized clocks. Docker logs showed repeated deadlines during the control failure. This establishes memory exhaustion during the incident and supports resource pressure as a contributor. The exact allocation/trigger and causal chain for every API timeout are not proven. Client configuration/WSL failure are not supported by current evidence. Current responsiveness alone does not establish future stability.

## Preservation and resume gates

- External runtime-blocked ZIP SHA256 `368e1089d713e4a80803d241cea033e474eeb9f3f57b0a9a3ede0506a5165131` rechecked; all2660entries pass CRC, checkpoint/hidden ticket present, private.local excluded.
- `preservation-and-isolation.json`: seven legacy database aggregate account/public/test-domain counts exactly match pre-incident inventory (333accounts). Queries used PostgreSQL read-only transactions. This is aggregate preservation evidence, not a claim of a byte-for-byte historical data snapshot comparison.
- New phone-demo has4PHONE_DEMO accounts,2Athlete/2Coach profiles,8session rows and applied accounts0005/public_auth0003. No data reset, account relabel or migration rerun.
- Existing private profile/env/allowlist files still present; secret values not emitted. Volume mounts inspected and retained.
- Test control database marker `fcp-isolated-test-cluster-v1`; internal test network contains only the three test data services, no demo/development/unrelated member. Existing guarded test hooks still enforce target/role/cluster and deny reuse/no-migration shortcuts.
- Phone-demo Compose config matches explicit dedicated mode/database/profile, sole gateway127.0.0.1:8087published, no direct backend/data ports.

P1-022 resumes after these checks. Serialize tests/builds; keep the19saved apps stopped during PostgreSQL work and start only the required candidate services for browser verification. Do not repeat the bulk19-app start on this2GiBVM. Existing data services and unrelated workloads remain running. Any engine restart or resource-setting change still needs explicit approval. P1-022 completion depends on its actual regressions and independent review, not this recovery assessment.
