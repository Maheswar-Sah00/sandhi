<p align="center"><img src="assets/banner.png" alt="Sandhi compares pages one and two of a rent agreement. Both carry reference EX378913." width="100%"></p>

<h1 align="center">Sandhi · सन्धि</h1>
<p align="center"><strong>Document splitting with BharatGen Patram 1.5</strong><br>Patram Innovision Hackathon · Track 3 · Zero silent errors</p>

<p align="center">
<a href="https://maheswar-sah00.github.io/sandhi/"><img alt="Try the demo" src="https://img.shields.io/badge/Try_the_demo-393EE1?style=for-the-badge"></a>
<a href="https://maheswar-sah00.github.io/sandhi/watch.html?v=narrated"><img alt="Watch the narrated demo" src="https://img.shields.io/badge/Watch_2m_42s-14163D?style=for-the-badge"></a>
<a href="submission/Sandhi.pdf"><img alt="Read the report" src="https://img.shields.io/badge/Two_page_report-B84812?style=for-the-badge"></a>
</p>

## 🎯 The page that nearly became a second file

A lender receives one scan with a salary slip, a bank statement and a rent agreement. On page five of [our example](submission/screenshots/1-accepted.png), the heading **Rent agreement** appears again. Patram calls it a new document.

Look one page back. Both pages carry the same reference, and the page counter moves from **1 of 3** to **2 of 3**. Splitting here would separate the terms from the rest of the agreement.

Sandhi records the evidence for each break and keeps the original decision alongside any correction.

## 🔄 Try one decision

<img src="assets/workflow.png" width="100%" alt="Read the scan, compare adjacent pages, review conflicts and export only settled records.">

