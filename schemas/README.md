# Sandhi image-only interface

All files are UTF-8 JSONL, one object per line, indexed by opaque page_id. The manifest uses bundle order. Only runtime grouping uses bundle_id. No filenames or IDs in prompts. Blank values are JSON null. The physical page SHA-256 covers the exact encoded image file. The separate labels file is opened only by the scorer. Do not expose the label or manifest to rules.

- manifest.jsonl: page_id, bundle_id, position (1-based), image (relative to manifest), sha256.
- labels.jsonl: page_id, start (boolean), condition (string), fields (object of available verified targets, omit unscored fields).
- readings.jsonl: page_id, sha256, model, revision, prompt_hash, seconds, confidence (number or null), text (Patram transcription or visible evidence), fields (see below), second (fields or null). Extra provenance and timing fields allowed.
- decisions.jsonl: page_id, boundary (answer object), fields (mapping to answer objects). First page of each bundle is structural and excluded from all boundary metrics.
- Field keys: type, title, holder, ref, date, page, total. Values string or null except page and total positive integers or null.
- Answer object: status (accept, review or abstain), value (boolean for boundary, otherwise scalar or null), reason (string), evidence (string), strength (number, larger is stronger).
- engine.decide(readings) accepts only an ordered list of reading dicts for ONE bundle and returns a list of decision dicts. Call engine.decide(readings,variant='plain'|'unknown'|'rules'|'full') for ablations. No use of identifiers except to echo the page_id. Only full controls release. No dataset text, filename evidence or external OCR.
