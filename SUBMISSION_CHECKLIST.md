# Track 3 submission checklist

**Primary task** · Assess each extracted field for lender review. Bundle splitting is secondary pending official confirmation. The evidence below records the existing run. See the [plan](docs/track-3.md) before submission.

- [ ] Verify event, portal, deadline, splitting eligibility and required benchmarks against the current official checklist.
- [ ] Confirm whether hosted readings qualify or matched open-weight evidence is mandatory.
- [ ] Confirm language requirements, narration and submission limits. Align the 800-word README, two-page PDF and video of at most three minutes with verified field results.
- [ ] Check field tables against replay, disclose errors and verify public links before manual submission.

| Requirement | Evidence | Status |
|---|---|---|
| Public code | [Sandhi](https://github.com/Maheswar-Sah00/sandhi) at [freeze](https://github.com/Maheswar-Sah00/sandhi/tree/frozen-v1) | Public |
| Patram reads images | [Reader](reader/__main__.py), [pinned model](reader/model.py), [hosted adapter](reader/batch.py), [prompts](reader/prompts.py) | Hosted for the main benchmark. The earlier [T4 image audit](results/earlier-colab.json) uses a different pipeline. |
| Open weights | [Colab](reader/Colab.ipynb), [Kaggle](reader/Kaggle.ipynb) | The frozen held-out table has no matched open-weight replication. This is a compliance risk. |
| Accept, send for review, abstain | [Engine](engine/__init__.py), [decision log](results/sample/decisions.jsonl) | Internal review means send for review. No answer is inferred from missing evidence. |
| Public benchmark and independent stress set | [OpenPSS](results/openpss), [GST](results/gst), [SAMPLE](results/sample), [sources](docs/sources.md) | Separate sets. Do not average them. |
| Degradation and instruction cases | [Builder](data/build.py), [condition results](results/sample/summary.json) | Blur, skew, photocopy effects, commands, stamps, missing headers, faint print, mixed holders, duplicates, missing and shuffled pages. No verified handwriting subset. |
| Trade-off and baselines | [Scorer](eval/__init__.py), [curve](results/sample/curve.csv), [bundle results](results/gst/bundles.jsonl) | Plain, unknown, always continue, rules, no guard, no second pass and full. Hosted responses omit log probabilities, so no matched confidence baseline there. |
| Failures | [False splits](results/openpss/diagnostic.json), [wrong fields](results/gst/errors.jsonl), [SAMPLE errors](results/sample/errors.jsonl) | Dutch archive scans fail severely. Fields need a separate review. |
| Reproduce offline | Run python evaluate.py with Python 3.11 or newer. Run python verify_archive.py for the prior audit. | Saved outputs and SHA-256 hashes, no inference needed. |
| Integrity | [Label isolation](redteam/test_isolation.py), [engine tests](tests/test_image_engine.py), [scoring tests](eval/test_eval.py) | Predictions precede loading scoring labels. Freeze precedes holdout generation. |
| Working demo | [Browser replay](https://maheswar-sah00.github.io/sandhi/?v=1), [upload app](app/review.py) | Browser uses saved SAMPLE readings. Python supports fresh scans with an authorised GPU. |
| Video and report | [Muted, captioned film](Sandhi.mp4), [script](docs/Voiceover.txt), [two-page PDF](Sandhi.pdf) | Read the on-screen captions. The final film is intentionally silent and captioned. |

Tests run with python -m unittest redteam.test_isolation tests.test_image_engine eval.test_eval after installing requirements.txt. The clean replay needs only Python. This is a research prototype. A person should check fields, records with multiple holders, and unsupported layouts before filing.
See the [supplementary Hindi-English development check](results/bilingual-dev/summary.json) for the bilingual examples. It was run after the holdouts and is separate from the frozen table.



## Separate open-weight check

On a separate Kaggle T4 run, we used Patram 1.5 open weights on 30 development pages. 13 of 13 accepted decisions were right. We sent 12 of 25 to review. Coverage was 52%. The table above uses hosted Patram on held-out pages. [Read the saved answers](data/gpu-dev/dev-open.jsonl) · [See the scores](data/gpu-dev/results/summary.json)
