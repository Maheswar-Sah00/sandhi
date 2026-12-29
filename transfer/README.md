# Follow-up protocol

The original policy, metrics and film remain the comparison point. This is a post-hoc experiment after seeing the original failures. The additional streams were collected before this follow-up commit and are exploratory. No claim of a blind replication.

1. Assess a packet safeguard on saved readings. When four fifths of a packet of at least five pages claim page one, withhold automatic decisions across the packet. Legitimate single-page collections can trigger it.
2. Train a separate image-layout control on the 22 smallest complete streams of OpenPSS LONG train shard 2 (zero-based file index 1). Four folds group by whole stream. Apply once to the original two test streams and then size ranks 19 and 20. Reject byte-identical training/test images. Rank gaps by distance from a 0.5 split probability and keep the top 70% rounded up. This is a fixed workload comparison using no scoring labels for selection. Layout alone is not Patram and does not qualify as the submission.
3. Obtain open-weight Patram readings on Kaggle. The original-prompt jobs use the pinned checkpoint, conditional crops and cached image hashes. A separate transfer experiment uses Patram activations and forced A/B logits. Use only training streams and development forms for fitting. Do not mix these with the hosted scores.

Reproduce from the repository root with Python 3.12, NumPy and scikit-learn 1.7.2 using python -m transfer.audit. The saved layout arrays contain geometry only. Regenerate them with transfer/layout.py from the matching image directories. The key for each row is the manifest sequence with first pages excluded.

Run python -m transfer.replay to check the follow-up boundary and reference decisions against the saved results without GPU inference. When a transcription has a unique valid page counter, the new policy can use it to resolve a conflicting total or a header-only start guess without pagination. It requires a second structural cue, keeps the original uncertainty on fields and does not unblock injection warnings. The threshold and tie rules were committed at b07730d before scoring the follow-up. Development used separate packets but the original errors were already known. The original results remain at results/{sample,gst,openpss}. No new score here is a blind test.

The app now uses this safeguard. Reference values on a circular require a unique label-linked match even when only the cropped view recognises a circular. Repeated first-page claims trigger a manual hold. All 660 OpenPSS gaps are therefore unresolved. Zero accepted gaps means accuracy is undefined.

## Post-deadline GPU replication protocol

Use the same manifest order whether Kaggle expands the dataset or leaves pages.zip intact. From the repository root, run these commands on the downloaded exports.

    python -m transfer.gpu_score original-archive
    python -m transfer.gpu_score original-forms
    python -m transfer.gpu_score transfer-run

The first two compare the original and revised rules on the same open-weight readings. The third trains a separate logistic classifier on adjacent Patram page vectors from fit, dev and official-dev. It rejects exact train/test image overlap. We rank predictions by distance from 0.5 at 50%, 70%, 80% and full coverage. The separate 0.99 score cutoff is exploratory. It offers no guarantee of 99% accuracy. Fixed quotas measure the cost of accepting more decisions and are never used to release documents in the app.

A SHA-256 comparison found no identical training images in any of the five evaluation sets. Related templates may still occur. OpenPSS and the extra streams already informed earlier analysis, so this is a replication on known data.

For the packet layout experiment, install NumPy, SciPy, scikit-learn and CatBoost. Run `python -m transfer.paired_control` to select a classifier on 19 grouped source families, then `python -m transfer.paired_control --score` to evaluate the locked code. These commands regenerate results/transfer/paired_control.json. The experiment uses complete packets and no Patram readings. Its errors rule it out for automatic filing.

## Recheck the open-weight experiments

Run `python -S -m transfer.ledger` for the original prompt run and `python -S -m transfer.vector_audit` for the linear classifier. These checks use the published per-page decisions, scores, manifests and labels. They verify the reported counts without rerunning inference. To reproduce the header baseline, run `python -m transfer.header_baseline PATH_TO_SCAN_FOLDERS` with the official-dev and gst scans.

The classifier reads two internal Patram layers on the same page and compares them with the previous page. Its inputs exclude filenames, labels and page numbers supplied by the dataset. Use the private feature export with `python -m transfer.fusion PATH_TO_TRANSFER_RUN` and repeat with `--score` for the combined classifier. The first pass chooses weights on grouped folds and locks source hashes. The second scores the known archive streams. Private vectors and raw transcripts are excluded from this repository.

For the next evaluation, the 16 shortest streams in the LONG test shard are reserved. No scan hash appears in earlier runs. Three streams have a source family in common with training. The primary generalisation check excludes those families. The all-stream result will include them. The linear model is frozen by hash in transfer/holdout.py before the new scans are scored.
