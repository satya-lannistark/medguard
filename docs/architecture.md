# Architecture and design decisions — MedGuard

The compatibility demo is isolated from the expanded benchmark. `lab/suite.py` creates a deterministic, versioned corpus with independent gold labels. Prompt serialization excludes expected outputs and category labels. A deterministic parser extracts values from the fixture grammar without consulting gold labels. The native Ollama adapter only accepts loopback HTTP, disables redirects and records final text, not reasoning traces.

`lab/benchmark.py` preflights installed tags, captures digest/metadata and runtime version, executes models sequentially, alternates model order between repeats, and writes append-only observations. A dedicated unscored warm-up fixture records observed first-request latency; optional unloading verifies runtime model residency before warm-up. It does not clear OS caches. A warm-up inference failure or three consecutive inference errors stop execution; observations already written remain. Output directories must be new.

`lab/suite.py` distinguishes JSON validity, exact answer, source-ID validity, fixture evidence agreement, abstention, internal consistency and unsupported answers. Model output remains data, not executable instructions. Missing or conflicting values allow optional citations of the absence/conflict evidence. Evidence labels are not semantic entailment. `lab/report.py` constructs local, escaped, standalone HTML from the summary without a web dependency.

The original FastAPI UI continues to run the five-case quick experiment. No external data or writes to hospital systems, model fine-tuning, or real treatment actions.
