# Independent checkpoint review

28 December 2026, 12:37 IST. Scope is the image-only rebuild on development material. No final test generation, final reads, or target files were opened for this audit. The previous Dutch archive OCR experiment does not qualify as evidence for this pipeline.

## Provisional readiness: 30/100

This is a judgement against the rubric at the implementation checkpoint, not a measured result or prediction of placement. Reassess after integration and a frozen run.

| Area | Points | Evidence and missing work |
|---|---:|---|
| Evaluation | 11/25 | The scorer has ablations, per-field reporting, matched confidence when available, error lists, bundle metrics and exact bounds. Missing a frozen replay and credible unseen layouts. |
| Results | 0/25 | No verified image-only test report available to audit. Do not convert development or hosted smoke numbers into final results. |
| Patram | 7/20 | The pinned open-weight reader and optional second crop exist. A completed validated open-weight run on the new inputs is still needed. |
| Problem | 10/15 | Applicant bundle misfiling is a credible error. Confirm which checks can block release, particularly a conflicting holder and a missing page. No operational savings measured. |
| Demo and documentation | 2/15 | Schema and module notes exist. End-to-end evidence, fresh-clone replay, concise report and narrated demo for this version remain unverified. |

## Five fixes in priority order

1. **Prove model execution.** Publish the commit, tag, prompt hashes, model revision, cached model responses, timing and rerun instructions. Run the cache check below. Hosted diagnostics and open-weight results require separate tables.
2. **Improve the layout holdout before freezing.** At this checkpoint style pairs 0/3, 1/4 and 2/5 share document geometry and much of the header structure. Change field placement, reading order and typography, vary document counts and lengths, and remove deterministic one/two/three-page rotation. If retained, describe the holdout as style variants. Randomizing a seed alone does not establish transfer. In bank statements, derive opening balance from the previous closing balance unless deliberately testing a broken ledger. Review matching account/date fields, missing headers, and whether an end marker or page count gives away too much. Hindi and phone captures were not evident in this generator.
3. **Treat release safety separately.** Reconcile actual engine releases against exact page intervals and review any blocked structural first page. Require an explicit check for holder conflicts, including before export. Report wrong accepted field counts and misfiled records separately. A correct boundary does not guarantee a correct holder or reference. Injection guard coverage depends on Patram transcribing the command.
4. **Freeze and score once.** Capture data version, model, prompts, thresholds, image rendering dependencies and final command before collecting test pages. Never overwrite a first score. Preserve all failures, count duplicate images, and report how many bundles had any silent error. The confidence baseline uses response-level token confidence, not calibrated boundary confidence. The independent-trial upper bound can be optimistic under shared templates.
5. **Run a clean-judge rehearsal.** Keep the archived OCR code isolated from all current entry points. Use a clean checkout to replay, compare hashes, record the actual app, and verify the two-page and three-minute limits. Verify public circular sources, usage rights, and type/reference labels before using them. Report separate public and fictional results.

## Checks and limitations

The audit checked the module sources and development manifests, with the reader, engine and evaluator imported from their separate worktrees. All 15 tests across redteam.test_isolation, tests.test_image_engine and eval.test_eval passed. This covers input rejection, blank and malformed reads, metadata isolation, field conflicts, injection examples, document release and interval arithmetic. Unit fixtures are not benchmark results.

The first development render contained 150 verified images, 149 unique hashes, 25 bundles and 125 internal gaps. The development public circular manifest contained 63 verified images, four bundles and 59 gaps. The checks read no ground truth and do not certify label accuracy or licensing. A generator update requires a fresh development check.

Run from the integrated root:

    python -m unittest redteam.test_isolation tests.test_image_engine eval.test_eval
    python -m redteam.check data/dev/manifest.jsonl

For image-only open-weight evidence, append --readings followed by the readings JSONL path. This recomputes the raw response parse and checks the prompt, model revision, page digest and optional second response. It cannot prove remote execution on its own. Use --allow-missing only for a replay without original images and disclose the verified image count.
