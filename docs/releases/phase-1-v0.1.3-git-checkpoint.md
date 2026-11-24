# Authorized local v0.1.3 checkpoint

The owner approved the verified navigation patch and authorized a local `main` commit, message `fix: make navigation authentication-aware and preserve user sessions`, annotated tag `v0.1.3`, description `Phase 1 - Authentication Navigation Patch`, and a verified external Git bundle. This supersedes historical pending-review/prohibition notes in the candidate documentation. No remote/push/deployment/history rewriting/Phase2 is authorized. EXT-01/EXT-02 remain unresolved; the checkpoint denotes technical delivery, not professor acceptance.

Precommit verification reviews the actual v0.1.2 diff, candidate hashes, recorded571backend/141host/83frontend/13browser results, production build/type checking, independent reviews and final no-findings recheck, memory-only capability and session protection, all26permanent tickets, data/private files/backups and secret/hygiene exclusions. No OTP demonstration, rate-limit reset or application test rerun is needed merely for checkpointing. Application, test and immutable evidence bytes remain those already verified.

The original reviewed101file candidate manifest remains preserved by its external source archive and private audit copy. The precommit derivative updates only the authorization/progress/ticket documentation and adds this procedure; `committed:false` and source identities retain their assembly-time meaning. Actual commit/tag identities come from Git rather than a fabricated self-reference. Private audit/recovery records are ignored under `.local/v013-git-checkpoint/`.

Inspect the checkpoint and candidate contents from the repository root:

```powershell
git status --short
git show --no-patch v0.1.3
git rev-parse "v0.1.3^{commit}"
git cat-file -t v0.1.3
git rev-parse v0.1.0
git rev-parse v0.1.1
git rev-parse v0.1.2
$FcpManifestPath = 'docs/releases/phase-1-v0.1.3-candidate.json'
$FcpDigest = ((Get-Content 'docs/releases/phase-1-v0.1.3-candidate.sha256' -Raw).Trim() -split '\s+')[0]
if ((Get-FileHash -LiteralPath $FcpManifestPath -Algorithm SHA256).Hash.ToLowerInvariant() -ne $FcpDigest) { throw 'Manifest checksum mismatch' }
$FcpManifest = Get-Content -LiteralPath $FcpManifestPath -Raw | ConvertFrom-Json
foreach ($FcpFile in $FcpManifest.delta_files) {
  if ((Get-FileHash -LiteralPath $FcpFile.path -Algorithm SHA256).Hash.ToLowerInvariant() -ne $FcpFile.sha256) { throw "Artifact mismatch: $($FcpFile.path)" }
}
```

Recover source to a **new unused destination**, never over existing data:

```powershell
git archive --format=zip --output=../hamghadam-phase1-v0.1.3.zip v0.1.3
Expand-Archive -LiteralPath ../hamghadam-phase1-v0.1.3.zip -DestinationPath ../hamghadam-phase1-v0.1.3-recovered
```

The external bundle uses a new exclusive UTC filename under `C:\Users\Asus\fitness-coaching-checkpoints\`, contains complete main history and all four release tags, and excludes internal T3 runtime refs without changing them. Its actual path/hash and recovery receipt are reported after creation. Use `git bundle verify '<exact-bundle-path>'` to inspect it. Fresh bare local recovery, with no remote configured, validates the bundle and exports all tagged files for byte/hash comparison. Neither the bundle nor source archive includes private configuration, live databases, caches or external backups. Fresh isolated application setup follows [v0.1.3 instructions](../setup/v0.1.3-auth-navigation.md).

No `.gitignore` or `.gitattributes` change is necessary. Existing accounts/sessions/databases, private files, limiter state, backups, earlier tags, manifests, reports and evidence must remain preserved. Stop after checkpoint/recovery verification.
