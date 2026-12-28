> **Historical only | Dutch OpenPSS 224x224 and OCR-text experiments.** Keep the OCR sidecar and learned classifier out of Track 3. The separate frozen image-only OpenPSS benchmark remains in results/openpss.

# Sandhi  /  सन्धि
**Track 3 · Document splitting · Real archive edition**

[Watch the original image-only walkthrough](Sandhi.mp4) · [Read the brief](Sandhi.pdf) · [Inspect every answer](reads-audit.json) · [Results](reads-scores.json)

Page 5 begins a new document in stream 43. Our model and layout checker both missed it. The walkthrough shows how to catch that failure with the published boundaries and retain both decisions in an audit. The reviewer uses the labels for demonstration. The automatic policy never sees them as inputs.

## Completed open-weight run

[Run in Colab](https://colab.research.google.com/github/Maheswar-Sah00/sandhi/blob/main/Sandhi.ipynb) · [GPU image results](gpu-scores.json) · [GPU + OCR audit](original-gpu.json)

The free T4 ran Patram 1.5 7B in NF4 on the 277 real pages. The returned JSON matched every input hash and the image-only replay matched the downloaded scores and audit. We combined those saved GPU readings with the OCR check locally. On 270 boundaries this accepted 214 (79.26% coverage), got 210 right (98.13%), sent 39 to review and abstained on 17. Three starts were missed and one false split was accepted. Patram returned no START predictions by itself. The OCR checker overrode 121 decisions and supplied all 80 correctly accepted starts. Do not attribute these scores to the open model alone. Image-only Patram plus layout checks got 67/71 correct at 26.30% coverage.

## Archive OCR edition

Run **python combined.py** after installing requirements.txt to reproduce all available comparisons without a key. The hosted + OCR result uses Patram 1.5 with the original image and first 480 characters of existing archive text. The checker uses the full OCR. This capability requires real page text. Images alone do not reproduce these scores.

| Complete files | Accepted | Correct | Accuracy | Coverage | Review | Missed / false splits | Starts found |
|---|---:|---:|---:|---:|---:|---:|---:|
| Original 7 | 218/270 | 215 | 98.62% | 80.74% | 52 | 2 / 1 | 80/113 |
| Next 3, development | 152/202 | 148 | 97.37% | 75.25% | 50 | 1 / 3 | 57/87 |
| Last 3, validation | 201/244 | 193 | 96.02% | 82.38% | 43 | 8 / 0 | 52/91 |

All three rows use the careful rule and have zero abstentions. See [all comparisons](combined.json), [original audit](original-second.json), [development audit](development-extra.json) and [validation audit](validation-validation_reads.json). The original image-only rule accepted 56/270 with 53 right. The upgraded check accepted 162 additional decisions in total with the same number of errors. On stream 43 it detects the start on page 5. Pages 4 and 7 still require confirmation. In the 17 low-contrast cases in the first seven files it correctly accepted 15 continuations and reviewed both starts.

**What the model contributes.** The main gain comes from existing OCR. We use Patram to propose a decision. A text classifier compares two neighbouring pages using mail headers, greetings, reference numbers, dates and repeated wording. It averages an Extra Trees classifier and a histogram gradient boosting classifier. With agreement we require 0.80 support. With conflict or no answer we require 0.84 and mark the decision as an OCR override. Scores are not calibrated probabilities. We report 82 overrides on the first set and 53 on the last. On validation, the text-only check accepted 204/244 at 96.08%, slightly better than the combination. Patram with OCR alone got 153/244 right. The combination does not establish that Patram outperforms text alone.

**Limits.** We chose thresholds and features on ten files. The last three came next in length order and were scored after freezing the rule in commit 0a21eaa. They share no identical scans with the first ten. They are from the same benchmark and may have similar content. All eight validation errors were missed starts, including page 33 in the first validation file. That file reached only 91.94% accepted accuracy. Always inspect high-impact decisions. No result here establishes reliability on other languages or lower-quality OCR.

### Run the enhanced workflow

1. Run python prepare.py and streamlit run app.py. Upload a complete numbered packet from records/0 through records/12. Select Saved Patram reads, Archive OCR + images and Hosted · image and OCR. For the first seven files you can also compare other readers.
2. To rebuild the text scores, run python prepare.py --train followed by python expanded.py . and python combined.py. The two LONG training shards supplied 63,646 adjacent pairs from 76 streams after excluding pairs with nonempty OCR identical to any evaluation page. The exclusions use text, never test labels. No artificial pages or perturbations. Text comes from the public archive, not from Patram. Training and test streams have distinct IDs.
3. For new scans, provide an ordered JSON list of OCR strings and install the training files first. Live mode reads only the images with Patram and uses the supplied text locally in the checker. The hosted second pass is a separate benchmark script. Saved mode uses hashes of the input pixels to recover cached readings. It never infers new documents from the filenames.
4. To refresh the hosted text-assisted calls, back up second.json, extra.json and validation_reads.json elsewhere before running python second.py long.parquet then python second.py long.parquet fresh and python second.py long.parquet final. This sends images and OCR excerpts to BharatGen. Use only approved documents. The second passes reuse five repeated images with identical prompts. Run python combined.py afterwards.

### Reading the output

The column reader distinguishes reads (hosted image), gpu (Colab image), second / extra / validation_reads (hosted image plus OCR), and text (OCR-only control). The reader policy accepts all usable model readings. Agreement needs matching evidence at 0.65. Gated uses 0.65 / 0.85. Careful uses 0.80 / 0.84. The final validation was for careful only. Accepted accuracy divides correct accepts by accepts. Coverage divides accepts by all boundaries. Abstentions count against coverage. The app keeps both original and manual decisions.

## Reproduce the original image walkthrough

Use Python 3.12 from this folder.

    python -m pip install -r requirements.txt
    python evaluate.py

The script retrains the layout checker using saved features and scores the recorded hosted reads. It writes the scores and per-boundary decisions. Use the following to download the public source and launch the review interface.

    python prepare.py
    python -m streamlit run app.py

Select Saved Patram reads and upload all seven numbered PNGs in records/0. The app matches their pixels against the recorded reads, computes the layout scores again and opens a review queue. In this example select new document at pages 2 and 5 and continue at pages 3 and 6. Page 5 overrides an accepted error. Export contains pages 1, 2–4 and 5–7 plus audit.json. Review accepted decisions before release. The checking interface and download are live in the film. Model calls are cached.

## Earlier image-only results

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

Move gpu.json to a backup before fresh inference to avoid cached predictions. The Colab notebook does this automatically. For a GPU with a Hugging Face account authorized for [Patram](https://huggingface.co/bharatgenai/Patram1.5-7B), use a local Hugging Face login or HF_TOKEN. Review pinned remote model code before loading.

    python prepare.py --train
    python features.py long.parquet longtrain.parquet
    python -m pip install -r gpu.txt
    python read.py long.parquet --gpu
    python evaluate.py gpu
    python combined.py

For a new hosted run, move reads.json to a backup first and run python read.py long.parquet. The API script prompts privately for credentials. Hosted calls consume credits. Use only authorized public inputs. Next experiments should test full-resolution original scans and separate first-page evidence on unseen files.
