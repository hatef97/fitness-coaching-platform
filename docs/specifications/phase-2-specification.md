# Hamghadam — Phase 2 Software Specification

**Current storage authority: owner approved2026-12-02:** [ADR0010](../adr/0010-proposed-silo-academic-storage.md) selects PGSTY SILO RELEASE.2026-11-12T00-00-00Z-distroless at the exact published multi-platform manifest digest sha256:a72e17773bdeb151999f9bf9d3bd842fb03850a577b730ab8c63343bb1f468fd. SILO is a MinIO-derived S3-compatible fork, NOT official MinIO. Academic qualification EXT-03 requires professor confirmation, not yet obtained. Keep minio==7.2.20, CP2-01v0.2.1/current authorization/encryption/30-day retention/effective-deletion-derived7-day expiry and all acceptance IDs/outcomes. Earlier evaluation-only/adoption-pending statements retain their historical scope and no longer block implementation. P2-024 must prove clean pinned installation or verified license-compliant offline installation before final delivery; no fresh pull/signature/attestation verification is inferred.

**Current owner authority:** Owner final approval2026-11-26: CP2-01 v0.2.1 including C01-C07 and both C07 corrections is APPROVED. Consolidated implementation authorization RESUMED for eligible independent tickets. Storage qualification/adoption remains separately blocked; do not resume specialized SILO investigation. Stop at P2-026 or when no eligible independent work remains. Final release/tag/merge/push/deployment require separate authority. Earlier pending-review wording below records the pre-approval snapshot and no longer suspends implementation.

**CP2-01 v0.2:** C01-C06 approved as documented; only C07 corrections v0.2.1 await final approval after independent v0.2 review. Implementation/evaluation remains suspended. Every new file request reauthorizes; an already-authorized response may finish. Restore uses a matched application+all-Mock checkpoint and verified current privacy manifest. SILO evaluation only, no substitution/adoption approval. [Amendment](phase-2-amendment-01-academic-simplification.md).

**Revision:** CP2-01 v0.2 synchronized documentation, based on the owner-approved v0.1 behavioral contract/Q1-Q17. Amendment approved in principle with explicit conditions; final owner contract review/resumption pending. No implementation completion or acceptance pass; intended v0.2.0 remains conditional.

Observed source baseline: branch phase-2, HEAD 319f718de53822ef48b11b6d94992b13d92e08b3; stable v0.1.3 at ae1e38f4ba46230f8f7dccc39582d675681db106. The working tree intentionally contains uncommitted requirements/domain/status records; clean-tree assumptions are invalid. Preserve them.

Companion [acceptance contract](phase-2-acceptance-checklist.md). This document contains **74 functional**, **16 non-functional/security** and **8 academic-delivery** requirements, with 98 stable requirement-to-acceptance scenario-set mappings. A scenario set is not a single test or a reported pass.

## Problem Statement

Athletes need a real, understandable way to choose an eligible Coach, agree one online training or nutrition offer, submit only necessary assessment information, pay through an honest academic mock workflow and control private sharing/deletion. Coaches need owned offers, bounded capacity and association-scoped access rather than free access to Athlete data. Both parties need deterministic deadlines, cancellation and financial truth, including late payments and unfinished refunds.

Phase 1 already provides accounts, Basic Profiles, role dashboards and protected public/Administrator sessions. It has no implemented directory/packages/Engagements, assessments, financial ledger or MinIO attachment workflow. New features must extend that application without weakening its protections or presenting Phase 3 program delivery as implemented.

## Solution

Deliver an integrated Persian RTL Phase 2 product on the existing Django/DRF and Next.js Modular Monolith: minimal eligible-Coach discovery and real Coach-owned packages; one snapshotted package per Engagement; request/accept/reject/expire/cancel/activate/unfulfilled lifecycle; shared Coach capacity and concurrent-open uniqueness; engagement-specific two-level schema-validated JSONB assessment and explicit consent; mock-provider verified payment, full escrow and duplicate-safe full refunds; private MinIO files with current authorization, revocable signed access and verified deletion.

Actual program creation/delivery/revisions, fulfilled completion/release and Coach settlement remain Phase 3. A no-delivery period end closes unfulfilled and refunds in full; pending money or cleanup never restores service or fabricates success. Preserve all eight cumulative academic obligations and Phase 1 functionality.

### Authority, scope and actors

The approved [requirements reconciliation](../requirements/phase-2-reconciliation.md) and Q answers are the product authority; [PROJECT_RULES](../PROJECT_RULES.md), [workflow](../agents/development-workflow.md) and semester source precedence remain binding. This specification organizes approved behavior into stable clauses and expanded matrices; the reconciliation remains its provenance/summary, not a competing policy. Implementation details and exact framework/API/schema/transaction/signing/job/dependency choices belong to subsequent technical planning.

Use the root [domain glossary](../../GLOSSARY.md) throughout. Guest is unauthenticated; Athlete and Coach are mutually exclusive public account roles; Administrator has its separate privileged authentication/permission boundary. Authorized system/Infrastructure Operator activity is operational authority, not another public role. Basic Profile completion, declared-adult participation, Coach demo eligibility and real credential verification are distinct.

One Engagement binds one Athlete, one Coach and one selected Service Package with independent financial lifecycle. Open means awaiting response, accepted-awaiting-payment or active. Declared age18+ limits new/continuing Phase 2 participation, not otherwise-active Phase 1 account functions. No formal age, phone ownership or credential verification is inferred from demo fixtures.


Source notation: **Q01-Q17** refers to approved answers and clarifications in the [interview record](../requirements/phase-2-clarification.md); **P2/P3/P4** refers to pages 2/3/4 of the semester [phases PDF](../references/project-phases.pdf); **S2/S3/S5/S7** refers to those pages in the detailed [specification PDF](../references/project-specification.pdf); **R3-R9** refers to the corresponding [PROJECT_RULES](../PROJECT_RULES.md) sections, with R5.n naming its cumulative obligation. **BASE** means the current approved Phase 1 contract/amendment chain linked in Further Notes. **M1-M10** identifies behavioral matrices in this document. An approved Q refinement controls affected source ambiguities; source tags do not imply that owner-selected policy values came from the PDFs.

ADR1: [one package / financial lifecycle](../adr/0001-engagement-commercial-boundary.md); ADR2: [request commercial snapshot](../adr/0002-request-commercial-terms-snapshot.md); ADR3: [closed service / financial obligations](../adr/0003-closed-engagement-financial-obligations.md); ADR4: [assessment access / deletion boundary](../adr/0004-assessment-access-and-deletion-boundary.md).


### Functional, security and delivery requirements

The clauses below are normative must outcomes. M1–M10 are authoritative expanded behavioral views within this specification; each row must be read with the common permission/time/audit rules. No framework spelling or route is implied by a conceptual state name.

#### Coach discovery and professional profiles

| Requirement | Required behavior | Source | Acceptance |
| --- | --- | --- | --- |
| P2-FR-001 — Public eligible-coach discovery | Guests and authenticated users must be able to browse real, currently eligible public coaches and their available packages. Inactive or demo-ineligible coaches must disappear from public results and direct public detail access; a stale public card grants no right to request service. | Q01,Q05,Q17; P2; S2; R3 | P2-AC-001 |
| P2-FR-002 — Minimal public professional profile | The public professional projection must contain display name, professional introduction, training/nutrition specialties, collaboration conditions, explicit qualification provenance and available packages. It must not publish phone/email, fabricated ratings/reviews, credentials or professional history. | Q01,Q02,Q05; S2; R3 | P2-AC-002 |
| P2-FR-003 — Owned professional information | A Coach must be able to maintain their own professional introduction, supported specialties and collaboration conditions through real persistence, while preserving existing Basic Profile validation and ownership. Submitted identities, role, qualification provenance or eligibility claims must not change protected values. | Q01,Q05; Q09; R3; BASE | P2-AC-003 |
| P2-FR-004 — Controlled eligible-demo-coach provisioning | Eligibility for synthetic demo coaches must be established only by a controlled authorized provisioning operation with explicit synthetic qualification provenance and non-sensitive audit metadata. Ordinary Coach registration or public profile/package edits must never establish qualified status. Full credential review is not implemented. | Q01,Q05,Q17; R3; ADR1; BASE | P2-AC-004 |
| P2-FR-005 — Public availability remains current | Public coach/package availability and authenticated request eligibility must use current persisted eligibility, not stale browser data. Deactivating a package removes future availability without changing existing Engagement eligibility or commercial snapshots. | Q05,Q17; R3; ADR2 | P2-AC-005 |

#### Service packages and commercial terms

| Requirement | Required behavior | Source | Acceptance |
| --- | --- | --- | --- |
| P2-FR-006 — Package contents and supported services | A Coach-owned Service Package must define title, TRAINING or NUTRITION online service, description, duration in whole days, integer-toman price and promised revision count. Inputs must be valid for those domain meanings; malformed, missing mandatory or forbidden-service values cannot create an offer. No exact new product maxima are invented here. | Q02,Q05,Q10; S5; R3 | P2-AC-006 |
| P2-FR-007 — Package ownership and management | Coaches must create, view and manage their own packages, including availability/deactivation. Backend ownership comes from the authenticated actor and existing resource relationship, never a client-supplied coach identifier. Other coaches, athletes and public Administrator credentials cannot alter them. | Q05; R3; BASE | P2-AC-007 |
| P2-FR-008 — Historically used packages | A package referenced by an Engagement must remain historically traceable and may be deactivated rather than permanently deleted. Its later title/description/price/duration/revision changes must not erase the historical commercial record. | Q05; ADR2; R9 | P2-AC-008 |
| P2-FR-009 — Request-time Commercial Terms Snapshot | At successful request submission, preserve the selected package's commercial terms, including its identity/type, title/description, collaboration terms, duration, price and promised revisions as applicable. The server must resolve the selected offer, not accept forged client prices or substitute ownership/service type. | Q03,Q05; ADR1,ADR2; S5 | P2-AC-009 |
| P2-FR-010 — Snapshot independence | Package edits/deactivation and later assessment editing, consent changes, closure or financial retries must not alter an existing Engagement's Commercial Terms Snapshot or invoice amount. Financial and audit history must not use the snapshot to retain medical assessment values. | Q05,Q10,Q12,Q14; ADR2,ADR4 | P2-AC-010 |
| P2-FR-011 — Single-package financial unit | Every Engagement must reference one selected package and its own invoice/financial lifecycle. Checkout must not combine packages or engagements; multiple coaching purchases are separate Engagements under the approved open-uniqueness rules. | Q03,Q06; ADR1; S5 | P2-AC-011 |

#### Engagement lifecycle

