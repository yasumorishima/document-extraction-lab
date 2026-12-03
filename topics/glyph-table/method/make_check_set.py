"""Build the check set for a person checking ML suggestions (added 2026-12-03).
Pre-registration: results/preregistration-ml-check-2026-12.md.

Reads the public pages again with the table (same setup as run_ml.py) only to get each glyph's position,
checks that the table's answers match the stored round-2 record glyph for glyph, labels each glyph from
the truth by position, draws the pre-registered sample and renders one crop per item.
Usage: python make_check_set.py <jinsui dir> <round-2 records dir> <out dir> [seed] [key.json of an earlier set to exclude]
(Set B, 2026-12-03: seed 20261204, set A excluded, box margin 1px instead of 3px.)
Writes <out>/items.json (what the page shows: id, kind, suggestion, image file), <out>/key.json (answer
key, kept out of the page), <out>/pool.json (counts) and <out>/img/<id>.png.
"""
import json, random, re, subprocess, sys, unicodedata
from pathlib import Path
here = Path(__file__).parent
sys.path.insert(0, str(here))
import read_page, run_ml, ml_knn2

SEED = 20261203
MONTHS = "202512,202606,202607,202608,202609,202610,202611"
BETA = "2.0"
DPI = 200

def truth_char(boxes, b):
    cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
    hit = [ch for ch, x, adv, y, size, *_ in boxes if x <= cx <= x + adv and y - 0.35 * size <= cy <= y + size]
    return hit[0] if len(hit) == 1 else None

def nfkc(s): return unicodedata.normalize("NFKC", s)

if __name__ == "__main__":
    d, rec_dir, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    (out / "img").mkdir(parents=True, exist_ok=True)
    th, _, table, _, jobs = run_ml.setup_public(d, MONTHS.split(","), {"1", "2", "3", "4", "5"})
    pool, typed_pool, info_all = [], [], {}
    for pdf, name in jobs:
        rec = json.load(open(rec_dir / f"{name}.json"))
        got = []
        info = {}
        read_page.read(pdf, table, th, info=info, fallback=lambda b, c: got.append((b[:4], c)) or "x")
        info_all[name] = info
        assert [c for _, c in got] == [g[0] for g in rec["glyphs"]], name   # same reading as the record
        boxes = [c for l in json.load(open(d / f"{name}-truth.json"))["lines"] for c in l["chars"]]
        for i, ((bb, t), g) in enumerate(zip(got, rec["glyphs"])):
            if t is not None: continue
            m = g[1][BETA][0]
            tc = truth_char(boxes, bb)
            item = {"page": name, "glyph": i, "bbox": [round(v, 2) for v in bb], "truth": tc}
            if m != ml_knn2.NON:
                pool.append({**item, "suggestion": m, "right": tc is not None and nfkc(m) == nfkc(tc)})
            if tc is not None: typed_pool.append(item)
    seed = int(sys.argv[4]) if len(sys.argv) > 4 else SEED
    margin = 1 if len(sys.argv) > 5 else 3
    if len(sys.argv) > 5:
        seen = {(k["page"], k["glyph"]) for k in json.load(open(sys.argv[5]))}
        pool = [p for p in pool if (p["page"], p["glyph"]) not in seen]
        typed_pool = [t for t in typed_pool if (t["page"], t["glyph"]) not in seen]
    rng = random.Random(seed)
    right = [p for p in pool if p["right"]]; wrong = [p for p in pool if not p["right"]]
    pick = rng.sample(right, 32) + rng.sample(wrong, min(8, len(wrong)))
    used = {(p["page"], p["glyph"]) for p in pick}
    typed = rng.sample([t for t in typed_pool if (t["page"], t["glyph"]) not in used], 20)
    items = [{**p, "kind": "suggest"} for p in pick] + [{**t, "kind": "type"} for t in typed]
    rng.shuffle(items)
    heights = {}
    shown, key = [], []
    for n, it in enumerate(items, 1):
        iid = f"q{n:02d}"; pdf = d / f"{it['page']}-outline.pdf"
        if it["page"] not in heights:
            h = re.search(r"Page size:\s+[\d.]+ x ([\d.]+)", subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True).stdout)
            heights[it["page"]] = float(h[1])
        H = heights[it["page"]]; x0, y0, x1, y1 = it["bbox"]; s = DPI / 72
        # crop: the line around the glyph (90pt either side, 14pt above and below)
        cx0, cx1 = max(0, x0 - 90), x1 + 90; cy0, cy1 = max(0, H - y1 - 14), H - y0 + 14
        subprocess.run(["pdftoppm", "-png", "-r", str(DPI), "-f", "1", "-l", "1", "-singlefile",
                        "-x", str(int(cx0 * s)), "-y", str(int(cy0 * s)), "-W", str(int((cx1 - cx0) * s)),
                        "-H", str(int((cy1 - cy0) * s)), str(pdf), str(out / "img" / iid)], check=True)
        box = [round((x0 - cx0) * s) - margin, round((H - y1 - cy0) * s) - margin, round((x1 - x0) * s) + 2 * margin, round((y1 - y0) * s) + 2 * margin]
        shown.append({"id": iid, "kind": it["kind"], "suggestion": it.get("suggestion"), "img": f"img/{iid}.png", "box": box})
        key.append({"id": iid, **it})
    json.dump(shown, open(out / "items.json", "w"), ensure_ascii=False, indent=1)
    json.dump(key, open(out / "key.json", "w"), ensure_ascii=False, indent=1)
    json.dump({"seed": seed, "beta": BETA, "pages": len(jobs), "suggestions": len(pool), "right": len(right),
               "wrong": len(wrong), "wrong_not_a_character": sum(p["truth"] is None for p in wrong),
               "typed_pool": len(typed_pool), "read_info": info_all}, open(out / "pool.json", "w"), ensure_ascii=False, indent=1)
    print(len(pool), len(right), len(wrong), len(typed_pool))
