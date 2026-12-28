# Follow-up protocol

The original policy, metrics and film remain the comparison point. This is a post-hoc experiment after seeing the original failures. The additional streams were collected before this follow-up commit and are exploratory. No claim of a blind replication.

1. Assess a packet safeguard on saved readings. When four fifths of a packet of at least five pages claim page one, withhold automatic decisions across the packet. Legitimate single-page collections can trigger it.
2. Train a separate image-layout control on the 22 smallest complete streams of OpenPSS LONG train shard 2 (zero-based file index 1). Four folds group by whole stream. Apply once to the original two test streams and then size ranks 19 and 20. Reject byte-identical training/test images. Rank gaps by distance from a 0.5 split probability and keep the top 70% rounded up. This is a fixed workload comparison using no scoring labels for selection. Layout alone is not Patram and does not qualify as the submission.
3. Obtain open-weight Patram readings on Kaggle. The original-prompt jobs use the pinned checkpoint, conditional crops and cached image hashes. A separate transfer experiment uses Patram activations and forced A/B logits. Use only training streams and development forms for fitting. Do not mix these with the hosted scores.

Reproduce from the repository root with Python 3.12, NumPy and scikit-learn 1.7.2 using python -m transfer.audit. The saved layout arrays contain geometry only. Regenerate them with transfer/layout.py from the matching image directories. The key for each row is the manifest sequence with first pages excluded.
