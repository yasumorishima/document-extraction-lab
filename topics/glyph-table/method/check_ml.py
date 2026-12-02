"""Score the arms built from run_ml.py records (added 2026-12-02).
Pre-registration: results/preregistration-ml-2026-12.md.

Arms:
  table      the glyph table alone ("?" where it does not accept a glyph)  = the method as before
  ml_q       table, and the ML answer for every "?"
  ml_q_conf  table, and the ML answer for a "?" only when ml_knn.accept(d1, d2, D, rho)
  ml_all     the ML answer for every glyph (no table)
  ml_all_conf the ML answer for every glyph when accepted, else "?"
Silent errors: sample sets use score_text.score (substituted + extra, as in evaluation-2026-11.md);
the public set uses bag "over" (its headline). Both are reported for every set.

Usage:
  python check_ml.py grid  <set.json> ...            dev: every (D, rho) of the grid, the pick by the rule
  python check_ml.py eval  <D> <rho> <set.json> ...   held-out: every arm at the frozen setting
set.json: {"name", "records": dir, "truth": "<path with {name}>", "nfkc": bool, "strip": "<prefix to drop from file stem>"}
"""
import glob, json, math, sys, unicodedata
from collections import Counter
from pathlib import Path
here = Path(__file__).parent
sys.path.insert(0, str(here)); sys.path.insert(0, str(here.parent / "tools"))
from score_text import score, bag
import ml_knn

GRID_D = [0.3, 0.4, 0.5, 0.6, 0.8, math.inf]
GRID_RHO = [0.5, 0.6, 0.7, 0.8, 0.9]
BASE = 0xF0000

def cls(c):
    c = unicodedata.normalize("NFKC", c)
    if c.isdigit(): return "digit"
    if "a" <= c.lower() <= "z": return "latin"
    n = unicodedata.name(c, "")
    if "HIRAGANA" in n or "KATAKANA" in n: return "kana"
    if "CJK UNIFIED" in n: return "kanji"
    return "punct/other"

def build(rec, arm, D, rho):
    def one(g):
        t, m, d1, d2 = g
        if arm == "table": return t or "?"
        if arm == "ml_q": return t or (m or "?")
        if arm == "ml_q_conf": return t or (m if m and ml_knn.accept(d1, d2, D, rho) else "?")
        if arm == "ml_all": return m or "?"
        if arm == "ml_all_conf": return m if m and ml_knn.accept(d1, d2, D, rho) else "?"
    return "".join(one(rec["glyphs"][ord(c) - BASE]) if ord(c) >= BASE else c for c in rec["text"])

def pages(s):
    for f in sorted(glob.glob(str(Path(s["records"]) / "*.json"))):
        if Path(f).name.startswith("_"): continue
        stem = Path(f).stem
        yield stem, json.load(open(f)), s["truth"].format(name=stem[len(s.get("strip", "")):] if s.get("strip") else stem)

def score_set(s, arm, D=math.inf, rho=1.0, cache=None):
    tot = Counter(); subs = Counter(); bycls = Counter()
    for stem, rec, tr in (cache if cache is not None else pages(s)):
        text = build(rec, arm, D, rho)
        sc = score(text, tr, nfkc=s["nfkc"]); bg = bag(text, tr, nfkc=s["nfkc"])
        for k, v in sc["counts"].items(): tot[k] += v
        for k, v in bg.items(): tot["bag_" + k] += v
        for k, v in sc["substituted"].items():
            subs[k] += v; bycls[cls(k.split("->")[0])] += v
        tot["pages"] += 1; tot["glyphs"] += len(rec["glyphs"])
    tot["silent_seq"] = tot["substituted"] + tot["extra"]
    tot["silent"] = tot["bag_over"] if s.get("headline") == "bag" else tot["silent_seq"]
    return {"counts": dict(tot), "substituted_by_class": dict(bycls), "substituted_top": dict(subs.most_common(20))}

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "grid":
        sets = [json.load(open(p)) for p in sys.argv[2:]]
        caches = {s["name"]: list(pages(s)) for s in sets}
        base = {s["name"]: score_set(s, "table", cache=caches[s["name"]])["counts"] for s in sets}
        rows = []
        for D in GRID_D:
            for rho in GRID_RHO:
                added = filled = 0; per = {}
                for s in sets:
                    c = score_set(s, "ml_q_conf", D, rho, caches[s["name"]])["counts"]
                    a = c["silent"] - base[s["name"]]["silent"]; f = base[s["name"]]["bag_unassigned"] - c["bag_unassigned"]
                    added += a; filled += f; per[s["name"]] = {"added_silent": a, "filled": f, "unassigned_left": c["bag_unassigned"]}
                rows.append({"D": D if D != math.inf else "inf", "rho": rho, "added_silent": added, "filled": filled, "per_set": per})
                print(rows[-1]["D"], rho, added, filled, file=sys.stderr, flush=True)
        zero = [r for r in rows if r["added_silent"] <= 0]
        key = lambda r: (-r["filled"], r["rho"], float(r["D"]))
        pick = min(zero, key=key) if zero else min(rows, key=lambda r: (r["added_silent"], -r["filled"], r["rho"], float(r["D"])))
        print(json.dumps({"baseline": base, "grid": rows, "pick": pick, "rule": "zero added silent errors on dev, most '?' filled; ties: smaller rho, then smaller D"}, ensure_ascii=False, indent=1))
    else:
        D = float(sys.argv[2]); rho = float(sys.argv[3])
        out = {"setting": {"D": D, "rho": rho}}
        for p in sys.argv[4:]:
            s = json.load(open(p)); cache = list(pages(s))
            out[s["name"]] = {arm: score_set(s, arm, D, rho, cache) for arm in ("table", "ml_q", "ml_q_conf", "ml_all", "ml_all_conf")}
            print(s["name"], {a: (v["counts"]["silent"], v["counts"]["bag_unassigned"]) for a, v in out[s["name"]].items()}, file=sys.stderr, flush=True)
        print(json.dumps(out, ensure_ascii=False, indent=1))
