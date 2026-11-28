"""R3 of results/preregistration-scorer-realign-2026-11.md: re-run the four shift-pattern counts with
score(..., realign=True) and list every set whose silent count (substituted + extra) changes.
Usage: python realign_effect.py <selfcheck-dir> <variants-dir> <jinsui-dir> <out.json>"""
import json, runpy, sys
from pathlib import Path
T = Path(__file__).parent; sys.path.insert(0, str(T))
import score_text
sel, var, pub, outp = sys.argv[1:5]
runs = [("count_shift_patterns.py", [f"{sel}/en", f"{sel}/ja"]), ("count_shift_patterns_all.py", [var]),
        ("count_shift_patterns_docling.py", [var])] + ([("count_shift_patterns_public.py", [pub])] if pub != "-" else [])
orig = score_text.score; res = {}
for script, args in runs:
    got = {}
    for mode in (False, True):
        score_text.score = (lambda t, p, nfkc=False, loose=False, _m=mode: orig(t, p, nfkc, loose, realign=_m))
        tmp = Path(outp).with_suffix(f".{mode}.tmp.json"); sys.argv = [script, *args, str(tmp)]
        runpy.run_path(str(T / script), run_name="__main__"); d = json.load(open(tmp)); tmp.unlink()
        d = d.get("by_arm", d)
        got[mode] = {k: v.get("silent", v.get("silent_reported")) for k, v in d.items() if isinstance(v, dict)}
    for k in got[False]:
        if got[False][k] != got[True].get(k): res[f"{script}: {k}"] = {"before": got[False][k], "realign": got[True][k], "P": None}
score_text.score = orig
json.dump(res, open(outp, "w"), ensure_ascii=False, indent=1)
for k, v in res.items(): print(k, v["before"], "->", v["realign"])
