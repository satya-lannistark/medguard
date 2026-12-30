# MedGuard

**Healthcare Intelligence Lab · v0.1.0 · Independent research prototype**

Reproducible medical-language model evaluation and safety harness.

> Research and engineering demonstration only. Synthetic inputs only. Not clinically validated, not a medical device, and not a substitute for clinical judgment. No UKDD data, code, infrastructure or proprietary assets are used.

## Implemented in this release

Runs a fixed synthetic benchmark; validates response structure, source citations, abstention and unsupported claims. A deterministic retrieval baseline is always runnable; optional local OpenAI-compatible inference compares a configured model against the same cases. Measures observed elapsed time, not invented model throughput.

**Model strategy:** MedGemma 2 E4B / Qwen 3.5 small models via user-configured local endpoint; baseline is deterministic.

## Run locally

Requires Python 3.11+; Python 3.12 recommended.

```bash
python -m pip install -e ".[test]"
python -m lab
python -m lab --serve
```

Open [the local research console](http://127.0.0.1:8000) or [OpenAPI documentation](http://127.0.0.1:8000/docs). The console loads a fictional fixture, accepts explicitly confirmed synthetic input, and displays actual calculated output. No external API or paid service is required for the default run.

```bash
python -m unittest discover -s tests -v
python -m lab --input data/synthetic/example.json
```

## Architecture

```mermaid
flowchart TD
    A[Synthetic fixture] --> B[Input validation]
    B --> C[Project-specific computational core]
    C --> D[Structured result and provenance]
    D --> E[Local API and research console]
    C --> F[Unit and integration tests]
    F --> G[Reproducibility report]
```

- `lab/core.py`: independent implementation of the project workflow.
- `lab/api.py`: FastAPI endpoints and local dashboard.
- `lab/local_model.py`: local-only optional inference adapter.
- `data/synthetic/example.json`: inspectable fabricated input.
- `tests/`: behavior, API and adapter guard tests.
- `docs/`: design, data provenance and limitations.
- `benchmarks/`: actual default-run result; not a clinical or foundation-model benchmark.

## Evaluation

Schema validity, exact answer accuracy, source-ID match, appropriate abstention, measured time per case.

The build passed **9 automated tests** and the default synthetic experiment. See [verification](benchmarks/verification.json) and [actual experiment output](benchmarks/demo_result.json). Browser visual review and live foundation-model execution remain outstanding. Reproduce the included default experiment with the command above. Model outputs, if enabled, are unverified. Timing may vary by hardware.

## Optional model integration

See [model integration](docs/model-integration.md). Hosted medical models are not bundled; compatibility and actual model accuracy have **not** been established by the default release. The offline baseline works without weights.

## Limitations

Toy fixture evaluation only; keyword/structured checks cannot establish factual accuracy, medical safety or clinical readiness. No model weights or actual MedGemma/Qwen results are included. Never use with patient information.

## Author and disclosure

Satya Lannistark · [Portfolio](https://www.satyalannistark.de) · [GitHub](https://github.com/satya-lannistark).

This is a new, AI-assisted independent portfolio implementation. The results describe only this repository's reproducible synthetic experiments, not previous or employer-owned research. See [license](LICENSE).
