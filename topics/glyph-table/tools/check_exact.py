"""Does the comparison hide a misread? (added 2026-12-24, results/conversions-2026-12.md)
Characters are compared without the difference of full and half width. NFKC, used for that before, also makes ① 1, ㎡ m2 and Ⅰ I. This counts, in stored readings, the
glyphs that only NFKC calls right, and then puts such errors in on purpose and counts how many run_other.printed finds.
Usage: python check_exact.py <prepared dir> <dir of the ITEMS pickles> [...]      pairs of directories; pages that were turned are left out
"""
import glob, json, pickle, re, sys
from collections import Counter
from multiprocessing import Pool
from pathlib import Path
M = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(M / "method"), str(M / "tools")]
import run_other
from read_page import width_free
from run_checked import nf
SWAP = {"①": "1", "②": "2", "③": "3", "④": "4", "⑤": "5", "Ⅰ": "I", "Ⅱ": "II", "㎡": "m2", "⑴": "(1)", "…": "..."}

def page(job):
    d, f = job; n = re.match(r"(.+?-p\d+)", Path(f).name)[1]; items, info = pickle.load(open(f, "rb"))
    if info["turn"] or not (t := Path(d) / f"{n}-truth.json").exists(): return None
    z = info["scale"]; rows = {}
    for c in (c for l in json.load(open(t))["lines"] for c in l["chars"]): rows.setdefault(int(c[3] // 40), []).append(c)
    near = lambda b: [c for k in (-2, -1, 0, 1) for c in rows.get(int((b[1] + b[3]) / 80) + k, ()) if c[1] - c[4] <= (b[0] + b[2]) / 2 <= c[1] + c[2] + c[4]]      # only the lines around: printed() compares with every box it is given
    new = lambda b, ch: run_other.printed(near(b), b, ch); read = [([v / z for v in b[:4]], c) for b, c in items if c]
    def old(b, ch): cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2; return any(nf(c) == nf(ch) and x - 0.1 * s <= cx <= x + a + 0.1 * s and y - 0.35 * s <= cy <= y + s for c, x, a, y, s, *_ in near(b))
    hidden = Counter(c for b, c in read if old(b, c) and not new(b, c)); put = [(b, SWAP[c]) for b, c in read if c in SWAP and new(b, c)]
    return len(read), hidden, len(put), sum(not new(b, c) for b, c in put), sum(not old(b, c) for b, c in put)

if __name__ == "__main__":
    jobs = [(d, f) for d, i in zip(sys.argv[1::2], sys.argv[2::2]) for f in sorted(glob.glob(f"{i}/*.pickle"))]
    with Pool(4) as p: R = [r for r in p.map(page, jobs, chunksize=4) if r]
    print("readings", len(R), "of", len(jobs), "glyphs", sum(r[0] for r in R), "| right only by NFKC:", dict(sum((r[1] for r in R), Counter())), "| errors put in", sum(r[2] for r in R), "found", sum(r[3] for r in R), "found by the comparison before", sum(r[4] for r in R))
