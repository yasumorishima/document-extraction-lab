"""Does last year's special issue in the table help to read this year's? (added 2026-12-23, results/preregistration-long-2026-12.md)
Usage: python run_long.py <prepared-dir> <out.json> <issue to read> --base=<issue>,<issue>.. --extra=<issue>[,<issue>..]
Tables: base = the glyphs of the ordinary issues in --base; +extra = the same and those of the special issues in --extra. Labels come from the text
layer, without those of an impossible size (run_other.strangers). An issue can be limited to some of its
pages (issue:3-11+16). Reading: read(beside=2, zoom_parts=True), arm "+++" of run_other.py, unchanged.
CACHE=<dir> keeps every page's reading, so that a stopped run continues.
"""
import json, os, re, sys, time
from multiprocessing import Pool
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import read_page, run_other

def chosen(d, spec):
    ym, _, ks = spec.partition(":"); ps = run_other.pages(d, ym)
    if not ks: return ps
    keep = {k for part in ks.split("+") for a, _, b in [part.partition("-")] for k in range(int(a), int(b or a) + 1)}
    return [p for p in ps if int(re.search(r"-p(\d+)-", p)[1]) in keep]
def label(p): return run_other.labels_scaled((p, 1.0))
def one(job):
    pdf, arm, target, scales = job; f = os.environ.get("CACHE") and Path(os.environ["CACHE"]) / f"{Path(pdf).name[:-12]}{arm}.json"
    if f and f.exists(): return tuple(json.load(open(f)))
    r = run_other.read_one((pdf, arm, scales))
    if f: Path(str(f) + ".tmp").write_text(json.dumps(r, ensure_ascii=False)); os.replace(str(f) + ".tmp", f)
    return r

if __name__ == "__main__":
    opt = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--")); d, out, target = [a for a in sys.argv[1:] if not a.startswith("--")]
    d = Path(d); base, extra = opt["base"].split(","), opt["extra"].split(","); W = int(os.environ.get("W", 4)); t0 = time.time()
    tables = {}; t = read_page.Table()
    for group, arm in ((base, "base+++"), (extra, "extra+++")):
        for ym in group:
            with Pool(W) as p: run_other.extend(t, p.map(label, chosen(d, ym), chunksize=1), True, True)
        tables[arm] = read_page.copy(t)
    run_other.TABLE = tables; H = run_other.height(run_other.pages(d, base[0])[0]); res = {"target": target, "base": base, "extra": extra, "table": {a: len(x) for a, x in tables.items()}, "pages": {}}
    jobs = [(p, a, target, (1.0,) if abs(H / run_other.height(p) - 1) < 0.005 else (1.0, H / run_other.height(p))) for p in run_other.pages(d, target) for a in tables]
    with Pool(W) as p:
        for n, a, r in p.imap(one, jobs, chunksize=1): res["pages"].setdefault(n, {})[a] = r
    json.dump(res, open(out, "w"), ensure_ascii=False, separators=(",", ":"))
    for a in tables:
        q = [p[a] for p in res["pages"].values()]; c = sum(x["truth_chars"] for x in q)
        print(target, a, "table", res["table"][a], "chars", c, "misread", sum(len(x["misread"]) for x in q), "missing %.1f%%" % (100 * sum(x["short"] for x in q) / c), "held", sum(x["held2"] for x in q), "of", len(q), round(time.time() - t0), "s", flush=True)
