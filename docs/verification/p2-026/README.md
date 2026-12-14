# P2-026 — exact artifact approval

On 2026-12-13 the owner explicitly approved the revised report and authorized P2-027. [Owner approval and review limits](owner-approval.json), [local exact-identity check](approved-artifact-check.json).

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| HTML | 2800670 | `b61c160b6fa815d7ea07d0f7513f2b7ed30c06e225c32687ce9a9804553179df` |
| PDF, 29 pages | 2393565 | `7510e5a457faf8a4f035f7c9adbe233e7720aaf77585a093d1530d6db41debbc` |
| Inputs JSON | 7325 | `4ec611050da2759507609336dcec45a12cf955ae97f7fcb974a556c0306423ca` |

The recorded source commit is `dd9a96cf9e1458e7e60932f5e8bc2c72f71c1c1b`. The approved report revision is an uncommitted worktree extension of that commit; the commit alone does not contain this approved pair. [Immutable approved snapshot](../../reports/archive/p2-026-owner-approved-20261213/) preserves all three files and their as-generated manifest. Neither the pair nor inputs were regenerated or edited to record approval.

The owner reports that the external reviewer inspected all 29 pages, screenshot/font identities, all 98 acceptance IDs, offline desktop/mobile rendering and presentation corrections. The reviewer did **not** independently re-execute application tests or fully verify the physical schema source, four report scripts or 42 inputs. Those limits are preserved; owner artifact approval is not professor acceptance or a comprehensive independent application audit.

P2-026 and P2-AC-096 are complete. The report's embedded 95/3 pending narrative and its as-generated manifest remain the approved historical snapshot. Current acceptance is supplied by the later [P2-027 supplement](../p2-027/acceptance-reconciliation.md); changing the frozen report merely to update status would create a different approval identity. The earlier [withheld-review record](../../reports/archive/p2-026-reviewed-20261204/review-history.json) and [correction evidence](../../reports/p2-026-revision/revision-review.json) remain intact.

The owner authorizes reconciliation through P2-027 only. P2-028 remains a separate release authorization gate. No commit, tag, merge, push, deployment or professor approval follows from this record.
