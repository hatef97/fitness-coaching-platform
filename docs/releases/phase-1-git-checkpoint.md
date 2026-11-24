# Phase 1 local Git checkpoint

The owner explicitly authorized a local commit on `main` and an annotated tag `v0.1.0`, with commit message `feat: complete phase 1 of fitness coaching platform` and tag description `Phase 1 - Technical Delivery`. No remote, push, deployment, history rewrite or Phase2 branch/work is authorized by this checkpoint.

The tag identifies the completed CP1-01 Phase1 **technical delivery**, not professor acceptance or unqualified academic completion. EXT-01 (12-table interpretation) and EXT-02 (academic deadline) remain unresolved. The original manifest retains its truthful assembly-time uncommitted/unpublished provenance; the subsequent Git checkpoint supplements it without rewriting immutable artifacts, evidence, report approval or checksums.

## Contents and hygiene

The tree includes backend/frontend source, migrations, infrastructure, locks, tests, project instructions and licensed installed skill copies, all23 permanent `.scratch/phase-1/issues/` tickets, specifications, SRS, diagrams, API/schema documentation, setup/demo instructions, sanitized verification evidence and acceptance/manifest files. Preserve both the exact human-approved HTML/46-page PDF under `docs/reports/archive/cp1-01-human-approved-20261124/` and the final status derivative HTML/47-page PDF identified by the manifest.

The existing `.gitignore` already excludes `.local/`, private environment files, dependency/runtime directories and caches; it is unchanged. All154 exact `backend/static-collected/` files identified in the manifest are intentionally added despite that directory's default ignore rule. They total2964506bytes and are required for verification of the immutable575-file manifest from a recovered tree. They contain public dependency static assets and bundled licenses, not private runtime data. Other build/cache outputs are excluded. No intended file exceeded2MB at inspection; historical evidence remains to preserve provenance. External backup archives remain outside the repository.

`.gitattributes` disables text conversion to preserve exact source and immutable delivery bytes despite the host's `core.autocrlf=true`. `THIRD_PARTY_NOTICES.md` preserves the pinned skill-source MIT notice and Django/DRF static-asset license notices; installed skill instructions are unmodified. Font and bundled vendor notices remain with their files.

See `docs/verification/local-git-checkpoint/precommit-audit.json` for the actual audit and consistency results. No application regression or OTP-consuming demonstration is claimed to have been rerun for this Git-only operation. Private local configuration/data and all existing external archives are preserved separately; neither Git nor the public source archive contains usable local runtime credentials or live databases.

## Inspect and recover

Run from the repository root after the authorized checkpoint succeeds:

```powershell
git status --short --branch
git log -1 --format=fuller main
git show --no-patch v0.1.0
git rev-parse "v0.1.0^{commit}"
git cat-file -t v0.1.0
git ls-tree -r --name-only v0.1.0
uv run --project backend --frozen python scripts/verify-phase1-release.py
```

For a source recovery copy, choose a new destination outside the working tree; never extract over existing development/demo data:

```powershell
git archive --format=zip --output=../hamghadam-phase1-v0.1.0.zip v0.1.0
Expand-Archive -LiteralPath ../hamghadam-phase1-v0.1.0.zip -DestinationPath ../hamghadam-phase1-recovered
```

Use the recovered `docs/demo/phase-1-phone-professor-demonstration.md` to generate fresh private configuration and prepare a separate controlled local demo. A source recovery does not restore private credentials, existing database volumes or prove real phone ownership. Do not reset any existing database or bypass OTP limits. Recovery commands above are instructions; only actual verification recorded with the checkpoint establishes what was executed.
