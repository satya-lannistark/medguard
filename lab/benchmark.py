"""Sequential, locally executed benchmark CLI with versioned synthetic fixtures."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import json
from pathlib import Path
import platform
import statistics
import sys
import time
import urllib.parse
import urllib.request
from . import __version__
from .ollama_engine import OllamaConfig, InferenceError, NoRedirect, complete
from .suite import build_suite, fingerprint, prompt, baseline, decode, KEYS, SUITE_ID, SEED, SYSTEM_PROMPT
from .report import write_report

def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False)+"\n", encoding="utf-8")

def runtime_request(cfg, route, body=None):
    parsed = urllib.parse.urlsplit(cfg.endpoint)
    url = urllib.parse.urlunsplit((parsed.scheme, parsed.netloc, route, "", ""))
    req = urllib.request.Request(url, data=None if body is None else json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect()).open(req, timeout=cfg.timeout_seconds) as res:
            blob = res.read(2_000_001)
        if len(blob)>2_000_000:
            raise ValueError("oversized response")
        data = json.loads(blob)
        if not isinstance(data, dict): raise ValueError("non-object response")
        return data
    except (OSError, ValueError, TypeError) as exc:
        raise InferenceError(f"Ollama {route} preflight failed: {type(exc).__name__}") from exc

def model_metadata(cfg):
    names = runtime_request(cfg, "/api/tags").get("models", [])
    for model in names:
        if cfg.model in (model.get("name"), model.get("model")):
            if model.get("remote_model") or model.get("remote_host") or not model.get("digest"):
                raise ValueError(f"{cfg.model}: not verified as an installed local model")
            return {k: model.get(k) for k in ("name", "model", "digest", "size", "details")}
    raise ValueError(f"{cfg.model} is not listed by local Ollama. Install and confirm the exact local tag first.")

def residency_snapshot(cfg, metadata):
    """Best-effort point-in-time runtime residency, not peak memory or utilization."""
    try:
        for model in runtime_request(cfg, "/api/ps").get("models", []):
            if cfg.model in (model.get("name"), model.get("model")) or model.get("digest") == metadata["digest"]:
                return {k: model.get(k) for k in ("size", "size_vram", "context_length")}
    except InferenceError:
        pass
    return None

def unload(cfg, metadata):
    """Explicit model unload and verification, not OS filesystem-cache eviction."""
    def loaded():
        return any(cfg.model in (m.get("name"), m.get("model")) or
                   m.get("digest") == metadata["digest"]
                   for m in runtime_request(cfg, "/api/ps").get("models", []))
    if loaded():
        runtime_request(cfg, "/api/generate", {"model": cfg.model, "keep_alive": 0, "stream": False})
    for _ in range(10):
        if not loaded(): return True
        time.sleep(0.5)
    raise InferenceError(f"Could not verify that {cfg.model} was unloaded")

def measure(case, cfg):
    started = time.perf_counter()
    meta = {}
    try:
        if cfg is None:
            raw = json.dumps(baseline(case), ensure_ascii=False)
            meta = {"backend": "deterministic-parser", "done": True}
        else:
            raw, meta = complete(prompt(case), cfg, system_prompt=SYSTEM_PROMPT, keep_alive="10m")
        return decode(case, raw, meta, (time.perf_counter()-started)*1000)
    except InferenceError as exc:
        return decode(case, None, meta, (time.perf_counter()-started)*1000, str(exc))

def summarize(rows):
    if not rows: raise ValueError("No benchmark rows")
    valid = [r for r in rows if r["checks"]["schema"]]
    measured = [r for r in rows if r["status"]=="completed" and
                isinstance(r["inference"].get("eval_count"), int) and
                isinstance(r["inference"].get("eval_duration"), int) and r["inference"]["eval_duration"] > 0]
    elapsed = sorted(r["elapsed_ms"] for r in rows)
    # Linear interpolation of quantile on observed wall times.
    at = (len(elapsed)-1)*0.95
    lo = int(at); hi = min(lo+1, len(elapsed)-1)
    categories = {}
    for field in ("category", "difficulty"):
        groups = {}
        for label in sorted({r[field] for r in rows}):
            group = [r for r in rows if r[field]==label]
            groups[label] = {"n": len(group), **{k: sum(r["checks"][k] for r in group)/len(group) for k in KEYS}}
        categories[field] = groups
    return {"n": len(rows), "valid_outputs": len(valid),
            "scores": {k: sum(r["checks"][k] for r in rows)/len(rows) for k in KEYS},
            "conditional_scores_valid_only": {k: sum(r["checks"][k] for r in valid)/len(valid) if valid else None for k in KEYS if k!="schema"},
            "status_counts": dict(Counter(r["status"] for r in rows)),
            "median_elapsed_ms": statistics.median(elapsed),
            "p95_elapsed_ms": elapsed[lo]+(elapsed[hi]-elapsed[lo])*(at-lo),
            "total_elapsed_ms": sum(elapsed),
            "generation_tokens_per_second": (sum(r["inference"]["eval_count"] for r in measured)*1e9 /
                                              sum(r["inference"]["eval_duration"] for r in measured)) if measured else None,
            "groups": categories}

def run_benchmark(models, per_category, repeats, output, machine, cold_start=False,
                  think=False, constrained=True, max_tokens=192, context_length=2048):
    if not models or len(set(models))!=len(models) or len(models)>8:
        raise ValueError("Supply 1..8 distinct model identifiers")
    if not 1<=repeats<=5: raise ValueError("repeats must be 1..5")
    cases = build_suite(per_category)
    settings = {"think": think, "constrained": constrained, "max_tokens": max_tokens, "context_length": context_length}
    configs = {m: None if m=="baseline" else OllamaConfig.from_payload(settings, model_override=m) for m in models}
    metadata = {m: {"backend":"deterministic-parser"} if c is None else model_metadata(c) for m,c in configs.items()}
    for m,c in configs.items():
        if c is not None:
            metadata[m]["runtime_version"] = runtime_request(c, "/api/version").get("version")
            metadata[m]["settings"] = c.metadata()
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    plan = {"version": __version__, "suite": SUITE_ID, "suite_sha256": fingerprint(cases), "seed": SEED,
            "synthetic": True, "machine_label": machine, "platform": {"system":platform.system(),
            "release":platform.release(), "architecture":platform.machine(), "python":platform.python_version()},
            "started_utc": datetime.now(timezone.utc).isoformat(), "models": models,
            "model_metadata": metadata, "per_category": per_category, "unique_cases": len(cases),
            "repeats": repeats, "cold_start_requested": cold_start, "settings": settings,
            "qualification": "Template-generated synthetic administrative fixtures, not a medical benchmark or clinical validation. Evidence match is gold source-ID agreement, not semantic entailment. Repeat observations are not independent cases."}
    write_json(output/"plan.json", plan)
    write_json(output/"cases.json", cases)
    rows, warmups = [], []
    expected = len(cases)*len(models)*repeats
    with (output/"observations.jsonl").open("x", encoding="utf-8") as log:
        for iteration in range(1,repeats+1):
            order = models if iteration%2 else list(reversed(models))
            for model in order:
                cfg = configs[model]
                if cfg is not None:
                    verified = unload(cfg, metadata[model]) if cold_start else False
                    warm_case = {"id":"warmup-not-scored", "category":"warmup", "difficulty":"unscored",
                                 "question":"What is the recorded training label?",
                                 "context":{"s9":"training label: Practice Quartz"},
                                 "expected":{"answer":"Practice Quartz","required_sources":["s9"],
                                             "optional_absence_sources":[],"abstain":False}}
                    warm = measure(warm_case, cfg)
                    warmups.append({"model":model, "repeat":iteration, "unloaded_verified":verified,
                                    "residency_after_warmup":residency_snapshot(cfg, metadata[model]), **warm})
                    write_json(output/"warmups.json", warmups)
                    print(f"{model}: first request {warm['elapsed_ms']/1000:.2f}s ({warm['status']}); excluded from timed scores", flush=True)
                    if warm["status"]=="inference_error":
                        raise InferenceError(f"{model}: warm-up failed. Partial artifacts saved in {output}")
                consecutive_errors = 0
                for case in cases:
                    row = {"model":model, "repeat":iteration, **measure(case,cfg)}
                    rows.append(row)
                    log.write(json.dumps(row, ensure_ascii=False, allow_nan=False)+"\n")
                    log.flush()
                    consecutive_errors = consecutive_errors+1 if row["status"]=="inference_error" else 0
                    if consecutive_errors>=3:
                        raise InferenceError(f"Three consecutive inference errors. Partial artifacts saved in {output}")
                    print(f"[{len(rows)}/{expected}] {model} | {case['id']} | {row['status']} | {'PASS' if row['checks']['all_checks'] else 'FAIL'} | {row['elapsed_ms']/1000:.2f}s", flush=True)
    by_model = {m:summarize([r for r in rows if r["model"]==m]) for m in models}
    result = {**plan, "completed_utc":datetime.now(timezone.utc).isoformat(), "observations":len(rows),
              "warmups":warmups, "results":by_model, "complete": True}
    write_json(output/"summary.json", result)
    write_report(output/"comparison.html", result)
    print(f"\nCOMPLETE: {len(rows)} scored observations. Report: {output/'comparison.html'}", flush=True)
    return result

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--models", nargs="+", required=True, help="baseline and/or exact installed Ollama tags")
    parser.add_argument("--per-category", type=int, default=20, help="1..20; 20 = full 140 cases")
    parser.add_argument("--repeats", type=int, default=1)
    parser.add_argument("--output", type=Path, default=None, help="New directory for report artifacts")
    parser.add_argument("--machine", default="local machine", help="Non-identifying hardware label")
    parser.add_argument("--cold-start", action="store_true", help="Unload selected model and verify before warm-up (may interrupt other work using that model)")
    parser.add_argument("--think", action="store_true")
    parser.add_argument("--unconstrained", action="store_true")
    parser.add_argument("--max-tokens", type=int, default=192)
    parser.add_argument("--context-length", type=int, default=2048)
    args = parser.parse_args()
    output = args.output or Path("benchmark-results")/datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S-%fZ")
    try:
        run_benchmark(args.models,args.per_category,args.repeats,output,args.machine,
                      args.cold_start,args.think,not args.unconstrained,args.max_tokens,args.context_length)
    except (ValueError, InferenceError, OSError) as exc:
        print(f"BENCHMARK STOPPED: {exc}", file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        print(f"Interrupted. Inspect partial artifacts if present: {output}", file=sys.stderr)
        return 130
    return 0

if __name__=="__main__":
    sys.exit(main())
