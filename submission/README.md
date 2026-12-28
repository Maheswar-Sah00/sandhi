# Sandhi · Track 3 submission

[Try the review desk](https://maheswar-sah00.github.io/sandhi/) · [Watch the narrated film](https://maheswar-sah00.github.io/sandhi/watch.html?v=narrated) · [Read the report](Sandhi.pdf)

| HackerEarth field | File or link |
|---|---|
| Title, description and run instructions | [Copy-ready text](HackerEarth.txt) |
| Screenshots | [Continue](screenshots/1-accepted.png) · [Review](screenshots/2-review.png) · [Fields](screenshots/3-fields.png) · [Printed command](screenshots/4-attack.png) |
| Video | [Narrated MP4](Sandhi.mp4) · [On-screen script](Captions.txt) |
| Presentation | [Two-page PDF](Sandhi.pdf) |
| Repository | [Main branch](https://github.com/Maheswar-Sah00/sandhi) |
| Source upload | [Compact source ZIP](Source.zip) |
| Additional evidence | [Kaggle T4 development run](GPU-evidence.zip) |

## How to check the entry

- **Document splitting.** Inspect the [page decisions](../results/sample/decisions.jsonl). Each gap has a status, reason and supporting evidence. Review means send to a person. Abstain means there is no usable answer.
- **Patram.** The [open-weight reader](../reader/model.py) uses a pinned revision. The [Kaggle outputs](../data/gpu-dev/) cover development pages only. The larger comparisons use [hosted readings](../reader/batch.py).
- **Accuracy and workload.** Run python evaluate.py from the repository root. Compare [GST](../results/gst/), [OpenPSS](../results/openpss/) and [SAMPLE](../results/sample/). Each directory includes the curve, decisions, errors and document counts.
- **Stress cases.** The [generator](../data/build.py) covers blur, skew, photocopy effects, stamps, missing pages, repeated pages and planted commands. There is no verified handwriting or phone-photo subset.
- **Limits.** Dutch scans produced false splits. GST references sometimes contained the wrong identifier. See the [report](Sandhi.pdf) before relying on the split or field results.

The compact source package omits the historic archive and the full SAMPLE image collection to fit the upload limit. Clone the repository to check every included scan against its digest.
The video and saved demo show the original decisions. New uploads in the Python app use the [follow-up policy](../transfer/README.md). Run python -m transfer.replay to verify the updated numbers separately.
