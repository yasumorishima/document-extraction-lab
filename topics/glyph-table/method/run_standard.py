"""Is the full set of rules safe as the standard way to read? (added 2026-12-23, results/preregistration-standard-2026-12.md)
Reads the same pages with the reading that was the default until then and with the full set, each with its own table; threshold and size tolerance are the
ones picked from the first month's pages, the same for both.
Usage: python run_standard.py <dir> <out.json> <first>=<page,page,..> ...     one argument per condition: the pages the table is built from = the pages to
read, as names <name>-outline.pdf / <name>-truth.json in <dir>. A name ending in @<deg> is that page turned or tilted (samples only, run_rotated.turned).
"over": characters read that the page does not have, counted per page, whatever their place; "misread": by place (not for @ pages).
ARM="grow+++.s!!!!" is the set of round 2 (results/preregistration-standard2-2026-12.md); OLD=<arm> reads with that arm and the new table in place of the first reading; TH=0.936 fixes the threshold (size tolerance 1), as in run_other.py.
"""
import json, os, sys, time
from multiprocessing import Pool
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import glyphs, read_page, run_other
ARMS = {"old": os.environ.get("OLD", "once"), "new": os.environ.get("ARM", "grow+++.s!!!")}     # "grow+++.s!!!!": round 2

def pick(ps):
    """As run_pages.py: the least similar copies of one character against the most similar different characters, over all first pages."""
    glyphs.SIZE_TOL = 99; reps = {}
    for p in ps:
        for b, key in read_page.labelled_glyphs(p, p.replace("-outline.pdf", "-truth.json"), with_size=True)[0]: reps.setdefault(key, []).append(b)
    tol = max(max(abs(b[4] - bs[0][4]), abs(b[5] - bs[0][5])) for bs in reps.values() for b in bs[1:]); glyphs.SIZE_TOL = tol
    same = min(glyphs.dice(bs[0], b) for bs in reps.values() for b in bs[1:]); keys = list(reps)
    diff = max(glyphs.dice(reps[a][0], reps[b][0]) for i, a in enumerate(keys) for b in keys[i + 1:] if not read_page.same_char(a[0], b[0]))
    return ((same + diff) / 2 if same > diff else same - 0.005), tol

def condition(job):
    d, spec = job; first, _, pages = spec.partition("="); path = lambda n: str(Path(d) / f"{n}-outline.pdf"); t0 = time.time()
    ps = [path(n) for n in first.split(",")]; th, tol = (float(os.environ["TH"]), 1) if "TH" in os.environ else pick(ps); run_other.TH, glyphs.SIZE_TOL = th, tol
    old = None
    for p in ps: old = read_page.build(p, p.replace("-outline.pdf", "-truth.json"), th, old)
    new = run_other.extend(read_page.Table(), [run_other.labels_scaled((p, 1.0)) for p in ps], True, True, read_page.LABELS if ARMS["new"].count("!") > 3 else True); old = old if ARMS["old"] == "once" else new; run_other.TABLE = {ARMS["old"]: old, ARMS["new"]: new}
    out = {"threshold": round(th, 4), "size_tol_px": tol, "table": [len(old), len(new)], "table_unsure": [sum(e[1] == "?" for e in t) for t in (old, new)], "pages": {}}
    for n in pages.split(","):
        out["pages"][n] = r = {}
        for a, arm in ARMS.items():
            t1 = time.time(); x = run_other.read_one((path(n), arm, (1.0,)))[2]
            r[a] = {k: x[k] for k in ("over_char", "short", "truth_chars", "q", "held", "held2", "turn", "left")} | {"misread": None if "@" in n else x["misread"], "seconds": round(time.time() - t1, 2)}
    return f"{first.split(',')[0]} -> {pages.split(',')[0]}", out, round(time.time() - t0)

if __name__ == "__main__":
    d, out, specs = sys.argv[1], sys.argv[2], sys.argv[3:]; res = {}
    with Pool(int(os.environ.get("W", 4))) as p:
        for first, r, sec in p.imap_unordered(condition, [(d, s) for s in specs]):
            res[first] = r; json.dump(res, open(out, "w"), ensure_ascii=False, separators=(",", ":")); P = r["pages"].values()
            s = lambda a, k: sum(len(x[a][k] or ()) if k == "misread" else x[a][k] for x in P); c = s("old", "truth_chars")
            print(f"{first[:34]:34s} pages {len(P):3d} chars {c:6d} | misread {s('old', 'misread')} -> {s('new', 'misread')} | over {s('old', 'over_char')} -> {s('new', 'over_char')} | missing {100 * s('old', 'short') / c:.2f} -> {100 * s('new', 'short') / c:.2f}% | held {s('old', 'held' if ARMS['old'] == 'once' else 'held2')} -> {s('new', 'held2')} | {s('old', 'seconds') / len(P):.1f} -> {s('new', 'seconds') / len(P):.1f} s a page", flush=True)
