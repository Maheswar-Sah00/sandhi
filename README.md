# Sandhi  /  सन्धि
**Track 3 · Document splitting · Real archive edition**

[Watch the two-minute walkthrough](Sandhi.mp4) · [Read the brief](Sandhi.pdf) · [Inspect every answer](reads-audit.json) · [Results](reads-scores.json)

Page 5 begins a new document in stream 43. Our model and layout checker both missed it. The walkthrough shows how to catch that failure with the published boundaries and retain both decisions in an audit. The reviewer uses the labels for demonstration. The automatic policy never sees them as inputs.

## Reproduce without credentials

Use Python 3.12 from this folder.

    python -m pip install -r requirements.txt
    python evaluate.py

The script retrains the layout checker using saved features and scores the recorded hosted reads. It writes the scores and per-boundary decisions. Use the following to download the public source and launch the review interface.

    python prepare.py
    python -m streamlit run app.py

Select Saved Patram reads and upload all seven numbered PNGs in records/0. The app matches their pixels against the recorded reads, computes the layout scores again and opens a review queue. In this example select new document at pages 2 and 5 and continue at pages 3 and 6. Page 5 overrides an accepted error. Export contains pages 1, 2–4 and 5–7 plus audit.json. Review accepted decisions before release. The checking interface and download are live in the film. Model calls are cached.

## Results

| Rule | Right / accepted | Accepted accuracy | Coverage | Review | Abstain |
|---|---:|---:|---:|---:|---:|
| Usable Patram answers | 79/160 | 49.38% | 59.26% | 0 | 110 |
| Agreement at 0.65 | 68/84 | 80.95% | 31.11% | 76 | 110 |
| Agreement at 0.80 | 53/56 | 94.64% | 20.74% | 104 | 110 |
| Agreement at 0.90 | 26/27 | 96.30% | 10.00% | 133 | 110 |

At 0.80 we caught 1 of 113 true splits, silently merged 3 and left 109 unresolved. All 52 other correct accepts were continuations. Counting abstentions, 214/270 decisions still need human attention. Always continuing would get 157/270 right at full coverage. These exploratory results do not establish deployment safety.

Patram 1.5 reads each image and proposes START, CONTINUE or UNKNOWN. Invalid outputs are also mapped to UNKNOWN. Missing answers abstain. A separate Extra Trees model scores adjacent pages using ink projections, margins and intensity statistics. A proposal is accepted only if the score for the proposed class reaches the threshold. Otherwise it goes to review. Scores are not calibrated probabilities. Questions are prioritized by the minimum number of pages either answer settles.

## Data and limitations

[OpenPSS LONG](https://irlab.science.uva.nl/wp-content/papercite-data/pdf/heus_open24.pdf) by van Heusden, Kamps and Marx, via the [Nutrient mirror](https://huggingface.co/datasets/nutrientdocs/openpss-mirror). Original terms apply. We selected the seven shortest complete streams by page count then ID. They contain 277 existing scans at 224 by 224 pixels. This is a small Dutch archive sample, not representative of Indian paperwork. The layout checker uses up to position 150 per stream from LONG train shard 0 and excludes training pairs sharing any test image hash. No generated pages, artificial noise or reconstructed streams.

Our natural stress slice selects boundaries with next-page grayscale standard deviation below 0.06 after background normalization and resizing to 128 pixels for feature extraction. All 17 abstained. The slice overlaps the benchmark. It is not an independent stress dataset. No broad claims about handwriting or prompt injection are supported.

## Fresh inference

Hosted results in this release are separate from open-weight inference, which has not been measured on this edition. For a GPU with a Hugging Face account authorized for [Patram](https://huggingface.co/bharatgenai/Patram1.5-7B), use a local Hugging Face login or HF_TOKEN. Review pinned remote model code before loading.

    python prepare.py --train
    python features.py long.parquet longtrain.parquet
    python -m pip install -r gpu.txt
    python read.py long.parquet --gpu
    python evaluate.py gpu

For a new hosted run, move reads.json to a backup first and run python read.py long.parquet. The API script prompts privately for credentials. Hosted calls consume credits. Use only authorized public inputs. Next experiments should test full-resolution original scans and separate first-page evidence on unseen files.
