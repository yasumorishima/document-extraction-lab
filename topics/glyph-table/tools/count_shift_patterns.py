"""Count scorer "shift patterns" in stored AI outputs (pre-registered in
results/preregistration-scorer-shift-2026-11.md).
Usage: python count_shift_patterns.py <en-truth-dir> <ja-truth-dir> <out.json>"""
import json, re, sys
from collections import defaultdict
from difflib import SequenceMatcher
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from score_text import score, truth_text, norm, _prep

here = Path(__file__).parent.parent
summ = json.load(open(here / "results/ai/summary-months2-12.json"))
tot = defaultdict(lambda: defaultdict(int)); pats = defaultdict(list)
for f in sorted((here / "results/ai/models").glob("*.json")):
    m = re.match(r"(ja|outline)-statement-2026-(\d\d)\.([a-z0-9-]+)\.([^.]+)\.run(\d)\.json", f.name)
    lang, month, model, variant, run = m.groups()
    if month == "01": continue
    lang = "ja" if lang == "ja" else "outline"
    key = f"{lang} | {model} | {variant.split('-', 1)[1]} | 150dpi"
    nfkc = summ[key].get("nfkc", False)
    tp = Path(sys.argv[1] if lang == "outline" else sys.argv[2]) / f"outline-truth-2026-{month}.json"
    text = json.load(open(f))["text"]
    c = score(text, tp, nfkc=nfkc)["counts"]
    for k in ("truth_chars", "correct", "substituted", "unassigned", "missing", "extra"): tot[(key, run)][k] += c.get(k, 0)
    w = truth_text(tp, nfkc); g = norm(_prep(text, nfkc, False))
    ops = [o for o in SequenceMatcher(None, w, g, autojunk=False).get_opcodes()]
    for i in range(len(ops) - 2):
        a, e, b = ops[i], ops[i + 1], ops[i + 2]
        kinds = {a[0], b[0]}
        if kinds == {"insert", "delete"} and e[0] == "equal" and 1 <= e[2] - e[1] <= 3 \
           and max(a[2]-a[1], a[4]-a[3]) == 1 and max(b[2]-b[1], b[4]-b[3]) == 1:
            pats[key].append({"month": month, "run": run, "truth": w[a[1]-3:b[2]+3], "output": g[a[3]-3:b[4]+3]})
check = {}
for (key, run), t in tot.items():
    check[f"{key} run{run}"] = dict(t) == summ[key]["per_run"][run]
out = {"sanity_all_equal": all(check.values()), "sanity": check, "by_arm": {}}
for key in sorted({k for k, _ in tot}):
    runs = [r for k, r in tot if k == key]
    silent = sum(tot[(key, r)]["substituted"] + tot[(key, r)]["extra"] for r in runs)
    out["by_arm"][key] = {"runs": len(runs), "silent_reported": silent, "P": len(pats[key]), "patterns": pats[key]}
json.dump(out, open(sys.argv[3], "w"), ensure_ascii=False, indent=1)
print("sanity:", out["sanity_all_equal"], [k for k, v in check.items() if not v][:4])
for k, v in out["by_arm"].items(): print(k, v["silent_reported"], v["P"])
