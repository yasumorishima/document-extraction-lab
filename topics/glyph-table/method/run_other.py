"""The table on other public reports, issue by issue (added 2026-12-22).
Pre-registration: results/preregistration-other-2026-12.md (and preregistration-dots-2026-12.md for --beside).
Usage: python run_other.py <prepared-dir> <out.json> <issue 1> <issue 2> ...     (issue = file prefix, oldest first, e.g. geppo-202605)
The table is built from issue 1; every later issue is read. No setting is chosen per report: TH and TOL are the values of the population report.
Arms: once = the table of issue 1. plain = once, without undoing a change of paper size. grow = after each issue is read, its glyphs are confirmed
(here from the text layer) and added, so issue n is read with a table from issues 1 .. n-1.
--beside (results/preregistration-dots-2026-12.md): arms once+ and grow+ as well, = small marks need a character beside them, and a shape too big to be
the small mark whose box it lies in is not labelled as that mark.
--touch (results/preregistration-touch-2026-12.md): arms once, once+, once++, grow+, grow++; ++ = read(beside=2).
--regions (results/preregistration-scale-2026-12.md): arms once, once++, once+++, grow++, grow+++; +++ = read(beside=2, zoom_parts=True),
and its table is built without labels of an impossible size (`strangers`, results/preregistration-scale2-2026-12.md). held2 (results/preregistration-hold-2026-12.md) = the hold decided without lines, markers and dots; the reading is the same.
ITEMS=<dir> also stores every glyph read.
"""
import glob, json, math, os, pickle, re, sys, time, unicodedata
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
    text = pdf.replace("-outline.pdf", "-text.pdf"); return None if glyphs.shown(pdf) or not os.path.exists(text) else glyphs.shown(text)
def seen(pdf, z):
    m = upright(pdf); fills = PAGE_FILLS(pdf)[0]
    if m: a, b, c, d, e, f = m; fills = [_same(fl, ([(a*x + c*y + e, b*x + d*y + f) for x, y in s] for s in fl)) for fl in fills]
    return fills if z == 1.0 else read_page.enlarge(fills, z)
