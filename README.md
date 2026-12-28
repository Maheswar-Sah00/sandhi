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

## 🔎 What I’d change

- **Check whether the evidence is independent.** Patram reported page one on [632 of 662 Dutch scans](results/openpss/diagnostic.json). Sandhi trusted two signals from the same reader and accepted 422 false splits. I would keep this layout under manual review.
- **Read the label with the number.** On GST circulars, [3 of 7 accepted references](results/gst/errors.jsonl) were wrong. A file number passed as a circular number. Correct page breaks did not guarantee correct fields.
- **Measure the cost of rereading.** Without the second pass, [412 SAMPLE gaps](results/sample/summary.json) passed with no observed errors. With it, 368 did. Neither GST nor SAMPLE reached the 70% coverage goal with the full policy.

## 🧪 Reproduce the results

From the repository root with Python 3.11 or newer, run

```bash
python evaluate.py
```

The [scorer](eval/) checks saved decisions and hashes without a GPU or key. For new scans, see the [reader setup](reader/README.md) and [upload app](app/review.py).

[Submission files](submission/) · [Sources and limits](docs/sources.md) · [Hindi-English development check](results/bilingual-dev/summary.json) · [Editable diagrams](assets/src/) · [Earlier experiment](archive/)
