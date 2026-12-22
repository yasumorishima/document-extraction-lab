"""The table on other public reports, issue by issue (added 2026-12-22).
Pre-registration: results/preregistration-other-2026-12.md.
Usage: python run_other.py <prepared-dir> <out.json> <issue 1> <issue 2> ...     (issue = file prefix, oldest first, e.g. geppo-202605)
The table is built from issue 1; every later issue is read. No setting is chosen per report: TH and TOL are the values of the population report.
Arms: once = the table of issue 1. plain = once, without undoing a change of paper size. grow = after each issue is read, its glyphs are confirmed
(here from the text layer) and added, so issue n is read with a table from issues 1 .. n-1.
"""
import glob, json, re, sys, time
from collections import Counter
from multiprocessing import Pool
from pathlib import Path
here = Path(__file__).parent
sys.path.insert(0, str(here)); sys.path.insert(0, str(here.parent / "tools"))
import glyphs, read_page
from run_checked import nf
TH, TOL = 0.936, 1
glyphs.SIZE_TOL = TOL

def height(pdf):
    m = re.search(rb"/MediaBox\s*\[\s*([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)", open(pdf, "rb").read()); a = [float(x) for x in m.groups()]
    return max(a[2] - a[0], a[3] - a[1])

def pages(d, issue): return sorted(glob.glob(str(d / f"{issue}-p*-outline.pdf")), key=lambda p: int(re.search(r"-p(\d+)-", p)[1]))
def upright(pdf):
    """Ghostscript turns a sideways page upright (/Rotate) only when it still has text, so the outlined page has to be turned the same way for its
    truth to fit. Used for labelling the table's own pages (a person would turn the page too) and for scoring, never for reading."""
    return None if glyphs.shown(pdf) else glyphs.shown(pdf.replace("-outline.pdf", "-text.pdf"))
def seen(pdf, z):
    m = upright(pdf); fills = PAGE_FILLS(pdf)[0]
    if m: a, b, c, d, e, f = m; fills = [_same(fl, ([(a*x + c*y + e, b*x + d*y + f) for x, y in s] for s in fl)) for fl in fills]
    return fills if z == 1.0 else read_page.enlarge(fills, z)
def _same(fl, subs): g = glyphs.Fill(subs); g.evenodd = fl.evenodd; return g
PAGE_FILLS = glyphs.page_fills

def labels_scaled(job):
    """labelled_glyphs of a page enlarged by z: the outlines and the truth boxes are both enlarged."""
    pdf, z = job
    import tempfile
    t = json.load(open(pdf.replace("-outline.pdf", "-truth.json")))
    for l in t["lines"]:
        for c in l["chars"]: c[1] *= z; c[2] *= z; c[3] *= z; c[4] *= z
    old = glyphs.page_fills; glyphs.page_fills = lambda p: (seen(p, z), 0)
    try:
        with tempfile.NamedTemporaryFile("w", suffix=".json") as f:
            json.dump(t, f); f.flush(); gl, stray, per = read_page.labelled_glyphs(pdf, f.name)
    finally: glyphs.page_fills = old
    return gl, per

def extend(table, labelled):
    for gl, per in labelled:
        if per and max(per) > 1: table.one_per_fill = False
        for b, c in gl: read_page.add(table, b, c, TH, bars=True)
    return table