| Requirement | Required behavior | Source | Acceptance |
| --- | --- | --- | --- |
| P2-FR-012 — Authorized request submission | Only an eligible Athlete with a complete Basic Profile, declared age at least 18, valid service-specific Initial Assessment and explicit initial-sharing consent may submit their own request to a currently available package/eligible coach. Current capacity and open-uniqueness gates must hold; pending requests reserve no capacity. | Q01,Q03,Q06,Q09; BASE; M1-T01 | P2-AC-012 |
| P2-FR-013 — Authoritative response deadline | Coach response eligibility ends exactly 72 elapsed hours after successful request submission. Display the server-authoritative deadline/status; browser clock changes and delayed background processing must not extend acceptance/rejection eligibility. | Q07; S3; R7; M1-T02,T05 | P2-AC-013 |
| P2-FR-014 — Coach acceptance | Only the associated eligible Coach may accept an awaiting-response request before its response deadline, with the approved Initial Assessment available and current capacity. Acceptance must consistently establish awaiting-payment status, the snapshotted invoice, payment deadline and exactly one reserved slot. | Q04,Q06,Q07; S3; M1-T02 | P2-AC-014 |
| P2-FR-015 — Reasoned coach rejection | Only the associated eligible Coach may reject an awaiting-response request before its deadline, recording a reason. Rejection closes initial-assessment access and cannot charge the Athlete or release capacity that was never reserved. | Q04,Q08,Q14; M1-T03 | P2-AC-015 |
| P2-FR-016 — Athlete request withdrawal | The owning eligible Athlete may withdraw an awaiting-response request. It becomes cancelled, closes coach assessment access and preserves necessary non-medical history without an invented reservation or charge. | Q08,Q13,Q14; M1-T04 | P2-AC-016 |
| P2-FR-017 — Response expiration | At the response deadline, a still-awaiting request must become effectively response-expired and be eligible for terminal-state processing. No expired request may block a fresh eligible request or grant summary access because a cleanup task is delayed. | Q06,Q07,Q14; M1-T05 | P2-AC-017 |
| P2-FR-018 — Awaiting-payment deadline | Acceptance establishes a 48-elapsed-hour backend payment-confirmation deadline. At its exact end an unpaid Engagement is effectively payment-expired, no longer eligible for activation, with its occupied reservation released consistently. | Q06,Q07,Q11; M1-T06,T07 | P2-AC-018 |
| P2-FR-019 — Activation and contractual duration | Only a successful valid authoritative backend payment confirmation, while accepted/eligible and before the payment deadline, may activate the Engagement. Start and end derive from that activation and the snapshotted whole-day duration, each day exactly 24 hours; no optional sensitive data is a prerequisite. | Q04,Q07,Q09,Q11; M1-T06 | P2-AC-019 |
| P2-FR-020 — Accepted pre-payment cancellation | Either associated eligible party may cancel an accepted, not-yet-confirmed-paid Engagement with a recorded reason. Close access and release its reservation without initiating a charge; an already-in-flight payment later verified follows the late-payment/full-refund rule. | Q08,Q11; M1-T08 | P2-AC-020 |
| P2-FR-021 — Active pre-delivery cancellation | Either associated eligible party may cancel an active Engagement before genuine delivery, with a recorded reason. Consistently close service/access and old file links, release capacity and establish full refund of confirmed payments or durable Refund Obligation; provider failure must not keep the service open. | Q04,Q08,Q11,Q15; M1-T09 | P2-AC-021 |
| P2-FR-022 — Unfulfilled period end | An active Engagement reaching its contractual end without any delivered program must close as Unfulfilled Engagement, never successful completion. Revoke assessment/file access, release capacity and fully refund confirmed payments without escrow release to the Coach, preserving required non-medical history. | Q04,Q07,Q08,Q11,Q14; M1-T11; ADR1 | P2-AC-022 |
| P2-FR-023 — Participation eligibility loss | Athlete/Coach account deactivation, revoked Coach demo eligibility, or discovery of declared age below 18 must immediately deny affected business/access and close all relevant open Engagements with a system reason, revoked sharing/links, released occupancy and full-refund obligations for confirmed payments. | Q17,Q11,Q14; M1-T10 | P2-AC-023 |
| P2-FR-024 — Terminal-state permanence | Rejected, response-expired, payment-expired, cancelled and unfulfilled service states are terminal. Late payment, retries or restored account/Coach eligibility must not reopen them, reclaim reassigned capacity or allow successful completion; renewal requires a fresh eligible request. | Q04,Q06,Q11,Q17; ADR3; M1-T14 | P2-AC-024 |
| P2-FR-025 — Transition authorization and retry outcomes | Every lifecycle command must enforce M1 source-state, actor, consent, eligibility and deadline guards. Invalid/stale/repeated transitions must have a truthful outcome and no unauthorized or duplicate state, capacity, financial or access effect; committed transitions retain required non-medical audit metadata. | Q04,Q06,Q07,Q08,Q11,Q13,Q17; R3,R7 | P2-AC-025 |

#### Capacity and concurrent engagements

| Requirement | Required behavior | Source | Acceptance |
| --- | --- | --- | --- |
| P2-FR-026 — Concurrent coaching and open uniqueness | An Athlete may have concurrent engagements with different Coaches and independent TRAINING/NUTRITION services. Only one effectively open Engagement per Athlete + Coach + Service Type is permitted; open means awaiting response, accepted-awaiting-payment or active. | Q03,Q06; S3,S5; M3 | P2-AC-026 |
| P2-FR-027 — One shared coach capacity | Coach Capacity is a single total limit across training/nutrition. Each accepted-unpaid or active Engagement occupies one slot, not one slot per distinct Athlete; awaiting-response requests occupy zero. Financial-pending terminal Engagements occupy zero. | Q06,Q11; M3 | P2-AC-027 |
| P2-FR-028 — Full-capacity gates and contention | Deny new requests and acceptances while current effective capacity is exhausted. Concurrent requests/acceptances, capacity changes and expiry/cancellation must never produce occupancy above the applicable limit or grant two contenders the same final slot. | Q06,Q07; M3 | P2-AC-028 |
| P2-FR-029 — Capacity release | Release any reservation/occupancy exactly once when the relevant accepted/active Engagement reaches an applicable terminal state; account for effective expiry even when a background task is late. A pending-request rejection/expiry must not decrement an unreserved slot or free another engagement's occupancy. | Q06,Q07,Q08,Q11,Q17; M3 | P2-AC-029 |
| P2-FR-030 — Owned capacity changes | An authorized Coach may manage their own overall limit, but cannot reduce it below current effective occupancy. Another user or forged owner cannot set it. Simultaneous reduction and acceptance must preserve the final limit/occupancy invariant. | Q05,Q06; M3 | P2-AC-030 |
| P2-FR-031 — Renewal by new cooperation | Renewal is a new request after the previous matching open Engagement is closed, using a newly selected package snapshot, assessment and explicit consent. Do not automatically extend old contractual time, revive old sharing or transfer medical content. | Q03,Q05,Q06,Q09,Q17; ADR1,ADR2 | P2-AC-031 |

#### Assessment and consent

| Requirement | Required behavior | Source | Acceptance |
| --- | --- | --- | --- |
| P2-FR-032 — Required Initial Assessment schema | Initial Assessment must be engagement-specific, represented as schema-validated JSONB, with declared age in years, height, weight, goal, training level/experience; TRAINING additionally requires training place, equipment and available days; NUTRITION requires activity level. It is not a public profile. | Q09; P3; S2,S5; M6 | P2-AC-032 |
| P2-FR-033 — Private editable drafts | Assessment drafts may be edited freely by the owning authorized Athlete and must never be visible to Coaches, Administrators or unrelated users, even when the Engagement has an older shared section. No persistence/autosave mechanism or extra draft-retention product feature is prescribed. | Q09,Q12,Q16; M6 | P2-AC-033 |
| P2-FR-034 — Optional general fields and minimization | Gender, dietary preferences and food budget are optional. Do not request blood type, extensive medication/supplement questionnaires or unnecessary service-irrelevant sensitive fields. The form must explain that the platform is not a doctor and preserve the reference medical-content boundary. | Q02,Q09; S7; R3; M6 | P2-AC-034 |
| P2-FR-035 — Optional Sensitive Assessment | Only after activation may the Athlete manage the service-relevant optional sensitive section: injury information, medical limitations, nutrition food allergies and relevant body/medical files. Absence of any/all sensitive values/attachments must not block payment, activation or continuation. | Q09,Q13; P4; M6 | P2-AC-035 |
| P2-FR-036 — Explicit section-scoped sharing consent | Before sharing each section, obtain explicit informed consent identifying the associated Coach, purpose, exact section/content scope and access duration. Default selection or a different engagement's consent is insufficient; no automatic cross-coach/engagement transfer is allowed. | Q09,Q12,Q13; S7; M2,M6 | P2-AC-036 |
| P2-FR-037 — Fixed reviewed assessment before activation | After request submission until activation, preserve the Initial Assessment used for review. To replace it the owner must withdraw/cancel and submit a new request. An ordinary profile edit or changed package must not silently replace the reviewed summary. | Q05,Q09,Q12; M6 | P2-AC-037 |
| P2-FR-038 — Active assessment replacement | During an eligible active Engagement the Athlete may update initial/sensitive sections and explicitly consent to sharing replacement content. Coach reads must expose only the latest explicitly shared content and deny superseded sensitive content and associated attachments, including old links; unconsented replacement drafts remain private. | Q12,Q13,Q15; ADR4; M6 | P2-AC-038 |
| P2-FR-039 — Sensitive-consent withdrawal | The Athlete may withdraw sharing consent for the sensitive section. Immediately revoke Coach access to its content/attachments and prior issued links without cancelling the Engagement, releasing its slot or changing the paid contract. Re-sharing requires fresh consent while active/eligible. | Q09,Q13,Q15; M7 | P2-AC-039 |
| P2-FR-040 — Essential-consent withdrawal | Before confirming withdrawal of essential Initial Assessment sharing, explain closure/capacity/full-refund consequences. Confirmed withdrawal closes open cooperation under approved cancellation rules and denies all engagement-dependent assessment access; retained non-medical history and pending financial obligations remain. | Q08,Q11,Q13; M1-T12; M7 | P2-AC-040 |
| P2-FR-041 — Withdrawal, deletion and re-sharing are distinct | Withdrawing consent does not claim physical deletion. Deleting an optional sensitive field/file must not itself cancel cooperation; deletion of essential content that removes required sharing follows its essential-withdrawal consequence. Clearly disclose that recipient-downloaded copies cannot be recalled or erased remotely. | Q12,Q13,Q14; approved reconciliation; M7,M9 | P2-AC-041 |
| P2-FR-042 — Adult participation without account destruction | Limit Phase 2 assessment/coaching participation to declared age at least 18, without birth-date collection or formal age-verification claims. Preserve Phase 1 identities/authentication and otherwise-active underage account/profile/session functions; owner access/deletion of retained prior content follows normal authorization after closure. | Q09,Q14,Q17; BASE; M2,M10 | P2-AC-042 |

#### Mock payments, escrow and refunds

| Requirement | Required behavior | Source | Acceptance |
| --- | --- | --- | --- |
| P2-FR-043 — Owned engagement invoices | Create an Engagement-specific invoice on valid acceptance from the request-time price snapshot and preserve its historical association. Only the owning Athlete may initiate payment for that accepted eligible cooperation; the associated Coach may see only their authorized financial projection. | Q03,Q05,Q10; S5; M4 | P2-AC-043 |
| P2-FR-044 — Exact currency and no Phase 2 deductions | Store financial values as integer IRR; accept/display integer toman with explicit labels and exact multiplication by 10. Invoice equals the snapshotted price. Phase 2 adds no fee, tax line, discount or commission deduction, and does not declare a permanent future zero-commission policy. | Q10; S5; M4 | P2-AC-044 |
| P2-FR-045 — Mock adapter and authoritative verification | Use a sandbox/mock PaymentProvider boundary only. Before recording a successful payment/activating, backend verifies payment identity, invoice association, expected amount/currency and authoritative provider status. Browser redirects, submitted success fields or public Admin proofs are not verification; collect/store no real card data. | Q04,Q11; P3; S5; M4 | P2-AC-045 |
| P2-FR-046 — Eligible payment attempts and definitive failure | Initiate attempts only for the owning Athlete's accepted eligible invoice within deadline. A definitive failed/cancelled attempt may permit another attempt only while those guards still hold; no hidden retry may charge a closed/expired cooperation or substitute a new invoice. | Q07,Q08,Q11; M4,M5 | P2-AC-046 |
| P2-FR-047 — Uncertain payment result | Unknown or unavailable provider outcome is Pending Payment Verification, never paid/failed by assumption. Block another payment attempt until the existing uncertain attempt is resolved. Pending verification does not extend the deadline or prevent terminal access/capacity effects. | Q07,Q11; ADR3; M4,M5 | P2-AC-047 |
| P2-FR-048 — Cancellation and payment ordering | Use authoritative committed backend ordering with deadline checks. Confirmation winning while eligible/before deadline activates; later cancellation takes the active full-refund path. Cancellation or effective expiration winning first prevents activation and fully refunds any subsequently verified charge. | Q07,Q08,Q11; ADR3; M5 | P2-AC-048 |
| P2-FR-049 — Late payments never restore service | Accurately record independently verified late payments and fully refund them where the closed/ineligible invoice cannot activate. Do not reopen a terminal Engagement, restore sharing, lengthen its term or reclaim a slot already used by another Engagement. | Q11,Q17; ADR3; M4,M5 | P2-AC-049 |
| P2-FR-050 — Duplicate callbacks and additional confirmed payments | Repeated callback/verification/retry for the same financial event must not duplicate ledger credit, activation, slot occupancy or refund. A genuinely independent additional confirmed payment must be recorded as a distinct actual event and fully refunded as applicable, not suppressed as a repeated callback. | Q11; P3; S5; M4 | P2-AC-050 |
| P2-FR-051 — Immutable financial history | Record financial events in an immutable ledger with enough non-medical payment/invoice/event identity and amounts to reconcile actual mock outcomes. Application/runtime/Admin mutation or deletion of posted entries is forbidden; legitimate corrections append traceable events rather than rewrite history. | Q04,Q11,Q14,Q16; P3; S5; M4 | P2-AC-051 |
| P2-FR-052 — Escrow remains held until genuine fulfillment | All confirmed valid primary payment is held in the academic escrow model. Phase 2 time passage, manual actions, cancellation or failed processing must never release it to the Coach, create payout/commission or claim real escrow settlement. Additional/late funds follow full-refund obligations. | Q04,Q08,Q10,Q11; P3; ADR1; M4 | P2-AC-052 |
| P2-FR-053 — Full refund cases | Every confirmed payment owed under approved pre-delivery cancellation, essential-consent withdrawal, ineligibility, unfulfilled closure or late/additional-payment rules must be refunded in full without penalty/partial amount/fee. Pre-confirmation cancellation creates no new charge; in-flight confirmed money remains accurately handled. | Q04,Q08,Q10,Q11,Q13,Q17; M4,M5 | P2-AC-053 |
| P2-FR-054 — Durable Refund Obligation and pending truth | If provider completion is unavailable, durably retain the full Refund Obligation and show Refund Pending. Closure, access revocation and capacity release must persist independently. Only actual authoritative mock-provider refund confirmation may mark refunded; retry/restart must not lose the obligation or duplicate refund. | Q11; ADR3; M4,M5 | P2-AC-054 |
| P2-FR-055 — Financial reconciliation and conserved history | Provide deterministic backend verification/reconciliation of pending attempts and refunds with confirmed identity/history and no double counting. Live outcomes remain authoritative. Controlled synthetic restore returns application database and ALL Mock state together to one matched local checkpoint; all post-checkpoint synthetic activity is discarded. Do not claim preservation of later events or production financial disaster recovery. Current privacy deletions/revocations are reapplied separately before private access. | Q11,Q14,Q16; R7; ADR3; M4; CP2-01 v0.2 | P2-AC-055 |

