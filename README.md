# Sandhi | सन्धि
### Which pages belong together?

BharatGen Patram Innovision · Track 3 · Document splitting

A school receiving office scans a stack of delivery notes. If a page goes into the wrong record, even a correct transcription can mislead the clerk. Sandhi asks Patram 1.5 to read each page, compare consecutive pairs twice, and send uncertain boundaries to a person. A single decision can settle multiple pages. Exported records include an audit of the original and manual decisions.

[Pair verification notebook](https://colab.research.google.com/github/Maheswar-Sah00/seam-patram/blob/main/Sandhi.ipynb) · [Single-page baseline notebook](https://colab.research.google.com/github/Maheswar-Sah00/seam-patram/blob/main/Seam.ipynb) · [Patram 1.5](https://huggingface.co/bharatgenai/Patram1.5-7B)

[Two-page report](Sandhi-Report.pdf) | [86-second demo](Sandhi-Demo.mp4) | [Original policy offline viewer](https://raw.githubusercontent.com/Maheswar-Sah00/seam-patram/main/Sandhi.html)

## V2 results and reproduction

Install requirements.txt and run `python corroborate.py` for CPU replay or `streamlit run app.py` for interactive review. [Counts and errors](reports/v2.json) accompany per-boundary audits in reports/v2-*.json. All V2 results use hosted Patram reads.

| Sample | Correct / accepted | Accepted accuracy | Coverage | Review | Missed / false splits |
|---|---:|---:|---:|---:|---:|
| Nutrient our200 | 368 / 377 | 97.61% | 54.32% | 317/694 | 0 / 9 |
| Nutrient strict | 225 / 227 | 99.12% | 32.71% | 467/694 | 0 / 2 |
| School heading mode | 34 / 34 | 100% | 89.47% | 4/38 | 0 / 0 |
| OpenPSS initial | 80 / 80 | 100% | 51.28% | 76/156 | 0 / 0 |
| OpenPSS fresh | 55 / 59 | 93.22% | 38.31% | 95/154 | 1 / 3 |

Nutrient uses five folds by sorted stream index modulo five. Each fit excludes entire streams with identical page hashes in the validation fold. Extra Trees combines Patram signals with margins, ink density and projection similarities. Strong reference checks can bypass the classifier. Otherwise at least one Patram vote must support the proposal. The score cutoffs are 0.80 and 0.925. These are exploratory results with thresholds chosen after inspection. Scores are uncalibrated.

On 224 px OpenPSS pages both Patram prompts collapsed to opposite constant answers across all 310 gaps. The old verifier trusted inferred page resets, making 22 false splits on the initial sample. V2 suppresses pagination on thumbnails and uses a separate layout classifier. **With opposite votes, the classifier alone determines acceptance.** This measures a fallback, not improved Patram comprehension. Of 112 training streams in [SHORT train shard 0](https://huggingface.co/datasets/nutrientdocs/openpss-mirror/resolve/main/SHORT/train-00000-of-00002.parquet), 25 shared a page with evaluation and were excluded. We also tried a preliminary fit on disjoint later test streams, discarded before final evaluation. The reported model fits only official training data.

The first 20 streams informed the cutoffs (0.90 for continue, 0.65 for split). We froze these for streams 21–40, using up to ten pages each. On fresh pages the original rule got 2/21 right. Always continuing gets 126/154 right at full coverage. V2 correctly auto-splits 4/28 actual splits, misses one and routes 23 to review. Strict mode (0.95 and 0.80) accepts only 27 continuations, all correct. Do not deploy on thumbnails without human review.

School mode is opt-in and uses the original checks plus a cropped Patram heading read on ambiguous boundaries. It assumes the delivery note template. Its small synthetic sample does not establish generalization.

To regenerate visual features, run `python geometry.py public.parquet open.parquet train.parquet`. To repeat additional hosted calls run `python external.py open.parquet --fresh` and `python heading.py` before V2 replay. Use the original policy instructions below for the first sample and Nutrient reads. The offline HTML and notebooks cover earlier experiments.

## Measured open-weight run

We ran Seam.ipynb on a free Colab T4 with Patram 1.5 7B in NF4. On the original 24 Nutrient packets, page checks accepted 29 of 87 boundaries and got 26 right (89.66% accepted accuracy, 33.33% coverage). On school stress cases, 33 of 38 were accepted and all 33 were correct. The sanitized observations are in weights-evidence.

Run `python hybrid.py` to combine the T4 readings with hosted pair checks on those same packets. This accepted 40 of 87 public boundaries with 36 correct (90% accuracy, 45.98% coverage). Sandhi.ipynb is an untested open-weight port of pair verification. The full 200-packet experiment used the hosted API. Files named Seam-Report and Seam-Demo cover the earlier pilot.

## Original policy evaluation

From this repository on Python 3.11+ run the following offline. The replay uses saved model decisions and redacted comparisons. It never uses gold labels to choose answers.

    python replay.py

See reports/comparison.json and reports/*-answers.json for the complete accuracy, coverage, reviewer share, abstentions, error types and packet audit. The model outputs are cached observations. Run fresh inference before making claims about a different checkpoint.

## Try a packet

    python -m pip install -r requirements.txt
    python -m streamlit run app.py --server.address localhost

Start on the synthetic instruction case, compare the two highlighted sheets, resolve the requested gap, then download only settled records. Select missing_id for an ambiguous case. Original scans for public benchmarks are not redistributed. All 46 synthetic examples are included. API mode sends the selected pages to BharatGen and consumes API credits. Local GPU mode requires the model and gpu.txt. Only use permitted public or synthetic documents.

## Expanded hosted experiment

| Data and policy | Correct / accepted | Accuracy | Coverage | Review |
|---|---:|---:|---:|---:|
| Nutrient · horizontal pair | 508 / 694 | 73.20% | 100% | 0% |
| Nutrient · broad | 487 / 624 | 78.04% | 89.91% | 10.09% |
| Nutrient · verified | 317 / 340 | 93.24% | 48.99% | 51.01% |
| Nutrient · strict | 208 / 212 | 98.11% | 30.55% | 69.45% |
| School supplies · verified | 31 / 31 | 100% | 81.58% | 18.42% |
| OpenPSS SHORT · verified | 5 / 28 | 17.86% | 17.95% | 82.05% |

The hosted API ran patram1.5-7B with greedy decoding, max 100 tokens and the prompts in sandhi.py. Nutrient our200 contains 894 pages in 200 packets, 694 internal gaps. First-page boundaries are excluded. For the broad policy, the 176 later packets had 419 correct out of 541 accepted across 607 gaps. No exact page hashes overlap the first 24 packets. The improved verified rule was selected after inspecting the public results. All our200 comparisons are exploratory, including the packet-bootstrap intervals (2,000 draws). No test examples were used to fit a model. The broad policy and evidence thresholds are distinct rule sets. The app uses verified at grade 4 and strict at 5. A grade is not a probability.

The OpenPSS transfer sample uses the first ten pages or fewer from each of the first 20 streams in file order. No exact page hashes overlap our200. The scans are small 224 x 224 thumbnails. Every horizontal view said split and every vertical view said continue, which makes either prompt unreliable in isolation. The verified rule produced 22 false splits and one missed split. At the strict level no answers remained. Do not treat abstention as success. The app warns on low resolution. Next step is a controlled retest with original-resolution scans.

## Fresh model execution

The free T4 notebooks require internet and read access to the official gated repo. Use a read-only Hugging Face token in the hidden prompt. Never add it to Git. Runtime availability and session duration vary. The NF4 path uses the model card chat template and pinned checkpoint revision. On a CUDA host with PyTorch and corresponding torchvision already installed:

    python -m pip install -r gpu.txt
    python run_gpu.py 24
    python verify.py sandhi-run/decisions.json
    python run_gpu.py packet.pdf
    python run_gpu.py examples/clean/01.png examples/clean/02.png

Use 200 instead of 24 to run the expanded pair method on all packets. Each packet is checkpointed. Reuse only for the same configuration. The separate earlier open-weight baseline, python weights.py, uses one page reading and the legacy policy in evaluate.py. The Colab archive for this variant is seam-results.zip. Export its sanitized evidence with python export.py weights-run weights-evidence. The previous hosted pilot is under evidence/. It used 24 packets and eight stress streams. Its metrics and the exploratory forest in seam.py must not be described as results of the expanded method.

To reproduce hosted calls, obtain public.parquet from the URL in weights.py, check SHA-256 against SHA there and run:

    python sandhi.py public.parquet
    python score.py public.parquet private-api sandhi-evidence.json
    python external.py open.parquet
    python replay.py
    python -m unittest discover

The hosted scripts prompt privately for the BharatGen API key. open.parquet is [OpenPSS SHORT test](https://huggingface.co/datasets/nutrientdocs/openpss-mirror/resolve/main/SHORT/test-00000-of-00001.parquet). The OpenPSS script verifies its checksum.

## What can be released?

The verifier uses horizontal and vertical Patram classifications, per-page reference comparisons, pagination and a visible aspect ratio change exceeding 5%. With the shape cue disabled, verified accuracy on our200 is 90.68% at 23.20% coverage. Shape is only supporting evidence and can be misleading when a single document changes layout.

An accepted gap is fixed, a review gap has a provisional suggestion, and abstain has no proposed answer. Both ends and all internal joins must be settled before release. This equals the intersection over all possible completions of unresolved binary gaps, checked for all 1,093 gap sequences through length six. It cannot correct an already accepted error. The next question maximizes the minimum number of pages unlocked across the two outcomes. We have not established actual reviewer time savings.

## Attribution

* [Nutrient our200](https://huggingface.co/datasets/nutrientdocs/doc-split-benchmark), CC BY-SA 4.0 packaging. Derived annotations retain this license. Signals are redacted and anonymized.
* [OpenPSS, van Heusden, Kamps and Marx, TPDL 2024](https://doi.org/10.1007/978-3-031-72437-4_24), SHORT test from the [Nutrient mirror](https://huggingface.co/datasets/nutrientdocs/openpss-mirror). Original terms apply. No page images or OCR text bundled.
* [UCI Optical Recognition of Handwritten Digits](https://archive.ics.uci.edu/dataset/80/optical+recognition+of+handwritten+digits), Alpaydin and Kaynak, CC BY 4.0 via scikit-learn. Digits resized and composited into synthetic sheets. They do not represent full handwritten pages.
* [Patram 1.5](https://huggingface.co/bharatgenai/Patram1.5-7B), BharatGen, Apache 2.0. Weights not included.
