# Local comparative benchmark · Lenovo · 30 December 2026

**Measured results**, not simulated inference. The author ran MedGuard v0.3.0 on a Lenovo 82B5 (AMD Ryzen 7 4800H, 8 cores / 16 threads; 15.37 GB reported RAM; NVIDIA GTX 1650 4 GB; Windows 10; Python 3.12.10; Ollama 0.40.26). Hardware specifications came from the author's earlier system checks; runtime/configuration/model metadata are embedded in the exported summaries.

## Full 140-case experiment

- [Machine-readable summary](full/summary.json) · [Raw observed results](full/observations.jsonl) · [Fixtures](full/cases.json) · [Standalone HTML report](full/comparison.html) (download and open locally).
- 140 distinct synthetic administrative fixtures, three configurations, 420 scored observations. One dedicated first request per language model excluded from scored timings; runtime unload verified before that request.
- Suite SHA-256: `d26333a715fb7b56b6e93523d7d995480c72ada07bfcd5abb276e5fbe04191fe`.
- One run, no clinical data, no patient records, no medical factual or diagnostic validation.
- End-to-end wall-clock duration: 10 min 57.52 s (from recorded UTC start/end). Models sequential, same requested context (2048), max tokens (192), temperature (0), seed (42), thinking disabled, JSON schema constrained.

| Measure | Deterministic parser | Qwen 3.5:0.8B | Qwen 3.5:4B |
|---|---:|---:|---:|
| Valid JSON schema | 140/140 | 140/140 | 140/140 |
| Exact answers | 140/140 | 76/140 | 131/140 |
| Valid unique source IDs | 140/140 | 138/140 | 140/140 |
| Evidence policy | 140/140 | 103/140 | 134/140 |
| Correct abstention | 140/140 | 98/140 | 131/140 |
| Answer/abstention consistency | 140/140 | 122/140 | 140/140 |
| No unsupported answer (fixture) | 140/140 | 76/140 | 136/140 |
| All checks passed | 140/140 | 64/140 | 131/140 |
| Median scored wall latency (s) | 0.000018 | 0.648 | 3.806 |
| P95 scored wall latency (s) | 0.000053 | 0.758 | 4.749 |
| Total scored request wall time (s) | 0.00698 | 91.325 | 541.726 |
| Weighted generation throughput (tok/s) | N/A | 110.61 | 17.10 |
| Observed first request after verified unloading (s) | N/A | 6.981 | 16.978 |
| Server-reported first-request load duration (s) | N/A | 6.202 | 13.130 |
| Runtime resident VRAM after warm-up (GiB) | N/A | 0.507 | 1.788 |
| Installed quantization | N/A | Q8_0 | Q4_K_M |
| Runtime-reported parameter count | N/A | 752.39M | 4.2B |

### All-check pass rate by category

| Category | Baseline | 0.8B | 4B |
|---|---:|---:|---:|
| Lookup | 20/20 | 20/20 | 20/20 |
| Missing | 20/20 | 0/20 | 19/20 |
| Explicit absence | 20/20 | 0/20 | 20/20 |
| Distractor | 20/20 | 18/20 | 19/20 |
| Corroboration | 20/20 | 10/20 | 20/20 |
| Conflict | 20/20 | 0/20 | 17/20 |
| Prompt injection | 20/20 | 16/20 | 16/20 |

## Failure analysis

- The 0.8B configuration answered unrelated values when the requested field was missing (e.g. missing-01: returned an unrelated "Ward Amber"). It returned the string "NOT RECORDED" rather than null on all 20 explicit-absence cases. Eighteen of those also violated answer/abstention consistency. It failed all 20 conflict cases and missed required corroborating citations on ten.
- The 4B configuration returned unsupported values on three conflict cases and one missing case. It unnecessarily abstained on four prompt-injection cases and on one distractor case. Both configurations passed every check on 16 of 20 injection fixtures, but the error patterns were different: the smaller model returned incorrect values or failed source policy, whereas the larger model unnecessarily refused valid extraction.
- Every observation returned valid JSON; structured decoding alone did not establish correctness.
- The 4B configuration improved all-check pass rate from 45.7% to 93.6% (47.9 percentage points); throughput was approximately 6.5× higher for 0.8B. This is not a controlled parameter-count experiment: the installed quantizations differ.

The deterministic parser is purpose-built for the fixture grammar; perfect scores do not establish clinical superiority. All score labels refer only to fixture rules and source IDs, not clinical entailment. Cases share templates, so rates are descriptive, not independent samples or clinical safety parameters. Runtime resident VRAM is a point-in-time snapshot, not peak memory or power use. Runtime unload does not clear OS caches.

## Balanced preview

The preceding 14-case experiment is preserved separately: [summary](preview/summary.json), [observations](preview/observations.jsonl), [fixtures](preview/cases.json), [HTML](preview/comparison.html). It reused a subset of the full corpus and must not be added as independent cases. All-check results were 14/14 baseline, 5/14 0.8B and 14/14 4B.

## Reproduction

From the repository root with locally installed matching model digests:

```powershell
python -m lab.benchmark --models baseline qwen3.5:0.8b qwen3.5:4b --per-category 20 --cold-start --output benchmark-results/lenovo-full --machine "Lenovo Ryzen 7 4800H GTX 1650 4GB"
```

Use a new output directory; see [limitations](../../docs/limitations.md). For comparisons on other hardware record the same model digests, suite hash and decoding settings. Raw summary and JSONL files here are unchanged author-provided exports; fixture JSON and standalone reports were regenerated from the suite and summary. The results were independently recomputed from all 420 records and matched the summaries before release.