#### Private assessment files

| Requirement | Required behavior | Source | Acceptance |
| --- | --- | --- | --- |
| P2-FR-056 — Allowed optional attachment uses | Only relevant optional Sensitive Assessment JPEG/PNG images and PDF documents are allowed; no SVG, HTML, archives, executables, video, coach credentials or program-delivery files enter this workflow. | Q02,Q09,Q15; P3; M8 | P2-AC-056 |
| P2-FR-057 — Concurrent upload quotas | Per Engagement, allow at most 10 MiB per file, 10 retained attachments and 50 MiB aggregate retained size. Enforce authoritative actual content sizes and quotas under concurrent requests; client declarations, replacement/retry and alternate ownership references cannot bypass them. One MiB is 1048576 bytes. | Q15; M8 | P2-AC-057 |
| P2-FR-058 — Private MinIO storage and content validation | Assessment objects must use actual private MinIO storage and encryption at rest. Validate actual content/signature rather than extension/MIME alone; process images safely and remove EXIF, handle PDF safely as download rather than inline active content. Invalid processing must not expose a usable shared object. | Q15; P3; S7; R3; M8 | P2-AC-058 |
| P2-FR-059 — Attachment ownership and binding | Bind uploaded objects and private access to the owning Athlete and one authorized Engagement/section. Only that owner may manage optional attachments; the Coach may read only the current shared authorized content, never reassign, upload into another Athlete's assessment or select an arbitrary storage key. | Q09,Q12,Q13,Q15; M2,M8 | P2-AC-059 |
| P2-FR-060 — Signed access with current revocation | Every new protected file request, including retries/range requests using an earlier signed link, must check current session/account, owner or associated Coach, effective Engagement state, version, consent, eligibility, retention and deletion. A previously issued link must not authorize a new request after revocation. No direct public/object-storage URL is returned. An already-authorized in-flight response may finish; per-chunk reauthorization is not promised. Audit file opens without secret/body disclosure. | Q12,Q13,Q15,Q17; P4; ADR4; M2,M8; CP2-01 v0.2 | P2-AC-060 |
| P2-FR-061 — Upload and storage-failure behavior | Failed validation/storage/attachment association must not publish partial objects, grant sharing or report a successful retained attachment. Preserve truthful failure/pending cleanup and bounded quotas; reconcile application-controlled orphan/staged data safely without altering unrelated objects or medical history. | Q11,Q14,Q15; R3,R7; M8,M9 | P2-AC-061 |
| P2-FR-062 — Owned attachment deletion | An authorized Athlete may delete an optional attachment without cancelling the Engagement. Immediately revoke applicable reads/prior links and cover every application-controlled stored version/derivative; durable cleanup and verified physical deletion follow the common data lifecycle. | Q13,Q14,Q15; M8,M9 | P2-AC-062 |

#### Assessment retention, deletion and recovery

| Requirement | Required behavior | Source | Acceptance |
| --- | --- | --- | --- |
| P2-FR-063 — Post-closure access and retention | At effective closure, end all Coach access to initial/sensitive assessment and files immediately. Under normal authentication/ownership the Athlete may access/delete unremoved own assessment until at most 30 days after closure; after the retention boundary deny content access and automatically purge it. | Q14,Q17; M2,M9 | P2-AC-063 |
| P2-FR-064 — Explicit all-version assessment deletion | An owned deletion request must immediately deny access to relevant assessment content and cover all application-controlled versions, dependent files/derivatives and sensitive snapshots. Necessary commercial/financial/non-medical audit history remains; immutable records must not preserve hidden medical copies. Owner clarification2026-12-03 (D24): optional INITIAL per-field deletion is available after activation or closure; REQUESTED/ACCEPTED review stays fixed, with voluntary withdraw/cancel+new request for changes. Whole INITIAL deletion remains available with explicit closure acknowledgment. | Q12,Q13,Q14; ADR4; M9 | P2-AC-064 |
| P2-FR-065 — Durable cleanup and verified deletion status | If physical cleanup fails or is uncertain, persist the deletion obligation and retry safely across process/recovery failures. Show Deletion Pending until all application-controlled relevant physical cleanup is verified; a logical tombstone or a successful API response alone does not prove physical deletion. | Q14; ADR4; M9 | P2-AC-065 |
| P2-FR-066 — Encrypted assessment-data backup age-out | Keep daily assessment-data backups encrypted and enforce the existing Q14 limit of no recoverable copy later than seven days after effective deletion. For every recoverable backup bundle, expires_at is the EARLIEST of created_at+7days and effective_deletion_at+7days for any logically deleted assessment content present or possibly present in its DB/object/version/derivative contents, including pending/uncertain physical cleanup. The deletion timestamp is the effective logical-deletion time (the retention cutoff for automatic expiry), not later cleanup time. Unknown content coverage/timestamps cannot justify a longer expiry; a bundle already at/past its applicable deadline cannot be finalized as recoverable unless the relevant deleted content is verifiably excluded from both DB export and all controlled object copies. Copying/repacking never resets that deadline. Verify physical archive removal with host scheduling independent of Compose; do not delete unrelated Git/source/Phase1 artifacts. No regulatory-compliance claim. | Q14; S7; ADR4; M9; CP2-01 v0.2; C07 corrections v0.2.1 | P2-AC-066 |
| P2-FR-067 — Restore must reapply deletion records | Restore to a new isolated target in maintenance using an operator-controlled CURRENT privacy manifest with source/target environment, matched checkpoint identity/digest and verifiable integrity. The current operator-controlled manifest must cover ALL relevant private-access revocation outcomes: engagement closure, participation eligibility loss, superseded shared assessment versions, consent withdrawal and explicit deletion. Include minimal resource/engagement and affected actor/grant scope, effective time, superseded/revoked revision and access epoch, plus deletion scopes/effective_deletion_at (including retention expiry). Restore applies these outcomes before private access; no rollback may promote a revoked grant or superseded version. If the newer shared content is absent from an older checkpoint, do not fall back to older content. Apply actor-specific scopes without removing otherwise-authorized retained owner access. A valid signature alone is not freshness; missing, invalid, mismatched, incomplete or unestablished current privacy state keeps private access disabled. Preserve the matched local Mock rollback limitation; privacy metadata does not reconstruct post-checkpoint financial events. | Q14; ADR4; M9; CP2-01 v0.2; C07 corrections v0.2.1 | P2-AC-067 |

#### Administration and audit

| Requirement | Required behavior | Source | Acceptance |
| --- | --- | --- | --- |
| P2-FR-068 — Read-only authorized administration | Within the existing secured Django Admin boundary, explicitly permission-controlled Administrators may inspect authorized commercial Engagement information, financial records/status and relevant non-sensitive audit metadata through read-only projections. | Q16; BASE; M2 | P2-AC-068 |
| P2-FR-069 — No Administrator medical or mutation bypass | Administrator category, elevated flags, blanket athlete consent or alternate Admin routes/exports/filters must not expose assessment values, private file bytes/live links, editable ledger entries, arbitrary Engagement mutations or discretionary refunds. Infrastructure Operator access is a separate trust boundary and must be described honestly. | Q16; ADR4; BASE; M2 | P2-AC-069 |
| P2-FR-070 — Non-sensitive attributable audit | Record required lifecycle, financial, sharing/replacement/withdrawal, file-open/deletion and eligibility actions with actor/system identity, action, resource identifier and timestamp, plus necessary non-sensitive outcome/reason/correlation metadata. Do not permanently copy medical text/values/files, OTP/tokens or live signed capabilities into immutable audit/finance/diagnostics. | Q04,Q11,Q12,Q13,Q14,Q15,Q17; R3,R7 | P2-AC-070 |

#### Integrated frontend journeys

| Requirement | Required behavior | Source | Acceptance |
| --- | --- | --- | --- |
| P2-FR-071 — Guest and existing authentication journey | Provide real public coach/profile/package browsing and an understandable entry into the existing authentication flow when a protected action is selected. Preserve existing role/completion-aware navigation, guest/restoring/expired/error behavior and the single current authentication/session design. | Q01,Q05; BASE; R4 | P2-AC-071 |
| P2-FR-072 — Complete Athlete journey | Provide integrated owned request/terms/assessment/consent/status/deadline/invoice/mock-payment/escrow/refund/cancellation/history and active assessment/file share/update/revoke/delete journeys. Include adult/completion gates and honest verification/refund/deletion pending states using actual backend data. | Q01–Q17; R4 | P2-AC-072 |
| P2-FR-073 — Complete Coach journey | Provide integrated owned professional/package/capacity management, incoming requests, authorized summaries, accept/reject/cancel, active Engagement/associated-athlete views and appropriate financial/commercial history. No unrestricted Athlete directory or private medical access from an old relationship is permitted. | Q01,Q05,Q06,Q08,Q09,Q12–Q17; R4 | P2-AC-073 |
| P2-FR-074 — Honest interface states and consequences | Each applicable journey must define initial/restoring/loading, empty, successful, validation, access-denied, deadline-expired, conflict and dependency-unavailable states. Explain essential-consent closure/refund and deletion versus withdrawal before relevant confirmation; retry feedback never assumes payment/upload/refund/deletion success. | Q07,Q08,Q11,Q13,Q14; BASE; R4 | P2-AC-074 |

#### Non-functional and security requirements

