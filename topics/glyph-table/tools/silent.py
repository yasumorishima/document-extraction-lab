"""Characters left out without a "?" (added 2026-12-24, results/preregistration-bold-2026-12.md): characters of the truth with no shape of the reading, read
or "?", on them. The other measures do not show them: "missing" counts them together with "?".
Usage: python silent.py <dir of the pages> <dir of the pickles kept by ITEMS=<dir> run_donors.py> [issue ..]     prints one line per issue and the pages with the most
"""
import json, pickle, re, sys
from collections import Counter
from pathlib import Path

def silent(d, f):
    items, info = pickle.load(open(f, "rb")); n = re.match(r"(.+?-p\d+)grow", f.name)[1]
    boxes = [c for l in json.load(open(Path(d) / f"{n}-truth.json"))["lines"] for c in l["chars"] if c[0].strip()]
    w, h = [float(v) for v in re.search(rb"/MediaBox\s*\[\s*[-\d.]+\s+[-\d.]+\s+([-\d.]+)\s+([-\d.]+)", (Path(d) / f"{n}-outline.pdf").read_bytes()).groups()]
    dx, dy = {0: (0, 0), 90: (0, w), 180: (w, h), 270: (h, 0)}[info["turn"]]; z = info["scale"]; cells = {}
    for b, _ in items:
        b = [b[0] / z + dx, b[1] / z + dy, b[2] / z + dx, b[3] / z + dy]
        for gx in range(int(b[0] // 20), int(b[2] // 20) + 1):
            for gy in range(int(b[1] // 20), int(b[3] // 20) + 1): cells.setdefault((gx, gy), []).append(b)
    def covered(c):
        x0, x1, y0, y1 = c[1], c[1] + c[2], c[3] - 0.35 * c[4], c[3] + c[4]
        return any(x0 < (b[0] + b[2]) / 2 < x1 and y0 < (b[1] + b[3]) / 2 < y1 or b[0] < (x0 + x1) / 2 < b[2] and b[1] < c[3] + 0.3 * c[4] < b[3] and b[3] - b[1] < 3 * c[4]
                   for gx in range(int(x0 // 20), int(x1 // 20) + 1) for gy in range(int(y0 // 20), int(y1 // 20) + 1) for b in cells.get((gx, gy), ()))
    lost = [c[0] for c in boxes if not covered(c)]; return n, len(boxes), lost

if __name__ == "__main__":
    by = {}
    for f in sorted(Path(sys.argv[2]).glob("*.pickle")):
        n, k, lost = silent(sys.argv[1], f); i = n.rsplit("-p", 1)[0]
        if len(sys.argv) < 4 or i in sys.argv[3:]: by.setdefault(i, []).append((n, k, lost))
    for i, P in sorted(by.items()):
        c, s = sum(k for _, k, _ in P), sum(len(l) for *_, l in P)
        print(f"{i}: {s} of {c} characters without any shape ({100 * s / c:.2f}%)", {n.rsplit('-', 1)[1]: len(l) for n, _, l in P if len(l) > 5}, "".join(x for x, _ in sum((Counter(l) for *_, l in P), Counter()).most_common(12)))
