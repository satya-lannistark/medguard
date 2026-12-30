# MedGuard

**Healthcare Intelligence Lab · v0.3.0 · Independent research prototype**

A reproducible, local medical-language-model engineering evaluation harness using synthetic administrative evidence.

> Research and engineering demonstration only. No patient data or clinical validation. No UKDD datasets, code, infrastructure or proprietary assets are used.

## What is implemented

- 140 deterministic synthetic cases across seven task categories and three difficulty tiers.
- Native Ollama structured outputs, exact installed model tags, model digests, runtime version and decoding settings.
- Sequential automated model comparison with configurable repeats and balanced per-category subsets.
- Separate schema, exact answer, valid source ID, evidence policy, abstention, answer/abstention consistency, unsupported-answer and all-checks scores.
- Categorized transport, truncation, invalid JSON and schema failures; raw final responses and case-level provenance.
- Warm-up exclusion, optional verified model unloading, wall latency, p95, weighted generation throughput and optional resident VRAM snapshots.
- Self-contained comparison HTML, machine-readable summary, fixture hash and incremental JSONL observations.
- Original five-case API/dashboard retained as a compatibility smoke test; scores are **not** directly comparable with the new suite.

## Measured local benchmark — Lenovo (30 December 2026)

**420 scored observations on 140 unique synthetic administrative fixtures**, with observed scores recomputed against the published raw results. [Full benchmark, failure analysis and reproducibility artifacts](benchmarks/lenovo-2026-12-30/README.md).

| Configuration | All checks | Exact answers | Median latency | Generation tok/s |
|---|---:|---:|---:|---:|
| Deterministic fixture parser | 140/140 | 140/140 | 0.018 ms | — |
| Qwen 3.5:0.8B (Q8_0) | 64/140 | 76/140 | 0.648 s | 110.61 |
| Qwen 3.5:4B (Q4_K_M) | 131/140 | 131/140 | 3.806 s | 17.10 |

Both Qwen models passed JSON schema checks on all 140 cases, yet they differed substantially in extraction, conflict resolution and abstention. Both passed all checks on 16/20 prompt-injection fixtures. The 4B configuration produced four unsupported answers according to fixture rules; it is not clinically validated. Results are one run of correlated synthetic templates, not medical performance estimates. Quantizations differ; this comparison does not isolate parameter count. No MedGemma validation is claimed.

[Historical v0.2.0 five-case Qwen experiments](benchmarks/legacy-v0.2.0/) are retained separately with their original scoring.

## Run locally

Python 3.11+ (3.12 recommended). Install dependencies in a virtual environment:

```bash
python -m pip install -e ".[test]"
python -m unittest discover -s tests -v
python -m lab --serve
```

Local five-case console: [127.0.0.1:8000](http://127.0.0.1:8000).
The automated benchmark uses a separate CLI and does not require the console server.

### Automated comparison

After installing local model tags with Ollama, confirm with `ollama list`. Use a small balanced preview first:

```bash
python -m lab.benchmark --models baseline qwen3.5:0.8b qwen3.5:4b --per-category 2 --output benchmark-results/preview --machine "Lenovo Ryzen 7 4800H GTX 1650"
```

Each model receives 14 scored cases in the preview. For all 140 unique cases, set `--per-category 20`, choose a **new output directory**, and optionally set `--repeats 2` or `--cold-start`. The latter unloads the selected model before each unscored first request; do not use while another application needs it. Run the models sequentially on constrained hardware. Use identical suite hashes and decoding settings for comparisons across machines.

Open the generated `comparison.html` in your browser. `summary.json` contains aggregated results, `observations.jsonl` contains every completed observation (flushed every case), `warmups.json` contains initial requests, and `plan.json` and `cases.json` record provenance. Interrupted or failed runs can retain partial artifacts but do not produce a completed summary. Model weights are not bundled. See [integration notes](docs/model-integration.md).

### Baseline-only run without Ollama

```bash
python -m lab.benchmark --models baseline --output benchmark-results/baseline
```

## Architecture

```mermaid
flowchart TD
    A[Seeded synthetic fixture generator] --> B[Versioned corpus and fingerprint]
    B --> C[Sequential benchmark runner]
    C --> D[Deterministic parser]
    C --> E[Local Ollama adapter]
    D --> F[Case-level schema and evidence checks]
    E --> F
    F --> G[Incremental observation log]
    G --> H[Summary JSON and comparison HTML]
```

See [data card](docs/data-card.md), [design](docs/architecture.md) and [limitations](docs/limitations.md). Text-only MedGemma-compatible Ollama tags may be attempted separately if installed and compatible; no MedGemma or image-model validation has been completed.

## About the Developer

**Satya Lannistark — Medical AI Engineer**

Independent research and engineering project within the Healthcare Intelligence Lab, exploring medical AI reliability, model evaluation and resource-efficient local inference.

Development incorporates AI-assisted engineering tools. Local benchmark experiments were executed by Satya Lannistark, with reproducible results, raw observations and documented evaluation methodology available in this repository.

All experiments use synthetic data. No employer-owned research assets or confidential patient information are included.

[Portfolio](https://www.satyalannistark.de) · [GitHub](https://github.com/satya-lannistark) · [MIT License](LICENSE)
