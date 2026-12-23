"""Is each outlined page the printed page? (added 2026-12-23) Both are rendered by poppler and the ink compared: the share of dark pixels of one that have no
dark pixel of the other within 2 pixels, the larger of the two directions. Over 5% prints OTHER: do not read it nor label from it.
Usage: python check_drawn.py <prepared-dir> <issue> ...     Needs pdftoppm and Pillow. A font that is not embedded is replaced by poppler too, by its own choice,
so such a page shows as OTHER unless both choose the same. False alarms are common (thin strokes, sizes that differ by a pixel): try it on issues known to be good first, and look at the marked pages (2026-12-23).
"""
import glob, subprocess, sys, tempfile
from PIL import Image, ImageChops, ImageFilter
def ink(pdf, k, t):
    subprocess.run(["pdftoppm", "-r", "100", "-gray", "-f", str(k), "-l", str(k), "-singlefile", "-png", pdf, t], check=True, capture_output=True)
    return Image.open(t + ".png").convert("L").point(lambda v: 255 if v < 128 else 0)
d, *issues = sys.argv[1:]
for ym in issues:
    out = []
    for k in range(1, len(glob.glob(f"{d}/{ym}-p*-outline.pdf")) + 1):
        with tempfile.TemporaryDirectory() as t: a, b = ink(f"{d}/{ym}.pdf", k, t + "/a"), ink(f"{d}/{ym}-p{k}-outline.pdf", 1, t + "/b")
        if a.size != b.size: out.append((k, 1.0)); continue
        lost = lambda x, y: ImageChops.subtract(x, y.filter(ImageFilter.MaxFilter(5))).histogram()[255] / max(1, x.histogram()[255])
        out.append((k, max(lost(a, b), lost(b, a))))
    print(ym, "largest difference %.1f%%" % (100 * max(v for _, v in out)), "OTHER", [k for k, v in out if v > 0.05])
