"""Scorer self-check by injection (pre-registered in
results/preregistration-scorer-selfcheck-2026-11.md).

Usage: python check_scorer.py <out.json> <truth.json> ... [--realign]
"""
import json, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from score_text import score, truth_text

def positions(text, n, rng, gap=3, pairs=False):
    idx = [i for i, c in enumerate(text) if c != "\n"]
    chosen = []
    for i in rng.sample(idx, len(idx)):
        span = (i, i + 1) if pairs else (i,)
        if pairs and (i + 1 >= len(text) or text[i + 1] == "\n"): continue
        if all(abs(i - j) >= gap + (1 if pairs else 0) for j in chosen):
            chosen.append(i)
        if len(chosen) == n: break
    return sorted(chosen)

def inject(text, ops, rng):
    """ops: list of (pos, kind). Applied right to left so positions stay valid."""
    alphabet = sorted(set(text) - {"\n", "?"})
    pairs = []
    t = list(text)
    for p, kind in sorted(ops, reverse=True):
        if kind == "sub":
            c = rng.choice([a for a in alphabet if a != t[p]]); pairs.append(t[p] + "->" + c); t[p] = c
        elif kind == "del": del t[p]
        elif kind == "ins": t.insert(p, rng.choice(alphabet))
        elif kind == "q": t[p] = "?"
    return "".join(t), sorted(pairs)

def counts(res):
    c = res["counts"]
    return {k: c.get(k, 0) for k in ("correct", "substituted", "missing", "extra", "unassigned")}

CASES = {"T1": {"sub": 10}, "T2": {"del": 10}, "T3": {"ins": 10}, "T4": {"q": 10},
         "T5": {"sub": 5, "del": 5, "ins": 5, "q": 5}}
KEY = {"sub": "substituted", "del": "missing", "ins": "extra", "q": "unassigned"}

REALIGN = "--realign" in sys.argv
_score = score
score = lambda t, p: _score(t, p, realign=REALIGN)
out = {"cases": {}, "examples": {}}
truths = [a for a in sys.argv[2:] if a != "--realign"]
fails = {}
for tp in truths:
    w = truth_text(tp); n = len(w.replace("\n", ""))
    r = counts(score(w, tp)); ok = r == {"correct": n, "substituted": 0, "missing": 0, "extra": 0, "unassigned": 0}
    out["cases"].setdefault("T0a", []).append(ok)
    r = counts(score("", tp)); ok = r == {"correct": 0, "substituted": 0, "missing": n, "extra": 0, "unassigned": 0}
    out["cases"].setdefault("T0b", []).append(ok)
    for seed in range(10):
        for name, spec in CASES.items():
            rng = random.Random(f"{Path(tp).name}-{name}-{seed}")
            k = sum(spec.values()); pos = positions(w, k, rng); rng.shuffle(pos)
            ops, i = [], 0
            for kind, m in spec.items():
                ops += [(p, kind) for p in pos[i:i + m]]; i += m
            text, pairs = inject(w, ops, rng)
            res = score(text, tp); got = counts(res)
            exp = {"correct": None, "substituted": 0, "missing": 0, "extra": 0, "unassigned": 0}
            for kind, m in spec.items(): exp[KEY[kind]] = m
            ok = all(got[x] == exp[x] for x in exp if x != "correct")
            if name == "T1": ok = ok and sorted(f"{a}->{b}" for a, b in [s.split("->") for s in pairs]) == sorted(
                sum(([s] * m for s, m in res["substituted"].items()), []))
            out["cases"].setdefault(name, []).append(ok)
            silent_ok = got["substituted"] + got["extra"] == exp["substituted"] + exp["extra"]
            out.setdefault("silent", {}).setdefault(name, []).append(silent_ok)
            if not ok:
                d = {x: got[x] - exp[x] for x in exp if x != "correct" and got[x] != exp[x]}
                fails.setdefault(name, []).append({"truth": Path(tp).parent.name + "/" + Path(tp).name, "seed": seed, "diff": d})
        rng = random.Random(f"{Path(tp).name}-T6-{seed}")
        pos = positions(w, 5, rng, pairs=True)
        text, _ = inject(w, [(p, "sub") for p in pos] + [(p + 1, "sub") for p in pos], rng)
        out["cases"].setdefault("T6", []).append(counts(score(text, tp)))
summary = {}
for name, v in out["cases"].items():
    if name == "T6":
        summary[name] = {"runs": len(v), "substituted_10": sum(x["substituted"] == 10 for x in v),
                         "silent_10": sum(x["substituted"] + x["extra"] == 10 for x in v),
                         "silent_below_10": sum(x["substituted"] + x["extra"] < 10 for x in v),
                         "mean": {k: sum(x[k] for x in v) / len(v) for k in ("substituted", "missing", "extra")}}
    else:
        summary[name] = {"runs": len(v), "exact": sum(v)}
for name, v in out.get("silent", {}).items(): summary[name]["silent_total_exact"] = sum(v)
json.dump({"summary": summary, "failures": fails}, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
print(json.dumps(summary, ensure_ascii=False, indent=1))
for k, v in fails.items(): print(k, len(v), v[:3])