| Requirement | Required behavior | Source | Acceptance |
| --- | --- | --- | --- |
| P2-NFR-001 — Authentication and session continuity | Preserve PostgreSQL-authoritative per-request eligibility/revocation, D18 browser-session replacement, Q27-A non-rotating absolute sessions, memory-only access JWTs and scoped HttpOnly refresh cookies. Preserve guarded phone-demo/nonownership/production-refusal boundaries and independent Administrator password/TOTP/recovery safeguards. | BASE; R3; Q09,Q16,Q17 | P2-AC-075 |
| P2-NFR-002 — Complete object-level authorization | Enforce role, owner/association, current account and Engagement state, section/version and consent on every protected list/detail/mutation/file and financial operation. Unauthorized/unknown private references must not reveal content or resource existence through projections, counts, search/filter, errors or alternate endpoints. | Q06,Q09,Q11–Q17; P4; R3 | P2-AC-076 |
| P2-NFR-003 — CSRF and shared-origin boundary | Preserve explicit Django CSRF protection on unsafe browser operations, relative same-origin calls, existing cookie separation/trusted-proxy/cache/security headers and deployed HTTPS guarantees. A Bearer token, shared origin or signed file ticket does not waive required protections. | BASE; R3; S7 | P2-AC-077 |
| P2-NFR-004 — Consistent durable business outcomes | Persist state/financial obligations/access effects/capacity and audit consistently across relevant operations. A local failure must not expose partial successful grants or lose required obligations; outages in provider/MinIO must not undo committed terminal restrictions. Cross-system atomicity is not assumed. | Q06,Q08,Q11,Q14,Q15,Q17; R7 | P2-AC-078 |
| P2-NFR-005 — Concurrency and idempotency correctness | All relevant constraints/effects must hold under independent concurrent actors and retries: open uniqueness, final capacity slot, payment/closure/expiry ordering, duplicate events/refunds, consent/version changes, upload quotas and deletion/restore. Do not rely on a disabled UI button or one worker. | Q06,Q11–Q15,Q17; P3; R7 | P2-AC-079 |
| P2-NFR-006 — Authoritative time and centralized policy | Use authoritative backend time for effective deadlines, duration and retention; centralize/document approved policy values. Exact boundary closes the relevant permission regardless of browser time or delayed jobs. Introduce no arbitrary latency/uptime/performance SLA or signed-link lifetime in this specification. | Q07,Q14,Q15; R7 | P2-AC-080 |
| P2-NFR-007 — Validation and medical-data minimization | Validate schema/types and service relevance on the backend, preserve safe ORM/output escaping and bounded inputs, and never trust client owner/state/amount/consent claims. Approved medical minimization and form guidance remain; no unapproved regulatory or clinical assurance is presented. | Q02,Q05,Q09,Q12,Q14; S7; R3 | P2-AC-081 |
| P2-NFR-008 — Private storage and secret protection | Protect sensitive storage and backups at rest, use private MinIO and least-privilege application access, and fail closed when authorization/key/storage validity cannot be established. Keep credentials, JWT/refresh/MFA material and signed capabilities out of ordinary logs, URLs disclosed in reports and browser persistence. | Q14,Q15; S7; BASE; R3 | P2-AC-082 |
| P2-NFR-009 — Truthful safe errors and retry feedback | Expose consistent meaningful Persian errors for validation, unauthenticated/forbidden, stale/conflicting state, effective expiry, quota and unavailable dependencies without exception/medical/provider-secret details. Distinguish pending/failed/confirmed results and do not blindly retry charge or switch identity during a mutation. | Q07,Q11,Q14,Q15; BASE; R7 | P2-AC-083 |
| P2-NFR-010 — Hamghadam RTL and accessibility continuity | Reuse the existing Persian RTL typography, local Vazirmatn, colors/spacing/forms/navigation and responsive system. Preserve the approved 360/768/1440 widths, 200% zoom, keyboard/focus/labels/live feedback/reduced-motion and existing text-contrast targets; isolate technical/numeric LTR content. | BASE; Q05,Q13; R4 | P2-AC-084 |
| P2-NFR-011 — Maintainable existing architecture | Preserve the approved Django/DRF and Next.js Modular Monolith and clear domain responsibilities; reuse current authentication/UI/testing interfaces. Keep technical module/schema/API/locking/signing/job/library decisions in planning, with no duplicate auth, speculative microservices or new framework requirement. | BASE; R3; Q01–Q17 | P2-AC-085 |
| P2-NFR-012 — Isolated real integration verification | Use isolated synthetic environments with real PostgreSQL/Redis and real MinIO for relevant integration/concurrency/storage checks, real Next.js/Django browser integration and a mock payment provider. Test-target guards must protect existing data/volumes/counters; do not substitute SQLite or mock storage flags for physical-deletion evidence. | Owner testing-seam approval; Q14,Q15; BASE; R7 | P2-AC-086 |
| P2-NFR-013 — Recovery without medical resurrection | Supported recovery requires verified manifest integrity, environment/checkpoint binding and established CURRENT coverage of engagement closure, participation eligibility loss, superseded shared assessment versions, consent withdrawal and explicit deletion before private readiness. Include affected actor/resource/revision scopes; applying an older backup must not restore previously revoked private access or expose a superseded version. Unknown/incomplete current state keeps private access disabled. Keep the simple operator-controlled architecture, non-medical metadata and artifact exclusions; no chained journal or automatic enterprise recovery guarantee. | Q14; ADR4; R7; CP2-01 v0.2; C07 corrections v0.2.1 | P2-AC-087 |
| P2-NFR-014 — Non-sensitive observability | Retain enough authorized non-sensitive status/event/correlation information to investigate business/financial/access/cleanup outcomes and reproduce evidence. Never treat an attempted operation, source review or planned test as a committed successful event or executed test. | Q11,Q12,Q14,Q15,Q16; R6,R7 | P2-AC-088 |
| P2-NFR-015 — Cumulative data and account compatibility | Subsequent implementation must preserve existing Phase 1 identities, profiles, valid session semantics, Administrator safeguards, private runtime data and immutable release/report/evidence artifacts. Future migrations require fresh/populated isolated verification and truthful physical/planned schema documentation, not table padding. | BASE; Q09,Q14,Q17; R8,R9 | P2-AC-089 |
| P2-NFR-016 — Reproducible local operation | Document reproducible development/demo/test prerequisites and integrated startup, relevant configuration, synthetic provisioning, migration/test/cleanup/backup/restore procedures against the actual eventual release. Use the existing Docker/shared-origin workflow and respect constrained environment capacity; do not infer live health from old evidence. | BASE; R4,R7,R8; Q01,Q14,Q15 | P2-AC-090 |

#### Cumulative academic delivery

| Requirement | Required behavior | Source | Acceptance |
| --- | --- | --- | --- |
| P2-DEL-001 — Runnable cumulative application | Deliver an integrated runnable frontend/backend with all approved Phase 2 behavior and preserved Phase 1 functionality. No API-only package, fabricated dashboard or isolated mockup establishes phase completion. | R5.1,R5.2,R8; Q01–Q17; P3 | P2-AC-091 |
| P2-DEL-002 — Updated requirements and technical documentation | Update cumulative SRS, API/OpenAPI, architecture/security/decision and setup documentation and relevant UML to match delivered behavior, including approved deferrals, permissions and operational procedures. Do not rewrite historical Phase 1 release evidence. | R5.3,R8; P3; BASE | P2-AC-092 |
| P2-DEL-003 — Database and migration documentation | Deliver actual physical database documentation/diagrams/constraints/migration evidence and separate planned conceptual material, with transparent domain/security/framework accounting. EXT-01 remains owner-controlled; no fixed table count or professor approval is invented. | R5.3,R8; BASE; P3 | P2-AC-093 |
| P2-DEL-004 — Executed verification and independent review evidence | Execute applicable functional/security/concurrency/storage/browser/build/type/regression checks and independent code review at delivery; resolve required findings. Record commands/date/source/environment/outcome/output and genuine pass/fail/skip/manual distinctions, not summed overlapping counts. | R5.4,R7,R8; P3; BASE | P2-AC-094 |
| P2-DEL-005 — Reproducible professor demonstration | Supply safe isolated prerequisites/startup/synthetic accounts and eligible-coach provenance plus stepwise real guest/Athlete/Coach/Admin journeys, mock financial alternatives and privacy/file/deletion demonstration. Use non-identifying assessment files and preserve guarded OTP/Admin secrets. | R5.6,R8; Q01,Q14; BASE | P2-AC-095 |
| P2-DEL-006 — Self-contained Persian report and print | Deliver a professional self-contained offline Persian RTL HTML report with embedded required assets, real application screenshots, actual tests/security/review outcomes, scope/architecture/database/API/demo/evaluation instructions and truthful limitations; provide print-ready PDF where required and the required human review of identified report bytes. | R5.5,R6,R8; BASE | P2-AC-096 |
| P2-DEL-007 — Acceptance reconciliation | Reconcile every stable requirement/acceptance set and all eight project delivery obligations against actual delivered artifacts/procedures/evidence and gaps. No unmet mandatory check or missing academic deliverable can be hidden by finished tickets or successful build. | R5,R7,R8; Q01–Q17 | P2-AC-097 |
| P2-DEL-008 — Verified stable source and release checkpoint | Target v0.2.0 only after cumulative verification and separately authorized Git/release actions. Identify actual source/artifact hashes and stable recoverable checkpoint, preserve v0.1.3/history/private data and distinguish local technical delivery from publication/deployment/professor acceptance. | R5.8,R9; BASE | P2-AC-098 |


### Behavioral matrices

### M1 — Engagement transitions

The approved reconciliation's transition summary is expanded here once for execution and acceptance. State names are conceptual, not database enum or endpoint choices. All rows require current authenticated authority where human-initiated, role/ownership and valid account/profile/participation gates. System work has controlled authority, never a public client-selected actor. At or after a relevant deadline the state is **effectively expired even before materialization**, including access, uniqueness and capacity eligibility. A terminal result includes an observable closure time/reason.

Common **close effects**: deny all Coach assessment/file access and prior links; release only a slot actually reserved/occupied, once; preserve non-medical commercial/audit history; establish full-refund obligations for confirmed money where applicable, with unknown/late money following M4/M5. Financial completion is not a precondition for service closure. Common **audit**: actor/system identity, action, resource, authoritative timestamp, non-sensitive reason/outcome; never copy medical content. Common **failure**: unauthorized/wrong-state/expired operations grant nothing; concurrent outcomes follow committed backend order and exact time guards; replay cannot duplicate effects. Relevant FR/AC rows test both guards and effects.

| Transition | Source → result | Authorized actor / trigger and guards | Capacity | Financial and access effects | Audit / failure / retry |
| --- | --- | --- | --- | --- | --- |
| M1-T01 | No submitted request → awaiting response | Athlete owner, 18+, complete Basic Profile, valid initial section/consent; available package/eligible Coach, no matching open Engagement and capacity not full; snapshot at submission | None | No charge; only associated Coach may read consented initial summary | Record submission; concurrent duplicate/full/unavailable offer fails without partial request or reservation |
| M1-T02 | Awaiting response → accepted-awaiting-payment | Associated eligible Coach, before submission +72h, reviewed summary available and current free capacity | Reserve exactly one | One snapshotted invoice, deadline acceptance +48h; initial summary only | Record acceptance; final-slot/state race admits only valid outcomes, replay no extra invoice/slot |
| M1-T03 | Awaiting response → rejected | Associated eligible Coach before response deadline; recorded reason | No release of nonexistent slot | Close effects; no new charge | Record rejection/reason; foreign actor/missing reason/wrong state fails |
| M1-T04 | Awaiting response → cancelled | Owning Athlete withdraws while request effectively awaiting | None | Close effects; no new charge | Record withdrawal; late acceptance cannot follow committed cancellation |
| M1-T05 | Awaiting response → response-expired | Authoritative response deadline reached | None | Close effects; initial summary inaccessible even with late job | Record actual expiry without inventing human actor; processing repeat has no double effects |
| M1-T06 | Accepted-awaiting-payment → active | Backend-authoritative valid payment/invoice/amount/currency/status confirmation, still eligible and before acceptance +48h | Existing slot continues; no second reservation | Full escrow; start now, end start + snapshotted days ×24h; sensitive access only after explicit sharing consent | Record verified event and activation; no browser/public flag may force it |
| M1-T07 | Accepted-awaiting-payment → payment-expired | Authoritative payment deadline reached without qualifying activation | Release once | Close effects; independently confirmed in-flight payment is recorded/refunded, never activation | Record expiry; delayed processing/pending verification cannot extend eligibility |
| M1-T08 | Accepted-awaiting-payment → cancelled | Either associated eligible party with reason, or an approved closure trigger | Release once | Close effects; no new charge; in-flight result follows M5 | Record actor/reason; confirmation winning first is evaluated as active cancellation instead |
| M1-T09 | Active without delivered program → cancelled | Either associated eligible party with recorded reason before contractual end | Release once | Close effects and full mock refund or durable pending obligation | Record cancellation; duplicate/outage cannot retain service or multiply refund |
| M1-T10 | Any effectively open state → closed/cancelled with system reason | Athlete/Coach deactivation, revoked Coach demo eligibility or discovery of underage participation; M10 | Release only if occupied | Immediate denial and close effects; confirmed payments refunded in full | Record eligibility cause without medical values; restoration does not reopen |
| M1-T11 | Active without delivered program → unfulfilled | Contractual end reached, no genuine delivery | Release once | Close effects, full refund; no successful completion, commission or Coach release | Record unfulfilled end; repeated processing cannot create delivery or duplicate money |
| M1-T12 | Any effectively open state → cancelled/closed by consent consequence | Athlete confirms withdrawal/deletion of required initial sharing after explanation | Release only if occupied | Close effects; full refund of confirmed payments; unknown/late outcomes M4/M5 | Record non-sensitive consent/closure metadata; owner-only and duplicate-safe |
| M1-T13 | Active → active with sensitive section denied | Owner withdraws sensitive consent or deletes optional sensitive content | Unchanged | Revoke relevant content/links; service and invoice continue | Record section/resource action; re-sharing requires fresh explicit consent |
| M1-T14 | Any terminal service state → same terminal service state | Late/duplicate callbacks, retries or restored account/Coach eligibility | Never reclaim/reoccupy | Only valid reconciliation/refund/deletion/history operations; no assessment regrant | Record distinct actual financial events/actions as applicable, not fake extra successes |

