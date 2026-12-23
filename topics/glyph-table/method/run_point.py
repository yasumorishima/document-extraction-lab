"""Decimal points between digits: the same pages with and without read(point=True) (added 2026-12-23, results/preregistration-point-2026-12.md)
Usage: python run_point.py <prepared-dir> <out.json> <table issue> <issue> ...   (oldest first; issue:3-11+16 = only these pages)
Arms: grow+++ of run_other.py (the table grows with every issue read), and "grow+++." = the same with point=True. The table is the same for both.
ARMS="grow+++ grow+++. grow+++.!" adds the arm with doubt=True (results/preregistration-doubt-2026-12.md); grow+++, grow+++. or grow+++.! must be among them.
Arm "grow+++.s!!" (results/preregistration-three-2026-12.md): doubt=2, no enlargement of a page as a whole, and its own table without the shapes `rivals` throws out.
CACHE=<dir> keeps every page's reading, so that a stopped run continues; use a new one for another list of issues.
"""
import json, os, sys, time
from multiprocessing import Pool
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import read_page, run_other
from run_long import chosen, label
ARMS = tuple(os.environ.get("ARMS", "grow+++ grow+++.").split())

def one(job):
    f = os.environ.get("CACHE") and Path(os.environ["CACHE"]) / f"{Path(job[0]).name[:-12]}{job[1]}.json"
    if f and f.exists(): return tuple(json.load(open(f)))
    r = run_other.read_one(job)
    if f: Path(str(f) + ".tmp").write_text(json.dumps(r, ensure_ascii=False)); os.replace(str(f) + ".tmp", f)
    return r

if __name__ == "__main__":
    d, out, issues = Path(sys.argv[1]), sys.argv[2], sys.argv[3:]; W = int(os.environ.get("W", 4)); t0 = time.time(); H = run_other.height(chosen(d, issues[0])[0])
    with Pool(W) as p: L = p.map(label, chosen(d, issues[0]), chunksize=1)
    t = run_other.extend(read_page.Table(), L, True, True); t2 = run_other.extend(read_page.Table(), L, True, True, True) if any("!!" in a for a in ARMS) else t
    res = {"table_issue": issues[0], "issues": {}}
    for ym in issues[1:]:
        ps = chosen(d, ym); run_other.TABLE = {a: t2 if "!!" in a else t for a in ARMS}
        jobs = [(p, a, (1.0,) if abs(H / run_other.height(p) - 1) < 0.005 else (1.0, H / run_other.height(p)) if "s" not in a else (1.0,)) for p in ps for a in ARMS]
        with Pool(W) as p: rows = p.map(one, jobs, chunksize=1); lab = p.map(run_other.labels_scaled, [(q, next(r["scale"] for n, a, r in rows if n == Path(q).name[:-12])) for q in ps], chunksize=1)
        r = {"table": len(t), "pages": {}, "wrong": {}}
        for n, a, x in rows: r["wrong"].setdefault(a, []).extend([n, *w] for w in x.pop("wrong")); r["pages"].setdefault(n, {})[a] = x
        fine = lambda ls: [l for l, q in zip(ls, ps) if not run_other.broken(r, Path(q).name[:-12])]; run_other.extend(t, fine(lab), True, True)
        if t2 is not t:
            own = {n: x["scale"] for n, a, x in rows if "!!" in a}; same = all(own[n] == x["scale"] for n, a, x in rows)
            with Pool(W) as p: lab2 = lab if same else p.map(run_other.labels_scaled, [(q, own[Path(q).name[:-12]]) for q in ps], chunksize=1)
            run_other.extend(t2, fine(lab2), True, True, True)
        res["issues"][ym] = r; json.dump(res, open(out, "w"), ensure_ascii=False, separators=(",", ":"))
        for a in ARMS:
            q = [p[a] for p in r["pages"].values()]; c = sum(x["truth_chars"] for x in q)
            print(ym, a, "chars", c, "misread", sum(len(x["misread"]) for x in q), "missing", sum(x["short"] for x in q), "%.1f%%" % (100 * sum(x["short"] for x in q) / c), "held", sum(x["held2"] for x in q), "of", len(q), "points", sum(x["points"] for x in q), "unread .", sum(x["left"].get(".", 0) for x in q), round(time.time() - t0), "s", flush=True)
