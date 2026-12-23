"""Glyph table + machine learning (ml_knn.py): record, for every glyph of every later page,
what the table read and what the nearest-neighbour reader says (added 2026-12-02).

The arms (table only, ML on "?", ML on "?" when confident, ML alone) are made from these
records by check_ml.py, so one read per page serves every arm and every setting.
Pre-registration: results/preregistration-ml-2026-12.md.

Usage:
  python run_ml.py sample <variants-dir> <prefix> <out-dir> [--vertical]
      months 2026-01..12; table and ML from 2026-01 (threshold as run_method.py)
  python run_ml.py public <prepared-dir> <months, comma-separated> <out-dir> [pages to read, e.g. 1,2,3,4,5]
      table and ML from all pages of the first month (threshold as run_pages.py)
Output per page: <out-dir>/<name>.json = {"text": text with one private-use character per glyph,
  "glyphs": [[table char or null, ml char, d1, d2], ...]} plus <out-dir>/_setup.json.
"""
import glob, json, re, sys, time
from multiprocessing import Pool
from pathlib import Path
here = Path(__file__).parent
sys.path.insert(0, str(here))
import glyphs, read_page, pick_threshold, ml_knn

BASE = 0xF0000

def read_one(job):
    pdf, out_name, vertical = job
    recs = []
    def fb(b, c):
        m, d1, d2 = KNN.classify(b)
        recs.append([c, m, round(d1, 5), round(d2, 5)])
        return chr(BASE + len(recs) - 1)
    t0 = time.time()
    text, _ = read_page.read(pdf, TABLE, TH, vertical=vertical, fallback=fb, **read_page.FIRST)
    json.dump({"text": text, "glyphs": recs, "seconds": round(time.time() - t0, 1)},
              open(OUT / f"{out_name}.json", "w"), ensure_ascii=False)
    return out_name

def setup_sample(d, prefix):
    pdf = d / f"{prefix}-statement-2026-01.pdf"; tr = d / f"{prefix}-truth-2026-01.json"
    th, detail = pick_threshold.pick(pdf, tr)
    table = read_page.build(pdf, tr, th)
    gl, _, _ = read_page.labelled_glyphs(pdf, tr)
    jobs = [(str(d / f"{prefix}-statement-2026-{m:02d}.pdf"), f"{prefix}-2026-{m:02d}") for m in range(2, 13)]
    return th, detail, table, gl, jobs

def setup_public(d, months, want):
    def pages(ym):
        ps = sorted(glob.glob(str(d / f"{ym}-p*-outline.pdf")), key=lambda p: int(re.search(r"-p(\d+)-", p)[1]))
        return [(p, p.replace("-outline.pdf", "-truth.json")) for p in ps]
    # threshold and size tolerance exactly as run_pages.py
    glyphs.SIZE_TOL = 99; reps = {}
    for pdf, tr in pages(months[0]):
        gl, _, _ = read_page.labelled_glyphs(pdf, tr, with_size=True)
        for b, key in gl: reps.setdefault(key, []).append(b)
    tol = max(max(abs(b[4] - bs[0][4]), abs(b[5] - bs[0][5])) for bs in reps.values() for b in bs[1:])
    glyphs.SIZE_TOL = tol
    same = min((glyphs.dice(bs[0], b), k) for k, bs in reps.items() for b in bs[1:])
    keys = list(reps)
    diff = max((glyphs.dice(reps[a][0], reps[b][0]), a, b) for i, a in enumerate(keys) for b in keys[i+1:] if not read_page.same_char(a[0], b[0]))
    th = (same[0] + diff[0]) / 2 if same[0] > diff[0] else same[0] - 0.005
    table = None; gl_all = []
    for pdf, tr in pages(months[0]):
        table = read_page.build(pdf, tr, th, table)
        gl_all += read_page.labelled_glyphs(pdf, tr)[0]
    jobs = [(p, Path(p).name.replace("-outline.pdf", "")) for ym in months[1:] for p, _ in pages(ym)
            if want is None or re.search(r"-p(\d+)-", p)[1] in want]
    return th, {"value": round(th, 4), "size_tol_px": tol}, table, gl_all, jobs

if __name__ == "__main__":
    vertical = "--vertical" in sys.argv; args = [a for a in sys.argv if a != "--vertical"]
    kind, d = args[1], Path(args[2])
    if kind == "sample":
        OUT = Path(args[4]); TH, detail, TABLE, gl, jobs = setup_sample(d, args[3])
    else:
        OUT = Path(args[4]); want = set(args[5].split(",")) if len(args) > 5 else None
        TH, detail, TABLE, gl, jobs = setup_public(d, args[3].split(","), want)
    OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.time(); KNN = ml_knn.KNN(gl)
    json.dump({"threshold": detail, "table_groups": len(TABLE), "train_glyphs": len(gl),
               "train_vectors": len(KNN.y), "train_chars": len(set(KNN.y)), "train_seconds": round(time.time() - t0, 1),
               "size_tol_px": glyphs.SIZE_TOL, "ml": {k: getattr(ml_knn, k) for k in ("GRID", "ASPECT", "AUG", "CAP", "FLIP")}},
              open(OUT / "_setup.json", "w"), ensure_ascii=False, indent=1)
    jobs = [(p, n, vertical) for p, n in jobs if not (OUT / f"{n}.json").exists()]   # a rerun skips finished pages
    with Pool(4) as pool:                     # fork: workers share TABLE, TH, KNN, OUT
        for n in pool.imap_unordered(read_one, jobs): print(n, flush=True)
