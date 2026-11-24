# P1-020 execution evidence — in progress

Approved CP1-01v1.0, specification/checklist revision0.3. [Schema/compatibility notes](../../../database/cp1-01-expansion.md) describe the tested expansion and the existing-environment cutover gate. P1-020 is complete within its schema/preservation scope; phone registration/login/UI are subsequent021/022work, not claimed here.

## Actual checks

| Record | Observed result |
| --- | --- |
| red-phone-normalization.json | Collection fails because canonical_phone is absent. |
| green-phone-normalization.json |77phone/email/name checks passed. |
| red-phone-postgresql.json |14new schema checks failed before phone fields existed. |
| red-legacy-insert-compatibility.json |1failed/14passed: old-column SQL INSERT failed without the new identity-kind SQL default. |
| green-phone-and-legacy-schema.json |156account checks passed after fixing that default. |
| red-phone-challenge-schema.json |10failed before channel/phone expansion existed. |
| green-challenge-and-populated-migration.json |26phone/challenge/populated migration checks passed. |
| legacy-inventory-command.json / legacy-inventory.json |7fixed local targets,333reserved-domain identities,3selected generated manifest identities confirmed;0writes and0existing-environment cutovers. Other rows' synthetic provenance is not inferred from domain alone. |
| source-identification-and-pure-regression.json |78passed, including the recorder source-identity contract; actual before/after public-source manifests captured. |
| admin-and-schema-regression.json |Incomplete interrupted broad run: anFwas observed, no reliable final pass/fail totals; interrupted in Argon2 work and pytest teardown also errored. Retained as incomplete, never a passing regression. |
| focused-broad-run-failure.json |All3invalid-stored-name cases passed in isolation. This does not explain or erase the broader failure. |
| pinned-admin-and-schema-regression.json |310passed97.03s;0fail/skip. Before/after423file source manifests match27f132b09fdbfc6b3aef836b79a71cb32a584f969e87f9b0fb0a99ff395add97. |

All command records identify dates/commands/environment and retain actual output. Original migration-generation authority refusal under asset settings is not a successful generation: the command was rerun through the guarded isolated-test planning environment with only the relevant migration directory writable. No runtime migration guard was bypassed. Only disposable test schema was applied/rehearsed.

## Source identification and review

Fresh independent Spec review:0actionable findings. Fresh independent Standards review:1P2evidence finding, missing exact tested-source identity. Both verified the proposal checkpoint SHA256a60f99684b723975cff05a868f1f69cd01e157fed5787abb0a4cd1667794ca3d and compared the scoped changes read-only. No independent reviewer reran tests or altered state.

Parent reproduced the evidence gap with an actual failing recorder test (`KeyError: source_identity`), added automatic before/after source/lock/contract content manifests, and passed that test with the focused78group. Pinned regression records now link to `docs/verification/source-identities/`. Earlier unpinned records are not retroactively called exact source snapshots. The fresh source-pinned310case regression passed. Subsequent specification prose-only clarifications are recorded in post-run-application-source-equivalence.json; application/locks/tests remain byte-identical. No fresh independent retest of the small recorder fix is claimed.

## Runtime and safety

The incomplete broad run was interrupted through SIGINT to its exact disposable test-runner container; no application/data service was killed. To reduce contention for the next verification,16previously running owned app/probe names were recorded in `temporarily-paused-app-processes.json` and stopped. PostgreSQL/Redis/inbox services and the unrelated job-board remain untouched. All16names were actually restored (restored-original-app-processes.json); all5original8080-8084CSRF origins returned200/no-store (restored-original-origins.json). No data services/volumes were reset.

No real phone ownership, phone/UI acceptance, academic compliance, human review or Git/deployment action is claimed. Do not expose generated OTPs or authentication material through evidence. P1-020scoped completion has real final verification/review resolution; external source checkpoint metadata is recorded at this exit. Broader phone/UI/security/report gates remain021-023/018/019.

Useful lesson so far: preserving old column values is insufficient expand compatibility if new NOT NULL columns lack SQL defaults. Rehearse old-writer SQL and populated forward migrations through approved real database seams. Source/evidence identification belongs in the runner so subsequent checks cannot omit it.
