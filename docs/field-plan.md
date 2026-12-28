# Track 3 plan for lender review

Reuse the six completed work areas. Only revisit a failed test or reproduction check. No eight-worktree split or learned classifier.

| Area | Keep | Patch |
|---|---|---|
| Decisions | Existing field evidence and reasons | Lead with each value and status. Accept releases that field, Review asks a person to check it, Abstain leaves it blank. Show wrong accepts, including 3 of 7 accepted GST references. Keep multi-page splitting secondary pending checklist confirmation. |
| Data | Synthetic SAMPLE pages at 150-200 DPI | Focus on salary slips, bank statements, GST invoices and utility bills. Label any four-type subset as exploratory. Keep the small Hindi-English development slice separate. Exclude historical Dutch 224x224 OCR-text runs. |
| Reader | Patram 1.5-7B reading pixels only | Keep hosted readings distinct from pinned open weights. Retain the [live GPU script](../reader/README.md) for independent checks with fresh output paths. |
| Stress | Existing fixtures and failure logs | Focus only on same-type back-to-back documents, headerless continuation, similar names, blur/skew/fade and a planted instruction. Mark missing cases untested. Preserve the full frozen cohort. |
| Integrity | Label-leak test and frozen-v1 policy | Freeze any revised policy, cohort and scorer under a new tag before final scoring on unseen data. Never retune on published results. Generate tables only from saved readings after SHA-256 verification. Show correct/accepted, accepted/eligible, Review and Abstain shares per field beside direct Patram. Leave accuracy undefined for zero accepts. |
| Submission | GPU-free replay and [submission checklist](../SUBMISSION_CHECKLIST.md) | Align the 800-word README, two-page PDF and video of at most three minutes with verified field outcomes. Keep the existing boundary artifacts labelled until updated. |

## Verify from the repository root

Use Python 3.11 or 3.12. The freeze identifies the policy. Use the later evidence commit for replay.

    git merge-base --is-ancestor frozen-v1 HEAD
    python evaluate.py
    python -m pip install -r requirements.txt
    python -m unittest redteam.test_isolation tests.test_image_engine eval.test_eval

Replay compares SAMPLE, GST and OpenPSS separately in temporary storage. Stop on a mismatch and inspect that cohort before considering fresh inference. Never replace saved readings.