Effective expiry wins over a stale requested/accepted/active row and client action. Simultaneous closure causes produce one consistent terminal explanation/effects according to authoritative ordering, without prescribing an extra unapproved precedence scheme. Real delivery, fulfilled completion and delivery-triggered release remain Phase 3; no product action simulates them.

### M2 — Role, ownership, state and consent permissions

| Actor / current conditions | Allowed surface | Denied surface / regression obligation |
| --- | --- | --- |
| Guest | Public eligible-coach/profile/package projection and existing public auth | Requests, invoices, assessments and private files |
| Athlete owner, active account/complete Basic Profile/declared 18+ | Own eligible requests/contracts/payment actions, drafts, active assessment/consent/file management, appropriate own commercial/financial history | Another owner's resources, Coach package management, qualification/role/state/amount overrides |
| Athlete owner after closure, normally authenticated/authorized | Own remaining assessment and deletion controls before closure +30 days; own non-medical history | Sharing/resuming service, removed content or content at/after retention deadline |
| Otherwise-active underage Athlete | Existing Phase 1 account/profile/session functions and authorized retained-own-content access/deletion under M9 | New/continued Phase 2 coaching or sharing; no DOB/account deletion/role switch is introduced |
| Incomplete public profile | Existing narrow own-profile/security/session completion exceptions | Phase 2 business access; assessment cannot bypass Basic Profile completion |
| Associated eligible Coach, awaiting/accepted request | Necessary initial summary with current consent; owned request/invoice status and valid M1 actions | Sensitive content/files, drafts, unrelated Athlete records |
| Associated eligible Coach, active Engagement | Latest explicitly shared initial and optional sensitive section/attachments subject to current consent | Draft/unconsented/superseded content, medical access from another Engagement or mere prior association |
| Coach after closure/ineligibility | Necessary non-medical commercial/financial history only while normally authorized | All assessment and private attachments, even with an old valid signature or refund pending |
| Coach managing offers | Owned profile/packages/capacity with current required authority | Other Coach ownership, self-qualification and changes to old commercial snapshots |
| Unrelated authenticated user / wrong role | Public data and independently owned authorized resources | Cross-account reads/writes/counts/filter oracles, selected raw object keys, nested references |
| Verified Administrator with explicit relevant permissions | Read-only protected commercial/financial/non-sensitive audit projections | All medical assessment/file contents/live links, ledger edits, arbitrary state/refund operations; privilege/blanket consent does not override |
| Controlled system operations | Only required deadline, eligibility, payment/refund, cleanup/restore/provisioning operations under their guards | Client impersonation of system, discretionary business-policy changes or bypass publication |
| Infrastructure Operator | Existing separately authorized infrastructure trust boundary | No claim that application Admin restrictions technically exclude host/storage/key operators |

Every protected read/list/download and write checks current authority; GET/read projections and hidden-field filtering/export are in scope. Consent applies to recipient, Engagement, section and current shared version; owner self-access still needs normal account authorization. Editing a private draft alone preserves otherwise-authorized Coach access to the latest explicitly shared version and never reveals the draft. Explicitly sharing its replacement makes the previous shared content superseded and revokes the applicable old content/attachment links; consent withdrawal, closure or another current denial still takes effect immediately.

### M3 — Capacity and open-cooperation allocation

| Event / case | Required outcome |
| --- | --- |
| Awaiting-response request | Zero reservation; a matching effectively open triple still blocks a duplicate |
| Accepted-unpaid / active | One slot each across both service types; one Athlete with both types occupies two |
| Full capacity | No new request or acceptance; existing snapshots do not confer reservation rights before acceptance |
| Concurrent last-slot acceptance / capacity reduction | Permitted serial outcome only; occupancy never exceeds limit, and reduction below occupancy fails |
| Expiry/cancel/ineligibility/essential-consent terminal event | Release actual occupancy once, effective at cutoff despite late processing; no release from an unreserved request |
| Refund/verification pending after closure | Zero service occupancy; a late verified payment cannot reclaim reassigned capacity |
| Multiple Coaches/types and renewal | Different triples permitted; same triple at most one open; renewal uses new request after matching closure, with fresh terms/consent |
| Package sale deactivation | Stops new sales only; does not independently cancel existing Engagement or free/revoke its slot |

### M4 — Payment, escrow and refund outcome truth

| Provider/business outcome | Service / attempt eligibility | Required financial truth |
| --- | --- | --- |
| No confirmed payment | No activation; accepted invoice may initiate eligible attempt | Never fabricate charge/escrow/refund |
| Definitive failure/cancellation | Retry only while accepted/eligible/before deadline | Preserve failed outcome, not paid status |
| Unknown/lost result | Pending verification, block new attempt; do not extend deadline | Reconcile authoritative result, not browser assumption |
| Verified correct identity/invoice/amount/currency/status before deadline | Activate only if still eligible | Full primary amount held; no fee/tax line/discount/commission/payout |
| Invalid/unverified association/amount/currency/status | Cannot activate or credit a different invoice | Truthful denied/unresolved outcome; no trusted client success fields |
| Verified charge after effective closure | Never reopen | Record actual charge and full-refund obligation/result |
| Same callback/operation repeated | No repeated activation/occupancy | One effect per actual event; no duplicate credit/refund |
| Independent additional confirmed charge | No second service grant | Distinct actual financial event, fully refunded as applicable |
| Cancel/unfulfilled/eligibility/essential-consent closure after confirmed payment | Closed service/access; released slot | Full refund owed, no penalty/partial refund/Coach release |
| Refund unavailable or unknown | Service stays closed | Durable Refund Obligation / Refund Pending, not refunded |
| Authoritative refund completion | No service reopening | Record actual completion once; reconcile held/owed/refunded totals |
| Correction/retry/reconciliation | Existing guards/history remain | Append traceable confirmed events/obligations without rewriting ledger or hiding actual money |

An obligation is not a confirmed provider event. Financial reconciliation must account for confirmed receipts, held/refund-owed funds and actual confirmed refunds without double counting an obligation as another payment. No real money/card/settlement integration is claimed.

### M5 — Cancellation, deadlines and late-payment ordering

| Race / boundary | Required result |
| --- | --- |
| Valid backend confirmation commits first before deadline, then cancellation | Activate/start once, then active full-refund cancellation; close/revoke/release once |
| Cancellation commits first, then verified payment | Stay cancelled, record/refund actual charge; never reassume a slot |
| Exact/past payment deadline, cleanup delayed, then confirmation | Effective expiration prevents activation; verified money is recorded/refunded |
| Accepted cancellation with no confirmed/in-flight charge | Close/free slot, no invented charge or refund success |
| Unknown attempt plus deadline/cancellation/ineligibility | Close access/free slot as applicable; reconcile uncertain payment independently and refund if later confirmed |
| Repeated cancellation/expiry/callback/refund after slot reassignment | Terminal old service, untouched new slot, no duplicated money |
| Active contractual boundary without genuine delivery | Unfulfilled/full refund; time alone never justifies completed status or Coach release |

### M6 — Assessment editing and sharing

| Section/stage | Editing and access contract |
| --- | --- |
| Required initial | Declared age/height/weight/goal/level/experience; TRAINING place/equipment/days; NUTRITION activity; schema-validated JSONB |
| Optional general | Gender/preferences/food budget may be omitted without failure |
| Private draft | Owner editable; not published to Coach/Admin/unrelated user; no mandatory autosave/history product |
| Submitted before activation | Initial review content fixed, including optional fields; change/per-field deletion requires voluntary withdraw/cancel and a new request. Whole INITIAL deletion remains available with acknowledged canonical closure (D24 approved2026-12-03). |
| Optional sensitive after activation | Relevant injury/medical limitations, nutrition allergies and relevant private images/documents, with explicit recipient/purpose/duration consent |
| Active replacement | Owner may update initial/sensitive section; fresh explicit sharing consent; Coach only latest shared content, no draft or superseded sensitive attachments |
| Across engagements/Coaches | No automatic transfer of medical data or consent; commercial snapshot remains independent |
| Audit/history | Attributable metadata; no permanent medical values/files in immutable ledger/audit |

### M7 — Consent withdrawal and deletion consequences

| Action | Required effect |
| --- | --- |
| Decline/missing initial sharing consent | Cannot submit/share required request summary |
| Withdraw sensitive sharing | Deny section/old links immediately; Engagement/capacity/contract continue |
| Confirm essential initial-sharing withdrawal | Explain first, then close with applicable capacity/full-refund effects; necessary non-medical history remains |
| Delete optional field/attachment | Deny/remove relevant content under M9 without independent cancellation |
| Delete essential content that removes necessary sharing | Approved essential-withdrawal consequence applies, not an invisible still-sharing copy |
| Re-share current active eligible section | Fresh explicit consent; no resurrection of deleted or superseded data |
| Withdrawal versus physical deletion | Separate actions/statuses; withdrawal alone makes no physical-deletion claim |
| Previously downloaded recipient copy | Explain remote recall/erasure cannot be guaranteed |

### M8 — Attachment upload, read, revocation and deletion

| Stage / case | Required outcome |
| --- | --- |
| Optional owner upload in eligible active assessment | One owner/Engagement/section binding; no Coach/other-user reassignment |
| JPEG/PNG/PDF with content validation | Actual safe content processing, image EXIF removal, safe PDF download; no public storage; encryption at rest |
| File/count/total boundaries | At most 10 MiB each, 10 retained and 50 MiB per Engagement, including concurrent contenders; client size/keys are not authority |
| Forbidden or failed processing / storage association | No usable public/shared partial object or false success; truthful failure and safe cleanup |
| Current authorized owner/associated Coach read | Short-lived signed access plus current normal authorization/state/section/version/consent, non-sensitive access audit |
| Old signature after supersession/withdrawal/delete/closure/ineligibility | Deny, even before its signature expires; no direct public-MinIO bypass |
| Optional attachment deletion | Revoke immediately, all controlled stored versions/derivatives covered; no independent contract cancellation |
| Physical deletion unavailable | Durable cleanup obligation, retry and Deletion Pending until actual cleanup verification; no unrelated-object deletion |
| Excluded attachment use | No credentials, program delivery/revisions, executables, HTML/SVG, archives or video |

### M9 — Retention, backups and restoration

