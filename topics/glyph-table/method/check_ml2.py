"""Score round-2 arms from run_ml2.py records (added 2026-12-02).
Pre-registration: results/preregistration-ml2-2026-12.md. Arms and silent-error measures as check_ml.py;
an ML answer NON ("not a character") is written "?".
Usage:
  python check_ml2.py grid <set.json> ...                 dev: every (beta, D, rho), the pick by the rule
  python check_ml2.py eval <beta> <D> <rho> <set.json> ... held-out: every arm at the frozen setting
"""
import json, math, sys
from collections import Counter
from pathlib import Path
here = Path(__file__).parent
sys.path.insert(0, str(here)); sys.path.insert(0, str(here.parent / "tools"))
from score_text import score, bag
import check_ml, ml_knn2

BETAS = ["0.0", "0.5", "1.0", "2.0"]
BASE = 0xF0000

def build(rec, arm, beta, D, rho):
    def one(g):
        t, ml = g; m, d1, d2 = ml[beta]
        m = None if m == ml_knn2.NON else m
        if arm == "table": return t or "?"
        if arm == "ml_q": return t or (m or "?")
        if arm == "ml_q_conf": return t or (m if m and ml_knn2.accept(d1, d2, D, rho) else "?")
        if arm == "ml_all": return m or "?"
        if arm == "ml_all_conf": return m if m and ml_knn2.accept(d1, d2, D, rho) else "?"
    return "".join(one(rec["glyphs"][ord(c) - BASE]) if ord(c) >= BASE else c for c in rec["text"])

def score_set(s, arm, beta="0.0", D=math.inf, rho=1.0, cache=None):
    tot = Counter(); subs = Counter(); bycls = Counter()
    for stem, rec, tr in cache:
        text = build(rec, arm, beta, D, rho)
        sc = score(text, tr, nfkc=s["nfkc"]); bg = bag(text, tr, nfkc=s["nfkc"])
        for k, v in sc["counts"].items(): tot[k] += v
        for k, v in bg.items(): tot["bag_" + k] += v
        for k, v in sc["substituted"].items(): subs[k] += v; bycls[check_ml.cls(k.split("->")[0])] += v
        tot["pages"] += 1; tot["glyphs"] += len(rec["glyphs"])
    tot["silent_seq"] = tot["substituted"] + tot["extra"]
    tot["silent"] = tot["bag_over"] if s.get("headline") == "bag" else tot["silent_seq"]
    return {"counts": dict(tot), "substituted_by_class": dict(bycls), "substituted_top": dict(subs.most_common(20))}

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "grid":
        sets = [json.load(open(p)) for p in sys.argv[2:]]
        caches = {s["name"]: list(check_ml.pages(s)) for s in sets}
        base = {s["name"]: score_set(s, "table", cache=caches[s["name"]])["counts"] for s in sets}
        rows = []
        for beta in BETAS:
            for D in check_ml.GRID_D:
                for rho in check_ml.GRID_RHO:
                    added = filled = 0; per = {}
                    for s in sets:
                        c = score_set(s, "ml_q_conf", beta, D, rho, caches[s["name"]])["counts"]
                        a = c["silent"] - base[s["name"]]["silent"]; f = base[s["name"]]["bag_unassigned"] - c["bag_unassigned"]
                        added += a; filled += f; per[s["name"]] = {"added_silent": a, "filled": f}
                    rows.append({"beta": beta, "D": D if D != math.inf else "inf", "rho": rho, "added_silent": added, "filled": filled, "per_set": per})
                    print(beta, rows[-1]["D"], rho, added, filled, file=sys.stderr, flush=True)
        zero = [r for r in rows if r["added_silent"] <= 0]
        tie = lambda r: (r["rho"], float(r["D"]), float(r["beta"]))
        pick = min(zero, key=lambda r: (-r["filled"], *tie(r))) if zero else min(rows, key=lambda r: (r["added_silent"], -r["filled"], *tie(r)))
        print(json.dumps({"baseline": base, "grid": rows, "pick": pick,
                          "rule": "zero added silent errors on dev, most '?' filled; ties: smaller rho, smaller D, smaller beta"}, ensure_ascii=False, indent=1))
    else:
        beta, D, rho = sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
        out = {"setting": {"beta": beta, "D": D, "rho": rho}}
        for p in sys.argv[5:]:
            s = json.load(open(p)); cache = list(check_ml.pages(s))
            out[s["name"]] = {arm: score_set(s, arm, beta, D, rho, cache) for arm in ("table", "ml_q", "ml_q_conf", "ml_all", "ml_all_conf")}
            print(s["name"], {a: (v["counts"]["silent"], v["counts"]["bag_unassigned"]) for a, v in out[s["name"]].items()}, file=sys.stderr, flush=True)
        print(json.dumps(out, ensure_ascii=False, indent=1))