def read_one(job):
    from score_text import bag
    from make_check_set import truth_char
    pdf, arm, scales = job; tr = pdf.replace("-outline.pdf", "-truth.json"); items = []; info = {}
    def fb(b, c): items.append((b[:4], c)); return c or "?"
    text, _ = read_page.read(pdf, TABLE[arm], TH, info=info, fallback=fb, scales=scales)
    b = bag(text, tr, nfkc=True, loose=True)
    boxes = [x for l in json.load(open(tr))["lines"] for x in l["chars"]]; z = info["scale"]; wrong = []; blank = Counter(); left = Counter()
    w, h = [float(v) for v in re.search(rb"/MediaBox\s*\[\s*[-\d.]+\s+[-\d.]+\s+([-\d.]+)\s+([-\d.]+)", open(pdf, "rb").read()).groups()]
    dx, dy = {0: (0, 0), 90: (0, w), 180: (w, h), 270: (h, 0)}[info["turn"]]     # read() turns about the origin
    for bx, ch in items:
        bx = [bx[0] / z + dx, bx[1] / z + dy, bx[2] / z + dx, bx[3] / z + dy]; t = truth_char(boxes, bx)
        if ch is None: blank["not a character" if t is None else "character"] += 1; left[t] += t is not None
        elif t is None or nf(t) != nf(ch): wrong.append([ch, t, [round(v, 2) for v in bx]])
    return Path(pdf).name[:-12], arm, {"over": b["over"], "q": b["unassigned"], "short": b["short"], "truth_chars": b["truth_chars"], "glyphs": len(items),
        "q_character": blank["character"], "q_not_character": blank["not a character"],
        "held": info["held"], "turn": info["turn"], "skew": info["skew"], "scale": z, "left": dict(left.most_common(40)), "wrong": wrong}

if __name__ == "__main__":
    d, out, issues = Path(sys.argv[1]), sys.argv[2], sys.argv[3:]; t0 = time.time(); W = 4
    H = height(pages(d, issues[0])[0])
    with Pool(W) as p: lab = p.map(labels_scaled, [(x, 1.0) for x in pages(d, issues[0])], chunksize=1)
    base = extend(read_page.Table(), lab); TABLE = {"once": base, "plain": base, "grow": read_page.copy(base)}
    res = {"threshold": TH, "size_tol_px": TOL, "first": issues[0], "table": len(base), "table_ambiguous": ["".join(sorted(e[3])) for e in base if e[1] == "?"],
           "first_glyphs": sum(len(g) for g, _ in lab), "issues": {}}
    for ym in issues[1:]:
        ps = pages(d, ym); jobs = []; sc = {p: (1.0,) if abs(H / height(p) - 1) < 0.005 else (1.0, H / height(p)) for p in ps}
        for p in ps:
            jobs.append((p, "once", sc[p]))
            if len(sc[p]) > 1: jobs.append((p, "plain", (1.0,)))
            if ym != issues[1]: jobs.append((p, "grow", sc[p]))
        with Pool(W) as pool:
            rows = pool.map(read_one, jobs, chunksize=1)
            zs = {n: r["scale"] for n, a, r in rows if a == "once"}
            lab = pool.map(labels_scaled, [(p, max(sc[p], key=lambda z: abs(round(z, 4) - zs[Path(p).name[:-12]]) < 1e-9)) for p in ps], chunksize=1)
        r = {"pages": {}, "arms": {}, "wrong": {}}
        for n, a, x in rows:
            r["wrong"].setdefault(a, []).extend([[n, *w] for w in x.pop("wrong")]); r["pages"].setdefault(n, {})[a] = x
        for a in ("once", "plain", "grow"):                             # where an arm is the same reading as "once", it is not read twice
            x = [v.get(a, v["once"]) for v in r["pages"].values()]; r["arms"][a] = {k: sum(y[k] for y in x) for k in ("over", "q", "short", "truth_chars", "glyphs", "q_character", "q_not_character", "held")}
            r["arms"][a]["wrong_by_position"] = sum(len([w for w in r["wrong"].get(a if a in v else "once", []) if w[0] == n]) for n, v in r["pages"].items())
        n0 = len(TABLE["grow"]); extend(TABLE["grow"], lab); r["new_shapes"] = len(TABLE["grow"]) - n0; r["scales"] = sorted(set(zs.values())); res["issues"][ym] = r
        json.dump(res, open(out, "w"), ensure_ascii=False, indent=1)
        print(ym, "scale", r["scales"], "new shapes", r["new_shapes"], {a: {k: v[k] for k in ("over", "wrong_by_position", "q_character", "q_not_character", "held")} for a, v in r["arms"].items()}, "chars", r["arms"]["once"]["truth_chars"], round(time.time() - t0), "s", flush=True)
        print("   once wrong", Counter(f"{w[2]}→{w[1]}" for w in r["wrong"].get("once", [])).most_common(15), flush=True)
    print("table", len(base), "ambiguous", res["table_ambiguous"][:30])