| Event / boundary | Required outcome |
| --- | --- |
| Effective Engagement closure | Immediate end of all Coach assessment access; no pending financial exception |
| Owner before closure +30 days | Normally authorized read/delete of remaining own content, including otherwise-active underage owner; no service restart |
| At/after closure +30 days | No further content disclosure, automatic assessment/file purge; late cleanup does not extend permission |
| Explicit deletion takes effect | Immediate logical denial and durable all-version cleanup requirement, including applicable sensitive stored copies/derivatives |
| Cleanup fails or result unknown | Pending remains durable across retries/recovery; no verified-complete claim until actual relevant physical absence is established |
| Backup containing deleted Phase 2 assessment data | Encrypted; age out no later than seven days after deletion takes effect, not seven days after an arbitrarily later retry |
| Recovery of older backup | Apply required deletion records before restored application availability; no revived object access/content; fail closed if required enforcement cannot be established |
| Records/evidence retained | Necessary non-medical commercial/financial/audit metadata; no raw medical payload in deletion/restore history |
| Excluded from seven-day policy | Git recovery/source backups, historical academic reports, Phase 1 evidence and unrelated Phase 1 data |
| Development/tests/screenshots/demo | Controlled synthetic assessment and non-identifying files; policies are project choices, not regulatory-compliance claims |

### M10 — Participation eligibility loss

| Trigger / restoration | Required consequence |
| --- | --- |
| Athlete account deactivation | Current business/engagement access denied; relevant open engagements close with system reason and applicable release/full-refund obligations |
| Coach account deactivation | Same for affected cooperation; no current public eligible listing or continuing medical access |
| Revoked demo-coach eligibility | No new requests/acceptances or existing sharing; affected open services close consistently |
| Declared age discovered below18 | No coaching participation; affected open cooperation closes/refunds; otherwise-active Phase 1 account/profile/session and authorized retained-own-content controls preserved |
| Account/Coach eligibility restored | No old service reopening, access regrant or slot reclaim; new eligible request required |
| Package deactivated for future sale only | Existing snapshot/eligibility/term remains, unless an independent approved closure trigger occurs |


### Frontend journeys and interface contract

Use real persisted backend projections. Required states apply to every relevant J row: loading/restoration, empty, validation, success, access-denied, effective deadline, stale/conflicting operation and dependency-unavailable. Pending payment/refund/deletion states are independent visible outcomes, not success banners. Backend decisions remain authoritative after direct navigation, reload, identity change and crafted requests.

| Journey | Entry and actions | Success and alternatives | Feedback / access boundary |
| --- | --- | --- | --- |
| J1 Guest discovery/auth | Open real eligible directory, Coach detail, available package; choose protected action | Public data available; use existing sign-in/register and account-completion navigation when needed; no mandated new auth/return-URL system | No eligible results, unavailable/deactivated offer, restoring/error states; no contact/private disclosure |
| J2 Athlete request/review | Complete Basic Profile/declared-adult gate; choose offer, initial assessment, review commercial terms and section consent; submit | Owned awaiting request with frozen terms and72h deadline; see accepted/rejected/expired/withdrawn result and own48h invoice where accepted | Field errors, missing consent, duplicate open triple, full capacity, stale offer/ineligible Coach; no partial request or medical auto-transfer |
| J3 Athlete mock finance | Open own accepted invoice, initiate eligible Mock payment, inspect result/escrow/refund/history; cancel where permitted | Verified activation starts full contracted duration; failed eligible attempt can retry; unknown/pending/late/cancelled outcomes follow M4/M5 | Explicit Mock/IRR-toman labels, no real card inputs, no second uncertain charge, truthful pending-refund and terminal status |
| J4 Athlete active privacy/files | Manage draft and explicitly shared initial/sensitive replacements; optional upload/read/revoke/delete; review essential-withdrawal consequences | Latest consented sharing; sensitive withdrawal/optional delete keeps service; essential withdrawal closes/refunds; owner retained content up to30d | Type/size/count/total errors, unconsented draft privacy, old-link denial, storage failure, deletion pending/verified, downloaded-copy limitation |
| J5 Coach workspace | Manage owned professional fields/packages/capacity; incoming requests/summaries; accept/reject with reason; inspect active associated athletes/shared content/history and cancel | Real role/owner/state-scoped data; one reserved/active slot per Engagement; honest term and financial status, never invented income/delivery | Empty requests/athletes, capacity reduction/full/final-slot conflict, expired action, missing current consent, superseded/closed links; no unrestricted Athlete listing |
| J6 Existing secured Administrator | Authenticate through independent password/MFA gate and required permission; inspect approved read-only projections | Non-sensitive commercial/financial/audit inspection only | Missing permission/partial MFA/invalid session denies; no private medical drilldown/download, live signed link, ledger/state/refund edit or extra Admin frontend |

Cancellation and essential-consent withdrawal explain service/access/capacity/refund consequences before confirmation; withdrawal versus deletion and pending versus completed outcomes are clear. No coach program builder, chat input, fake deliver button, ratings or disabled pseudo-feature implying Phase 3 completion is introduced.

## User Stories

1. As a Guest, I want to browse eligible Coaches and available packages, so that I can choose an actual supported coaching offer.
2. As a Guest, I want to see honest qualification provenance without public contact data, so that I can understand the demo boundary without exposing private identities.
3. As a Guest, I want to enter existing account authentication for protected actions, so that I can use the same secure identity journey.
4. As a Coach, I want to maintain my professional introduction and supported specialties, so that I can describe my own online services.
5. As a Coach, I want to remain unqualified after ordinary registration, so that I can avoid an unsupported claim of credential approval.
6. As an Authorized Deployment Operator, I want to provision only eligible synthetic demo coaches with provenance, so that I can run an honest reproducible academic demonstration.
7. As a Coach, I want to create training and nutrition Service Packages, so that I can offer the approved online service types.
8. As a Coach, I want to set package description, duration, price and promised revisions, so that I can state clear commercial terms.
9. As a Coach, I want to edit or deactivate my own package, so that I can manage future availability while preserving past obligations.
10. As an Athlete, I want to see the terms I selected preserved at request submission, so that I can avoid later repricing of my cooperation.
11. As an Athlete, I want to have each selected package form its own Engagement and invoice, so that I can understand each independent purchase.
12. As an Athlete, I want to complete only my own required Initial Assessment, so that I can give the intended Coach enough context to review my request.
13. As an Athlete, I want to declare age in years without supplying my birth date, so that I can meet the adult-participation rule with minimal data.
14. As an Otherwise-active underage Athlete, I want to retain Phase 1 account and session functions, so that I can manage my account while coaching participation is unavailable.
15. As an Athlete, I want to keep editable assessment drafts private, so that I can prepare information without sharing it unintentionally.
16. As an Athlete, I want to provide service-specific required fields and omit optional fields, so that I can avoid unnecessary medical disclosure.
17. As an Athlete, I want to give informed recipient-, purpose- and duration-specific consent, so that I can control who can see each assessment section.
18. As an Athlete, I want to submit a request to a currently eligible available offer, so that I can start a permitted coaching relationship.
19. As an Athlete, I want to see the authoritative response deadline and request status, so that I can know whether my request can still be accepted.
20. As a Coach, I want to review only the necessary consented initial summary of my request, so that I can decide without premature medical access.
21. As a Coach, I want to accept an eligible request with available capacity, so that I can reserve a real place for that Engagement.
22. As a Coach, I want to reject a request with a reason, so that I can communicate a clear terminal outcome.
23. As an Athlete, I want to withdraw an unanswered request, so that I can stop a cooperation before acceptance.
24. As an Athlete, I want to see unanswered or unpaid requests expire on time, so that I can avoid indefinite obligations or reservations.
25. As an Athlete, I want to pay only the invoice amount from my package snapshot, so that I can avoid surprise charges or deductions.
26. As an Athlete, I want to see mock-provider payment confirmed by the backend, so that I can know that a browser return cannot invent success.
27. As an Athlete, I want to see pending verification when the provider result is unknown, so that I can avoid making another uncertain charge.
28. As an Athlete, I want to retry a definitively failed payment only while eligible, so that I can recover without bypassing deadlines.
29. As an Athlete, I want to start the contracted period only after valid payment confirmation, so that I can receive the selected number of full 24-hour days.
30. As an Athlete, I want to activate without optional sensitive fields or attachments, so that I can participate with minimal disclosure.
31. As an Athlete, I want to use different Coaches and separate training/nutrition Engagements, so that I can choose independent services.
32. As a Coach, I want to have one total capacity across my online services, so that I can avoid accidental overbooking.
33. As a Coach, I want to reserve one slot on acceptance and keep it during active service, so that I can manage real commitments.
34. As a Coach, I want to avoid reservations for merely pending requests, so that I can review candidates without hidden occupancy.
35. As a Coach, I want to change my capacity without reducing it below occupied slots, so that I can keep existing commitments consistent.
36. As an Athlete, I want to avoid duplicate open cooperation for the same Coach and service type, so that I can avoid accidental overlapping purchases.
37. As an Athlete, I want to create a fresh renewal after closure, so that I can review new terms and consent separately.
38. As an Athlete, I want to update assessment sections during active service with fresh sharing consent, so that I can provide current information deliberately.
39. As a Coach, I want to see only the latest explicitly shared assessment content, so that I can avoid using stale or unconsented data.
40. As an Athlete, I want to share relevant optional body images or medical documents, so that I can give the associated Coach additional context when I choose.
41. As an Athlete, I want to have private uploads validated and limited safely, so that I can avoid unsafe or excessive attachment storage.
42. As an Athlete, I want to control each attachment's engagement ownership, so that I can prevent sharing with another Coach by identifier substitution.
43. As a Coach, I want to open only currently authorized private attachments, so that I can respect current cooperation and consent boundaries.
44. As an Athlete, I want to withdraw sensitive sharing while keeping the Engagement active, so that I can stop optional disclosure without losing the service.
45. As an Athlete, I want to understand that withdrawing essential sharing closes cooperation, so that I can make an informed choice about cancellation and refund.
46. As an Athlete, I want to delete an optional field or file without cancelling, so that I can exercise data control independently from the contract.
47. As an Athlete, I want to have old signed links fail after revocation or replacement, so that I can prevent continued application access to old content.
48. As an Athlete, I want to understand downloaded recipient copies cannot be recalled, so that I can have truthful privacy expectations.
49. As an Athlete, I want to cancel an accepted or active no-delivery Engagement under the agreed rules, so that I can end cooperation without an unapproved penalty.
50. As a Coach, I want to cancel eligible cooperation with a recorded reason, so that I can end an unsuitable commitment transparently.
51. As an Athlete, I want to receive a full mock refund when cooperation ends without delivery, so that I can avoid paying for an unfulfilled service.
52. As a Coach, I want to have capacity released when service closes even if refund is pending, so that I can avoid a financial outage retaining unavailable service slots.
53. As an Athlete, I want to see a durable pending-refund status until provider confirmation, so that I can avoid mistaking an obligation for returned funds.
54. As an Athlete, I want to have late payments refunded without reopening old cooperation, so that I can avoid unexpected renewed access or obligations.
55. As an Athlete, I want to have repeated callbacks and independent extra payments handled accurately, so that I can avoid duplicate money effects or lost financial history.
56. As an Athlete, I want to have unfulfilled period end distinguished from successful completion, so that I can receive an honest outcome without fake delivery.
57. As an Athlete, I want to retain authenticated access to my unremoved assessment for up to 30 days after closure, so that I can review or delete my own information.
58. As an Athlete, I want to have all application-controlled deleted content versions cleaned up, so that I can avoid hidden retained medical copies.
59. As an Athlete, I want to see deletion pending until physical cleanup is verified, so that I can understand the true state of my deletion request.
60. As an Athlete, I want to have deleted assessment backups age out within seven days, so that I can limit recovery copies under the approved policy.
61. As an Athlete, I want to have deletion records applied before restored service becomes available, so that I can avoid recovery resurrecting deleted information.
62. As an Administrator, I want to inspect only specifically authorized read-only commercial/financial/audit metadata, so that I can verify the academic financial workflow safely.
63. As an Athlete, I want to have application Administrator privilege excluded from medical access, so that I can keep the approved medical-data boundary intact.
64. As an Infrastructure Operator, I want to have operational access described separately from application permissions, so that I can avoid misleading security claims.
65. As an Athlete, I want to have eligibility loss close affected open cooperation safely, so that I can prevent unauthorized continuation or data access.
66. As an Athlete, I want to have restored eligibility require a new request, so that I can avoid reopening a previously closed contract.
67. As a Public user, I want to receive clear Persian RTL validation, empty, loading, denial and failure states, so that I can understand real application outcomes on my device.
68. As a Maintainer, I want to verify concurrency, authorization and actual MinIO behavior in isolated synthetic environments, so that I can protect existing application data while testing.
69. As a Professor, I want to run the cumulative real application and reproduce the documented journeys, so that I can evaluate actual delivered behavior.
70. As a Professor, I want to inspect updated SRS, APIs, database diagrams, tests and independent review, so that I can trace implementation to the approved contract.
71. As a Professor, I want to read a standalone Persian RTL report with real screenshots and print output, so that I can evaluate the identified release without relying on the conversation.
72. As an Owner, I want to see source-bound acceptance, qualifications and authorized checkpoint identity, so that I can approve a truthful academic delivery without implicit Git or implementation authorization.