1. [Open the review desk](https://maheswar-sah00.github.io/sandhi/) and select **Packet 2**. It replays fictional forms.
2. Compare the invoice and utility bill. The page counts disagree, so Sandhi asks for help.
3. Choose **New document**, then **Download records + audit**. Open the ZIP. The bill stays with its second page, its uncertain reference stays blank, and the audit keeps both decisions.

| A break needs review | The clerk can inspect each field |
|---|---|
| ![Invoice and utility bill](submission/screenshots/2-review.png) | ![Field evidence and exported records](submission/screenshots/3-fields.png) |

## 🏗️ How it works

<img src="assets/architecture.png" width="100%" alt="The reader and rules produce decisions before the offline evaluator opens the labels.">

| Problem | What Sandhi checks |
|---|---|
| A repeated heading looks like a new file | Consecutive printed pages, matching totals and a shared reference or matching holder, date and document type can outweigh the initial split prediction. |
| A scan is unclear | [Patram](reader/) can reread an enlarged header. [The rules](engine/) send weak or conflicting evidence for review and abstain when evidence is absent. |
| A page contains a command | The [review desk](submission/screenshots/4-attack.png) flags instruction-like text that Patram transcribes. A command it misses can slip through. |
| One unresolved page affects a whole record | The [exporter](site/template.html) holds the record until every boundary inside and around it is settled. |

## 📊 What the tests showed

We [froze the rules](https://github.com/Maheswar-Sah00/sandhi/tree/frozen-v1) before generating the held-out sets. **Hosted Patram 1.5** read these images. Its served revision is unknown. Each gap between pages counts once. Plain Patram must decide every gap, treating an unknown as continuation.

| Test | Plain errors / gaps | Correct / accepted | Accuracy | Coverage | Review | 95% error limit |
|---|---:|---:|---:|---:|---:|---:|
| [Real GST circulars](results/gst/summary.json) | 10/99 | 64/64 | 100% | 64.65% | 35.35% | 4.57% |
| [Fictional SAMPLE forms](results/sample/summary.json) | 190/591 | 368/368 | 100% | 62.27% | 37.73% | 0.81% |
| [OpenPSS LONG](results/openpss/summary.json) | 486/660 | 158/580 | 27.24% | 87.88% | 12.12% | 75.79% |

Accuracy counts accepted decisions only. Coverage tells you how many gaps the clerk could skip. All remaining gaps went to review. The one-sided bound assumes independent decisions. Pages can fail together, so we also counted packets with an accepted boundary error. GST had 0/8, SAMPLE 0/96 and OpenPSS 2/2.

**Open weights on Kaggle.** [Patram 1.5 7B in NF4 on a T4](data/gpu-dev/results/summary.json) read 30 development pages. Sandhi accepted 13 of 25 gaps, got all 13 right and referred 12. At 52% coverage, the upper error limit was still 20.58%. This small check cannot establish performance on the held-out sets.

## 🔎 After the first failure

**Post-deadline Kaggle replication.** [Patram 1.5 open weights](results/gpu/openpss.json) read all 662 OpenPSS pages and their header crops. The model reported page one 610 times. The original rules accepted 491 of 660 gaps (74.39% coverage), with just 134 right (27.29% accuracy). Every error was a false split. The revised check sent all 660 gaps to review. Run `python -S -m transfer.ledger` to verify both results from [page decisions](results/gpu/openpss.jsonl) and public labels. The ledger omits transcripts.

### Can Patram spot a break without reading the page number?

We trained a classifier on Patram’s internal page features, then compared it with a second approach that also looks at layout across the packet. Training used separate scans. These are **offline experiments on known datasets**. They do not control document release.

| Dataset | Method | Right / accepted | Accuracy | Coverage | Review |
|---|---|---:|---:|---:|---:|
| GST | Page features | 99 / 99 | 100% | 100% | 0 |
| Fictional SAMPLE | Page features | 473 / 473 | 100% | 80.03% | 118 |
| OpenPSS | Features + layout | 351 / 462 | 75.97% | 70% | 198 |
| Two additional streams | Features + layout | 490 / 564 | 86.88% | 70.06% | 241 |

The rows use different quotas. On GST, the 70% quota picked only 1 of 16 true starts. At full coverage it found all of them. A simple header matcher also solved GST. The consistent layout makes this a poor test of unfamiliar documents. On SAMPLE, accepting everything made 50 mistakes.

[All page-feature curves](results/vectors/scores.json) · [Combined model and baselines](results/transfer/fusion.json) · Verify the page scores with `python -S -m transfer.vector_audit`.

### What changed in the app?

The [replay](results/transfer/validation.json) uses scans we had already seen. The film and browser demo show the original decisions. New uploads in the Python app use the revised checks.

| Revised checks | Correct / accepted | Sent to review | Coverage |
|---|---:|---:|---:|
| SAMPLE (fictional) | 447 / 447 | 144 / 591 | 75.63% |
| GST circulars | 64 / 64 | 35 / 99 | 64.65% |
| OpenPSS LONG | No decisions accepted | 660 / 660 | 0% |

Only the fictional set cleared 70%. On the Dutch scans, every decision still needs a person. With no accepted decisions, accuracy is undefined.

- **Repeated headings.** Reading the printed counter when structured totals disagreed raised SAMPLE coverage to 75.63% (447/447 right). GST stayed at 64.65%.
- **Wrong identifier.** [GST references](results/transfer/references.json) originally had 3 errors in 7 accepted. Checking the label in both views left 4/4 correct and 20 for review.
- **Unfamiliar scans.** Patram reported page one on 632 of 662 scans. The guard sends every gap in these two streams to review.

**What would it cost to insist on 70%?** We tested a [separate layout classifier](results/transfer/paired_control.json) that compares neighbouring pages and repeated headings. It used no Patram answers. On OpenPSS it got 341/462 right, creating 90 false breaks and missing 31 real breaks. On two more streams it got 443/564 right at 70.06% coverage. That improved on the [first control](results/transfer/comparison.json) by just three correct decisions on each set. We kept it out of the app.

## 🧪 Reproduce the results

From the repository root with Python 3.11 or newer, run

```bash
python evaluate.py
```

The [scorer](eval/) checks saved decisions and hashes without a GPU or key. For new scans, see the [reader setup](reader/README.md) and [upload app](app/review.py).

[Submission files](submission/) · [Sources and limits](docs/sources.md) · [Hindi-English development check](results/bilingual-dev/summary.json) · [Editable diagrams](assets/src/) · [Earlier experiment](archive/)
