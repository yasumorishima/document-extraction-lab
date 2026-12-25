"""How far do the outlines of the same page differ between two conversions? (added 2026-12-25, results/rounding-2026-12.md)
Usage: python outline_shift.py <a.pdf> <b.pdf>     e.g. the page outlined by Ghostscript with -r720 (default) and with -r7200
Shapes are paired by their order in the page; width and height of each pair are compared, so a different position on the page does not count."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "method"))
import glyphs
def size(f):
    x = [p[0] for s in f for p in s]; y = [p[1] for s in f for p in s]; return max(x) - min(x), max(y) - min(y)
A, B = (glyphs.page_fills(f)[0] for f in sys.argv[1:3])
if len(A) != len(B): sys.exit(f"not comparable: {len(A)} and {len(B)} shapes")
d = [(abs(a[0] - b[0]), abs(a[1] - b[1])) for a, b in zip(map(size, A), map(size, B)) if max(b) <= 40]   # characters, not frames
for i, n in enumerate(("width", "height")): print(f"{n}: {len(d)} shapes, mean difference {sum(v[i] for v in d) / len(d):.3f} pt, largest {max(v[i] for v in d):.3f} pt")
