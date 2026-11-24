# P1-014 independent source review

Fresh read-only native Codex agents reviewed the scoped source delta against exact root members of the verified011ZIP (`external-checkpoint-final.json` in011) and014baseline hashes. The supplied ZIP SHA and relevant original members were verified. No Git history/diff was invented; neither reviewer changed files or ran tests.

## Standards — /root/p1014_standards_review

**One Low documented violation; zero actionable optional smells.** The new emergency input lacked a programmatic association with its validation error, contrary to technical-plan9.2. `role=alert` alone did not identify the affected field. `red-review-error-association.json/xml` reproduced the absent `aria-invalid`/associated description. The template now gives feedback a stable ID and conditionally links both shared factor inputs via `aria-describedby` and `aria-invalid`. The parent reviewed this small correction; green-review-security.json/xml passes all27focused cases and the full434backend suite also passes. Actual recovery browser assertions verify the error association. Finding resolved; no independent fix retest is claimed. No installed skill was modified.

## Spec/security — /root/p1014_spec_review

**Zero demonstrated specification/security defects.** Reviewed password/partial-session/epoch requirements, User→Device→Code locking, current protected one-time code, atomic audit, truthful recovery factor, shared privileged gate/CSRF/limits and public/Admin separation. The reviewer identified a nonblocking coverage limit: code/audit commit precedes Django session persistence; original dependency tests did not cover the latter. The parent added an actual `django_session` INSERT failure test (included in the passing27focused and434full suite) and explicitly documented that a post-consumption failure may spend one code without granting privilege. This is not a requirement to undo consumption or implement a second authentication architecture.

No independent runtime-test execution is claimed. Actual focused/full/browser outcomes and any later corrections are recorded in README.md. Review alone does not establish ticket or phase completion.
