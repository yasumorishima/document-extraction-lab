"""Misreads of pages that were judged tilted, with the places turned back first (added 2026-12-25, results/dpi-2026-12.md).
Usage: python misread_tilted.py <prepared dir> <items dir> [page ...]     items: what run_other.read_one writes when ITEMS is set
read() straightens a tilted page and reports places in the straightened frame; the truth is in the frame of the page as it is."""
import glob, json, math, pickle, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "method"))
import read_page, run_other

def misreads(items, tilt, boxes):
    """[(character read, place on the page)] of the glyphs that are not what is printed there"""
    c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt)); out = []
    for b, ch in items:
        if ch is None: continue
        x, y = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2; dx, dy = c * x - s * y - x, s * x + c * y - y
        q = [b[0] + dx, b[1] + dy, b[2] + dx, b[3] + dy]
        if not run_other.printed(boxes, q, ch): out.append((ch, [round(v, 1) for v in q]))
    return out

if __name__ == "__main__":
    d, items = sys.argv[1:3]
    for f in sorted(glob.glob(f"{items}/*.pickle")):
        page = Path(f).name.split("grow")[0].split("once")[0]
        if sys.argv[3:] and page not in sys.argv[3:]: continue
        got, info = pickle.load(open(f, "rb")); tilt = info.get("skew") or 0
        if abs(tilt) <= read_page.SKEW_MIN_DEG or info.get("turn"): continue
        boxes = [x for l in json.load(open(f"{d}/{page}-truth.json"))["lines"] for x in l["chars"]]
        print(page, f"tilt {tilt}: {len(misreads(got, 0, boxes))} flagged as reported, {len(m := misreads(got, tilt, boxes))} with the places turned back", m[:20])
