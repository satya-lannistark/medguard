# Ollama model integration (v0.2.0)

The default local-model evaluation uses Ollama's native loopback `/api/chat` API.
Install the model separately through the official runtime. Example PowerShell:

```powershell
$env:LAB_OLLAMA_ENDPOINT = "http://127.0.0.1:11434/api/chat"
$env:LAB_MODEL_ID = "qwen3.5:4b"
python -m lab --serve
```

Use this experiment payload:

```json
{"mode":"local-model","constrained":true,"think":false,"max_tokens":192,"context_length":2048}
```

The request uses a JSON Schema, temperature 0, seed 42, no streaming, and defaults to no thinking. Compare settings only under matched conditions. Set constrained false for a separate free-generation experiment; thinking can be enabled with a larger token budget. Do not mix those results with constrained results without labeling them.

The runner records final text, not reasoning traces; server-reported generation and prompt timings, token counts, termination reason and observed wall time; malformed/truncated/empty outputs; and errors separately from scoring. Overall pipeline scores include failures; conditional answer scores are computed only among schema-valid cases and are null if there are none. Expected source matching is not a medical grounding claim. Export JSON from the dashboard after each run.

The original v0.1.0 OpenAI-compatible adapter remains in the source for reference but is no longer the default MedGuard experiment path. No model checkpoints are bundled. Do not use any actual patient information.

References: [Ollama structured outputs](https://docs.ollama.com/capabilities/structured-outputs), [Thinking controls](https://docs.ollama.com/capabilities/thinking), [Ollama model library](https://ollama.com/library/qwen3.5), [MedGemma model card](https://developers.google.com/health-ai-developer-foundations/medgemma/model-card). External model terms apply; model weights are not redistributed. The native integration is mocked in automated tests; real local inference is a separate validation step.

## Automated v0.3.0 suite

The original five-case dashboard remains unchanged in scope; use `python -m lab.benchmark --help` for the expanded CLI. The automated runner checks the installed tag and digest and never pulls models. It records version and metadata, excludes the dedicated first request from scoring, sets a finite keep-alive and optionally unloads the model before warm-up. `--cold-start` affects only selected models' runtime residency, not disk caches. All model settings must be matched for comparable results.

A loopback endpoint alone does not guarantee that a runtime cannot proxy to the cloud. Use only locally installed weights, and for offline assurance disable Ollama cloud features according to its [local FAQ](https://docs.ollama.com/faq). The runner rejects obvious cloud tags and remote-model metadata; it cannot prove the runtime is offline. No actual patient data should ever be entered.

The default text suite does not establish MedGemma compatibility or multimodal performance. Supply an exact installed text-capable Ollama tag for an experimental run only if its license and hardware requirements are met. References: [Ollama generate API](https://docs.ollama.com/api/generate), [Ollama FAQ](https://docs.ollama.com/faq).
