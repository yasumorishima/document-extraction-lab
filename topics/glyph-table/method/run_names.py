"""How well does an issue read after an AI named its unknown shapes (name_shapes.py)? (added 2026-12-24, results/preregistration-names-2026-12.md)
Usage: python run_names.py <out.json> <shapes.json>=<issue,issue..> ...    reads the issues (files in the shapes file's <dir>) with five tables:
  base = the table as it was; both = names on which Haiku and the table's own candidates agree; ai = every name Haiku gave alike at all places;
  own = only the shapes the table read under an enlargement (no AI);
  truth = names from the new issue's text layer, the upper bound.   W = workers; ITEMS=<dir> keeps what was read
"""
import json, os, pickle, sys
from collections import Counter
from multiprocessing import Pool
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import glyphs, needs_table, read_page, run_other, name_shapes as ns
from run_donors import pages, labels
READ = "grow+++.s" + "!" * read_page.STANDARD["doubt"]; assert {**read_page.STANDARD, "doubt": 15} == dict(beside=2, zoom_parts=True, point=True, doubt=15)     # results/names used doubt=6 and FILL_AND_STROKE=0, results/first doubt=7

def read(job):
    f, key = job; items = []; real = read_page.read                # needs_table's share is measured on the same reading
    def spy(*a, fallback=None, **k):
        def fb(b, c): items.append((b[:4], c)); return fallback(b, c)
        return real(*a, fallback=fb, **k)
    read_page.read = spy
    try: x = run_other.read_one((f, key, (1.0,)))[2]
    finally: read_page.read = real
    return f, key, x, needs_table.count(items)

if __name__ == "__main__":
    out, specs = sys.argv[1], [a.split("=") for a in sys.argv[2:]]; W = int(os.environ.get("W", 4)); glyphs.SIZE_TOL, run_other.TH = ns.TOL, ns.TH; jobs, info = [], {}; run_other.TABLE = {}
    for f, issues in specs:
        D = json.load(open(f)); R = json.load(open(f + ".replies.json")); base = pickle.load(open(f + ".table.pickle", "rb")); d = Path(D["dir"])
        with Pool(W) as p: L = [x for _, x in p.map(labels, pages(d, D["issue"]), chunksize=1)]
        both, ai = ns.names(D, R), ns.names(D, R, False)
        own = [(s, c) for s, c in both if s["enlarged"]]
        T = {"base": base, "own": ns.extended(base, own), "both": ns.extended(base, both), "ai": ns.extended(base, ai), "truth": run_other.extend(read_page.copy(base), L, True, True, read_page.LABELS)}
        info[f"{D['table']}+{D['issue']}"] = {"shapes": len(D["shapes"]), "places": sum(len(s["places"]) for s in D["shapes"] if not s["enlarged"]), "named": {"own": len(own), "both": len(both), "ai": len(ai)}, "usd": round(sum(o["usd"] for o in R.values()), 4),
                                              "broken": sum("broken" in o for o in R.values()), "table": {a: [len(t), sum(e[1] == "?" for e in t)] for a, t in T.items()}}
        for a, t in T.items():
            key = f"{READ}|{D['table']}+{D['issue']}|{a}"; run_other.TABLE[key] = t; jobs += [(pdf, key) for i in issues.split(",") for pdf in pages(d, i)]
    res = {}
    with Pool(W) as p:
        for f, key, x, c in p.imap_unordered(read, jobs):
            _, k, a = key.split("|"); res.setdefault(k, {}).setdefault(Path(f).name[:-12], {})[a] = {**{q: x[q] for q in ("over_char", "short", "truth_chars", "q", "held2", "left", "misread")}, "in_line": c}
            json.dump({"info": info, "pages": res}, open(out, "w"), ensure_ascii=False, separators=(",", ":"))
    for k, P in res.items():
        print(k, info[k])
        for i in sorted({n.split("-p")[0] for n in P}):
            for a in ("base", "own", "both", "ai", "truth"):
                v = [x[a] for n, x in P.items() if n.startswith(i + "-p")]; ch = sum(x["truth_chars"] for x in v)
                print(f"   {i} {a:5s} pages {len(v)} chars {ch} | missing {100 * sum(x['short'] for x in v) / ch:5.2f}% | misread {sum(len(x['misread']) for x in v):3d} | held {sum(x['held2'] for x in v)} | needs_table {needs_table.share([x['in_line'] for x in v]):.2f}%")
    print("finished")
