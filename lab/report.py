"""Generate self-contained report; no network, images, JS or external services."""
from html import escape

METRICS = (
    ("schema", "Schema validity"), ("exact", "Exact answers"),
    ("source_ids_valid", "Valid unique source IDs"), ("evidence_match", "Evidence policy"),
    ("abstention", "Abstention correctness"), ("consistent", "Answer/abstention consistency"),
    ("no_unsupported_answer", "No unsupported answer"), ("all_checks", "All checks passed"),
)

def pct(v):
    return "—" if v is None else f"{100*v:.1f}%"

def number(v, unit=""):
    return "—" if v is None else f"{v:,.2f}{unit}"

def esc(v): return escape(str(v))

def write_report(path, data):
    models = data["models"]
    results = data["results"]
    cols = "".join(f"<th scope='col'>{esc(m)}</th>" for m in models)
    scores = []
    for key,label in METRICS:
        cells = "".join(f"<td><div class='bar'><span style='width:{max(0,min(100,100*results[m]['scores'][key])):.3f}%'></span></div><b>{pct(results[m]['scores'][key])}</b></td>" for m in models)
        scores.append(f"<tr><th scope='row'>{label}</th>{cells}</tr>")
    perf = []
    for label, fn in [
        ("Scored observations", lambda r: str(r["n"])),
        ("Valid outputs", lambda r: str(r["valid_outputs"])),
        ("Median wall latency", lambda r: number(r["median_elapsed_ms"]/1000," s")),
        ("P95 wall latency", lambda r: number(r["p95_elapsed_ms"]/1000," s")),
        ("Total scored wall time", lambda r: number(r["total_elapsed_ms"]/1000," s")),
        ("Generation throughput", lambda r: number(r["generation_tokens_per_second"]," tok/s")),
        ("Inference errors", lambda r: str(r["status_counts"].get("inference_error",0))),
    ]:
        perf.append(f"<tr><th scope='row'>{label}</th>"+ "".join(f"<td>{fn(results[m])}</td>" for m in models)+"</tr>")
    groups = []
    for field in ("category","difficulty"):
        groups.append(f"<tr class='section'><th colspan='{len(models)+1}'>{field.title()}</th></tr>")
        for label in results[models[0]]["groups"][field]:
            groups.append(f"<tr><th scope='row'>{esc(label)}</th>"+"".join(
                f"<td>{pct(results[m]['groups'][field][label]['all_checks'])} <small>n={results[m]['groups'][field][label]['n']}</small></td>" for m in models)+"</tr>")
    warm = []
    for w in data["warmups"]:
        load = w["inference"].get("load_duration")
        residency = w.get("residency_after_warmup") or {}
        vram = residency.get("size_vram")
        warm.append(f"<tr><td>{esc(w['model'])}</td><td>{w['repeat']}</td><td>{'Verified unloaded' if w['unloaded_verified'] else 'Prior load state unknown'}</td><td>{number(w['elapsed_ms']/1000,' s')}</td><td>{number(load/1e9 if isinstance(load,(int,float)) else None,' s')}</td><td>{number(vram/1024**3 if isinstance(vram,(int,float)) else None,' GiB')}</td><td>{esc(w['status'])}</td></tr>")
    warmtext = "".join(warm) or "<tr><td colspan='7'>No model warm-up was required for the deterministic baseline.</td></tr>"
    meta = "".join(f"<details><summary>{esc(m)} · model metadata</summary><pre>{esc(__import__('json').dumps(data['model_metadata'][m],indent=2))}</pre></details>" for m in models)
    total = sum(results[m]["n"] for m in models)
    path.write_text(f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>MedGuard | Model benchmark</title>
<style>
*{{box-sizing:border-box}}:root{{font-family:system-ui,-apple-system,Segoe UI,sans-serif;color:#142c34;background:#edf3f1}}body{{margin:0}}header{{padding:36px 5vw;background:#102e36;color:white}}header p{{color:#afceca;margin:0}}h1{{font-size:clamp(28px,5vw,46px);margin:8px 0}}main{{max-width:1280px;margin:auto;padding:20px}}h2{{font-size:21px;margin:0 0 16px}}.notice{{background:#fff7e6;border-left:4px solid #bc772c;padding:14px 18px;margin:0 0 20px}}section{{background:white;border:1px solid #cedbd7;border-radius:14px;padding:22px;margin-bottom:18px;overflow-x:auto}}.stats{{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px;margin:0 0 20px}}.stat{{border:1px solid #cedbd7;background:white;padding:18px;border-radius:12px}}.stat b{{display:block;font-size:26px}}.stat small,small{{color:#52666e}}table{{border-collapse:collapse;width:100%;min-width:520px;font-size:14px}}th,td{{padding:11px 12px;border-bottom:1px solid #e1e9e6;text-align:left}}thead th{{background:#f0f7f5}}th[scope=row]{{font-weight:550;min-width:150px}}td{{min-width:115px}}.bar{{height:8px;border-radius:5px;background:#dce7e4;margin-bottom:4px}}.bar span{{display:block;height:8px;border-radius:5px;background:#167a70}}.section th{{background:#f0f7f5}}pre{{white-space:pre-wrap;overflow-wrap:anywhere;background:#f0f6f4;border-radius:8px;padding:12px;font-size:12px}}details{{margin:10px 0}}footer{{color:#52666e;font-size:13px}}.sub{{color:#52666e;font-size:13px;overflow-wrap:anywhere}}@media(max-width:600px){{section{{padding:14px}}main{{padding:12px}}}}
</style></head><body><header><p>Healthcare Intelligence Lab · MedGuard {esc(data['version'])}</p><h1>Model benchmark</h1><p>{esc(data['machine_label'])} · {esc(data['suite'])} · {esc(data['started_utc'])}</p></header>
<main><div class="notice"><b>Research use only.</b> {esc(data['qualification'])}</div>
<div class="stats"><div class="stat"><small>Unique fixtures</small><b>{data['unique_cases']}</b></div><div class="stat"><small>Compared configurations</small><b>{len(models)}</b></div><div class="stat"><small>Scored observations</small><b>{total}</b></div><div class="stat"><small>Repeats per fixture/model</small><b>{data['repeats']}</b></div></div>
<section><h2>Quality metrics</h2><table><thead><tr><th scope="col">Metric</th>{cols}</tr></thead><tbody>{"".join(scores)}</tbody></table><p class="sub">End-to-end scores count failed inference, invalid schema and parsing as failures. Evidence policy permits valid optional evidence on abstention cases. Exact and unsupported-answer checks refer only to fixture labels.</p></section>
<section><h2>Pass rate by test category and difficulty</h2><table><thead><tr><th scope="col">Grouping</th>{cols}</tr></thead><tbody>{"".join(groups)}</tbody></table></section>
<section><h2>Scored-request performance</h2><table><thead><tr><th scope="col">Metric</th>{cols}</tr></thead><tbody>{"".join(perf)}</tbody></table><p class="sub">Wall times include round-trip overhead. First request per model/repeat is excluded; subsequent model calls may still reload if the runtime evicts weights. Throughput is total generated tokens / total generation duration across completed observations. Deterministic parser has no tokens.</p></section>
<section><h2>First-request / model-load diagnostics</h2><table><thead><tr><th>Model</th><th>Repeat</th><th>Initial state</th><th>Wall time</th><th>Reported load</th><th>Resident VRAM</th><th>Status</th></tr></thead><tbody>{warmtext}</tbody></table><p class="sub">Runtime unload does not clear the operating system file cache. Resident VRAM is an optional runtime snapshot after warm-up, not peak GPU memory or utilization.</p></section>
<section><h2>Reproducibility</h2><p class="sub">Suite SHA-256: {esc(data['suite_sha256'])}</p>{meta}<details><summary>Requested common settings</summary><pre>{esc(__import__('json').dumps(data['settings'],indent=2))}</pre></details><p>Raw observations and fixture labels are available in the accompanying JSON/JSONL files.</p></section>
<footer>Independent portfolio research · Satya Lannistark · No patient data or clinical validation</footer></main></body></html>""", encoding="utf-8")