def _same(fl, subs): return glyphs.Fill(subs).like(fl)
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
            json.dump(t, f); f.flush(); gl, stray, per = read_page.labelled_glyphs(pdf, f.name, with_size=True)
    finally: glyphs.page_fills = old
    boxes = [c for l in t["lines"] for c in l["chars"]]; cells = {}
    for i, (ch, x, adv, y, size, *_) in enumerate(boxes): cells.setdefault(int(y // 20), []).append(i)
    def italic(c):                                     # a slanted upright character is wide too, but it does not lie down
        m = re.search(r"/slant(-?[\d.]+)$", c[5]) if len(c) > 5 else None
        return bool(m) and abs(float(m[1])) < 2
    def home(b, ch):                                   # the character box this glyph got its label from
        cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
        return next((i for r in range(-2, 3) for i in cells.get(int(cy // 20) + r, ()) if boxes[i][0] == ch and boxes[i][1] <= cx <= boxes[i][1] + boxes[i][2] and boxes[i][3] - 0.35 * boxes[i][4] <= cy <= boxes[i][3] + boxes[i][4]), None)
    return [(b, c[0], c[0] in read_page.LOW | read_page.MID and b[3] - b[1] > 0.4 * c[1], ((b[2] - b[0]) / c[1], (b[3] - b[1]) / c[1]), h, h is not None and boxes[h][2] > 1.2 * boxes[h][4] and not italic(boxes[h]), boxes[h][5].split("/")[0] if h is not None and len(boxes[h]) > 5 else None) for b, c in gl for h in [home(b, c[0])]], per

def printed(boxes, b, ch):
    """Is this character in the text layer at this place? The main measure since 2026-12-23: every accepted glyph is looked up by position, so a real
    mark left unread cannot cancel a drawing read as a mark (over_char and bag count per page). Where boxes overlap, any of them may hold it."""
    cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
    return any(read_page.width_free(c) == read_page.width_free(ch) and x - 0.1 * size <= cx <= x + adv + 0.1 * size and y - 0.35 * size <= cy <= y + size for c, x, adv, y, size, *_ in boxes)

def broken(r, n):
    """The page was read (not held) but its text layer says something else for more than 5% of the characters: the text layer is wrong, not the
    shapes (a person labelling from the print would not be misled), so its labels are not added."""
    arm = next(a for a in ("grow+", "once+", "grow++", "once++", "grow+++", "grow+++.", "grow+++.!") if a in r["pages"][n]); p = r["pages"][n][arm]
    bad = sum(1 for w in r["wrong"].get(arm, []) if w[0] == n and w[2] is not None); n_read = p["glyphs"] - p["q_character"] - p["q_not_character"]
    if p["held"] or bad <= 0.05 * n_read: return False
    r.setdefault("text_layer_not_used", []).append(n); return True

def strangers(labelled, lying=False):
    """Labels that cannot be right, by size alone (added 2026-12-23, results/preregistration-scale2-2026-12.md): a chart's marker or tick inside a
    character's box got that character's label. In one issue the width and the height (in font sizes) of each character are compared with the
    character's median (its largest when seen twice): below half or above 1.8 times, where the median is at least a quarter of the font size.
    A letter, digit, kana or kanji under 0.35 of its font size in both directions is a stranger too. lying (added 2026-12-24,
    results/preregistration-unknown-2026-12.md): characters printed sideways have medians of their own (a digit's box is then wider than its size). Returns their (page, position)."""
    from statistics import median
    size = {}
    for gl, _ in labelled:
        for _, c, _, wh, _, wide, *_ in gl: size.setdefault((c, lying and wide), []).append(wh)
    ref = {c: [(median if len(v) > 2 else max)(x[i] for x in v) for i in (0, 1)] for c, v in size.items()}
    for c, k in list(ref):                                 # seen once or twice sideways: the upright character lying down says how large it should be
        if k and len(size[c, k]) < 3 and (c, False) in ref: ref[c, k] = ref[c, False][::-1]
    odd = lambda c, wh, k: any(m >= 0.25 and not 0.5 * m <= x <= 1.8 * m for x, m in zip(wh, ref[c, k])) or (max(wh) < 0.35 and c.isalnum() and unicodedata.category(c[0]) != "Lm")
    return {(i, j) for i, (gl, _) in enumerate(labelled) for j, (_, c, _, wh, _, wide, *_) in enumerate(gl) if odd(c, wh, lying and wide)}

OWN_FONT, OWN_NEAR = 5, 0.25

def same_font(labelled, out, lying=False):
    """LABELS=5 (added 2026-12-26, results/preregistration-font-2026-12.md): the strangers that are as large as the character is in their own font: seen there at
    least OWN_FONT times, and width and height (where they are at least a tenth of the font size) within OWN_NEAR of the medians there. l and i are a bare stem in a gothic font
    and half as wide as with serifs: every one of them had been dropped. る and 。 run together in bold stay out (1.45 times as wide as る). Returns their (page, position); with out=None those of all labels that fit."""
    from statistics import median
    key = lambda g: (g[6], g[1], lying and g[5]); size = {}
    for gl, _ in labelled:
        for g in gl:
            if len(g) > 6 and g[6]: size.setdefault(key(g), []).append(g[3])
    ref = {k: [median(x[a] for x in v) for a in (0, 1)] for k, v in size.items() if len(v) >= OWN_FONT}
    fits = lambda g: len(g) > 6 and key(g) in ref and all(m < 0.1 or abs(x / m - 1) <= OWN_NEAR for x, m in zip(g[3], ref[key(g)]))
    return {(i, j) for i, (gl, _) in enumerate(labelled) for j, g in enumerate(gl) if (out is None or (i, j) in out) and fits(g)}

def rivals(labelled):
    """Two different shapes in one character's box: only one of them is the character (added 2026-12-23, results/preregistration-three-2026-12.md; the
    dash of a chart's line in the box of a 7 had been labelled 7). A shape stays if the issue has it under the same label in a box of its own; the others are returned as (page, position)."""
    out, own, shared = set(), {}, []
    for i, (gl, _) in enumerate(labelled):
        box = {}
        for j, g in enumerate(gl): box.setdefault(g[4], []).append(j)
        for k, js in box.items():
            if k is None or len(js) < 2 or all(glyphs.dice(gl[js[0]][0], gl[j][0]) >= TH for j in js[1:]): [own.setdefault(gl[j][1], []).append(gl[j][0]) for j in js]
            else: shared += [(i, j) for j in js]
    for i, j in shared:
        b, c, *_ = labelled[i][0][j]
        if not any(glyphs.dice(b, x) >= TH for x in own.get(c, ())): out.add((i, j))
    return out

def extend(table, labelled, plus=False, sized=False, alone=False):
    out = strangers(labelled, alone >= 3) if sized else set()
    if alone >= 5: usual = same_font(labelled, None, True); out -= usual
    if alone: out |= rivals(labelled)
    odd, known = set(), set()
    for i, (gl, per) in enumerate(labelled):
        if per and max(per) > 1: table.one_per_fill = False
        for j, (b, c, big, wh, *_) in enumerate(gl):
            q = "?" if plus and big or (i, j) in out else c; k = read_page.add(table, b, q, TH, bars=int(alone) if alone in (2, 3, 4, 5) else True)
            table.sizes.setdefault(k, set()).add((q, round((b[3] - b[1]) / wh[1] if wh[1] else 0.0, 2)))
            if (i, j) in out: odd.add(k)
            elif alone >= 5 and (i, j) in usual: known.add(k)
    if alone >= 5:                                     # round 2: a shape dropped at one place and labelled at another where its size is not the usual one either (a chart's marker in the box of a 7) has no name
        for k in odd - known: table[k][1] = "?"
    return table

def read_one(job):
    from score_text import bag, norm, _prep
    from make_check_set import truth_char
    pdf, arm, scales = job; tr = pdf.replace("-outline.pdf", "-truth.json"); items = []; info = {}
    def fb(b, c): items.append((b[:4], c)); return c or "?"
    text, _ = read_page.read(pdf, TABLE[arm], TH, info=info, fallback=fb, scales=scales, beside=min(2, arm.count("+")), zoom_parts="+++" in arm, point="." in arm, doubt=arm.count("!"))
    b = bag(text, tr, nfkc=True, loose=True)
    boxes = [x for l in json.load(open(tr))["lines"] for x in l["chars"]]; z = info["scale"]; wrong = []; misread = []; blank = Counter(); left = Counter()
    w, h = [float(v) for v in re.search(rb"/MediaBox\s*\[\s*[-\d.]+\s+[-\d.]+\s+([-\d.]+)\s+([-\d.]+)", open(pdf, "rb").read()).groups()]
    dx, dy = {0: (0, 0), 90: (0, w), 180: (w, h), 270: (h, 0)}[info["turn"]]     # read() turns about the origin
    if info["turn"]:                                                             # the truth may be in the frame of the page as it is, not as it was read (a page turned by mistake): the frame with more shapes on characters
        back = {90: lambda b: (-b[3], b[0], -b[1], b[2]), 180: lambda b: (-b[2], -b[3], -b[0], -b[1]), 270: lambda b: (b[1], -b[2], b[3], -b[0])}[info["turn"]]
        on = lambda q: sum(truth_char(boxes, [q[0] / z, q[1] / z, q[2] / z, q[3] / z]) is not None for q in q_)
        q_ = [(b[0] + dx * z, b[1] + dy * z, b[2] + dx * z, b[3] + dy * z) for b, _ in items]; there = on(q_); q_ = [back(b) for b, _ in items]
        if on(q_) > there: items[:] = [(back(b), c) for b, c in items]; dx = dy = 0
    if os.environ.get("ITEMS"): pickle.dump((items, {**info, "turn": info["turn"] if dx or dy else 0}), open(f"{os.environ['ITEMS']}/{Path(pdf).name[:-12]}{arm}.pickle", "wb"))
    tilt = math.radians(info["skew"] or 0) if abs(info["skew"] or 0) > read_page.SKEW_MIN_DEG else 0.0      # places are reported in the straightened frame: turned back since 2026-12-25 (tools/misread_tilted.py)
    for bx, ch in items:
        if tilt: x, y = (bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2; mx, my = math.cos(tilt) * x - math.sin(tilt) * y - x, math.sin(tilt) * x + math.cos(tilt) * y - y; bx = [bx[0] + mx, bx[1] + my, bx[2] + mx, bx[3] + my]
        bx = [bx[0] / z + dx, bx[1] / z + dy, bx[2] / z + dx, bx[3] / z + dy]; t = truth_char(boxes, bx)
        if ch is None: blank["not a character" if t is None else "character"] += 1; left[t] += t is not None
        elif t is None or nf(t) != nf(ch): wrong.append([ch, t, [round(v, 2) for v in bx]])
        if ch is not None and not printed(boxes, bx, ch): misread.append([ch, t, [round(v, 2) for v in bx]])
    # the same count character by character: bag() joins the text first, and NFKC then joins a half-width kana and its voicing mark when they
    # happen to be neighbours in one of the two texts only (2 "extra" characters on a page that was read right)
    one = lambda c: norm(_prep(c, True, True)); over_char = sum((Counter(one(c) for _, c in items if c) - Counter(one(x[0]) for x in boxes)).values())
    return Path(pdf).name[:-12], arm, {"over": b["over"], "over_char": over_char, "misread": misread, "q": b["unassigned"], "short": b["short"], "truth_chars": b["truth_chars"], "glyphs": len(items),
        "q_character": blank["character"], "q_not_character": blank["not a character"],
        "held": info["held"], "held2": info["held2"], "drawings": info["drawings"], "unknown_share": [info["unknown_share"], info["unknown_share2"]], "turn": info["turn"], "skew": info["skew"], "scale": z, "zooms": info["zooms"], "points": info["points"], "left": dict(left.most_common(40)), "wrong": wrong}

if __name__ == "__main__":
    REG = "--regions" in sys.argv; TOUCH = REG or "--touch" in sys.argv; PLUS = TOUCH or "--beside" in sys.argv; sys.argv = [a for a in sys.argv if a not in ("--beside", "--touch", "--regions")]
    d, out, issues = Path(sys.argv[1]), sys.argv[2], sys.argv[3:]; t0 = time.time(); W = int(os.environ.get("W", 4))
    H = height(pages(d, issues[0])[0])
    with Pool(W) as p: lab = p.map(labels_scaled, [(x, 1.0) for x in pages(d, issues[0])], chunksize=1)
    base = extend(read_page.Table(), lab); TABLE = {"once": base, "plain": base, "grow": read_page.copy(base)}
    if PLUS: TABLE["once+"] = extend(read_page.Table(), lab, True); TABLE["grow+"] = read_page.copy(TABLE["once+"]); TABLE["once++"], TABLE["grow++"] = TABLE["once+"], TABLE["grow+"]; TABLE["once+++"] = extend(read_page.Table(), lab, True, True); TABLE["grow+++"] = read_page.copy(TABLE["once+++"])
    res = {"threshold": TH, "size_tol_px": TOL, "first": issues[0], "table": len(base), "table_ambiguous": ["".join(sorted(e[3])) for e in base if e[1] == "?"],
           "first_glyphs": sum(len(g) for g, _ in lab), "issues": {}}
    for ym in issues[1:]:
        ps = pages(d, ym); jobs = []; sc = {p: (1.0,) if abs(H / height(p) - 1) < 0.005 else (1.0, H / height(p)) for p in ps}
        for p in ps:
            jobs.append((p, "once", sc[p]))
            if len(sc[p]) > 1 and not TOUCH: jobs.append((p, "plain", (1.0,)))
            if ym != issues[1] and not TOUCH: jobs.append((p, "grow", sc[p]))
            if TOUCH: jobs += [(p, a, sc[p]) for x in (("++", "+++") if REG else ("++",)) for a in ("once" + x, "grow" + x)[:1 if ym == issues[1] else 2]]
            if PLUS and not REG: jobs += [(p, a, sc[p]) for a in ("once+", "grow+")[:1 if ym == issues[1] else 2]]
        with Pool(W) as pool:
            rows = pool.map(read_one, jobs, chunksize=1)
            zs = {n: r["scale"] for n, a, r in rows if a == "once"}
            lab = pool.map(labels_scaled, [(p, max(sc[p], key=lambda z: abs(round(z, 4) - zs[Path(p).name[:-12]]) < 1e-9)) for p in ps], chunksize=1)
        r = {"pages": {}, "arms": {}, "wrong": {}}
        for n, a, x in rows:
            r["wrong"].setdefault(a, []).extend([[n, *w] for w in x.pop("wrong")]); r["pages"].setdefault(n, {})[a] = x
        for a in ("once", "plain", "grow") + (("once+", "grow+") if PLUS and not REG else ()) + (("once++", "grow++") if TOUCH else ()) + (("once+++", "grow+++") if REG else ()):                             # where an arm is the same reading as "once", it is not read twice
            f = "once" + "+" * a.count("+"); x = [v.get(a, v[f]) for v in r["pages"].values()]; r["arms"][a] = {k: sum(y[k] for y in x) for k in ("over", "over_char", "q", "short", "truth_chars", "glyphs", "q_character", "q_not_character", "held")}
            r["arms"][a]["wrong_by_position"] = sum(len([w for w in r["wrong"].get(a if a in v else f, []) if w[0] == n]) for n, v in r["pages"].items())
        n0 = len(TABLE["grow"]); extend(TABLE["grow"], lab); ok = [l for l, p in zip(lab, ps) if not broken(r, Path(p).name[:-12])] if PLUS else []; PLUS and extend(TABLE["grow+"], ok, True); PLUS and extend(TABLE["grow+++"], ok, True, True); r["new_shapes"] = len(TABLE["grow"]) - n0; r["scales"] = sorted(set(zs.values())); res["issues"][ym] = r
        json.dump(res, open(out, "w"), ensure_ascii=False, indent=1)
        print(ym, "scale", r["scales"], "new shapes", r["new_shapes"], {a: {k: v[k] for k in ("over", "over_char", "wrong_by_position", "q_character", "q_not_character", "held")} for a, v in r["arms"].items()}, "chars", r["arms"]["once"]["truth_chars"], round(time.time() - t0), "s", flush=True)
        print("   once wrong", Counter(f"{w[2]}→{w[1]}" for w in r["wrong"].get("once", [])).most_common(15), flush=True)
    print("table", len(base), "ambiguous", res["table_ambiguous"][:30])