## Implementation Decisions

Only already-approved boundaries are decisions here: existing Django/DRF and Next.js/TypeScript Modular Monolith, PostgreSQL/Redis, shared browser origin/Caddy, existing session/Admin/design system, MinIO private assessment storage, JSONB assessment validation and a Mock PaymentProvider adapter. Domain responsibilities cover coaching offers, Engagements/capacity, assessment/consent/files, finance and non-medical auditing; their concrete module allocation/interfaces remain planning work.

One package/independent financial lifecycle, request-time commercial snapshot and closed-service/pending-finance separation are fixed by the ADRs. Immediate current authorization and signed-link revocation are fixed outcomes; no direct-storage redirect/proxy/signing mechanism is selected. Database constraints/transaction/locking/Idempotency/reconciliation/cleanup/restore choices must meet the matrices, not alter them. No migrations, endpoint paths, serializers, worker/library selections or runtime changes are specified or performed by this stage.

Centralize approved72h/48h/24h-day/30d/7d and10MiB/10-file/50MiB policy during planning. Ordinary schema key names, numeric/text validation ranges not already approved, timeout/TTL/error-code details, job triggers and test-target configuration must be documented and reviewed at technical readiness before dependent tickets/implementation. They may not invent a product limit, weaken a fixed boundary, require optional data or add performance SLAs. If an actual technical constraint contradicts the approved outcome, surface that exact conflict rather than silently substituting policy.

## Testing Decisions

The owner explicitly approved the primary existing shared-origin real Next.js/Django browser seam, supporting API, real PostgreSQL/Redis concurrency/integrity and operational deletion/backup/restore seams, and **real isolated MinIO integration** for privacy/current authorization/old-link revocation/upload quotas/physical deletion. No seam confirmation remains pending; this approval is not specification acceptance or executed testing.

| Category | Highest useful observable seam and scope |
| --- | --- |
| B — Browser integration | Real public/owned/admin journeys through the shared origin with actual backend/persistence and approved synthetic demo auth; role/state/RTL/accessibility and financial/consent/file feedback |
| A — API/security integration | Supported real backend interfaces for forged actor/owner/state/amount/consent references, denial/error semantics and exact boundary behavior the UI cannot express |
| P — PostgreSQL/Redis integration | Real isolated durable state/constraint/migration/concurrency and relevant shared abuse guards; independent connections and controlled time/failure fixtures, no SQLite substitution |
| M — MinIO integration | Real isolated private storage reached via authorized product interfaces, with controlled privileged test observation of actual object/version state; content processing, current authorization, old-link denial, quotas and verified deletion, not mocked object flags |
| O — Operational/admin integration | Existing privileged boundary/provisioning and controlled deadline/reconciliation/deletion/backup/restore operations; no new public endpoint solely to run a negative test |
| U — Pure behavior | Focused schema/normalization/currency/time-policy/validation where a real service is unnecessary; does not replace real storage/SQL/browser evidence |
| D — Delivery/document verification | Actual release-matched docs/API/schema/report/offline/print/screenshot/hash/reproduction and independent review evidence; manual/automated/source review distinguished |

Good tests assert externally visible authorization, persisted business outcomes, financial events, real object absence, permitted recovery and rendered behavior. Do not mirror private helpers, invent hidden test-only product privileges or count a fixture failure as a product regression. Prefer one full user boundary plus only the supporting seams necessary to prove security, concurrency and physical storage/recovery. Existing Phase 1 API/profile ownership and session mutation/revocation races, phone replacement/production-refusal cases and browser phone/profile/restoration/coordination/navigation flows are prior art; reuse their tested isolation/privacy patterns.

Test every relevant actor/state/consent combination, before/exact/after time boundary, same/different operation identity and concurrent ordering. Real MinIO evidence must inspect actual private object/version behavior and cleanup under controlled failures. Provider outcomes are simulated by the approved Mock adapter and explicitly labeled; do not claim real financial escrow. Isolate all services/credentials/volumes/namespaces and use synthetic/non-identifying fixtures. Preserve Phase 1 regression suites, secrets, existing data/volumes/counters and immutable evidence.

All 98 acceptance sets initially remain **Not implemented / Not verified**. Each needs actual command/procedure, date, source/artifact/environment, executed outcome and evidence at implementation; no numerical coverage or timing SLA is invented. Comprehensive cumulative release gates remain required even when ticket checks are targeted.

## Out of Scope

- Phase3 actual training/nutrition program authoring/delivery/revisions, genuine fulfilled completion and release, commission policy/Coach settlement, full credential submission/review/Administrator approval, active-Engagement chat, ratings/Bayesian/experience scoring. Exceptional medical access would require a separate explicitly approved policy; it is not preauthorized for Phase3.
- Phase4 final hardening/deployment/HTTPS/seed/defense/sequence-diagram/final E2E work. Phase2 feature security, real integrated verification and cumulative academic deliverables cannot wait for Phase4.
- Semester-wide maps/geolocation/PostGIS/Leaflet; Phase2 supplements, in-person/city-filter service, multi-package carts/aggregated checkout, subscriptions/automatic renewal, discounts/extra fees/tax lines/commission deductions, real provider/card integration, automatic payout or discretionary disputes.
- Fake delivery/complete/release shortcuts, public or Admin medical bypass, dual-role/auth/UI/architecture redesign or speculative new frameworks/infrastructure.
- This stage creates no application features/tests, migrations, dependencies/runtime configuration, implementation plan/tickets, Git mutations or deployment.

## Further Notes

### Sources and baseline contract chain

[AGENTS](../../AGENTS.md), [README](../../README.md), [PROJECT_RULES](../PROJECT_RULES.md), [workflow](../agents/development-workflow.md), [tracker](../agents/issue-tracker.md), [triage](../agents/triage-labels.md), [glossary](../../GLOSSARY.md), approved [interview](../requirements/phase-2-clarification.md)/[reconciliation](../requirements/phase-2-reconciliation.md) and ADR1–ADR4 above.

Read [delivered architecture](../architecture/phase-1-delivered-architecture.md) with the ordered [Phase1 specification](phase-1-specification.md), [acceptance](phase-1-acceptance-checklist.md), [technical-plan approvals](phase-1-technical-plan.md), [D18 amendment](../architecture/p1-006-session-contract-decision.md), [CP1-01 binding approval](phase-1-amendment-01-phone-ui-proposal.md), [v0.1.1 limits](phase-1-patch-011-demo-limits.md), [v0.1.2 phone](phase-1-patch-012-demo-phone-usability.md), [v0.1.3 navigation](phase-1-patch-013-auth-navigation.md) and [stable checkpoint](../releases/phase-1-v0.1.3-git-checkpoint.md). Historical email/allowlist/pending prose does not reopen superseded decisions.

Inspected testing prior art: [owned profile API tests](../../backend/apps/accounts/tests/test_profile_api.py), [phone session contract tests](../../backend/apps/public_auth/tests/test_phone_session_contract.py), [phone registration browser](../../tests/e2e/phone-demo-registration.spec.ts), [profile browser](../../tests/e2e/profile-completion.spec.ts), [session coordination browser](../../tests/e2e/public-session-coordination.spec.ts), [restoration browser](../../tests/e2e/session-restoration.spec.ts). These source inspections are not reruns.

### Decision coverage

The table lists every approved decision and all requirements directly tagged to it; cross-cutting approved source/Phase1/delivery clauses also apply. Q ranges in source rows include every decision in the range.

