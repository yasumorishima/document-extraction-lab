"""Round 2 records (added 2026-12-02): as run_ml.py, with ml_knn2 at several BETA values.
Pre-registration: results/preregistration-ml2-2026-12.md.

NON shapes: the first month read with its own table (same threshold); every glyph it leaves "?"
that no table group reaches at the threshold.
Usage: as run_ml.py (sample / public), same arguments.
Output per page: {"text": ..., "glyphs": [[table char or null, {beta: [ml char, d1, d2]}], ...]}.
"""
import glob, json, re, sys, time
from multiprocessing import Pool
from pathlib import Path
here = Path(__file__).parent
sys.path.insert(0, str(here))
import glyphs, read_page, run_ml, ml_knn2

BETAS = (0.0, 0.5, 1.0, 2.0)
BASE = 0xF0000

def unknowns(pdf, table, th, vertical):
    got = []
    def fb(b, c):
        # NON = no table group reaches the threshold at all (so not a confirmed character, and not a
        # look-alike group the table marked ambiguous)
        if c is None and read_page.nearest(table, b)[0] < th: got.append(b)
        return "x"
    read_page.read(pdf, table, th, vertical=vertical, fallback=fb, **read_page.FIRST)
    return got

def read_one(job):
    pdf, name, vertical = job
    items = []
    def fb(b, c):
        items.append((b, c)); return chr(BASE + len(items) - 1)
    t0 = time.time()
    text, _ = read_page.read(pdf, TABLE, TH, vertical=vertical, fallback=fb, **read_page.FIRST)
    res = {beta: m.classify_many([b for b, _ in items]) for beta, m in MODELS.items()}
    recs = [[c, {str(beta): [res[beta][i][0], round(res[beta][i][1], 5), round(res[beta][i][2], 5)] for beta in MODELS}]
            for i, (_, c) in enumerate(items)]
    json.dump({"text": text, "glyphs": recs, "seconds": round(time.time() - t0, 1)}, open(OUT / f"{name}.json", "w"), ensure_ascii=False)
    return name

if __name__ == "__main__":
    vertical = "--vertical" in sys.argv; args = [a for a in sys.argv if a != "--vertical"]
    kind, d = args[1], Path(args[2])
    if kind == "sample":
        OUT = Path(args[4]); TH, detail, TABLE, gl, jobs = run_ml.setup_sample(d, args[3])
        first = [str(d / f"{args[3]}-statement-2026-01.pdf")]
    else:
        OUT = Path(args[4]); want = set(args[5].split(",")) if len(args) > 5 else None
        months = args[3].split(",")
        TH, detail, TABLE, gl, jobs = run_ml.setup_public(d, months, want)
        first = sorted(glob.glob(str(d / f"{months[0]}-p*-outline.pdf")))
    OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    negs = [b for p in first for b in unknowns(p, read_page.copy(TABLE), TH, vertical)]
    MODELS = {beta: ml_knn2.KNN2(gl, negs, beta) for beta in BETAS}
    json.dump({"threshold": detail, "table_groups": len(TABLE), "train_glyphs": len(gl), "non_shapes": len(negs),
               "train_vectors": len(MODELS[0.0].y), "train_seconds": round(time.time() - t0, 1), "betas": BETAS,
               "ml": {k: getattr(ml_knn2, k) for k in ("GRID", "ASPECT", "AUG", "CAP", "FLIP", "NEGCAP")}},
              open(OUT / "_setup.json", "w"), ensure_ascii=False, indent=1)
    jobs = [(p, n, vertical) for p, n in jobs if not (OUT / f"{n}.json").exists()]
    with Pool(4) as pool:
        for n in pool.imap_unordered(read_one, jobs): print(n, flush=True)
