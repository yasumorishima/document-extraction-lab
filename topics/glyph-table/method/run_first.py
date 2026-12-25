"""How well are issues read with a first table made by AI alone (first_table.py)? (added 2026-12-24, results/preregistration-first-2026-12.md)
Usage: python run_first.py <out.json> <shapes.json>=<issue,issue..> ...    reads the issues (files in the shapes file's <dir>) with three tables:
  ai = names with a second support, the others "?" (the method); alike = every name Haiku gave alike at all places; truth = names from the first issue's text layer.
W = workers; MORE=! read with doubt=8 while the standard was doubt=7 (until round 6); the standard contains it now, so leave MORE out. Every page is kept in <out.json> as soon as it is read.
"""
import json, os, sys
from multiprocessing import Pool
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import glyphs, needs_table, read_page, run_other, first_table as ft, name_shapes as ns
from run_donors import pages, labels
from run_names import READ, read
ARMS = os.environ.get("ARMS", "ai,alike,truth").split(",")

def tables(f, W):
    D = json.load(open(f)); P, S, Z, U, V, O = (json.load(open(f + e)) if os.path.exists(f + e) else {} for e in (".replies.json", ".single.json", ".second.json", ".turned.json", ".third.json", ".other.json")); d = Path(D["dir"])
    with Pool(W) as p: L = [x for _, x in p.map(labels, pages(d, D["issue"]), chunksize=1)]
    n = {"ai": ft.names(D, P, S, Z, turned=U, third=V, other=O), "alike": ft.names(D, P)}
    T = {**{a: ft.table(v) for a, v in n.items()}, "truth": run_other.extend(read_page.Table(), L, True, True, read_page.LABELS)}
    usd = {k: round(sum(o["usd"] for o in v.values()), 4) for k, v in (("places", P), ("single", S), ("second", Z), ("turned", U), ("third", V), ("other", O))}
    return D, T, {"shapes": len(D["shapes"]), "asked": {"places": len(P), "single": len(S), "second": len(Z)}, "broken": sum("broken" in o for v in (P, S, Z) for o in v.values()), "usd": usd,
                  "named": {a: sum(c != "?" for _, c in v) for a, v in n.items()}, "table": {a: [len(t), sum(e[1] == "?" for e in t)] for a, t in T.items()}}

if __name__ == "__main__":
    out, specs = sys.argv[1], [a.split("=") for a in sys.argv[2:]]; W = int(os.environ.get("W", 4)); glyphs.SIZE_TOL, run_other.TH = ns.TOL, ns.TH; run_other.TABLE = {}; jobs, info, res = [], {}, {}
    for f, issues in specs:
        D, T, i = tables(f, W); info[D["issue"]] = i
        for a, t in ((a, T[a]) for a in ARMS):
            key = f"{READ}{os.environ.get('MORE', '')}|{D['issue']}|{a}"; run_other.TABLE[key] = t; jobs += [(pdf, key) for i in issues.split(",") for pdf in pages(D["dir"], i)]
    with Pool(W) as p:
        for f, key, x, c in p.imap_unordered(read, jobs):
            _, k, a = key.split("|"); res.setdefault(k, {}).setdefault(Path(f).name[:-12], {})[a] = {**{q: x[q] for q in ("over_char", "short", "truth_chars", "q", "held2", "left", "misread")}, "in_line": c}
            json.dump({"info": info, "pages": res}, open(out, "w"), ensure_ascii=False, separators=(",", ":"))
    for k, P in res.items():
        print(k, info[k])
        for i in sorted({n.split("-p")[0] for n in P}):
            for a in ARMS:
                v = [x[a] for n, x in P.items() if n.startswith(i + "-p")]; ch = sum(x["truth_chars"] for x in v)
                print(f"   {i} {a:5s} pages {len(v)} chars {ch} | missing {100 * sum(x['short'] for x in v) / ch:5.2f}% | misread {sum(len(x['misread']) for x in v):3d} | held {sum(x['held2'] for x in v)} | needs_table {needs_table.share([x['in_line'] for x in v]):.2f}%")
    print("finished")
