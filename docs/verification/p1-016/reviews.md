# P1-016 independent review and correction record

Fresh read-only native Codex reviewers verified the exact015external ZIP SHA256 and compared root members/source hashes, without inventing Git history. Original approved mappings/specification/technical plan remain intact. No agent edited files or executed application tests. Installed code-review practices were applied directly; no unavailable native Skill invocation is claimed.

## Spec — p1016_spec_review

**Two Medium documentation findings, corrected.**

1. The generated API matrix treated OpenAPI `security: [{}]` as required Bearer authentication, incorrectly requiring existing access/session for seven guest/cookie/alternative-proof operations. Actual source/runtime allow guest bootstrap/OTP and require the documented cookie/alternative proof on refresh/logout. The matrix now checks actual PublicBearer membership; CSRF and cookie/proof requirements remain explicit. A new independent structural check failed in `red-bearer-documentation.json`, then passed after correction in `green-bearer-documentation.json`.
2. The physical generator searched an entire FK definition for `(id)`, falsely labelling unrelated local primary keys as foreign keys because it matched the referenced User column. Matching now anchors to the local constrained-column prefix. The separate catalog checker extracts local column tuples; `red-physical-key-annotations.json` failed at AthleteProfile.id, and the regenerated catalog passed `green-physical-key-annotations.json`. Final checks also compare all relationship/cardinality tuples with actual FK/nullability/uniqueness metadata.

No additional actionable Spec/security finding. Actual/Planned distinction, table classification, external academic qualifications and absence of product-source changes were reviewed. The two fixes were visible/reported during review; executed regression verification belongs to the parent, not an independent retest claim.

## Standards — p1016_standards_review

**The same Medium Bearer matrix issue was observed and corrected during review. One additional Medium diagram finding was corrected.** Direct edges were painted before boxes, so a complete-account branch and its label were obscured by the incomplete-profile node; some long use-case associations likewise passed behind intervening nodes. The SVG renderer now routes long same-column branches and multi-column same-row associations around unrelated nodes. Actual shared-browser rendering and path sampling confirmed the complete branch bypass; the retained screenshot is a diagram rendering, not an application screenshot. Final structural/geometry check passed.

This accuracy finding follows PROJECT_RULES' requirement that delivered diagrams match actual behavior. No additional actionable baseline smell/hard violation was identified. The small correction was parent-reviewed; no independent browser/rendering test by the reviewer is claimed. Explicit LTR direction was also added for safe embedding in an RTL report.

## Final result and limits

Spec:2findings, both Medium, resolved. Standards:2observed Medium issues including the shared Bearer finding, resolved; no additional baseline smell. **Three unique confirmed documentation defects, all corrected with relevant checks.** No unresolved Critical/High finding. Final complete consistency check covers44mappings,18physical tables/fields/keys/relationships/constraints,11REST operation/security rows and6offline diagrams. Real API12checks, runtime OpenAPI identity, guarded migration/schema verification and separate manual/source inspection are in README.md. Structural checks do not prove all44scenario sets or academic acceptance; EXT-01/02 remain unresolved.
