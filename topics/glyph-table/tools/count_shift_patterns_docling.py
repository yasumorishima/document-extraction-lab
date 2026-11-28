"""Shift-pattern count on the stored docling outputs (months 2-12, self-made statements),
scored as in tools/summarize_docling.py (EN strict, JA nfkc; raw and "strip").
Usage: python count_shift_patterns_docling.py <samples-dir> <out.json>"""
import json, re, sys
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from score_text import score, truth_text, norm, _prep

D = Path(__file__).parent.parent / "results/oss/docling"; V = Path(sys.argv[1])
SEP = re.compile(r"^\s*\|?[\s|:\-]+\|?\s*$")
strip_md = lambda t: "\n".join(l for l in t.splitlines() if not SEP.match(l)).replace("|", " ")
def patterns(text, tp, nfkc):
    w = truth_text(tp, nfkc); g = norm(_prep(text, nfkc, False)); ops = SequenceMatcher(None, w, g, autojunk=False).get_opcodes(); out = []
    for a, e, b in zip(ops, ops[1:], ops[2:]):
        if {a[0], b[0]} == {"insert", "delete"} and e[0] == "equal" and 1 <= e[2] - e[1] <= 3 \
           and max(a[2]-a[1], a[4]-a[3]) == 1 and max(b[2]-b[1], b[4]-b[3]) == 1:
            out.append({"truth": w[a[1]-3:b[2]+3], "output": g[a[3]-3:b[4]+3]})
    return out
res = {}
for summ_path in (D / "summary.json", D / "round2/summary.json", D / "round3/summary.json"):
    summ = json.load(open(summ_path)); base = summ_path.parent
    for arm in summ:
        name = arm.replace(" (strip)", ""); strip = arm.endswith("(strip)")
        d = base / name
        if not d.is_dir() or "shift" in name: continue
        if base.name == "round3" and name not in ("E-en", "E-ja"): continue   # other round-3 sets use other samples
        lang = "ja" if "-ja" in name else "en"; pre = "ja-font" if lang == "ja" else "font"
        c = Counter(); pats = []
        for m in range(2, 13):
            f = d / f"{pre}-statement-2026-{m:02d}.txt"
            if not f.exists(): continue
            t = f.read_text(encoding="utf-8"); t = strip_md(t) if strip else t
            tp = V / f"{pre}-truth-2026-{m:02d}.json"
            c.update(score(t, tp, nfkc=lang == "ja")["counts"])
            pats += [{**p, "month": m} for p in patterns(t, tp, lang == "ja")]
        ref = summ[arm].get("counts", {})
        ok = bool(ref) and all(c.get(k, 0) == ref.get(k, 0) for k in set(c) | set(ref))
        res[f"{base.name}/{arm}"] = {"sanity": ok, "silent": c["substituted"] + c["extra"], "P": len(pats), "patterns": pats}
json.dump(res, open(sys.argv[2], "w"), ensure_ascii=False, indent=1)
for k, v in res.items(): print(f"{k:45s} silent {v['silent']:5d} P {v['P']:3d} sanity {v['sanity']}")