| Approved decision | Specification requirements | Acceptance |
| --- | --- | --- |
| Q01 | P2-FR-001, P2-FR-002, P2-FR-003, P2-FR-004, P2-FR-012, P2-FR-071, P2-FR-072, P2-FR-073, P2-NFR-011, P2-NFR-016, P2-DEL-001, P2-DEL-005, P2-DEL-007 | P2-AC-001, P2-AC-002, P2-AC-003, P2-AC-004, P2-AC-012, P2-AC-071, P2-AC-072, P2-AC-073, P2-AC-085, P2-AC-090, P2-AC-091, P2-AC-095, P2-AC-097 |
| Q02 | P2-FR-002, P2-FR-006, P2-FR-034, P2-FR-056, P2-FR-072, P2-NFR-007, P2-NFR-011, P2-DEL-001, P2-DEL-007 | P2-AC-002, P2-AC-006, P2-AC-034, P2-AC-056, P2-AC-072, P2-AC-081, P2-AC-085, P2-AC-091, P2-AC-097 |
| Q03 | P2-FR-009, P2-FR-011, P2-FR-012, P2-FR-026, P2-FR-031, P2-FR-043, P2-FR-072, P2-NFR-011, P2-DEL-001, P2-DEL-007 | P2-AC-009, P2-AC-011, P2-AC-012, P2-AC-026, P2-AC-031, P2-AC-043, P2-AC-072, P2-AC-085, P2-AC-091, P2-AC-097 |
| Q04 | P2-FR-014, P2-FR-015, P2-FR-019, P2-FR-021, P2-FR-022, P2-FR-024, P2-FR-025, P2-FR-045, P2-FR-051, P2-FR-052, P2-FR-053, P2-FR-070, P2-FR-072, P2-NFR-011, P2-DEL-001, P2-DEL-007 | P2-AC-014, P2-AC-015, P2-AC-019, P2-AC-021, P2-AC-022, P2-AC-024, P2-AC-025, P2-AC-045, P2-AC-051, P2-AC-052, P2-AC-053, P2-AC-070, P2-AC-072, P2-AC-085, P2-AC-091, P2-AC-097 |
| Q05 | P2-FR-001, P2-FR-002, P2-FR-003, P2-FR-004, P2-FR-005, P2-FR-006, P2-FR-007, P2-FR-008, P2-FR-009, P2-FR-010, P2-FR-030, P2-FR-031, P2-FR-037, P2-FR-043, P2-FR-071, P2-FR-072, P2-FR-073, P2-NFR-007, P2-NFR-010, P2-NFR-011, P2-DEL-001, P2-DEL-007 | P2-AC-001, P2-AC-002, P2-AC-003, P2-AC-004, P2-AC-005, P2-AC-006, P2-AC-007, P2-AC-008, P2-AC-009, P2-AC-010, P2-AC-030, P2-AC-031, P2-AC-037, P2-AC-043, P2-AC-071, P2-AC-072, P2-AC-073, P2-AC-081, P2-AC-084, P2-AC-085, P2-AC-091, P2-AC-097 |
| Q06 | P2-FR-011, P2-FR-012, P2-FR-014, P2-FR-017, P2-FR-018, P2-FR-024, P2-FR-025, P2-FR-026, P2-FR-027, P2-FR-028, P2-FR-029, P2-FR-030, P2-FR-031, P2-FR-072, P2-FR-073, P2-NFR-002, P2-NFR-004, P2-NFR-005, P2-NFR-011, P2-DEL-001, P2-DEL-007 | P2-AC-011, P2-AC-012, P2-AC-014, P2-AC-017, P2-AC-018, P2-AC-024, P2-AC-025, P2-AC-026, P2-AC-027, P2-AC-028, P2-AC-029, P2-AC-030, P2-AC-031, P2-AC-072, P2-AC-073, P2-AC-076, P2-AC-078, P2-AC-079, P2-AC-085, P2-AC-091, P2-AC-097 |
| Q07 | P2-FR-013, P2-FR-014, P2-FR-017, P2-FR-018, P2-FR-019, P2-FR-022, P2-FR-025, P2-FR-028, P2-FR-029, P2-FR-046, P2-FR-047, P2-FR-048, P2-FR-072, P2-FR-074, P2-NFR-006, P2-NFR-009, P2-NFR-011, P2-DEL-001, P2-DEL-007 | P2-AC-013, P2-AC-014, P2-AC-017, P2-AC-018, P2-AC-019, P2-AC-022, P2-AC-025, P2-AC-028, P2-AC-029, P2-AC-046, P2-AC-047, P2-AC-048, P2-AC-072, P2-AC-074, P2-AC-080, P2-AC-083, P2-AC-085, P2-AC-091, P2-AC-097 |
| Q08 | P2-FR-015, P2-FR-016, P2-FR-020, P2-FR-021, P2-FR-022, P2-FR-025, P2-FR-029, P2-FR-040, P2-FR-046, P2-FR-048, P2-FR-052, P2-FR-053, P2-FR-072, P2-FR-073, P2-FR-074, P2-NFR-004, P2-NFR-011, P2-DEL-001, P2-DEL-007 | P2-AC-015, P2-AC-016, P2-AC-020, P2-AC-021, P2-AC-022, P2-AC-025, P2-AC-029, P2-AC-040, P2-AC-046, P2-AC-048, P2-AC-052, P2-AC-053, P2-AC-072, P2-AC-073, P2-AC-074, P2-AC-078, P2-AC-085, P2-AC-091, P2-AC-097 |
| Q09 | P2-FR-003, P2-FR-012, P2-FR-019, P2-FR-031, P2-FR-032, P2-FR-033, P2-FR-034, P2-FR-035, P2-FR-036, P2-FR-037, P2-FR-039, P2-FR-042, P2-FR-056, P2-FR-059, P2-FR-072, P2-FR-073, P2-NFR-001, P2-NFR-002, P2-NFR-007, P2-NFR-011, P2-NFR-015, P2-DEL-001, P2-DEL-007 | P2-AC-003, P2-AC-012, P2-AC-019, P2-AC-031, P2-AC-032, P2-AC-033, P2-AC-034, P2-AC-035, P2-AC-036, P2-AC-037, P2-AC-039, P2-AC-042, P2-AC-056, P2-AC-059, P2-AC-072, P2-AC-073, P2-AC-075, P2-AC-076, P2-AC-081, P2-AC-085, P2-AC-089, P2-AC-091, P2-AC-097 |
| Q10 | P2-FR-006, P2-FR-010, P2-FR-043, P2-FR-044, P2-FR-052, P2-FR-053, P2-FR-072, P2-NFR-011, P2-DEL-001, P2-DEL-007 | P2-AC-006, P2-AC-010, P2-AC-043, P2-AC-044, P2-AC-052, P2-AC-053, P2-AC-072, P2-AC-085, P2-AC-091, P2-AC-097 |
| Q11 | P2-FR-018, P2-FR-019, P2-FR-020, P2-FR-021, P2-FR-022, P2-FR-023, P2-FR-024, P2-FR-025, P2-FR-027, P2-FR-029, P2-FR-040, P2-FR-045, P2-FR-046, P2-FR-047, P2-FR-048, P2-FR-049, P2-FR-050, P2-FR-051, P2-FR-052, P2-FR-053, P2-FR-054, P2-FR-055, P2-FR-061, P2-FR-070, P2-FR-072, P2-FR-074, P2-NFR-002, P2-NFR-004, P2-NFR-005, P2-NFR-009, P2-NFR-011, P2-NFR-014, P2-DEL-001, P2-DEL-007 | P2-AC-018, P2-AC-019, P2-AC-020, P2-AC-021, P2-AC-022, P2-AC-023, P2-AC-024, P2-AC-025, P2-AC-027, P2-AC-029, P2-AC-040, P2-AC-045, P2-AC-046, P2-AC-047, P2-AC-048, P2-AC-049, P2-AC-050, P2-AC-051, P2-AC-052, P2-AC-053, P2-AC-054, P2-AC-055, P2-AC-061, P2-AC-070, P2-AC-072, P2-AC-074, P2-AC-076, P2-AC-078, P2-AC-079, P2-AC-083, P2-AC-085, P2-AC-088, P2-AC-091, P2-AC-097 |
| Q12 | P2-FR-010, P2-FR-033, P2-FR-036, P2-FR-037, P2-FR-038, P2-FR-041, P2-FR-059, P2-FR-060, P2-FR-064, P2-FR-070, P2-FR-072, P2-FR-073, P2-NFR-002, P2-NFR-005, P2-NFR-007, P2-NFR-011, P2-NFR-014, P2-DEL-001, P2-DEL-007 | P2-AC-010, P2-AC-033, P2-AC-036, P2-AC-037, P2-AC-038, P2-AC-041, P2-AC-059, P2-AC-060, P2-AC-064, P2-AC-070, P2-AC-072, P2-AC-073, P2-AC-076, P2-AC-079, P2-AC-081, P2-AC-085, P2-AC-088, P2-AC-091, P2-AC-097 |
| Q13 | P2-FR-016, P2-FR-025, P2-FR-035, P2-FR-036, P2-FR-038, P2-FR-039, P2-FR-040, P2-FR-041, P2-FR-053, P2-FR-059, P2-FR-060, P2-FR-062, P2-FR-064, P2-FR-070, P2-FR-072, P2-FR-073, P2-FR-074, P2-NFR-002, P2-NFR-005, P2-NFR-010, P2-NFR-011, P2-DEL-001, P2-DEL-007 | P2-AC-016, P2-AC-025, P2-AC-035, P2-AC-036, P2-AC-038, P2-AC-039, P2-AC-040, P2-AC-041, P2-AC-053, P2-AC-059, P2-AC-060, P2-AC-062, P2-AC-064, P2-AC-070, P2-AC-072, P2-AC-073, P2-AC-074, P2-AC-076, P2-AC-079, P2-AC-084, P2-AC-085, P2-AC-091, P2-AC-097 |
| Q14 | P2-FR-010, P2-FR-015, P2-FR-016, P2-FR-017, P2-FR-022, P2-FR-023, P2-FR-041, P2-FR-042, P2-FR-051, P2-FR-055, P2-FR-061, P2-FR-062, P2-FR-063, P2-FR-064, P2-FR-065, P2-FR-066, P2-FR-067, P2-FR-070, P2-FR-072, P2-FR-073, P2-FR-074, P2-NFR-002, P2-NFR-004, P2-NFR-005, P2-NFR-006, P2-NFR-007, P2-NFR-008, P2-NFR-009, P2-NFR-011, P2-NFR-012, P2-NFR-013, P2-NFR-014, P2-NFR-015, P2-NFR-016, P2-DEL-001, P2-DEL-005, P2-DEL-007 | P2-AC-010, P2-AC-015, P2-AC-016, P2-AC-017, P2-AC-022, P2-AC-023, P2-AC-041, P2-AC-042, P2-AC-051, P2-AC-055, P2-AC-061, P2-AC-062, P2-AC-063, P2-AC-064, P2-AC-065, P2-AC-066, P2-AC-067, P2-AC-070, P2-AC-072, P2-AC-073, P2-AC-074, P2-AC-076, P2-AC-078, P2-AC-079, P2-AC-080, P2-AC-081, P2-AC-082, P2-AC-083, P2-AC-085, P2-AC-086, P2-AC-087, P2-AC-088, P2-AC-089, P2-AC-090, P2-AC-091, P2-AC-095, P2-AC-097 |
| Q15 | P2-FR-021, P2-FR-038, P2-FR-039, P2-FR-056, P2-FR-057, P2-FR-058, P2-FR-059, P2-FR-060, P2-FR-061, P2-FR-062, P2-FR-070, P2-FR-072, P2-FR-073, P2-NFR-002, P2-NFR-004, P2-NFR-005, P2-NFR-006, P2-NFR-008, P2-NFR-009, P2-NFR-011, P2-NFR-012, P2-NFR-014, P2-NFR-016, P2-DEL-001, P2-DEL-007 | P2-AC-021, P2-AC-038, P2-AC-039, P2-AC-056, P2-AC-057, P2-AC-058, P2-AC-059, P2-AC-060, P2-AC-061, P2-AC-062, P2-AC-070, P2-AC-072, P2-AC-073, P2-AC-076, P2-AC-078, P2-AC-079, P2-AC-080, P2-AC-082, P2-AC-083, P2-AC-085, P2-AC-086, P2-AC-088, P2-AC-090, P2-AC-091, P2-AC-097 |
| Q16 | P2-FR-033, P2-FR-051, P2-FR-055, P2-FR-068, P2-FR-069, P2-FR-072, P2-FR-073, P2-NFR-001, P2-NFR-002, P2-NFR-011, P2-NFR-014, P2-DEL-001, P2-DEL-007 | P2-AC-033, P2-AC-051, P2-AC-055, P2-AC-068, P2-AC-069, P2-AC-072, P2-AC-073, P2-AC-075, P2-AC-076, P2-AC-085, P2-AC-088, P2-AC-091, P2-AC-097 |
| Q17 | P2-FR-001, P2-FR-004, P2-FR-005, P2-FR-023, P2-FR-024, P2-FR-025, P2-FR-029, P2-FR-031, P2-FR-042, P2-FR-049, P2-FR-053, P2-FR-060, P2-FR-063, P2-FR-070, P2-FR-072, P2-FR-073, P2-NFR-001, P2-NFR-002, P2-NFR-004, P2-NFR-005, P2-NFR-011, P2-NFR-015, P2-DEL-001, P2-DEL-007 | P2-AC-001, P2-AC-004, P2-AC-005, P2-AC-023, P2-AC-024, P2-AC-025, P2-AC-029, P2-AC-031, P2-AC-042, P2-AC-049, P2-AC-053, P2-AC-060, P2-AC-063, P2-AC-070, P2-AC-072, P2-AC-073, P2-AC-075, P2-AC-076, P2-AC-078, P2-AC-079, P2-AC-085, P2-AC-089, P2-AC-091, P2-AC-097 |

### Academic qualification and readiness

EXT-01/table interpretation and EXT-02/schedule remain owner-controlled academic qualifications, not technical Phase2 blockers. Do not invent a table target, delivery date, professor approval, public deployment or established v0.2.0 release. All eight delivery obligations and independent implementation/code-review/human-report/release gates still apply.

The actual installed to-spec template/process was read. Its required test-seam check is satisfied by the owner's explicit response, including real MinIO and Phase1 regressions. A callable Skill invocation tool is absent; no formal tool invocation is claimed. The local tracker/triage vocabulary is known, but the owner's explicit no-ticket instruction and later-phase tracker rules override automatic publication/ready-for-agent labeling: **no tracker record or label is created**. This specification and companion acceptance contract are the authorized outputs, pending owner review.

Specification-level independent review and document validation are recorded in the [review evidence](../verification/phase-2-specification-review.md); they are not application test evidence. Stop after this packet for owner review. Subsequent technical planning is the next eligible stage only when separately instructed; no automatic to-tickets/implementation/Git/deployment follows.


### CP2-01 v0.2 matrix reconciliation

M1-M7 and M10 live product outcomes remain unchanged. M8 authorization is checked on every new request; an already-authorized response may complete after revocation. M9 recovery requires a current privacy manifest with verified integrity, matching environment/checkpoint and current deletion/revocation information; unknown currentness keeps private access disabled. The manifest is operator-controlled, not a chained journal or automatic freshness proof. Thirty-day retention and seven-day backup expiry remain mandatory. M4/M5 live financial ordering is unchanged; controlled demo restore rolls application and ALL Mock state back together and discards synthetic activity after the matched checkpoint. No current external-provider recovery guarantee is made. MinIO remains the named academic storage requirement; SILO evaluation does not replace it.

### C07 corrections v0.2.1 (only)

M9/FR066 use the effective deletion deadline even for a NEW backup created while physical cleanup is pending; creation age alone is insufficient. M9/FR067/NFR013 cover every relevant revocation outcome, including closure, eligibility loss and supersession as well as consent withdrawal/deletion. Current actor/resource/revision denial is applied before private readiness; no fallback to a superseded snapshot. See [correction record](../verification/phase-2-cp2-01-c07-corrections.md). C01-C06, ordinary product behavior and stable IDs are unchanged.
