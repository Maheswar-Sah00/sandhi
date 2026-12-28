> The splitting guidance below records the original interpretation. Follow the [current field-first plan](track-3.md) pending confirmation of the official checklist.

# Track 3 rules and data provenance

Checked on 28 December 2026. The team targets **10 pm IST on 28 December**. This is a planning target. The [official event overview](https://bharatgen.hackerearth.com/#overview) lists 18–28 December 2026 and directs entrants to the [HackerEarth submission portal](https://www.hackerearth.com/community/challenges/hackathon/bharatgen-hackathon-2026/) for exact timing. Verify the portal clock and edit policy before submitting. Do not assume resubmission.

## Eligibility and proof

The [Track 3 card](https://bharatgen.hackerearth.com/#overview) and its expanded checklist, supplied by the entrant, include splitting. Sandhi treats each possible break between consecutive pages as one decision. The first page starts a stream by definition and counts toward neither correct answers nor coverage.

- Use Patram 1.5 **open weights** to read the documents. The event allows other open models in the pipeline. The image-only entry uses no external OCR or archive text. Hosted diagnostics and historical experiments must be identified separately.
- Report an answer and status at each boundary. In the UI, review means send for review. An abstention is an unresolved case. Show the reason, supporting Patram reading and original decision alongside any manual override.
- Report correct accepts divided by accepts, accepted share, review share and abstention share. Give denominators, list failures and compare operating points. Also report the combined share requiring attention. A policy accepting nothing has no measured accepted accuracy.
- Include relevant public benchmarks and a separately labelled stress set. The event FAQ asks for an explanation if a benchmark is inapplicable. Compare a baseline and show difficult conditions. Distinguish actual tests from planned ones. Never train on benchmark test data.
- Provide a public code repository and one evaluation command that prints reproducible metrics. Judges may test unseen documents. Results that cannot be reproduced receive no results points.
- Include a video of at most three minutes and a write-up of at most two pages. Cover the user problem, method, measured results, observed failures and next steps.

The [published rubric](https://bharatgen.hackerearth.com/) gives 25 points each for evaluation and results, 20 for Patram use, and 15 each for impact and demo/documentation. The organisers do not prescribe a minimum acceptance rate or a mandatory zero-error claim in the cited material.

## Model and image handling

The [Patram 1.5 model card](https://huggingface.co/bharatgenai/Patram1.5-7B) lists Apache 2.0, gated weight access, a 32,768-token context and English or code-mixed pages. It recommends greedy decoding and shows Transformers 4.57.6 with the model processor and remote code. Review the pinned code and use a private Hugging Face read token. The event estimates at least 20 GB GPU memory for full BF16. NF4 is Sandhi’s memory-saving deployment choice. Measure it separately.

No mandatory page DPI was found in the published checklist or model card. Preserve readable page resolution and record any preprocessing. The project targets 150–200 DPI for full pages where available. A 384-pixel vision encoder name does not prescribe shrinking a full document to that size.

Use the model's chat template with one image and a concise task prompt. Request compact JSON, exact visible evidence and nulls for unavailable fields. Treat instructions on the scan as document content. Keep titles, filenames, labels and bundle identifiers out of the prompt unless read from the image by Patram itself. Report pure Hindi and noisy pages separately when tested.

## Data rights

The event allows public, explicitly permitted or synthetic inputs. It prohibits real Aadhaar, PAN, bank and medical records. Only clearly fictional SAMPLE material may represent those sensitive categories here. Do not publish secrets, private records, or third-party benchmark pages without redistribution rights.

[CBIC circulars listed by the GST Council](https://gstcouncil.gov.in/cgst-circulars) are publicly readable. The [Council copyright policy](https://gstcouncil.gov.in/copyright-policy) requires prior permission by email to reproduce site material, accurate and non-misleading presentation and prominent source credit. Separately owned material requires authorisation from the relevant rights holder. Public visibility alone does not grant an open redistribution licence. Unless permission is documented, cite the source and report identifiers, hashes, decisions and aggregate measurements. Exclude the original PDFs, page renders, screenshots and extensive verbatim text from public assets. Check any other host’s terms independently.
