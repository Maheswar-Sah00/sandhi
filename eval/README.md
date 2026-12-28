# Sandhi evaluation

Run from the repository root with Python 3.10 or later.

    python -m eval --manifest data/dev/manifest.jsonl --readings data/dev/readings.jsonl --labels data/dev/labels.jsonl --out results/dev

Use --require-images to reject missing page files. A normal replay checks every available image and requires the stored digest in every reading to match its manifest. Provenance reports how many images were verified locally and gives SHA-256 digests of the inputs and decisions. A matching digest alone does not establish the origin of a prediction. Use --once on an empty output directory to refuse overwriting any prior final run. Freeze your revision before collecting the final set.

Only the scorer opens labels. All decisions, including the matched confidence cut, are fixed before that read. The engine receives ordered Patram fields and text with temporary page IDs. No image names, paths, conditions, manifest metadata or ground truth are passed to it.

## Outputs

* summary.json prints on stdout. Boundary and field answers use separate denominators. direct_fields compares raw Patram values to available targets and counts missing values against correct_over_all_pct. Only explicitly annotated fields are evaluated. Comparisons use Unicode NFKC, case folding and whitespace normalization. Condition is that of the following page.
* decisions.jsonl has the uncorrected full-policy output. The first page of each bundle is structural and excluded from boundary metrics.
* errors.jsonl records every wrong accepted boundary and field, including its label and evidence. bundles.jsonl reports errors and complete releases by bundle. A complete release requires both outer edges and all internal edges to be resolved. Exact release means the page interval matches a true document.
* curve.csv retains full-policy accepts with strength at least the specified cut. Removed answers count as review. A run with no accepts has an empty curve. No test labels select a cut.

## Comparisons and uncertainty

Always-continue, plain Patram (missing start forced to continuation), Patram preserving unknown, rules, full without guard, full without second read and full are compared. A matched baseline accepts only the highest confidence plain predictions at the full policy's accepted count, with manifest order breaking ties. It is omitted when any boundary confidence is missing. Generation confidence measures the response and may not be calibrated to splitting.

All rates are percentages. Null means undefined. Review and abstain are reported separately and both count against coverage. upper_error_95 is the one-sided 95% exact binomial upper confidence limit for the error rate among accepts, rounded upwards. This assumes independent trials. Boundaries can cluster within documents, so also inspect bundles.any_silent_error and the separate upper limit for the fraction of bundles with at least one wrong accepted boundary. Small or related bundles limit generalization.

    python -m unittest eval.test_eval
