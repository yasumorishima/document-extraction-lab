"""Shift-pattern count on other stored outputs (addendum of
results/preregistration-scorer-shift-2026-11.md).
Usage: python count_shift_patterns_all.py <variants-dir> <out.json>"""
import json, re, sys
from collections import defaultdict
from difflib import SequenceMatcher
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from score_text import score, truth_text, norm, _prep

R = Path(__file__).parent.parent / "results"; V = Path(sys.argv[1])
summ = json.load(open(R / "ai/summary-months2-12.json"))

def patterns(text, tp, nfkc):
    w = truth_text(tp, nfkc); g = norm(_prep(text, nfkc, False)); ops = SequenceMatcher(None, w, g, autojunk=False).get_opcodes(); out = []
    for a, e, b in zip(ops, ops[1:], ops[2:]):
        if {a[0], b[0]} == {"insert", "delete"} and e[0] == "equal" and 1 <= e[2] - e[1] <= 3 \
           and max(a[2]-a[1], a[4]-a[3]) == 1 and max(b[2]-b[1], b[4]-b[3]) == 1:
            out.append({"truth": w[a[1]-3:b[2]+3], "output": g[a[3]-3:b[4]+3]})
    return out

sets = defaultdict(lambda: {"pages": 0, "silent": 0, "P": 0, "patterns": [], "sanity": None})
def add(name, text, tp, nfkc, where):
    c = score(text, tp, nfkc=nfkc)["counts"]; s = sets[name]
    s["pages"] += 1; s["silent"] += c.get("substituted", 0) + c.get("extra", 0)
    p = patterns(text, tp, nfkc); s["P"] += len(p); s["patterns"] += [{**x, "file": where} for x in p]
    return c

# AI conditions
tot = defaultdict(lambda: defaultdict(int))
for f in sorted((R / "ai/conditions").glob("*.json")):
    m = re.match(r"(.+)-statement-2026-(\d\d)\.([a-z0-9-]+)\.150dpi-([^.]+)\.run(\d)\.json", f.name)
    pre, mo, model, var, run = m.groups(); key = f"{pre} | {model} | {var} | 150dpi"
    c = add(f"ai/conditions {pre}", json.load(open(f))["text"], V / f"{pre}-truth-2026-{mo}.json", summ[key].get("nfkc", False), f.name)
    for k in ("truth_chars", "correct", "substituted", "unassigned", "missing", "extra"): tot[(key, run)][k] += c.get(k, 0)
for (key, run), t in tot.items():
    pre = key.split(" | ")[0]; ok = dict(t) == summ[key]["per_run"][run]
    sets[f"ai/conditions {pre}"]["sanity"] = ok if sets[f"ai/conditions {pre}"]["sanity"] in (None, True) else False
# method text
for f in sorted((R / "method/text").glob("*.txt")):
    m = re.match(r"(.+)-(cumulative|first_only)-2026-(\d\d)\.txt", f.name); pre, mode, mo = m.groups()
    tp = V / f"{pre}-truth-2026-{mo}.json"; name = f"method {pre} {mode}"
    c = add(name, f.read_text(), tp, False, f.name)
    ref = json.load(open(R / f"method/{pre}-12months.json")).get(f"{mode} 2026-{mo}", {}).get("counts")
    ok = ref is not None and all(c.get(k, 0) == ref.get(k, 0) for k in (set(c) | set(ref)) - {"moved"})
    sets[name]["sanity"] = ok if sets[name]["sanity"] in (None, True) else False
# OCRmyPDF
for d in ("ocrmypdf-12m", "ocrmypdf-ja", "oss/ocrmypdf-conditions"):
    for f in sorted((R / d).glob("*.txt")):
        m = re.match(r"(.+)-(\d\d)\.txt", f.name); pre, mo = m.groups()
        if mo == "01": continue
        tp = V / f"{pre}-truth-2026-{mo}.json"
        if not tp.exists(): sets[f"{d} {pre} (no truth)"]["pages"] += 1; continue
        for nf in (False, True): add(f"{d} {pre}{' nfkc' if nf else ''}", f.read_text(), tp, nf, f.name)
out = dict(sorted(sets.items()))
json.dump(out, open(sys.argv[2], "w"), ensure_ascii=False, indent=1)
for k, v in out.items(): print(f"{k:45s} pages {v['pages']:3d} silent {v['silent']:5d} P {v['P']:3d} sanity {v['sanity']}")
