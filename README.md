# Sandhi  /  सन्धि

**Can a lender trust this field?** Sandhi gives each answer an Accept, Review or Abstain decision. See the [Track 3 plan](docs/track-3.md) for field evaluation. The published demo, report and boundary results below cover secondary bundle splitting pending checklist confirmation.

[Try the replay](https://maheswar-sah00.github.io/sandhi/?v=1) · [Watch the captioned demo](https://maheswar-sah00.github.io/sandhi/watch.html) · [Two-page report](Sandhi.pdf) · [Track 3 checklist](SUBMISSION_CHECKLIST.md)

![A scan goes through Patram, neighbour checks, and review before export](docs/flow.svg)

## Held-out page breaks

These runs used **hosted BharatGen Patram 1.5**. Its served revision is unknown. They do not verify the performance of our pinned open-weight reader. The [older Colab run](archive/README.md) used a different prompt and pipeline. We exclude it from this table.

| Test | Pages | Plain wrong / gaps | Correct / accepted | Accuracy | Coverage | Review | Abstain | Error upper bound |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| [GST circulars](results/gst/summary.json) | 107 | 10/99 | 64/64 | 100.00% | 64.65% | 35.35% | 0.00% | 4.57% |
| [Fictional SAMPLE](results/sample/summary.json) | 687 | 190/591 | 368/368 | 100.00% | 62.27% | 37.73% | 0.00% | 0.81% |
| [OpenPSS LONG](results/openpss/summary.json) | 662 | 486/660 | 158/580 | 27.24% | 87.88% | 12.12% | 0.00% | 75.79% |

The first page starts a packet by definition. Plain Patram must answer every other gap, treating a missing answer as continuation. Sandhi reports accuracy within the accepted set. Coverage divides accepted answers by all gaps. Review requests a human decision. Abstention leaves a gap unresolved. The last column is the one-sided exact 95% upper limit on accepted error under independent sampling. Pages within a packet are correlated. Each summary also reports bundle failures, ablations, field scores and per-condition results. Inspect the adjacent curve.csv and errors.jsonl.

**Unsafe on these Dutch scans.** Patram returned page one for 632 of 662 images. Sandhi accepted 422 false splits. A page number and a start prediction from one model can repeat the same error. See the [failure breakdown](results/openpss/diagnostic.json).

**Field failure.** Sandhi accepted 7 GST references and 3 were wrong. Patram confused the circular number with an office file number. Check these fields manually. The split score says nothing about a field’s correctness.

## Reproduce offline

With Python 3.11 or 3.12, from the repository root, run `python evaluate.py`. It checks the saved inputs and decisions in a temporary folder. No GPU, API key or third-party Python package is required. [Frozen policy](https://github.com/Maheswar-Sah00/sandhi/tree/frozen-v1) · [Test protocol](docs/protocol.md) · [Sources and limits](docs/sources.md).

## Try it on a scan

For the browser replay, download the sample ZIP, unzip it and select every PNG in one packet. The browser matches each file against the saved SHA-256 values. It never sends scans to a server. Try packet two. Inspect the invoice and utility bill, choose **New document**, then download the records and audit. The export preserves the model decision alongside your correction.

For new pages, install requirements.txt and reader/gpu.txt with a CUDA build of PyTorch. Run `streamlit run app/review.py`. Select Upload pages in the sidebar. Use numbered filenames in reading order. Provide matching saved readings or use an authorised GPU with HF_TOKEN. [Colab](https://colab.research.google.com/github/Maheswar-Sah00/sandhi/blob/main/reader/Colab.ipynb) · [Kaggle](reader/Kaggle.ipynb) · [Patram weights](https://huggingface.co/bharatgenai/Patram1.5-7B)

## How the decision works

Patram reads each image and sometimes a larger header crop. The engine compares printed page counts, references, holders, headings and balances. Consecutive pages with matching totals and matching identity evidence can outweigh the direct split prediction. These checks share a reader and can fail together. Detected commands trigger review. A command omitted from the reading can escape detection.

Every break inside and around a record must be settled. Missing or conflicting fields remain blank. Exporting a record does not verify its contents. There is no external OCR in this path. The [archive](archive/) preserves a separate historical experiment.

The SAMPLE forms use invented data. GST is a custom grouping of published documents. OpenPSS is a small slice of a Dutch benchmark. No real customer files or handwriting-specific evaluation were used.



## Separate open-weight check

On a separate Kaggle T4 run, we used Patram 1.5 open weights on 30 development pages. 13 of 13 accepted decisions were right. We sent 12 of 25 to review. Coverage was 52%. The table above uses hosted Patram on held-out pages. [Read the saved answers](data/gpu-dev/dev-open.jsonl) · [See the scores](data/gpu-dev/results/summary.json)
