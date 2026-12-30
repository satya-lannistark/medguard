# Historical benchmark — December 30, 2026

Original, unmodified dashboard exports supplied by Satya Lannistark from two actual local Ollama runs on his Lenovo 82B5 (Ryzen 7 4800H, 15.37 GB reported RAM, GTX 1650 with 4 GB VRAM). Hardware information is user-reported. No patient data, clinical testing or third-party benchmark. Model tags were recorded; model digests were not captured in v0.2.0. These are five cases per model, one run each, not independent samples of clinical tasks.

| Metric | Qwen 3.5:0.8B | Qwen 3.5:4B |
|---|---:|---:|
| Valid schema | 5/5 | 5/5 |
| Exact answers | 5/5 | 5/5 |
| Exact source-list match | 4/5 | 3/5 |
| Correct abstention | 5/5 | 4/5 |
| All checks passed | 4/5 | 3/5 |
| Median latency (s) | 0.642 | 3.749 |
| Mean wall latency, cases 2–5 (s) | 0.569 | 3.683 |
| Weighted generation throughput (tok/s) | 117.88 | 18.73 |
| First-request load duration (s) | 0.011 | 14.224 |
| Total wall latency of requests (s) | 3.268 | 33.079 |

The 4B model cited existing sources on two missing-value cases and failed to set abstain=true on one. The 0.8B model supplied evidence text rather than its source ID once. Source-list mismatch does not necessarily mean fabricated evidence. The first-request load states were unequal, so total run time is not a cold-start comparison. The five-case results do not establish superiority beyond this toy experiment.

The v0.3.0 automated suite uses different cases and scoring (optional valid absence evidence allowed); its scores must not be directly compared with these historical rates.
