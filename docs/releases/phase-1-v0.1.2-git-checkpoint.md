# Authorized local v0.1.2 Git checkpoint

On 2026-11-24 the owner approved the verified demo phone-authentication usability patch and explicitly authorized a local commit on `main` with message `fix: simplify demo phone authentication and update Persian copy`, annotated tag `v0.1.2` with description `Phase 1 - Demo Phone Authentication Usability Patch`, and an external verified Git bundle. This supersedes earlier pending-review/commit-prohibition notes within their historical assembly context. No remote, push, deployment, history rewriting, active-demo counter reset or Phase2 is authorized. EXT-01/EXT-02 remain unresolved; this is technical delivery, not professor acceptance.

The precommit audit checks the actual diff over v0.1.1, recorded571 PostgreSQL/security,141host,79frontend unit and4browser successes, production build/type results, independent Spec/Standards reviews and corrections, local-only/explicit-entry behavior, repository hygiene, immutable report/evidence bytes, all25permanent tickets, private runtime exclusions, data and external backups. Application tests and OTP-consuming demonstrations are not rerun solely for checkpointing. Private audit/recovery artifacts remain under ignored `.local/v012-git-checkpoint/`; no usable credentials or recognized image text are published.

The candidate manifest retains assembly-time `committed:false`, the verified original source identities and explicit posttest documentation-only difference. The original reviewed manifest is preserved in the prior external source checkpoint; its updated precommit derivative changes only lifecycle documentation hashes/additions and records owner authorization. Actual commit and annotated-tag identities are authoritative in Git rather than invented within self-referential commit content. All approved application/test/configuration and immutable evidence bytes retain their reviewed hashes.

Inspect from the repository root:

```powershell
git status --short
git show --no-patch v0.1.2
git rev-parse "v0.1.2^{commit}"
git cat-file -t v0.1.2
git rev-parse v0.1.0
git rev-parse v0.1.1
$FcpManifestPath = 'docs/releases/phase-1-v0.1.2-candidate.json'
$FcpDigest = ((Get-Content 'docs/releases/phase-1-v0.1.2-candidate.sha256' -Raw).Trim() -split '\s+')[0]
if ((Get-FileHash -LiteralPath $FcpManifestPath -Algorithm SHA256).Hash.ToLowerInvariant() -ne $FcpDigest) { throw 'Manifest checksum mismatch' }
$FcpManifest = Get-Content -LiteralPath $FcpManifestPath -Raw | ConvertFrom-Json
foreach ($FcpFile in $FcpManifest.delta_files) {
  if ((Get-FileHash -LiteralPath $FcpFile.path -Algorithm SHA256).Hash.ToLowerInvariant() -ne $FcpFile.sha256) { throw "Artifact mismatch: $($FcpFile.path)" }
}
```

Recover the source into a **new unused directory**, never over existing application data:

```powershell
git archive --format=zip --output=../hamghadam-phase1-v0.1.2.zip v0.1.2
Expand-Archive -LiteralPath ../hamghadam-phase1-v0.1.2.zip -DestinationPath ../hamghadam-phase1-v0.1.2-recovered
```

The external Git bundle uses an exclusive UTC filename under `C:\Users\Asus\fitness-coaching-checkpoints\`. Its actual path/hash and verification are reported after creation; no future hash is fabricated here. Given that exact bundle path, use `git bundle verify '<bundle-path>'` and `git clone '<bundle-path>' '<new-unused-directory>'` for recovery, then inspect `v0.1.2` and its candidate hashes. The bundle contains local Git history/tags/source/evidence; neither it nor a source archive contains private keys, live databases or external backups. Fresh private configuration and isolated setup follow [v0.1.2 instructions](../setup/v0.1.2-demo-phone-usability.md) and the full demo guide.

No `.gitignore`/`.gitattributes` change is necessary. All essential source/locks/migrations/configuration, academic diagrams, immutable46page report pair and47page derivative remain included. Existing private configuration, accounts, sessions, databases and external backups must remain untouched. Stop after checkpoint and recovery verification.
