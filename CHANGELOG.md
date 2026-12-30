# Changelog

## 0.3.0
- 140-case synthetic evidence benchmark with category and difficulty breakdowns.
- Automated, sequential model comparison; installed model metadata, warm-up, optional verified unload and repeated observations.
- Distinct source-ID validity and evidence-policy checks; optional valid absence/conflict evidence, internal consistency and unsupported-answer checks.
- Standalone benchmark HTML and incremental JSONL with fixture fingerprint.
- Preserved actual Qwen 0.8B and 4B five-case exports as historical v0.2.0 evidence.
- Original quick API demo retained. Published one measured full Lenovo benchmark (420 scored observations), a balanced preview, raw outputs, reproducibility artifacts and limitations.

## 0.2.0
- Native Ollama client and JSON schema constrained decoding.
- Configurable thinking, context, token budget, explicit diagnostic statuses.
- Record final text, inference statistics, export JSON, scores conditional on valid output.
- Added integration mocks and tests.

## 0.1.0
- Initial independent synthetic prototype with deterministic baseline and web console.
