"""Which issue should the table be built from, and do two help? (added 2026-12-23, results/preregistration-donors-2026-12.md)
The standard reading (read_page.STANDARD) with one table per choice of issues; threshold 0.936, size tolerance 1.
Usage: python run_donors.py <dir> <out.json> <target>:<arm>=<issue+issue..> ...    names as <issue>-p<n>-outline.pdf in <dir>; PAGES=1,2,16 reads only
those pages; ARMS = the arms to read with, default the standard and the same with doubt=6 (`read_page.unvoiced`) (the tables always use every page); W = workers; ITEMS=<dir> keeps what was read. Every page is kept in <out.json> as soon as it is read.
"""
import json, os, re, sys, time
from multiprocessing import Pool
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import glyphs, read_page, run_other
ARMS = os.environ.get("ARMS", "grow+++.s!!!!!,grow+++.s!!!!!!").split(","); assert read_page.STANDARD == dict(beside=2, zoom_parts=True, point=True, doubt=5); run_other.TH, glyphs.SIZE_TOL = 0.936, 1

def pages(d, issue):
    return sorted((str(p) for p in Path(d).glob(f"{issue}-p*-outline.pdf")), key=lambda s: int(re.search(r"-p(\d+)-outline", s)[1]))

def labels(pdf): return pdf, run_other.labels_scaled((pdf, 1.0))

def table(job):
    key, ls = job; return key, run_other.extend(read_page.Table(), ls, True, True, 2)

if __name__ == "__main__":
    d, out, specs = sys.argv[1], sys.argv[2], [re.match(r"(.+?):(.+?)=(.+)", s).groups() for s in sys.argv[3:]]; W = int(os.environ.get("W", 4)); only = os.environ.get("PAGES")
    donors = {i for *_, ds in specs for i in ds.split("+")}; t0 = time.time()
    with Pool(W) as p: L = dict(p.imap_unordered(labels, [f for i in donors for f in pages(d, i)]))
    keys = {ds: ds for *_, ds in specs}
    with Pool(W) as p: T = dict(p.imap_unordered(table, [(k, [L[f] for i in ds.split("+") for f in pages(d, i)]) for k, ds in keys.items()]))
    run_other.TABLE = {f"{a}|{ds}": t for a in ARMS for ds, t in T.items()}; sizes = {ds: [len(t), sum(e[1] == "?" for e in t)] for ds, t in T.items()}
    print("tables", sizes, round(time.time() - t0), "s", flush=True)
    jobs = [(f, f"{a}|{ds}", (1.0,)) for t, _, ds in specs for a in ARMS for f in pages(d, t) if not only or re.search(r"-p(\d+)-outline", f)[1] in only.split(",")]; jobs = list(dict.fromkeys(jobs)); res = {}
    with Pool(W) as p:                                             # forked after TABLE is set
        for f, arm, x in p.imap_unordered(run_other.read_one, jobs):
            res.setdefault(arm, {})[f] = {k: x[k] for k in ("over_char", "short", "truth_chars", "q", "held2", "turn", "left", "misread")}
            json.dump({"tables": sizes, "arms": [list(s) for s in specs], "pages": res}, open(out, "w"), ensure_ascii=False, separators=(",", ":"))
    for t, a, ds, arm in ((*s, arm) for s in specs for arm in ARMS):
        P = [v for k, v in res[f"{arm}|{ds}"].items() if k.startswith(t + "-p")]; c = sum(v["truth_chars"] for v in P)
        print(f"{t} {a:6s} {arm:16s} {ds:42s} pages {len(P):3d} chars {c:6d} | misread {sum(len(v['misread']) for v in P):3d} | over {sum(v['over_char'] for v in P):3d} | missing {100 * sum(v['short'] for v in P) / c:5.2f}% | held {sum(v['held2'] for v in P)}")
