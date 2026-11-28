"""Paired comparison of AI arms on the public report (results/preregistration-public-ai-repeats-2026-11.md).
Per page: mean over runs of bag "over" (NFKC, loose). Per model pair: mean per-page difference with a
95% bootstrap interval (10,000 resamples of pages, seed 0). Broken replies are flagged and excluded.
Usage: python public_ai_paired.py <prepared-dir> <out.json>"""
import glob, json, random, re, sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from score_text import bag
prep = Path(sys.argv[1]); R = Path(__file__).parent.parent / "results/public/ai"
per = defaultdict(lambda: defaultdict(dict)); broken = []; runs = defaultdict(lambda: defaultdict(lambda: defaultdict(int))); usd = defaultdict(float)
for f in sorted(glob.glob(str(R / "*-p[1-5]-outline.*.150dpi-plain.run*.json"))):
    m = re.search(r"(\d{6}-p\d)-outline\.([a-z0-9-]+)\.150dpi-plain\.run(\d)\.json$", f); page, model, run = m.groups()
    if model == "fable-5-2": continue
    d = json.load(open(f)); usd[model] += d.get("usd_estimate", 0) if int(run) > (2 if model == "opus-5-5" else 1) else 0
    if d.get("stop_reason") != "end_turn" or not d.get("text", "").strip():
        broken.append({"file": Path(f).name, "stop_reason": d.get("stop_reason")}); continue
    b = bag(d["text"], prep / f"{page}-truth.json", nfkc=True, loose=True)
    per[model][page][run] = b["over"]
    for k in ("over", "short", "unassigned"): runs[model][run][k] += b[k]
models = sorted(per)
mean = {m: {p: sum(v.values()) / len(v) for p, v in per[m].items()} for m in models}
rng = random.Random(0); pairs = {}
for i, a in enumerate(models):
    for b in models[i + 1:]:
        pages = sorted(set(mean[a]) & set(mean[b])); diff = [mean[a][p] - mean[b][p] for p in pages]
        bs = sorted(sum(rng.choice(diff) for _ in diff) / len(diff) for _ in range(10000))
        lo, hi = bs[249], bs[9749]
        pairs[f"{a} - {b}"] = {"pages": len(pages), "mean_diff_per_page": round(sum(diff) / len(diff), 3),
                               "ci95": [round(lo, 3), round(hi, 3)], "claim": not (lo <= 0 <= hi)}
out = {"per_run": {m: dict(sorted(runs[m].items())) for m in models}, "runs_per_page": {m: sorted({len(v) for v in per[m].values()}) for m in models},
       "pairs": pairs, "broken": broken, "new_runs_usd": {m: round(v, 3) for m, v in usd.items()}}
json.dump(out, open(sys.argv[2], "w"), ensure_ascii=False, indent=1)
print(json.dumps({k: out[k] for k in ("per_run", "runs_per_page", "pairs", "new_runs_usd")}, indent=1)); print("broken", len(broken))
