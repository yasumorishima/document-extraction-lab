"""The standard way to build a table and read pages with it (added 2026-12-23; evaluated in results/standard-2026-12.md).

python standard.py table <table.json> <page>-outline.pdf ...      build a table from these pages (all pages of a first issue)
python standard.py read  <table.json> <page>-outline.pdf ... [--vertical]     read pages; "?" = not in the table; a held page is for a person to look at
Next to each page the table is built from: <page>-truth.json, the characters a person confirmed with their places (samples/make_sample.py and
public/truth_from_text.py write it), and, if the original page is a turned one, <page>-text.pdf.
Threshold: 0.936 with a size tolerance of 1 pixel, the values used for every public report but one. --threshold=auto picks both from the table's own
pages (used for the self-made samples and the population estimates); it can come out far too low on a report whose text layer is not clean.
"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import glyphs, read_page, run_other

def build(pdfs, th=run_other.TH, tol=run_other.TOL):
    """The table with every check of its labels: drawings in a character's box, labels of an impossible size, two shapes in one box."""
    run_other.TH, glyphs.SIZE_TOL = th, tol
    return run_other.extend(read_page.Table(), [run_other.labels_scaled((str(p), 1.0)) for p in pdfs], True, True, read_page.LABELS)

def save(path, table, th, tol):
    json.dump({"threshold": th, "size_tol_px": tol, "one_glyph_per_fill": table.one_per_fill, "bold_only": [i for i, e in enumerate(table) if isinstance(e[0], glyphs.Bold)], "font_sizes": [sorted(table.sizes.get(i, ())) for i in range(len(table))], "entries": [[e[0], e[1], e[2], sorted(e[3]), e[4]] for e in table]}, open(path, "w"), ensure_ascii=False)

def load(path):
    """(table, threshold); sets the size tolerance the table was built with."""
    d = json.load(open(path)); t = read_page.Table([(*b[:6], glyphs.Rows(b[6])), c, n, set(seen), low] for b, c, n, seen, low in d["entries"])
    for i in d.get("bold_only", []): t[i][0] = glyphs.Bold(t[i][0])
    t.sizes = {i: {tuple(x) for x in v} for i, v in enumerate(d.get("font_sizes", [])) if v}
    t.one_per_fill = d["one_glyph_per_fill"]; glyphs.SIZE_TOL = d["size_tol_px"]; return t, d["threshold"]

if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    if len(a) < 3 or a[0] not in ("table", "read"): sys.exit(__doc__)
    if a[0] == "table":
        th, tol = run_other.TH, run_other.TOL
        if "--threshold=auto" in sys.argv: from run_standard import pick; th, tol = pick(a[2:])
        t = build(a[2:], th, tol); save(a[1], t, th, tol)
        print(f"{len(t)} shapes, {sum(e[1] == '?' for e in t)} of them not to be told apart, threshold {th:.4f}")
    else:
        t, th = load(a[1])
        for p in a[2:]:
            i = {}; text, _ = read_page.read(p, t, th, vertical="--vertical" in sys.argv, info=i); held = i["held"] if "--vertical" in sys.argv else i["held2"]
            print(f"== {Path(p).name}{'  (held: a person should look at this page)' if held else ''}\n{text}")
