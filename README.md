# Seam | Zero silent errors

[Open in Colab](https://colab.research.google.com/github/Maheswar-Sah00/seam-patram/blob/main/Seam.ipynb) · [Patram 1.5](https://huggingface.co/bharatgenai/Patram1.5-7B)

When several documents arrive as one scan, a single wrong join can put a page into the wrong record. Seam uses Patram to read each image, compares adjacent records and withholds every document whose boundaries depend on an unresolved answer. The queue ranks the next question by how many pages resolving it could free in the worse of its two outcomes.

## Run

Use Python 3.11+ with a CUDA build of PyTorch and matching torchvision. On a Colab T4 or Kaggle GPU enable internet, request model access, and supply a read-only HF_TOKEN using the notebook secret manager or a hidden prompt. Never put tokens in source files.

    python -m pip install -r gpu.txt
    python weights.py

The evaluation downloads the public benchmark and uses the pinned official model with NF4 quantization. Each image is read once and cached locally. Rerun to resume. A separate command handles unseen permitted packets in page order.

    python weights.py packet.pdf
    python weights.py page1.png page2.png
    python evaluate.py weights-run
    python -m unittest discover

To compare the hosted API separately, run python collect.py public.parquet and enter a BharatGen key at the hidden prompt. This consumes credits. Score it with python evaluate.py hosted-run. Hosted and open-weight outputs must remain separate. Never upload sensitive records. See demo.html for the offline review simulation.

## Experiment

The fixed pilot uses the first 24 lexicographically sorted streams from Nutrient our200 and eight synthetic school-delivery packets (seed 300). It is an exploratory subset. We inspected the first packet during development. Treat performance on new streams as unverified. No benchmark test data is used to train a model. Input is always the page image, never the benchmark OCR or truth. Synthetic conditions include baseline, blur, skew, thresholded photocopy, an instruction in the page, missing identifiers, repeated vendors and handwritten digit composites. These are not real handwritten forms.

Only internal page gaps count. Direct is Patram's page-start label from the same read. Seam compares references and pagination and uses ordinal rule strength, not a probability. Threshold 3 is the default. Thresholds 1–4 illustrate the risk–coverage tradeoff. The JSON files include every proposed boundary, decision, reason, evaluation label and incorrect document release. Abstentions have no proposed answer. Accuracy is correct accepted decisions divided by all accepted. Coverage, reviewer share and abstention share divide by all internal gaps. Count both review and abstention as unresolved work.

A document is released only when both endpoints and all internal joins are settled. The exhaustive test covers every assignment of six or fewer gaps. The guarantee is conditional on accepted answers being correct. It does not address interleaving, physical omissions or confident misreads. The review queue assumes the operator can resolve a gap. It does not establish measured human time saved.

## Attribution

[Nutrient Doc-Split Benchmark](https://huggingface.co/datasets/nutrientdocs/doc-split-benchmark) our200 packaging CC BY-SA 4.0. Derived annotations retain this license. [UCI optical recognition of handwritten digits](https://archive.ics.uci.edu/dataset/80/optical+recognition+of+handwritten+digits) by Alpaydin and Kaynak via scikit-learn, resized and composited, CC BY 4.0. [Patram 1.5](https://huggingface.co/bharatgenai/Patram1.5-7B) by BharatGen, Apache 2.0. No weights included.

seam.py retains the exploratory text-based forest for comparison and supplies the generator. Its text-proxy scores are excluded from the main experiment. The final boundary policy in evaluate.py is deterministic and needs no training.
