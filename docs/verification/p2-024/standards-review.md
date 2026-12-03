# P2-024 independent Standards review

Reviewed2026-12-04 against fixed baseline/HEAD `3de1347bd3cb4456346102cbce83d85496ccc3a2`; no commits since baseline. Comparison: `git diff 3de1347bd3cb4456346102cbce83d85496ccc3a2 --`, plus the scoped untracked files identified below. Source review only; no tests or runtime operations executed. Historical evaluation scripts/configuration were excluded and not read or run.

Standards sources: root AGENTS.md, PROJECT_RULES sections3/6/7/9, development-workflow (verification, Docker reliability and evidence rules), complete P2-024 ticket, installed code-review smell baseline. No separate CODING_STANDARDS.md or CONTRIBUTING.md was found. Generated schema/catalog artifacts were inspected for provenance and representation; this is not fresh database/schema verification.

## Hard violations

- **Medium — restoration success does not establish frontend health.** `scripts/verify-phase2-clean-storage-install.py:85–90` runs `docker start` and immediately records `new_services_stopped_and_owned_frontend_restored=true`. The frontend has a real healthcheck, but the verifier never waits for it or checks readiness after restoring the paused service. A container that starts and subsequently fails can therefore leave this verifier reporting successful recovery. `docs/agents/development-workflow.md`, “Docker and environment reliability,” explicitly requires: “restore them afterward and check health.” Add a bounded health/readiness check before recording restoration success, retain its result, and fail truthfully on unhealthy/timeout. The later runtime receipt showing a healthy frontend supports this particular execution; it does not close the reusable verifier’s missing check.

**Focused correction reread:** The parent corrected the verifier during review. Corrected SHA-256 `5bf4acb1578e3453eb6e5f3186bfb726291e85da295f950bbd00d6c2064a24f1` now checks restored frontend health with30 bounded attempts, records success only after `healthy`, and marks cleanup failed on timeout/error. Rerun receipts use unique UTC paths/exclusive creation. This closes the finding at source level; operational rerun is parent-owned and was not independently executed here. The hash list below preserves the original review snapshot.

## Heuristic smells

None worth reporting at this scope. The small operator tools and explicit profile guards do not warrant a general abstraction or unrelated refactor.

Totals:1 original documented-standard finding, source correction reread;0 unresolved source findings,0 heuristic findings. No acceptance or phase completion is inferred.

## Exact reviewed SHA-256 identities

```text
0ae6b52645a09427e044c81fd6c2b871370e0c84c6a4275acf969816d98c23cd  backend/config/settings/base.py
9778bf353c8ab47efd1c303fbad08854b9da1c363af9e2dc9f768a332b85c0bb  backend/tests/test_public_contract.py
65b23c42647f61c84b5d978030c1bebc7d54cb7c5e8887f62975c8035ad756a8  backend/tests/test_phase2_demonstration.py
17dbb8677ece3a795c5b4277e3b8e03e924028c71cbd2040dbc69c9feede59fb  frontend/Dockerfile
ad9b0a83787ed75bac6e25f15a30038ea8c8cf1a445c45a5cb13c3f6f74e4980  infra/compose.phase2-phone-demo.yaml
ad61d0b6aa291f2737dcabb4088bfc5a988671a0dc11d3917d533bdda626f80f  infra/compose.phase2-worker.yaml
cb4c830c83f5703114247e8d7b24b6c08d3d25033ba1aeb2dd2601d85588d92d  scripts/prepare-phase2-storage.py
88c132a92f13293949a1c9c8e877bb1de6d69869ab3246db199b1b327d09c037  scripts/prepare-phone-phase2.mjs
969485de3f8890f70fb955ea7ead1b995d1ba1f78e9a14bf9e37a878642491e9  scripts/provision-phase2-phone-coach.py
a38e2a82cf4aaf0de336975ec3984f6f545e9e0fd54e2a6265892ac69ff9bf12  scripts/verify-phase2-clean-storage-install.py
2fb4ac4a90d14a5ae778ff46e345d80249956132bcf087ac7c61578aed2ee7a2  scripts/build-phase2-database-docs.py
287d89f8f29c767afdcc3953d0af429a99f77361f159cd4c858a89c8a5e4d448  scripts/open-phase2-demo.mjs
c63f52cf72720be42ef6e12394126114678f675745acd1e50304dbc4e36c23be  tests/e2e/phone-phase2-professor-demo.spec.ts
5ac714e798cddcb4e0df0bf6585aa8c43106cdf93d60a2d592dff1487c080cec  docs/api/phase-2-delivered-contract.md
eb631bc3fc9ab8dabb418f9d3d8483909149e2566526508998ce14691de3cd57  docs/api/phase-2-openapi.json
c93c01284f777e44ba48a9293177ce5c23845235d3161bed502aac7ecbd303f0  docs/architecture/phase-2-delivered-architecture.md
df2cb602dc65683b66f03ecb4071d2f93fb068997d08613109e634b136018c34  docs/database/phase-2-physical-erd.md
c628c756dac85d845e790aa5eab4f4e1e88382f958588134d6b19ab5dae75129  docs/demo/phase-2-professor-demonstration.md
047b1bc80d8505cbf4c80e9632d480d9a81fbdfeecd6607078fee27ceb6b0ce1  docs/specifications/phase-2-srs-delivered.md
10459fffb663148372ce798ab77b2abe6266a552fd87c7e4093c204487cf21da  docs/verification/p2-024/README.md
c18ce0ec4a247ab26399443f991324797fc684b851d5fca12a7fdeaa926cc500  docs/verification/p2-024/current-runtime-and-openapi.json
58c2662917445266415c436865def3dd47398bbaa07906cd7f2b3df6a271fc67  docs/verification/p2-024/current-schema-catalog.json
8197b28a57fa88797b735137bee94d374314e43622a47bbe21c4e66ed2c5cab8  docs/verification/p2-024/clean-pinned-storage-install.json
```
