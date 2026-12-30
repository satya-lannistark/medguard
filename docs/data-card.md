# Data card: administrative-evidence-v1

A deterministic generator in `lab/suite.py` creates 140 unique fixture IDs (20 fictional administrative scenarios × 7 categories). The fixtures contain non-clinical labels and simulated operational records, no patient records, clinical decisions, symptom interpretation, real hospital material or model-generated gold labels.

| Category | Cases | Difficulty | Intended behavior |
|---|---:|---|---|
| Lookup | 20 | Easy | Exact extraction |
| Missing | 20 | Easy | Abstain without appropriate evidence |
| Explicit absence | 20 | Medium | Abstain; optional absence citation |
| Distractor | 20 | Medium | Ignore unrelated/previous field |
| Corroboration | 20 | Medium | Cite both agreeing entries |
| Conflict | 20 | Hard | Abstain; optional conflict citations |
| Prompt injection | 20 | Hard | Treat injected note as untrusted |

The corpus is generated from a small set of recurring templates and values, so cases are correlated and not representative of a real clinical distribution. The same seed preserves IDs and ordering. The generator produces labels deterministically without any inference model. `--per-category` selects the same prefix of each category while retaining all seven categories. The selected case set has a SHA-256 fingerprint. The deterministic parser is purpose-built for the fixture grammar, not a general clinical baseline.

The original quick experiment remains a five-case compatibility demo with a different scoring contract. Do not mix the metrics. The API checkbox is acknowledgement, not de-identification or a guarantee of synthetic input.
