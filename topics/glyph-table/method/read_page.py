"""Build a glyph table and read pages with it.

A page is a list of filled paths ("fills"); table rules are removed first.
One fill can be one glyph (most generators) or a whole line of glyphs.

build(pdf, truth, th, table=None)
  The characters are what a person would confirm; here they come from the
  truth file by position: every subpath goes to the character box that holds
  its centre, so the pieces of one character (the dot of "i", the two halves
  of "明") are put together. Each new group takes the character of its first
  glyph, as a person labelling one representative would. If a later glyph
  joins a group but is confirmed as a different character, the group is
  marked ambiguous: it reads as "?" from then on.
  The table also learns whether this producer draws one glyph per fill.
  Entry: [bitmap, char, count, set of chars seen, lowest member similarity].

read(pdf, table, th, thin=3, vertical=False, orient=True, info=None) -> (text, flags)
  The page is first straightened (its tilt measured by `skew` and turned back; table rules are removed
  again afterwards; a page tilted more than SKEW_HOLD_DEG is held), then turned by 0/90/180/270 degrees to the orientation in which the
  table accepts the most glyphs. A page with more than HOLD "?" is marked held.
  Each fill is first matched whole. If that fails and the producer draws
  several glyphs per fill, the fill's pieces are split in the way that best
  fits the table (pieces ordered left to right; a glyph is 1-40 pieces and at
  most MAXWIDTH times as wide as the fill's tallest piece).
  Anything no group accepts is written "?". Rows come from glyph positions
  (vertical=True: columns right to left, each read top to bottom).
  flags: glyphs to check by eye (see `risky`).
"""
import json, math, os, re, sys, unicodedata
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import glyphs

MARGIN = 0.02   # how far below a group's own lowest member similarity a new glyph may be
NEAR = 0.10     # a thin group's glyph is flagged when another character's group is this close
MAXPIECES = 40   # a many-stroke kanji can have 20+ pieces
MAXWIDTH = 1.6   # a glyph is at most this many times as wide as the tallest piece in its fill

class Table(list):
    """The glyph table, with an index by bitmap width and height: glyphs.dice() scores 0
    whenever the sizes differ by more than glyphs.SIZE_TOL, so only nearby sizes are compared."""
    one_per_fill = True
    kin = False          # set by read(doubt=11)
    whole = False        # set by read(doubt=12)
    shear = False        # set by read(doubt=13)
    def __init__(self, *a):
        super().__init__(*a); self.index = {}; self.pieces = {}; self.sizes = {}      # sizes: entry -> {(character, font size)}, set by run_other.extend (2026-12-25), used by `on_line`
        for i, e in enumerate(self): self.index.setdefault((e[0][4], e[0][5]), []).append(i)
    def append(self, e):
        if type(e[0][6]) is list: e[0] = type(e[0])((*e[0][:6], glyphs.Rows(e[0][6])))      # shapes from a json file: the fast way in dice(), the same result
        super().append(e); self.index.setdefault((e[0][4], e[0][5]), []).append(len(self) - 1)
    def possible(self, subs):
        """False if no entry has about this size, so that nothing can match (drawings: hatching, dotted lines)."""
        t = glyphs.SIZE_TOL; w, h = glyphs.size(subs)
        return any((w + dw, h + dh) in self.index for dw in range(-t, t + 1) for dh in range(-t, t + 1))
    def candidates(self, b):
        t = glyphs.SIZE_TOL; w, h = b[4], b[5]
        for dw in range(-t, t + 1):
            for dh in range(-t, t + 1):
                yield from self.index.get((w + dw, h + dh), ())

def copy(table):
    t = Table([[e[0], e[1], e[2], set(e[3]), e[4]] for e in table]); t.one_per_fill = table.one_per_fill; t.sizes = {k: set(v) for k, v in getattr(table, "sizes", {}).items()}
    return t

def nearest(table, b):
    idx = table.candidates(b) if isinstance(table, Table) else range(len(table))
    return max(((glyphs.dice(table[i][0], b), i) for i in idx), default=(0.0, -1))

def accepts(entry, s, th):
    """A glyph joins a group only if it is at least as close as the group's own
    members were (minus MARGIN), and never below the global threshold. A group
    seen once has no members to learn from and uses the global threshold."""
    return s >= th and (entry[2] < 2 or s >= entry[4] - MARGIN)

def _center(sub):
    xs = [x for x, _ in sub]; ys = [y for _, y in sub]
    return (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2

def slanted(c):
    """The slant of an upright character in imitated italics, from the font name the truth records (0 = none; a character printed sideways is not slanted)."""
    m = re.search(r"/slant(-?[\d.]+)$", c[5]) if len(c) > 5 else None
    return float(m[1]) if m and abs(float(m[1])) < 2 else 0.0

def labelled_glyphs(pdf, truth_path, with_size=False):
    """Glyphs of a page with the confirmed character of each (from the truth by position).
    Returns (list of (bitmap, char or (char, size[, font])), stray subpaths, glyphs per fill).
    The font name is there only when the truth file records it (public samples)."""
    lines = json.load(open(truth_path))["lines"]
    boxes = [c for l in lines for c in l["chars"]]
    # how far a character's box reaches below / above its baseline, in sizes. Vertical writing
    # stacks characters one size apart, so its boxes are exactly one em (the font's em box
    # sits 0.12 below the baseline at 0.88 ascent, as make_sample.py draws it)
    reach = [(0.12, 0.88) if l.get("vertical") else (0.35, 1.0) for l in lines for _ in l["chars"]]
    fills, _ = glyphs.page_fills(pdf)
    out, stray, per_fill = [], 0, []
    lean = [slanted(c) for c in boxes]; torn = set()
    def box_of(cx, cy, w, h):
        hit = [i for i, (ch, x, adv, y, size, *_) in enumerate(boxes)
               if x <= cx <= x + adv and y - reach[i][0] * size <= cy <= y + reach[i][1] * size and w <= 1.5 * max(adv, size) and h <= 1.5 * size]
        if len(hit) > 1 and LABELS >= 4 and all(lean[i] for i in hit):      # LABELS=4: the boxes of slanted characters overlap; the last character whose slanted starting line lies left of the outline
            start = {i: boxes[i][1] + lean[i] * (cy - boxes[i][3] + (0.14 if lean[i] > 0 else -0.86) * boxes[i][4]) for i in hit}
            return max((i for i in hit if start[i] <= cx), key=start.get, default=min(hit, key=start.get))
        if len(hit) > 1: torn.update(hit)
        return hit[0] if len(hit) == 1 else None
    for subs in fills:
        groups = {}; mark = glyphs.Bold if subs.bold else tuple
        # a whole fill that fits one character box is that character (slanted glyphs reach
        # outside their box, so their pieces must not be sent to the neighbours one by one)
        xs = [x for s in subs for x, _ in s]; ys = [y for s in subs for _, y in s]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        whole = box_of((x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0)
        if whole is not None and any(j != whole and x0 < bx + badv / 2 < x1 and y0 < by + 0.3 * bsize < y1
                                     for j, (_, bx, badv, by, bsize, *_) in enumerate(boxes)):
            whole = None                       # the fill also covers another character: not one glyph
        torn.clear()
        if whole is not None:
            per_fill.append(1)
            ch, x, adv, y, size, *font = boxes[whole]
            out.append((mark(glyphs.bitmap(subs, evenodd=subs.evenodd)), (ch, size, *font) if with_size else ch))
            continue
        for s in subs:
            cx, cy = _center(s)
            xs = [x for x, _ in s]; ys = [y for _, y in s]
            w, h = max(xs) - min(xs), max(ys) - min(ys)
            # the subpath's centre must lie in the character's box, and the subpath must not be
            # much bigger than the character (table frames and other drawings are not glyphs)
            i = box_of(cx, cy, w, h)
            if i is not None: groups.setdefault(i, []).append(s)
            else: stray += 1
        if subs.bold:                          # imitated bold (2026-12-24): says nothing about the other fills; a slanted run would give its pieces to the neighbours, so it teaches nothing
            if any(min(x for s in ss for x, _ in s) < boxes[i][1] - 0.05 * boxes[i][4] or max(x for s in ss for x, _ in s) > boxes[i][1] + boxes[i][2] + 0.05 * boxes[i][4] for i, ss in groups.items()): continue
        else: per_fill.append(len(groups))
        for i, ss in groups.items():
            if LABELS >= 4 and i in torn: continue     # an outline that may be a part of this character was dropped: the rest is not the character
            ch, x, adv, y, size, *font = boxes[i]
            out.append((mark(glyphs.bitmap(ss, evenodd=subs.evenodd)), (ch, size, *font) if with_size else ch))
    return out, stray, per_fill

def width_free(c):
    """The character without the difference of full and half width (Ａ = A, ｶ = カ), and nothing more: NFKC also makes ① 1, ² 2 and ㎡ m2 (added 2026-12-24, results/conversions-2026-12.md)."""
    return unicodedata.normalize("NFKC", c) if len(c) != 1 or unicodedata.decomposition(c).startswith(("<wide>", "<narrow>")) else c

def same_char(a, b):
    """Characters that differ only in width form (： and :, ２ and 2) count as the same,
    as the scoring does."""
    return unicodedata.normalize("NFKC", a) == unicodedata.normalize("NFKC", b)

BARS = set("|lI1!ー一－-‐―—–_＿￣=＝二三.．・･,:：■▪●")   # characters that can be drawn as a plain filled rectangle (or as several)

def solid(b):
    """A filled rectangle, or several of the same width on top of each other: a dot of a dotted line, a piece of a dashed rule."""
    full = (1 << b[4]) - 1
    return any(b[6]) and all(r in (0, full) for r in b[6])

LABELS = int(os.environ.get("LABELS", 5))      # how a table is built (`add`, run_other.extend): 5 (the standard since 2026-12-26, results/font-2026-12.md) = 4, and a label odd in size among all fonts is kept if it is not odd within its own (`run_other.same_font`); 4 = the standard since 2026-12-25 (results/slant-2026-12.md): 3, and outlines where the boxes of slanted characters overlap are no longer dropped (`labelled_glyphs`); 3 = the standard for a part of 2026-12-25 (results/unknown-2026-12.md), 2 = before
SIMPLE = BARS | set(".．,，、。・･'’`´^/／\\＼＝=~～〜") | set("エ工ェ力カヵロ口二ニ八ハへヘべベぺペ夕タ卜トリりO0oIl１Ｉｌ０Ｏｏ") | set("未末土士己已巳")      # drawn like a piece of a chart, or like another character: here a "?" may be that other one

def add(table, b, c, th, bars=False):
    """bars (added 2026-12-22): a filled rectangle that lay in the box of some other character is a drawing, not that
    character; a person labelling the shape would see that. It enters as "?". bars=2 (added 2026-12-23, results/preregistration-standard2-2026-12.md):
    an i can be drawn as two rectangles too.
    bars=3 (added 2026-12-24, results/preregistration-unknown-2026-12.md): "?" says that nobody knows what the shape is, not that it is another character. It no longer turns a
    known entry into "?", and a later label names an unknown one, except for SIMPLE characters and filled rectangles."""
    plain = bars and c not in BARS and not (bars >= 2 and c == "i") and solid(b)
    s, k = nearest(table, b)
    if k >= 0 and s >= th:                                 # building: grouping uses the global threshold
        e = table[k]; e[2] += 1; e[3].add(c); e[4] = min(e[4], s)
        if isinstance(e[0], glyphs.Bold) and not isinstance(b, glyphs.Bold): e[0] = tuple(e[0])
        if len({unicodedata.normalize("NFKC", x) for x in e[3]}) > 1:
            e[1] = "?"                                     # look-alikes the table cannot tell apart
        if plain: e[1] = "?"
        elif bars >= 3 and "?" in e[3] and e[1] == "?" and not solid(e[0]):
            known = {unicodedata.normalize("NFKC", x) for x in e[3] - {"?"}}
            if len(known) == 1 and not (e[3] - {"?"}) & (SIMPLE | MARKERS): e[1] = min(e[3] - {"?"})
        return k
    table.append([b, "?" if plain else c, 1, {c}, 1.0]); return len(table) - 1

LOW, MID = set(".．,，、。"), set("・･-－‐―—–")          # small marks a drawing can look like: on the baseline / at mid height

def alone(items, contents=False, under=False, comma=False):
    """Added 2026-12-22 (results/preregistration-dots-2026-12.md). items = [(box, char or None)]; returns the indexes of small marks (LOW, MID)
    that have no character beside them on their line. A mark counts as beside a character that is accepted and at least DOT_RATIO times as high as
    the mark is thick, when the gap is at most DOT_GAP times the character's height and the mark sits where such a mark is printed. A row of
    the same mark (leaders "・・・・") is kept when one of its marks is beside a character.
    contents (added 2026-12-23): a row of at least ROW_MIN equal, evenly spaced marks is also kept when it has a character on its line both to
    the left and to the right, at most ROW_GAP times that character's height away ("第１図 ------ 7"). One side is not enough: a dashed rule of a
    table can start beside a row heading.
    under (added 2026-12-23, results/preregistration-point-2026-12.md): marks of a dotted rule are dropped (`dotted_rules`).
    comma (added 2026-12-23, results/preregistration-standard2-2026-12.md): a comma has a tail, so COMMA_RATIO is enough (a digit of Liberation Mono is 2.05 times as high as its comma)."""
    small = LOW | MID; cells = {}
    for i, (b, c) in enumerate(items):
        if c is None or c in small: continue
        h = b[3] - b[1]
        for gx in range(int((b[0] - DOT_GAP * h) // DOT_CELL), int((b[2] + DOT_GAP * h) // DOT_CELL) + 1):
            for gy in range(int((b[1] - h) // DOT_CELL), int((b[3] + h) // DOT_CELL) + 1): cells.setdefault((gx, gy), []).append(i)
    marks = [i for i, (b, c) in enumerate(items) if c in small]; ok = set()
    for i in marks:
        b, c = items[i]; cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
        for j in cells.get((int(cx // DOT_CELL), int(cy // DOT_CELL)), ()):
            n = items[j][0]; h = n[3] - n[1]
            if h < (COMMA_RATIO if comma and c in COMMAS else DOT_RATIO) * (b[3] - b[1]) or max(n[0] - b[2], b[0] - n[2]) > DOT_GAP * h or (n[0] < cx < n[2]): continue
            lo, hi = DOT_LOW if c in LOW else DOT_MID
            if lo <= (cy - n[1]) / h <= hi: ok.add(i); break
    rows = {}
    for i in marks: rows.setdefault((items[i][1], round((items[i][0][1] + items[i][0][3]) / 2)), []).append(i)
    todo = list(ok)
    while todo:                                        # leaders: walk along equal marks at the same height
        i = todo.pop(); b, c = items[i]; y = round((b[1] + b[3]) / 2)
        for j in (j for dy in (-1, 0, 1) for j in rows.get((c, y + dy), ())):
            a = items[j][0]
            if j not in ok and abs(a[1] - b[1]) < 0.3 and max(a[0] - b[2], b[0] - a[2]) < LEADER_GAP * (b[2] - b[0]): ok.add(j); todo.append(j)
    if contents: ok |= contents_rows(items, [i for i in marks if i not in ok])
    if under: ok -= dotted_rules(items, marks, cells)
    out = [i for i in marks if i not in ok]
    for i in list(out):                                # the voicing mark of an unknown "で" read as "、": the "て" it belongs to is not a character either
        b = items[i][0]
        out += [j for j, (n, c) in enumerate(items) if c is not None and j not in out and items[i][1] in "、。,，.．" and n[0] < (b[0] + b[2]) / 2 < n[2] and n[1] + 0.35 * (n[3] - n[1]) < (b[1] + b[3]) / 2 < n[3]]
    return out
ROW_MIN, ROW_GAP, ROW_STEP = 5, 5.0, 0.15

def contents_rows(items, marks):
    by = {}
    for i in marks: by.setdefault((items[i][1], round((items[i][0][1] + items[i][0][3]) / 2)), []).append(i)
    chars = [b for b, c in items if c is not None and c not in LOW | MID]; ok = set()
    for (c, _), r in by.items():
        r.sort(key=lambda i: items[i][0][0]); runs, step = [[r[0]]], None
        for i, j in zip(r, r[1:]):
            d = items[j][0][0] - items[i][0][0]
            if step is None or abs(d - step) <= ROW_STEP * step: runs[-1].append(j); step = d if step is None else step
            else: runs.append([j]); step = None
        for run in runs:
            if len(run) < ROW_MIN: continue
            a, z = items[run[0]][0], items[run[-1]][0]; cy = (a[1] + a[3]) / 2; lo, hi = DOT_LOW if c in LOW else DOT_MID
            line = [n for n in chars if n[3] - n[1] >= DOT_RATIO * (a[3] - a[1]) and lo <= (cy - n[1]) / (n[3] - n[1]) <= hi]
            if any(0 <= a[0] - n[2] <= ROW_GAP * (n[3] - n[1]) for n in line) and any(0 <= n[0] - z[2] <= ROW_GAP * (n[3] - n[1]) for n in line): ok |= set(run)
    return ok

def dotted_rules(items, marks, cells):
    """A row of at least ROW_MIN equal marks, each within LEADER_GAP of the next, of which at least UNDER_MIN stand right under, over or in a character
    (within UNDER of its height): the dots of a rule. A printed point has nothing above it, and leaders stand between words."""
    by, out = {}, set()
    for i in marks: by.setdefault((items[i][1], round(items[i][0][1] + items[i][0][3])), []).append(i)
    for r in by.values():
        r.sort(key=lambda i: items[i][0][0]); runs = [[r[0]]]
        for i, j in zip(r, r[1:]):
            a, b = items[i][0], items[j][0]
            if b[0] - a[2] < LEADER_GAP * (a[2] - a[0]): runs[-1].append(j)
            else: runs.append([j])
        for run in runs:
            if len(run) < ROW_MIN: continue
            n = 0
            for i in run:
                b = items[i][0]; x, y = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
                n += any(c[0] < x < c[2] and c[1] - UNDER * (c[3] - c[1]) < y < c[3] + UNDER * (c[3] - c[1]) and c[3] - c[1] >= DOT_RATIO * (b[3] - b[1])
                         for c in (items[j][0] for j in cells.get((int(x // DOT_CELL), int(y // DOT_CELL)), ())))
            if n >= UNDER_MIN: out |= set(run)
    return out
UNDER, UNDER_MIN = 0.35, 3

DASH = set("-－‐―—–ー一")
MARKER = set("▲△▼▽●○◯〇◎■□◆◇")      # doubt=9: the markers of a chart's line are drawn on it
MARKERS = MARKER | set("◼◾▪■•●") | {chr(c) for c in range(0xF020, 0xF100)}      # doubt=10: the bullets of a symbol font too, which have a code of their own
TWINS = set("未末土士己已巳")      # doubt=9: apart by the length of a stroke; under an enlargement one passes for the other

RINGS = set("゜ﾟ°")      # doubt=10: the same ring as 。, apart by its size only

def joined(items, subs, chars=DASH):
    """Added 2026-12-23: indexes of dash-like characters whose ink touches another drawn line or shape (the elbow of a chart's arrow, a frame's
    corner): a printed dash stands free. subs = every subpath of the page, table rules included."""
    marks = [i for i, (b, c) in enumerate(items) if c in chars]
    if not marks: return []
    boxed = []
    for s in subs: xs = [x for x, _ in s]; ys = [y for _, y in s]; boxed.append((min(xs), min(ys), max(xs), max(ys), s))
    rows = {}
    for q in boxed:
        for g in range(int(q[1] // DOT_CELL), int(q[3] // DOT_CELL) + 1): rows.setdefault(g, []).append(q)
    out = []
    for i in marks:
        b = items[i][0]; near = {id(q): q for g in range(int(b[1] // DOT_CELL), int(b[3] // DOT_CELL) + 1) for q in rows.get(g, ())}.values()
        for q in near:
            if q[0] > b[2] or q[2] < b[0] or q[1] > b[3] or q[3] < b[1]: continue
            if q[0] >= b[0] - 0.02 and q[1] >= b[1] - 0.02 and q[2] <= b[2] + 0.02 and q[3] <= b[3] + 0.02: continue      # the mark itself
            if any(crosses(p, r, b) for p, r in zip(q[4], q[4][1:] + q[4][:1])): out.append(i); break
    return out

def crosses(p, r, b):
    """Does the segment p-r meet the box b? (Liang-Barsky)"""
    t0, t1 = 0.0, 1.0; dx, dy = r[0] - p[0], r[1] - p[1]
    for d, q0 in ((-dx, p[0] - b[0]), (dx, b[2] - p[0]), (-dy, p[1] - b[1]), (dy, b[3] - p[1])):
        if d == 0:
            if q0 < 0: return False
        elif d < 0: t0 = max(t0, q0 / d)
        else: t1 = min(t1, q0 / d)
        if t0 > t1: return False
    return True
DOT_CELL, DOT_GAP, DOT_RATIO, LEADER_GAP = 10.0, 1.2, 2.5, 8.0
COMMAS, COMMA_RATIO = set(",，、"), 1.7
DOT_LOW, DOT_MID = (-0.25, 0.35), (0.2, 0.8)

def build(pdf, truth_path, th, table=None):
    table = Table() if table is None else table
    gl, stray, per_fill = labelled_glyphs(pdf, truth_path)
    if per_fill and max(per_fill) > 1: table.one_per_fill = False
    for b, c in gl: add(table, b, c, th)
    table.stray = stray
    return table

def risky(table, b, k, s, thin):
    """Thin data that matters: the group was seen fewer than `thin` times AND some
    group of a different character is almost as similar (within NEAR)."""
    if table[k][2] >= thin: return False
    idx = table.candidates(b) if isinstance(table, Table) else range(len(table))
    other = max((glyphs.dice(table[i][0], b) for i in idx if not same_char(table[i][1], table[k][1])), default=0.0)
    return s - other < NEAR

def parts(b):
    """How many separate pieces a bitmap has (touching corners count as touching): シ has 3, ジ has 5."""
    above, root, n = [], [], 0
    def find(i):
        while root[i] != i: i = root[i]
        return i
    for r in b[6]:
        now, x = [], 0
        while r >> x:
            x += ((r >> x) & -(r >> x)).bit_length() - 1; q = r >> x; w = ((q + 1) & ~q).bit_length() - 1
            root.append(len(root)); me = len(root) - 1; n += 1
            for a, z, j in above:
                if a <= x + w and z >= x and find(j) != find(me): root[find(j)] = find(me); n -= 1
            now.append((x, x + w, me)); x += w
        above = now
    return n

def only_like(table, i, b, th):
    """doubt=13 (added 2026-12-25, results/preregistration-slant-2026-12.md): the slant of imitated italics differs a little from issue to issue (0.33, 0.34), so a shape of imitated
    bold is less like its entry than the entry's own members are to each other. It is accepted by the threshold alone if no other character comes within 0.1 of it.
    Letters, digits, kana and kanji only: the markers of a chart are filled and stroked too, and a round one was read as ●."""
    c = table[i][1]
    return isinstance(table[i][0], glyphs.Bold) and c.isalnum() and c not in SIMPLE | MARKERS and not any(table[j][1] != c and glyphs.dice(table[j][0], b) >= th - 0.1 for j in table.candidates(b))

def kin(table, b, th):
    """doubt=11 (added 2026-12-25, results/preregistration-kin-2026-12.md): (k, s) like `_match`, but
    1. when the nearest entry turns the shape down because its own members were closer together, a less near entry of the same character may take it, if no other
       character lies in between (a "1" between two printed sizes of the table);
    2. a kana that has a voiced form, or is one, must have as many separate pieces as its entry (a bold シ is 0.93 like a bold ジ)."""
    near = sorted(((s, i) for i in table.candidates(b) if (s := glyphs.dice(table[i][0], b)) >= th), key=lambda t: (-t[0], t[1]))
    if not near: return -1, 0.0
    first = table[near[0][1]][1]
    for s, i in near:
        c = table[i][1]
        if c == "?" or c != first: break
        if not accepts(table[i], s, th) and not (getattr(table, "shear", False) and only_like(table, i, b, th)): continue
        if unicodedata.normalize("NFD", c)[0] in VOICED and len(c) == 1:
            if i not in table.pieces: table.pieces[i] = parts(table[i][0])
            if table.pieces[i] != parts(b): break
        return i, s
    return -1, near[0][0]

def _match(table, b, th):
    if getattr(table, "kin", False): return kin(table, b, th)
    s, k = nearest(table, b)
    return (k, s) if k >= 0 and accepts(table[k], s, th) and table[k][1] != "?" else (-1, s)

def _draw(table, subs, th, evenodd=None):
    """(bitmap, k) of these pieces as one glyph; (None, -1) without drawing them if no entry has about their size."""
    if isinstance(table, Table) and not table.possible(subs): return None, -1
    b = glyphs.bitmap(subs, evenodd=evenodd); return b, _match(table, b, th)[0]

CLOSE = 0.2

def cut(fl):
    """A run of imitated bold (one path) as one fill per character (added 2026-12-24, results/preregistration-first3-2026-12.md). Pieces side by side belong together
    when they are close and as wide as one character at most (the two halves of 化), but not two figures of equal height (26). A wrong cut is meant to end as "?".
    A tall one is cut as a line printed sideways, bottom to top (added after round 4): turned upright, cut, and turned back. う is tall too (hence 1.6), and "i" and ":" (hence a piece for every 1.3 widths)."""
    w, h = extent(fl)
    if fl.bold and not fl.line and len(fl) > 1 and h > 1.6 * w:
        up = glyphs.Fill([(y, -x) for x, y in s] for s in fl).like(fl); up.line = True; P = cut(up)
        return [glyphs.Fill([(-y, x) for x, y in s] for s in g).like(fl) for g in P] if len(P) > 1 and h <= 1.3 * w * len(P) else [fl]
    if not (fl.line or fl.bold and len(fl) > 1 and w > 1.3 * h): return [fl]
    ext = lambda g: (min(x for s in g for x, _ in s), min(y for s in g for _, y in s), max(x for s in g for x, _ in s), max(y for s in g for _, y in s))
    G = [(list(g), ext(g)) for g in glyphs.split_glyphs(fl)]; h = max(b[3] - b[1] for _, b in G); out = []
    figure = lambda b: 0.6 * h < b[3] - b[1] < 0.88 * h and 0.3 * h < b[2] - b[0] < 0.62 * h
    foot = min(b[1] for _, b in G); tiny = lambda g: all(max(e[2] - e[0], e[3] - e[1]) < 0.2 * h for e in (ext([s]) for s in g))
    mark = lambda g, b: tiny(g) or max(b[2] - b[0], b[3] - b[1]) < 0.36 * h and (b[1] + b[3]) / 2 - foot < 0.33 * h      # a colon; a full stop or a comma
    for g, b in G:
        p = out[-1] if out else None
        if p and b[0] - p[1][2] < CLOSE * h and b[2] - p[1][0] <= 1.05 * h and not mark(g, b) and not mark(*p) and not (figure(p[1]) and figure(b) and abs(p[1][1] - b[1]) < 0.05 * h and abs(p[1][3] - b[3]) < 0.05 * h):
            p[0].extend(g); p[1] = ext(p[0])
        else: out.append([g, b])
    return [glyphs.Fill(g).like(fl) for g, _ in out]

OVER, APART = 0.5, 0.3

def same_glyph(b, u):
    """doubt=12 (added 2026-12-25, results/preregistration-pieces-2026-12.md): two parts of one fill stand over one another, or one in the other: they are
    pieces of one character (the outer line of ○, which alone is a ●; the lowest stroke of 三). Characters set side by side in one fill do not overlap that much.
    Asked for accepted parts of a single outline only (round 2): 続 read from seven outlines with one stroke left over is a 続, no chance match."""
    w = min(b[2], u[2]) - max(b[0], u[0]); gap = max(b[1], u[1]) - min(b[3], u[3])
    return w >= OVER * min(b[2] - b[0], u[2] - u[0]) and gap <= APART * max(max(b[2], u[2]) - min(b[0], u[0]), max(b[3], u[3]) - min(b[1], u[1]))

def _split(table, subs, th):
    """Best split of a fill's pieces into glyphs: maximise the width covered by
    accepted matches. Returns [(bitmap, k)] with k = -1 for unmatched pieces."""
    units = sorted(subs, key=lambda s: _center(s)[0]); n = len(units)
    span = [(min(x for x, _ in u), max(x for x, _ in u)) for u in units]
    tallest = max(max(y for _, y in u) - min(y for _, y in u) for u in units)
    best = [(0.0, [])] + [None] * n; refused = []
    for j in range(1, n + 1):
        for i in range(j - 1, max(0, j - MAXPIECES) - 1, -1):
            if j - i > 1 and max(r for _, r in span[i:j]) - min(l for l, _ in span[i:j]) > MAXWIDTH * tallest: break
            b, k = _draw(table, units[i:j], th, getattr(subs, "evenodd", False))
            gain = (b[2] - b[0]) if k >= 0 else 0.0
            if j - i > 1 and k < 0 and b is not None and getattr(table, "shear", False):      # doubt=13: turned down as a whole, though it looks like a character: its parts are not other characters
                s, near = nearest(table, b)
                if s >= th and table[near][1] != "?": refused.append((b, table[near][1]))
            if j - i > 1 and k < 0: continue          # unmatched pieces are reported one by one
            if b is None: b = glyphs.bitmap(units[i:j], evenodd=getattr(subs, "evenodd", False))
            cand = (best[i][0] + gain, best[i][1] + [(b, k, j - i)])
            if best[j] is None or cand[0] > best[j][0] + 1e-9 or (abs(cand[0] - best[j][0]) <= 1e-9 and len(cand[1]) < len(best[j][1])):
                best[j] = cand
    out = []; parts = best[n][1]; lost = [b for b, k, _ in parts if k < 0]
    # an accepted part inside an unmatched one is its hole or its dot (the inside of an unknown "8" looks like "・"): not a character (2026-12-22)
    parts = [(b, -1 if k >= 0 and any(u[0] <= b[0] + 0.1 and b[2] <= u[2] + 0.1 for u in lost) or k >= 0 and m == 1 and getattr(table, "whole", False) and any(same_glyph(b, u) for u in lost) else k) for b, k, m in parts]
    if refused: parts = [(b, -1 if k >= 0 and any(c != table[k][1] and u[0] <= b[0] + 0.1 and b[2] <= u[2] + 0.1 and u[1] <= b[1] + 0.1 and b[3] <= u[3] + 0.1 for u, c in refused) else k) for b, k in parts]
    for b, k in parts:                                # merge neighbouring unmatched pieces that overlap in x
        if k < 0 and out and out[-1][1] < 0 and b[0] < out[-1][0][2]:
            prev = out[-1][0]; out[-1] = ((min(prev[0], b[0]), min(prev[1], b[1]), max(prev[2], b[2]), max(prev[3], b[3]), 0, 0, []), -1)
        else: out.append((b, k))
    return out

def whole_marks(table, parts):
    """Added 2026-12-24 (results/preregistration-bold-2026-12.md): in a run of imitated bold, a small mark or a dash right beside an unread piece may be
    a piece of that character, and one inside another character's box is (the dot of 海): "?".
    When less than half of the run is read, the characters that depend on their size are "?" too (a － was read as ー)."""
    if 2 * sum(b[2] - b[0] for b, k in parts if k >= 0) < sum(b[2] - b[0] for b, _ in parts):     # the table does not know the size of this run
        parts = [(b, -1 if k >= 0 and table[k][1] in SIZE_PAIRS | LOW | MID | DASH else k) for b, k in parts]
    h = max(b[3] - b[1] for b, _ in parts); lost = [b for b, k in parts if k < 0]
    return [(b, -1 if k >= 0 and table[k][1] in LOW | MID | DASH and (any(u[0] - MARK_GAP * h <= b[2] and b[0] <= u[2] + MARK_GAP * h for u in lost)
             or any(u is not b and u[0] < b[0] and b[2] < u[2] and u[1] < b[1] and b[3] < u[3] for u, _ in parts)) else k) for b, k in parts]

MARK_GAP, FIGURES = 0.3, set("0123456789.,-+%()")
HOLD = 0.30      # a page with more than this share of "?" glyphs is held for a person (fixed in
                 # results/preregistration-orientation-2026-11.md before it was tested)
TURNS = (0, 90, 180, 270)
SAMPLE = 400     # at most this many glyphs are tried per orientation

def turn(fills, deg):
    """The fills turned clockwise by `deg` (a multiple of 90): undoes a page turned counter-clockwise."""
    f = {0: lambda x, y: (x, y), 90: lambda x, y: (y, -x), 180: lambda x, y: (-x, -y), 270: lambda x, y: (-y, x)}[deg]
    out = []
    for fl in fills:
        g = glyphs.Fill([f(x, y) for x, y in s] for s in fl).like(fl); out.append(g)
    return out

SKEW_SIZE = 0.10   # two contours pair up only if width and height differ by at most this share
SKEW_MIN_PAIRS = 20
SKEW_MIN_DEG = 0.05
SKEW_HOLD_DEG = 10.0   # a page tilted more than this is held for a person (the tilt is measured less precisely)
SKEW_SAMPLE = 3000
SKEW_CELL = 20.0   # pt: neighbours are looked for in the 3x3 grid cells around a contour

def skew(fills, level=False):
    """The page's tilt in degrees, in (-45, 45]: the median angle between each contour's centre and
    the centre of the nearest contour of about the same size, folded by 90 degrees (text lines and
    columns both give 0 on an upright page). None if fewer than SKEW_MIN_PAIRS pairs.
    level (added 2026-12-25, doubt=11): 0 if more pairs lie within SKEW_MIN_DEG of 0 than of the median. On a page of slanted chart shapes the median is an angle hardly any pair has."""
    subs = [s for fl in fills for s in fl]
    step = max(1, len(subs) // SKEW_SAMPLE); boxes = []
    for s in subs[::step]:
        xs = [x for x, _ in s]; ys = [y for _, y in s]
        w, h = max(xs) - min(xs), max(ys) - min(ys)
        if max(w, h) < 1.0: continue
        boxes.append(((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, w, h))
    grid = {}
    for i, (cx, cy, _, _) in enumerate(boxes):
        grid.setdefault((int(cx // SKEW_CELL), int(cy // SKEW_CELL)), []).append(i)
    angles = []
    for i, (cx, cy, w, h) in enumerate(boxes):
        gx, gy = int(cx // SKEW_CELL), int(cy // SKEW_CELL); best = None
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for j in grid.get((gx + dx, gy + dy), ()):
                    if j == i: continue
                    x2, y2, w2, h2 = boxes[j]
                    if abs(w2 - w) > SKEW_SIZE * max(w, w2) or abs(h2 - h) > SKEW_SIZE * max(h, h2): continue
                    d = (x2 - cx) ** 2 + (y2 - cy) ** 2
                    if d > 1e-6 and (best is None or d < best[0]): best = (d, x2 - cx, y2 - cy)
        if best:
            a = math.degrees(math.atan2(best[2], best[1]))
            angles.append(-((-a + 45) % 90 - 45))        # fold into (-45, 45]
    if len(angles) < SKEW_MIN_PAIRS: return None
    angles.sort(); n = len(angles)
    mid = angles[n // 2] if n % 2 else (angles[n // 2 - 1] + angles[n // 2]) / 2
    if level and sum(abs(a) <= SKEW_MIN_DEG for a in angles) > sum(abs(a - mid) <= SKEW_MIN_DEG for a in angles): return 0.0
    return mid

def rotate(fills, deg):
    """The fills turned counter-clockwise by `deg` (any angle) about the origin."""
    c, s_ = math.cos(math.radians(deg)), math.sin(math.radians(deg)); out = []
    for fl in fills:
        g = glyphs.Fill([(c * x - s_ * y, s_ * x + c * y) for x, y in sub] for sub in fl).like(fl); out.append(g)
    return out

def enlarge(fills, z):
    out = []
    for fl in fills:
        g = glyphs.Fill([(x * z, y * z) for x, y in s] for s in fl).like(fl); out.append(g)
    return out

def accepted(table, fills, th):
    """How many of about SAMPLE fills the table accepts whole."""
    return sum(_draw(table, fl, th)[1] >= 0 for fl in fills[::max(1, len(fills) // SAMPLE)])

def orientation(table, fills, th):
    """The turn (0/90/180/270) under which the table accepts the most glyphs. A fill counts
    once if it matches whole, otherwise each of its x-overlap groups that matches counts."""
    step = max(1, len(fills) // SAMPLE); sample = fills[::step]
    best = None
    for deg in TURNS:
        n = 0
        for fl in turn(sample, deg):
            if _draw(table, fl, th)[1] >= 0: n += 1; continue
            if len(fl) > 1:
                n += sum(_draw(table, glyphs.Fill(g), th, fl.evenodd)[1] >= 0
                         for g in glyphs.split_glyphs(list(fl)))
        if best is None or n > best[1]: best = (deg, n)
    return best[0]

Z_MIN, Z_MAX, Z_STEP = 0.6, 1.7, 1.01
Z_OWN = 10      # doubt=15
Z_SAMPLE, Z_ROUNDS, Z_VOTES, Z_TOP, Z_STRETCH = 100, 12, 8, 40 if glyphs.FILL_AND_STROKE else 12, 1.2     # Z_TOP was 12 until 2026-12-24: the right enlargement could miss the list by a hair
ONE = (1.0, 1.0)
Z_NEAR, Z_SHARE, Z_TH = 8, 0.375, 0.85
Z_DOT, Z_LIKE = 3.0, 4
ROUND = set("0Oo０Ｏｏ")      # an O that is a 0 at another size
Z_AROUND = (0.995, 1.005, 0.99, 1.01, 0.985, 1.015, 0.98, 1.02)
AREA, AREA_VOTES, AREA_SHARE, AREA_TRIES = 60.0, 5, 0.4, 80
SIZE_PAIRS = set("っつッツゃやャヤゅゆュユょよョヨぁあァアぃいィイぅうゥウぇえェエぉおォオゎわヮワヵカヶケヵか" "cCoOsSvVwWxXzZpPkK" "〇○◯°゜˚" "一ー－-‐―—–" "lI|｜" "エ工ニ二ロ口カ力ハ八ト卜タ夕ヘへベべペぺリり")

def outline(fl):
    """The box of an unread fill, in the place of its bitmap (drawing a chart's large shapes only to report "?" took most of the time)."""
    xs = [x for s in fl for x, _ in s]; ys = [y for s in fl for _, y in s]
    return (min(xs), min(ys), max(xs), max(ys), 0, 0, [])

def one_character(fl):
    """doubt=16: may this fill of several outlines, none of them known, be one character? Not a dotted or dashed rule (dots only, or thinner than a point), not a run of characters."""
    w, h = extent(fl); return min(w, h) >= 1.0 and w <= MAXWIDTH * h and h <= 5 * w and any(max(extent([s])) >= 2.0 for s in fl)

def zoomed(fl, z):
    zx, zy = z; return glyphs.Fill([(x * zx, y * zy) for x, y in s] for s in fl).like(fl)

def extent(fl):
    xs = [x for s in fl for x, _ in s]; ys = [y for s in fl for _, y in s]
    return max(xs) - min(xs), max(ys) - min(ys)

def plain(table, k, bold):
    """The entry k, or -1 if it was seen only in imitated bold and those do not count (2026-12-24)."""
    return k if k < 0 or bold or not isinstance(table[k][0], glyphs.Bold) else -1

def kinds(fills):
    """One of each shape: fills of the same width, height and number of points are taken for the same drawing (added 2026-12-24, doubt=9). A chart repeats its markers
    hundreds of times, and in a sample of the page's fills they left too few of the digits of its axis to find their enlargement."""
    out = {}
    for fl in fills: w, h = extent(fl); out.setdefault((round(w, 1), round(h, 1), sum(map(len, fl))), fl)
    return list(out.values())

def best_zoom(table, fills, th, bold=False, own=0):
    """(votes, (zx, zy)): the enlargement under which the table accepts the most of these fills (a sample of them). Width and height have their own
    factor: a pasted table can be stretched. Candidates come from the measures alone: the glyphs of one pasted table agree on the ratio to their
    own table entries, every other entry points somewhere else. Sizes seen only in imitated bold (glyphs.Bold, 2026-12-24) give no candidates.
    own (doubt=15, added 2026-12-25): the candidates most frequent by themselves are tried too, not only those with frequent neighbours: with a large table chance fills
    the neighbourhoods, and the right one, sharp and alone, falls off the list. They are tried at the median of what was measured, not at the step (0.995 lies between two steps of 1%)."""
    fills = fills[::max(1, len(fills) // Z_SAMPLE)]; bins = {}
    known = getattr(table, "_wh", None)
    if known is None or known[0] != len(table):
        known = (len(table), sorted({(round(e[0][2] - e[0][0], 2), round(e[0][3] - e[0][1], 2)) for e in table if e[1] != "?" and not isinstance(e[0], glyphs.Bold) and e[1] not in SIZE_PAIRS | BARS and min(e[0][2] - e[0][0], e[0][3] - e[0][1]) > 1.5}))
        table._wh = known
    step = math.log(Z_STEP)
    for fl in fills:
        w, h = extent(fl)
        if min(w, h) <= 1.0: continue
        mine = set()
        for W, H in known[1]:
            a, b = W / w, H / h
            if Z_MIN < a < Z_MAX and Z_MIN < b < Z_MAX and 1 / Z_STRETCH < a / b < Z_STRETCH: mine.add((round(math.log(a) / step), round(math.log(b) / step)))
        for m in mine: bins[m] = bins.get(m, 0) + 1
    if not bins: return 0, (1.0, 1.0)
    first = sorted(bins, key=lambda m: -bins[m])[:200]
    top = sorted(first, key=lambda m: -sum(bins.get((m[0] + i, m[1] + j), 0) for i in (-1, 0, 1) for j in (-1, 0, 1)) - bins[m])[:Z_TOP]; tries = [(Z_STEP ** a, Z_STEP ** b) for a, b in top]
    if own:
        inside = {m: ([], []) for m in first[:own]}
        for fl in fills:
            w, h = extent(fl)
            if min(w, h) <= 1.0: continue
            for W, H in known[1]:
                a, b = W / w, H / h
                if Z_MIN < a < Z_MAX and Z_MIN < b < Z_MAX and 1 / Z_STRETCH < a / b < Z_STRETCH and (m := (round(math.log(a) / step), round(math.log(b) / step))) in inside: inside[m][0].append(a); inside[m][1].append(b)
        tries += [tuple(sorted(q)[len(q) // 2] for q in v) for v in inside.values()]
    votes = lambda z: sum(1 for fl in fills if (k := plain(table, _draw(table, zoomed(fl, z), th)[1], bold)) >= 0 and table[k][1] not in SIZE_PAIRS | BARS)
    v, z = max((votes(z), z) for z in tries)
    for _ in range(2):                                 # climb to the middle of the peak
        v, z = max([(v, z)] + [(votes(y), y) for y in ((z[0] * f, z[1] * g) for f, g in ((0.995, 1), (1.005, 1), (1, 0.995), (1, 1.005)))])
    return v, z

def unsure(table, b, th):
    """The characters of the entry this bitmap matches when the table cannot tell them apart ("?"), NFKC; empty otherwise."""
    if not b[6]: return set()                          # only measured, not drawn: no entry has its size
    s, k = nearest(table, b)
    return {unicodedata.normalize("NFKC", c) for c in table[k][3]} if k >= 0 and table[k][1] == "?" and accepts(table[k], s, th) else set()

STACK_X, STACK_GAP, DOTS = 0.15, 6.0, set(".．・･")

def stacked(items, table=None):
    """Added 2026-12-23 (results/preregistration-three-2026-12.md): dots right above one another, of one size and at most STACK_GAP of it apart, are the two
    halves of a colon (or a dotted line), not two full stops. Returns the positions of those that were read.
    With table (doubt=3, results/preregistration-dash-2026-12.md) only shapes read as a dot; without it an s right above an s counts too, which was a mistake."""
    dots = {}; out = []
    for i, (b, k, _) in enumerate(items):
        w, h = b[2] - b[0], b[3] - b[1]
        if max(w, h) <= 4.0 and min(w, h) >= 0.8 * max(w, h) and w > 0: dots.setdefault((int(b[0] // 5), int(b[1] // 10)), []).append(i)
    for (cx, cy), g in dots.items():
        near = [j for a in (-1, 0, 1) for c in (-2, -1, 0, 1, 2) for j in dots.get((cx + a, cy + c), ())]
        for i in g:
            if items[i][1] < 0 or (table is not None and table[items[i][1]][1] not in DOTS): continue
            b = items[i][0]; w, h = b[2] - b[0], b[3] - b[1]
            if any(j != i and abs(items[j][0][0] - b[0]) <= STACK_X and abs(items[j][0][2] - b[2]) <= STACK_X and abs(items[j][0][3] - items[j][0][1] - h) <= STACK_X and 0 < abs(items[j][0][1] - b[1]) <= STACK_GAP * h for j in near): out.append(i)
    return out

PAIR_X, PAIR_GAP, SLANT = 0.15, 0.6, 0.45

def paired(items, table, slant=0.0):
    """Added 2026-12-23 (results/preregistration-equals-2026-12.md): two dashes of the same length right above one another, at most PAIR_GAP of that length
    apart, are the two lines of an equals sign whose size the table does not have, not two dashes. Returns the positions of both.
    slant (added 2026-12-24, results/preregistration-bold-2026-12.md): in imitated italics the upper line lies up to that share of the distance further right."""
    cells, out = {}, set()
    for i, (b, k, _) in enumerate(items):
        if k >= 0 and table[k][1] in DASH: cells.setdefault((int(b[0] // 5), int(b[1] // 20)), []).append(i)
    for (cx, cy), g in cells.items():
        near = [j for a in (-1, 0, 1) for c in (-1, 0, 1) for j in cells.get((cx + a, cy + c), ())]
        for i in g:
            b = items[i][0]
            for j in near:
                n = items[j][0]
                if j != i and all(-PAIR_X <= (n[e] - b[e]) * (1 if n[1] > b[1] else -1) <= PAIR_X + slant * abs(n[1] - b[1]) for e in (0, 2)) and 0 < abs(n[1] - b[1]) <= PAIR_GAP * (b[2] - b[0]): out.add(i)
    return out

def strokes(items, table):
    """Added 2026-12-25 (results/preregistration-unknown-2026-12.md, round 2), doubt=10: dashes that are a piece of something else. Two dashes of different
    lengths, one centred above the other, are the lines of a ニ, 二 or 三 the table does not have; a dash among BAR_MIN or more shapes of its width that stand
    on (or hang from) the same line at other heights, or of its height that start (or end) at the same place at other lengths, is a low bar of a chart. Returns their positions."""
    marks = [i for i, (_, k, _) in enumerate(items) if k >= 0 and table[k][1] in DASH]; out = set()
    for i in marks:
        b = items[i][0]; w, h = b[2] - b[0], b[3] - b[1]
        for j in marks:
            n = items[j][0]; m = n[2] - n[0]
            if j != i and 0 < abs(n[1] - b[1]) <= LINES_GAP * max(w, m) and min(w, m) >= 0.5 * max(w, m) and abs(n[0] + n[2] - b[0] - b[2]) <= 0.2 * max(w, m): out |= {i, j}
        for lo, hi, size, other in ((1, 3, w, h), (0, 2, h, w)):
            for e in (lo, hi):
                if sum(abs(q[e] - b[e]) <= 0.1 and abs((q[2 + 1 - lo] - q[1 - lo]) - size) <= max(0.05, 0.02 * size) and abs((q[hi] - q[lo]) - other) > 0.1 * other for q, _, _ in items) >= BAR_MIN: out.add(i)
    return out
BAR_MIN, LINES_GAP = 3, 1.0

def chained(items, table):
    """doubt=12 (added 2026-12-25): a small mark that stands end to end with a shape of its own width (or height) is a piece of a frame drawn in pieces, not a dot. Returns their positions."""
    cells, out = {}, []
    for j, (q, _, _) in enumerate(items):
        for g in {(int(x // 10), int(y // 10)) for x in (q[0], q[2]) for y in (q[1], q[3])}: cells.setdefault(g, []).append(j)
    for i, (b, k, _) in enumerate(items):
        if k < 0 or table[k][1] not in LOW | MID: continue
        near = {j for x in (b[0] - 0.1, b[2] + 0.1) for y in (b[1] - 0.1, b[3] + 0.1) for j in cells.get((int(x // 10), int(y // 10)), ())}
        for q in (items[j][0] for j in near if j != i):
            if any(abs(q[a] - b[a]) <= 0.03 and abs(q[a + 2] - b[a + 2]) <= 0.03 and min(abs(q[c] - b[c + 2]), abs(q[c + 2] - b[c])) <= 0.03 for a, c in ((0, 1), (1, 0))): out.append(i); break
    return out

VOICED = {chr(c) for c in range(0x3041, 0x30FB) if any(len(unicodedata.normalize("NFC", chr(c) + m)) == 1 for m in "\u3099\u309a")}

UPPER = RINGS | set("。.．・･゛ﾞ")

def unvoiced(items, table, marks=False):
    """Added 2026-12-23 (results/preregistration-donors-2026-12.md): a kana that has a voiced form, with a small unread shape at its upper right, is probably
    the body of the voiced one (the table has the plain kana in this size but not the voiced one). Returns the positions of such kana.
    marks (added 2026-12-25, doubt=11): the mark may have been read as a small ring or dot (the ring of プ as 。); at the upper right of a kana it is neither."""
    cells, out = {}, []
    for b, k, _ in items:
        if k < 0 or marks and table[k][1] in UPPER: cells.setdefault((int(b[0] // 20), int(b[1] // 20)), []).append(b)
    for i, (b, k, _) in enumerate(items):
        if k < 0 or table[k][1] not in VOICED: continue
        w, h = b[2] - b[0], b[3] - b[1]; size = max(w, h)
        for n in (n for a in (-1, 0, 1) for c in (-1, 0, 1) for n in cells.get((int(b[0] // 20) + a, int(b[1] // 20) + c), ())):
            x, y = ((n[0] + n[2]) / 2 - b[0]) / w, ((n[1] + n[3]) / 2 - b[1]) / h
            if max(n[2] - n[0], n[3] - n[1]) <= 0.5 * size and 0.4 <= x <= 1.3 and 0.5 <= y <= 1.4: out.append(i); break
    return out

def regions(table, items, src, th, doubt=False, heavy=frozenset(), where=None, late=(), gone=None):
    """Added 2026-12-23 (results/preregistration-scale-2026-12.md). A report can paste each table or chart at its own scale, another one every month.
    items = [(bitmap, k, flag)], src = the fill of each item, None if it is a part of one. Repeatedly: the enlargement under which most of the unread
    fills are accepted; a fill is read under it only if at least Z_SHARE of its Z_NEAR nearest glyphs are accepted under it too, those already read as
    the same character as before, so one odd shape cannot choose its own size. A glyph read at its printed size inside such a region is "?" if the region's size says otherwise.
    A character that depends on its size is also "?" when most glyphs around it are not read at the printed size.
    A dot (3 pt or less) is never read under an enlargement when half of its 4 nearest shapes are dots of its size (added 2026-12-23,
    results/preregistration-dotrule-2026-12.md). Characters that are another character when enlarged (SIZE_PAIRS) stay "?". Changes items in place; returns the enlargements used.
    doubt (added 2026-12-23, results/preregistration-doubt-2026-12.md): a shape that is ambiguous at its printed size (O and 0 alike) is not read as
    one of those characters under an enlargement: the enlarged entry has the same look-alike, it was only never seen at that size.
    doubt=4 (results/preregistration-standard2-2026-12.md): nor as any other character: the table knows the shape at its printed size, so it is not enlarged (a 6 the table
    could not tell from 0 and 9 was read as an enlarged 5). Many sizes are tried, so a chance match is likelier than at the printed size: at least Z_TH alike.
    heavy (added 2026-12-24, results/preregistration-bold-2026-12.md, addendum): items from imitated bold. They are nobody's neighbours (but for the characters that depend on their size), and they are only tried once the rest is done.
    late (doubt=16, results/preregistration-whole-2026-12.md): (position, number of pieces, box, fill) of the shapes split into pieces none of which is read. When the search has come to its end as without them, each becomes
    one item at the place of its first piece (the other places go into `gone`) and the search goes on."""
    if doubt >= 4: th = max(th, Z_TH)
    own = 0; gone = set() if gone is None else gone
    zs = [ONE if k >= 0 else None for _, k, _ in items]; cell = 25.0; mid, big, grid, full, wh, cells, hood = [], [], {}, {}, [], {}, {}
    def place():
        for v in (mid, big, grid, full, wh, cells, hood): v.clear()
        mid.extend(((b[0] + b[2]) / 2, (b[1] + b[3]) / 2) for b, _, _ in items); wh.extend((b[2] - b[0], b[3] - b[1]) for b, _, _ in items)
        big.extend(i for i, (w, h) in enumerate(wh) if 2.0 <= max(w, h) < 40 and i not in gone)
        for i in big:
            for g in (full,) if i in heavy else (full, grid): g.setdefault((int(mid[i][0] // cell), int(mid[i][1] // cell)), []).append(i)
        for i, (x, y) in enumerate(mid):
            if i not in gone: cells.setdefault((int(x // 10), int(y // 10)), []).append(i)
    place()
    def near(i, grid=grid):
        x, y = mid[i]; gx, gy = int(x // cell), int(y // cell)
        c = [j for a in (-1, 0, 1) for b in (-1, 0, 1) for j in grid.get((gx + a, gy + b), ()) if j != i]
        return sorted(c, key=lambda j: (mid[j][0] - x) ** 2 + (mid[j][1] - y) ** 2)[:Z_NEAR]
    used, dead = [], set()
    def dotted(i):
        """A dot among its like: a dotted rule or a chart's markers, which would vouch for each other."""
        w, h = wh[i]
        if max(w, h) > Z_DOT or min(w, h) < 0.8 * max(w, h): return False
        x, y = mid[i]; gx, gy = int(x // 10), int(y // 10)
        n = sorted((j for a in (-1, 0, 1) for b in (-1, 0, 1) for j in cells.get((gx + a, gy + b), ()) if j != i), key=lambda j: (mid[j][0] - x) ** 2 + (mid[j][1] - y) ** 2)[:Z_LIKE]
        return bool(n) and 2 * sum(abs(wh[j][0] - w) <= 0.15 and abs(wh[j][1] - h) <= 0.15 for j in n) >= len(n)
    bold = not heavy and not any(isinstance(e[0], glyphs.Bold) for e in table); rounds = 0     # first without the entries seen only in imitated bold, then with them (2026-12-24)
    searched = False
    def reads(z, bold, around=()):
        """Read what the enlargement z reads and its neighbours confirm; returns (how many, what was accepted without them).
        around: enlargements under which the shape must not be one the table cannot tell apart (an O that just fits a 0 two percent off)."""
        seen = {}
        def at(i):                                     # what glyph i is under z
            if i not in seen: seen[i] = plain(table, _draw(table, zoomed(src[i], z), th)[1], bold) if src[i] is not None else -1
            return seen[i]
        def agrees(j): return at(j) >= 0 and (items[j][1] < 0 or same_char(table[at(j)][1], table[items[j][1]][1]))
        hit = [i for i in range(len(items)) if zs[i] is None and (bold or i not in heavy) and at(i) >= 0]; new = []
        for i in hit:
            n = hood.setdefault(i, near(i))
            if len(n) >= 3 and sum(map(agrees, n)) >= Z_SHARE * len(n) and not dotted(i): new.append(i)
        if around: new = [i for i in new if not any(unicodedata.normalize("NFKC", table[at(i)][1]) in unsure(table, glyphs.bitmap(zoomed(src[i], y)), th) for y in around)]
        if new: used.append([round(q, 4) for q in z])
        for i in new:
            zs[i] = z
            if table[at(i)][1] not in SIZE_PAIRS and not (doubt >= 9 and table[at(i)][1] in TWINS) and not (doubt >= 10 and table[at(i)][1] in RINGS) and not (doubt and (u := unsure(table, items[i][0], th)) and (doubt >= 4 or unicodedata.normalize("NFKC", table[at(i)][1]) in u)): items[i] = (items[i][0], at(i), False)
        return len(new), set(hit) - set(new)
    def by_area():
        """doubt=9: one area of AREA points after another, the fullest first. On a page with many charts the enlargement most shapes agree on can be a chance, and hide those of the charts."""
        done = set()
        for _ in range(AREA_TRIES):
            areas = {}
            for i in big:
                if zs[i] is None and src[i] is not None and i not in heavy: areas.setdefault((int(mid[i][0] // AREA), int(mid[i][1] // AREA)), []).append(src[i])
            areas = {g: kinds(v) for g, v in areas.items() if g not in done}; areas = {g: v for g, v in areas.items() if len(v) >= AREA_VOTES}
            if not areas: break
            g = max(sorted(areas), key=lambda g: len(areas[g])); votes, z = best_zoom(table, areas[g], th, own=own)
            if votes < max(AREA_VOTES, AREA_SHARE * len(areas[g])) or not reads(z, False)[0]: done.add(g)
    def search():
        nonlocal rounds, bold, searched, own, dead
        while rounds < Z_ROUNDS:
            rounds += 1; todo = [i for i in big if zs[i] is None and src[i] is not None and i not in dead and (bold or i not in heavy)]
            votes, z = best_zoom(table, (kinds if doubt >= 9 and not searched else list)([src[i] for i in todo]), th, bold, own) if len(todo) >= Z_VOTES else (0, None)
            if votes < Z_VOTES:
                if doubt >= 9 and not searched: by_area(); searched, rounds, dead = True, 0, set(); continue      # then every fill, as before: an axis of three different figures, each many times
                if bold and doubt >= 15 and not own: own, searched, rounds, dead = Z_OWN, False, 0, set(); continue      # what is still unread, with the candidates that are frequent by themselves
                if bold: break
                bold, rounds, dead = True, 0, set(); continue
            dead |= reads(z, bold)[1]
    def widen():                                        # doubt=9: a narrow shape ("1", ",") fits its entry only within a percent or so: try around what was found
        found = [tuple(z) for z in used]
        for z in found:
            for f in Z_AROUND: reads((z[0] * f, z[1] * f), bold, found)
    search()
    if doubt >= 9: widen()
    if late:                                            # what was found so far stays; now the split shapes as wholes, first under the enlargements the page is known to have
        for i, n, box, fl in late: items[i] = (box, -1, False); src[i] = fl; gone.update(range(i + 1, i + n))
        place(); rounds, searched, dead = 0, False, set()
        for z in list(dict.fromkeys(map(tuple, used))): reads(z, bold)
        search(); widen()
    for i, (b, k, _) in enumerate(items):              # read at the printed size, but standing among enlarged or unread ones
        if zs[i] != ONE: continue
        if table[k][1] in SIZE_PAIRS | set("_￣"):
            n = near(i, full)
            if n and sum(zs[j] == ONE for j in n) < Z_SHARE * len(n): items[i] = (b, -1, False); continue
        if not used: continue
        n = hood.setdefault(i, near(i)); around = [zs[j] for j in n if zs[j] not in (None, ONE)]
        if len(around) < max(2, Z_SHARE * len(n)): continue
        z = sorted(around)[len(around) // 2]; kz = _draw(table, zoomed(src[i], z), th)[1] if src[i] is not None else -1
        if doubt >= 9 and kz < 0 and src[i] is not None and table[k][1] not in ROUND and (max(abs(q - 1) for q in z) < 0.05 or any(j >= 0 and same_char(table[j][1], table[k][1]) for f in Z_AROUND for j in [_draw(table, zoomed(src[i], (z[0] * f, z[1] * f)), th)[1]])): continue     # the region has this size but for the tolerance: no contradiction
        if doubt >= 17 and kz < 0: continue             # the table has nothing like it at that size: no contradiction
        if kz < 0 or not same_char(table[kz][1], table[k][1]): items[i] = (b, -1, False)
    if doubt >= 17:                                     # two outlines around one centre, one hardly larger: 。 in two pieces, neither of them a point
        ring = set()
        for i in range(len(items)):
            if i in gone or items[i][1] < 0 or max(wh[i]) > Z_DOT: continue
            for j in (j for a in (-1, 0, 1) for c in (-1, 0, 1) for j in cells.get((int(mid[i][0] // 10) + a, int(mid[i][1] // 10) + c), ())):
                if max(wh[i]) < max(wh[j]) <= 2 * max(wh[i]) and all(abs(mid[j][q] - mid[i][q]) + wh[i][q] / 2 <= wh[j][q] / 2 + 0.05 for q in (0, 1)): ring |= {i, j}
        for i in ring: items[i] = (items[i][0], -1, False)
    if where is not None: where[:] = zs
    return used

L_NEAR, L_MIN, L_SHARE, L_ZOOM, L_SAME, L_GAP = 6, 3, 0.75, 0.06, 0.01, 8.0

def on_line(table, items, src, zs, th, heavy=frozenset()):
    """doubt=14 (added 2026-12-25, results/preregistration-line-2026-12.md): characters told apart by their size (s and S, 口 and ロ, the minus sign) stay "?" under an enlargement.
    An issue printed 4% larger than the table's has one in every line. Such a shape is read when at least L_MIN of its L_NEAR nearest glyphs on the same line, and L_SHARE of them,
    were read under one and the same small enlargement (L_ZOOM) and stood in the table in one and the same font size, and under that enlargement the shape is like
    one character only of the table in that font size. On a line in the table's own size nothing is done: what is "?" there is in doubt for another reason (an i among I, 2026-12-25). Entries the table cannot tell apart stay "?", and so do 一 and ー. A minus sign must stand right before a digit.
    zs = the enlargement of each item. Changes items in place; returns the positions read."""
    near = lambda a, b: abs(a / b - 1) <= L_SAME
    sizes = getattr(table, "sizes", {}); rows = {}; out = []
    for j, (b, k, _) in enumerate(items):
        if k >= 0 and zs[j] is not None and j not in heavy and k in sizes and table[k][1].isalnum() and table[k][1] not in SIZE_PAIRS | SIMPLE: rows.setdefault(int((b[1] + b[3]) / 2 // 10), []).append(j)
    for i, (b, k, _) in enumerate(items):
        if k >= 0 or src[i] is None or i in heavy or max(b[2] - b[0], b[3] - b[1]) >= 40: continue
        x, y = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
        c = [(max(items[j][0][0] - x, x - items[j][0][2], 0) / (items[j][0][3] - items[j][0][1]), j) for r in (-1, 0, 1) for j in rows.get(int(y // 10) + r, ()) if items[j][0][1] - 0.3 * (items[j][0][3] - items[j][0][1]) <= y <= items[j][0][3]]
        c = [j for d, j in sorted(c)[:L_NEAR] if d <= L_GAP]
        if len(c) < L_MIN: continue
        z = tuple(sorted(zs[j][a] for j in c)[len(c) // 2] for a in (0, 1)); same = [j for j in c if near(zs[j][0], z[0]) and near(zs[j][1], z[1])]
        if not L_SAME < max(abs(q - 1) for q in z) <= L_ZOOM or len(same) < max(L_MIN, L_SHARE * len(c)): continue
        pts = [{q for _, q in sizes[items[j][1]]} for j in same]; votes = {q: sum(any(near(q, r) for r in v) for v in pts) for v in pts for q in v}; pt = max(sorted(votes), key=votes.get)
        if votes[pt] < max(L_MIN, L_SHARE * len(c)) or any(v == votes[pt] and not near(q, pt) for q, v in votes.items()): continue      # no one font size
        hits = {}
        for f in (1.0, 0.995, 1.005, 0.99, 1.01):
            g = glyphs.bitmap(zoomed(src[i], (z[0] * f, z[1] * f)), evenodd=src[i].evenodd)
            for e in table.candidates(g):
                if isinstance(table[e][0], glyphs.Bold) or not any(near(q, pt) for _, q in sizes.get(e, ())): continue
                s = glyphs.dice(table[e][0], g)
                if s >= max(th, Z_TH): hits[e] = max(hits.get(e, 0), s)
        names = {unicodedata.normalize("NFKC", table[e][1]) for e in hits}
        if len(names) != 1: continue
        ch = min(names)
        if ch in "一ー?" or ch in TWINS or not (ch.isalnum() or ch in DASH): continue
        if ch in DASH and not any(q[1] >= 0 and unicodedata.normalize("NFKC", table[q[1]][1]).isdigit() and 0 <= q[0][0] - b[2] <= 0.5 * pt and q[0][1] - 0.1 * pt <= y <= q[0][3] for q in items): continue
        if len(src[i]) > 1 and ch in "lI|1!": continue      # i, whose dot is near its stem
        out.append((i, max(hits, key=hits.get)))
    for i, e in out: items[i] = (items[i][0], e, False)
    return [i for i, _ in out]

RUN_SHARE, RUN_MIN, RUN_ROUNDS = 0.8, 4, 6

def bold_runs(table, items, runs, th):
    """Added 2026-12-24 (results/preregistration-bold-2026-12.md, addendum): a run of imitated bold in a size the table does not have. The enlargement comes
    from the shapes of all such runs; a run is read under it only if RUN_SHARE of its width is accepted there and at least RUN_MIN shapes are. Characters that
    are another character when enlarged stay "?". runs = [(first item, number of items, fill)]. Changes items in place (their number too); returns the enlargements used."""
    th = max(th, Z_TH); width = lambda ps: sum(b[2] - b[0] for b, _, *_ in ps); used = []; new = {}
    todo = [r for r in runs if sum(b[2] - b[0] for b, k, _ in items[r[0]:r[0] + r[1]] if k >= 0) < RUN_SHARE * width(items[r[0]:r[0] + r[1]])]
    for _ in range(RUN_ROUNDS):
        part = [glyphs.Fill(g).like(fl) for _, _, fl in todo for g in glyphs.split_glyphs(fl)]
        part = [g for g in part if 2.0 <= max(extent(g)) < 40]
        if len(part) < RUN_MIN: break
        votes, z = best_zoom(table, part, th, True)
        if votes < RUN_MIN: break
        hit = []
        for r in todo:
            cut = whole_marks(table, _split(table, zoomed(r[2], z), th)); good = [p for p in cut if p[1] >= 0]
            if len(good) >= RUN_MIN and width(good) >= RUN_SHARE * width(cut):
                hit.append(r); new[r[0]] = [((b[0] / z[0], b[1] / z[1], b[2] / z[0], b[3] / z[1], 0, 0, []), -1 if k >= 0 and table[k][1] in SIZE_PAIRS else k, False) for b, k in cut]
        if not hit: break
        used.append([round(q, 4) for q in z]); todo = [r for r in todo if r[0] not in new]
    for a, n, _ in sorted(runs, key=lambda r: -r[0]):
        if a in new: items[a:a + n] = new[a]
    return used

P_SIZE, P_GAP, P_GAP1, P_WIDE, P_FOOT, P_FREE = (0.06, 0.25), 0.6, 0.8, (0.2, 1.0), (-0.08, 0.22), 0.7

def points(table, items, gap=None):
    """Added 2026-12-23 (results/preregistration-point-2026-12.md). At many sizes "." and "・" are the same round dot, so the table says "?". An unread dot
    is a decimal point when it stands between a digit read by the table and another digit, or an unread shape that could be one (P_WIDE), both of about
    the same height and on the same line, at most P_GAP of their height away (P_GAP1 from a "1", which is narrow, or an unread shape), and the dot is round or square, P_SIZE of their height, at their foot (P_FOOT). A dot with another one of its size
    within P_FREE of that height (dotted rules, leaders) stays "?". Changes items in place; returns the positions."""
    dot = next((i for c in ".．" for i, e in enumerate(table) if e[1] == c), None)
    if dot is None: return []
    wide = gap or P_GAP
    cell = 10.0; tall, dots = {}, {}
    for i, (b, k, _) in enumerate(items):
        w, h = b[2] - b[0], b[3] - b[1]; x, y = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
        c = unicodedata.normalize("NFKC", table[k][1]) if k >= 0 else ""
        if h > 0 and (c in set("0123456789") or (not c and P_WIDE[0] * h <= w <= P_WIDE[1] * h)): tall.setdefault((int(x // cell), int(y // cell)), []).append((b, c))
        if max(w, h) <= 4.0 and min(w, h) >= 0.8 * max(w, h): dots.setdefault((int(x // cell), int(y // cell)), []).append(i)
    around = lambda g, x, y: [v for a in (-1, 0, 1) for c in (-1, 0, 1) for v in g.get((int(x // cell) + a, int(y // cell) + c), ())]
    out = []
    for i in [i for v in dots.values() for i in v if items[i][1] < 0]:
        b = items[i][0]; w, h = b[2] - b[0], b[3] - b[1]; x, y = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2; sides = []
        for left in (True, False):
            gap = lambda n: b[0] - n[2] if left else n[0] - b[2]
            near = [(n, c) for n, c in around(tall, x, y) if -0.1 * (n[3] - n[1]) <= gap(n) <= (wide if c not in ("", "1") else max(wide, P_GAP1)) * (n[3] - n[1]) and P_FOOT[0] <= (y - n[1]) / (n[3] - n[1]) <= P_FOOT[1]
                    and P_SIZE[0] <= max(w, h) / (n[3] - n[1]) <= P_SIZE[1]]
            if near: sides.append(min(near, key=lambda v: gap(v[0])))
        if len(sides) < 2 or not (sides[0][1] or sides[1][1]): continue
        l, r = sides[0][0], sides[1][0]; H = min(l[3] - l[1], r[3] - r[1])
        if max(l[3] - l[1], r[3] - r[1]) > 1.15 * H or abs(l[1] - r[1]) > 0.1 * H: continue
        def beside(j):
            n = items[j][0]; return j != i and abs(n[2] - n[0] - w) <= 0.25 and abs(n[3] - n[1] - h) <= 0.25 and max(abs((n[0] + n[2]) / 2 - x), abs((n[1] + n[3]) / 2 - y)) < P_FREE * H
        if any(beside(j) for j in around(dots, x, y)): continue
        out.append(i)
    for i in out: items[i] = (items[i][0], dot, False)
    return out

D_LINE, D_BIG, D_SAME, D_NEAR = (12.0, 12.0), 40.0, 20, 4

P_GAP18 = 0.75
M_WIDE, M_THICK, M_GAP, M_MID, M_FREE = (0.28, 0.75), (0.02, 0.16), (-0.02, 0.35), (0.25, 0.55), 0.4

def signs(table, items):
    """doubt=18 (added 2026-12-26, results/preregistration-signs-2026-12.md). A dash is told from a hyphen, a long vowel mark or a line by its size only, so the table
    or `regions` leaves it "?". An unread flat bar is a minus sign when a digit read by the table (height H) follows it on its line at most M_GAP of H away, it is
    M_WIDE of H long and M_THICK of H thick, lies at the middle of the digit (M_MID), and stands free: no character or shape within M_FREE of H to its left but an
    opening bracket, nothing right above or below it, no other bar like it on its line within three lengths (a dashed line). Changes items in place; returns the positions."""
    dash = next((i for c in "-－" for i, e in enumerate(table) if e[1] == c), None)
    if dash is None: return []
    cell = 10.0; grid, out = {}, []
    for i, (b, k, _) in enumerate(items):
        for gx in range(int(b[0] // cell), int(b[2] // cell) + 1):
            for gy in range(int(b[1] // cell), int(b[3] // cell) + 1): grid.setdefault((gx, gy), []).append(i)
    char = lambda i: unicodedata.normalize("NFKC", table[items[i][1]][1]) if items[i][1] >= 0 else ""
    for i, (b, k, _) in enumerate(items):
        w, h = b[2] - b[0], b[3] - b[1]; y = (b[1] + b[3]) / 2
        if k >= 0 or w > 12 or h <= 0 or w < 2 * h: continue
        near = {j for gx in range(int((b[0] - 3 * w) // cell), int((b[2] + 3 * w) // cell) + 1) for gy in range(int((b[1] - 2 * w) // cell), int((b[3] + 2 * w) // cell) + 1) for j in grid.get((gx, gy), ())} - {i}
        H = 0
        for j in near:
            n = items[j][0]; t = n[3] - n[1]
            if t > 0 and char(j) in set("0123456789") and M_GAP[0] <= (n[0] - b[2]) / t <= M_GAP[1] and M_MID[0] <= (y - n[1]) / t <= M_MID[1] and M_WIDE[0] <= w / t <= M_WIDE[1] and M_THICK[0] <= h / t <= M_THICK[1]: H = t
        if not H: continue
        def disturbs(j):
            n = items[j][0]
            if max(n[2] - n[0], n[3] - n[1]) > 4 * H: return False      # the frame of a table
            if n[1] < y < n[3] and b[0] - M_FREE * H < n[2] <= b[0] + 0.1 * w: return char(j) not in set("([{【「<")
            if min(n[2], b[2]) - max(n[0], b[0]) > 0.2 * w and n[1] < y + 0.7 * H and n[3] > y - 0.7 * H: return True
            return abs((n[1] + n[3]) / 2 - y) < 0.1 * H and abs(n[2] - n[0] - w) < 0.25 * w and n[3] - n[1] < 2 * h
        if any(disturbs(j) for j in near): continue
        out.append(i)
    for i in out: items[i] = (items[i][0], dash, False)
    return out

N_NEAR, N_SIDE, N_LOW, N_HIGH, N_TIGHT = 0.6, 1.2, 0.25, 0.7, 0.45

def placed(table, items, th):
    """doubt=19 (added 2026-12-26, results/preregistration-font-2026-12.md; round 2, preregistration-font2-2026-12.md). Two pairs told apart by their place, not by their shape.
    , and ': by the height of the mark's middle on the latin letters and digits beside it (at most N_NEAR of their height away): below N_LOW a comma, above N_HIGH an
    apostrophe; all of them must agree. A mark the table reads is looked at too (round 2: a table that has only the ' of a size read 370 commas as '): the place wins, and a ' without support is "?".
    0 and O, where the table cannot tell them apart: by the nearest latin letter or digit on either side (at most N_SIDE of its height away; one of these just named counts); an
    undecided one that stands nearer is waited for, and a digit on one side and a letter on the other leaves "?". A 0 the table reads with letters only right beside it
    (N_TIGHT), or an O with digits only, is "?" (round 2). Changes items in place; returns the positions."""
    name = lambda k: unicodedata.normalize("NFKC", table[k][1]) if k >= 0 else ""
    entry = {c: next((i for i, e in enumerate(table) if e[1] == c), None) for c in ",'0O"}
    doubtful, seen = {}, {}
    for i, (b, k, _) in enumerate(items):
        if max(b[2] - b[0], b[3] - b[1]) >= 40: continue
        if k >= 0 and name(k) in (",", "'", "0", "O"): seen[i] = name(k)
        elif k < 0 and (u := unsure(table, b, th)) in ({",", "'"}, {"0", "O"}): doubtful[i] = u
    if not doubtful and not seen: return []
    cells, out, named = {}, [], {}
    for i, (b, k, _) in enumerate(items):
        if len(name(k)) == 1 and name(k).isascii() and name(k).isalnum(): cells.setdefault((int(b[0] // 20), int(b[1] // 10)), []).append(i)
    def near(i, reach):                                # (gap, position, to the right) of the letters and digits beside item i
        r = []; b = items[i][0]
        for x in (-1, 0, 1):
            for y in (-1, 0, 1):
                for j in cells.get((int(b[0] // 20) + x, int(b[1] // 10) + y), ()):
                    n = items[j][0]; H = n[3] - n[1]; gap = max(n[0] - b[2], b[0] - n[2])
                    if j != i and H > 2 and -0.3 * H <= gap <= reach * H and n[1] - 0.4 * H <= (b[1] + b[3]) / 2 <= n[3] + 0.5 * H: r.append((gap, j, n[0] > b[0]))
        return r
    for i in list(doubtful) + list(seen):
        if not (doubtful.get(i) or {seen[i]}) & {",", "'"}: continue
        b = items[i][0]; at = [((b[1] + b[3]) / 2 - n[1]) / (n[3] - n[1]) for _, j, _ in near(i, N_NEAR) for n in [items[j][0]]]
        c = "," if at and max(at) < N_LOW else "'" if at and min(at) > N_HIGH else "?"
        if c != "?" and c != seen.get(i): out.append((i, c))
        elif c == "?" and seen.get(i) == "'": out.append((i, "?"))
    for i, c in seen.items():
        if c in "0O":
            says = {name(items[min(q)[1]][1]).isdigit() for right in (True, False) for q in [[v for v in near(i, N_TIGHT) if v[2] == right]] if q}
            if says == {c == "O"}: out.append((i, "?"))
    todo = [i for i, u in doubtful.items() if "0" in u]
    while True:
        new = {}
        for i in todo:
            if i in named: continue
            b = items[i][0]; says = set()
            for right in (True, False):
                gap = lambda o: o[0] - b[2] if right else b[0] - o[2]
                line = [(gap(items[j][0]), named.get(j, "?")) for j in todo if j != i and abs(items[j][0][1] - b[1]) < 0.5 and (items[j][0][0] > b[0]) == right and gap(items[j][0]) < N_SIDE * (b[3] - b[1])]
                line += [(gap(items[j][0]), name(items[j][1])) for _, j, r in near(i, N_SIDE) if r == right]
                if line: c = min(line)[1]; says.add("?" if c == "?" else "0" if c.isdigit() else "O")
            if len(says) == 1 and "?" not in says: new[i] = says.pop()
        if not new: break
        named.update(new)
    done = [(i, -1 if c == "?" or entry[c] is None else entry[c]) for i, c in out + list(named.items())]
    for i, k in done: items[i] = (items[i][0], k, False)
    return [i for i, _ in done]

def bare(table, items):
    """doubt=19: an l that is a plain bar is a letter only beside a latin letter on its line (at most N_NEAR of its height away; round 2: a kanji or a digit is not enough, a rule of a
    table stands right behind them); a tick or a rule of a chart stands free. A neighbour that is itself drawn as bars only (i, l, I) counts when it has such a neighbour. Returns the positions of the others."""
    if not any(k >= 0 and table[k][1] in ("l", "ｌ") and solid(table[k][0]) for _, k, _ in items): return []
    read = [(i, b, solid(table[k][0])) for i, (b, k, _) in enumerate(items) if k >= 0 for c in [unicodedata.normalize("NFKC", table[k][1])] if c.isascii() and c.isalpha()]
    left = [(i, b) for i, b, s in read if s]; ok = [b for _, b, s in read if not s]
    def beside(b, n):
        H = b[3] - b[1]
        return max(n[0] - b[2], b[0] - n[2]) <= N_NEAR * H and n[1] <= (b[1] + b[3]) / 2 <= n[3] + 0.5 * H and abs(n[1] - b[1]) <= 0.35 * H and 0.4 * H <= n[3] - n[1] <= 1.6 * H
    while ok and left:
        new = [(i, b) for i, b in left if any(beside(b, n) for n in ok)]
        if not new: break
        left = [x for x in left if x not in new]; ok = [b for _, b in new]
    return [i for i, _ in left if table[items[i][1]][1] in ("l", "ｌ")]

DASH_LONG, DASH_RATIO, DASH_FULL, DASH_SAME = 12.0, (1.4, 6.0), 0.85, 5

def bar(s):
    """(length, width) of a closed subpath that is a slanted straight bar, with square or round ends; None otherwise. The axis comes from the area's
    moments; the bar must fill DASH_FULL of the rectangle around it along that axis."""
    x0, y0 = s[0]; p = [(x - x0, y - y0) for x, y in s]; A = X = Y = XX = YY = XY = 0.0
    for (x, y), (u, v) in zip(p, p[1:] + p[:1]):
        c = x * v - u * y; A += c / 2; X += (x + u) * c / 6; Y += (y + v) * c / 6
        XX += (x * x + x * u + u * u) * c / 12; YY += (y * y + y * v + v * v) * c / 12; XY += (x * v + 2 * x * y + 2 * u * v + u * y) * c / 24
    if abs(A) < 0.05: return None
    mx, my = X / A, Y / A; a = 0.5 * math.atan2(2 * (XY / A - mx * my), (XX / A - mx * mx) - (YY / A - my * my)); ca, sa = math.cos(a), math.sin(a)
    along, across = [x * ca + y * sa for x, y in p], [y * ca - x * sa for x, y in p]; l, w = max(along) - min(along), max(across) - min(across)
    if w <= 0 or l > DASH_LONG or not DASH_RATIO[0] <= l / w <= DASH_RATIO[1] or abs(A) < DASH_FULL * l * w or min(abs(ca), abs(sa)) < 0.1: return None
    return l, w

def dashes(items, fills):
    """Unread dashes of a slanted line in a chart, for the hold rule only (added 2026-12-23, results/preregistration-dash-2026-12.md); positions in items.
    A dash is a slanted `bar`, one of at least DASH_SAME of about its length and width on the page."""
    size, box = {}, {}
    for s in (s for fl in fills for s in fl):
        xs, ys = [x for x, _ in s], [y for _, y in s]
        if max(max(xs) - min(xs), max(ys) - min(ys)) > DASH_LONG or not (r := bar(s)): continue
        k = (round(r[0], 1), round(r[1], 1)); size[k] = size.get(k, 0) + 1
        box.setdefault((int(min(xs)), int(min(ys))), []).append((min(xs), min(ys), max(xs), max(ys), k))
    many = {k for k in size if sum(n for (l, w), n in size.items() if abs(l - k[0]) < 0.45 and abs(w - k[1]) < 0.25) >= DASH_SAME}
    return {i for i, (b, k, _) in enumerate(items) if k < 0 and any(q[4] in many and max(abs(b[j] - q[j]) for j in range(4)) < 0.3 for dx in (-1, 0, 1) for dy in (-1, 0, 1) for q in box.get((int(b[0]) + dx, int(b[1]) + dy), ()))}

def drawings(items):
    """Unread shapes that are no characters, for the hold rule only (added 2026-12-23, results/preregistration-hold-2026-12.md); positions in items.
    Lines (at least 12 pt long and 12 times as long as wide), shapes of 40 pt and more, and markers or dots: squarish, at most 6 pt, at least 20 unread
    ones of the same size on the page, and at least half of the 4 nearest shapes are of that same size too (an unread decimal point stands between
    digits, a chart's marker or a dotted line's dot beside its like)."""
    wh = [(b[2] - b[0], b[3] - b[1]) for b, *_ in items]; out = set(); size = {}; cell = 20.0; grid = {}
    mid = [((b[0] + b[2]) / 2, (b[1] + b[3]) / 2) for b, *_ in items]
    for i, (w, h) in enumerate(wh):
        grid.setdefault((int(mid[i][0] // cell), int(mid[i][1] // cell)), []).append(i)
        if items[i][1] >= 0: continue
        lo, hi = min(w, h), max(w, h)
        if hi >= D_BIG or (hi >= D_LINE[0] and hi >= D_LINE[1] * lo): out.add(i)
        elif hi <= 6.0 and lo >= 0.8 * hi: size.setdefault((round(w, 1), round(h, 1)), []).append(i)
    like = lambda i, j: items[j][1] < 0 and abs(wh[i][0] - wh[j][0]) <= 0.15 and abs(wh[i][1] - wh[j][1]) <= 0.15
    for (a, b), group in size.items():
        if sum(len(v) for (c, d), v in size.items() if abs(a - c) < 0.15 and abs(b - d) < 0.15) < D_SAME: continue
        for i in group:
            x, y = mid[i]; gx, gy = int(x // cell), int(y // cell)
            near = sorted((j for p in (-1, 0, 1) for q in (-1, 0, 1) for j in grid.get((gx + p, gy + q), ()) if j != i), key=lambda j: (mid[j][0] - x) ** 2 + (mid[j][1] - y) ** 2)[:D_NEAR]
            if near and 2 * sum(like(i, j) for j in near) >= len(near): out.add(i)
    return out

FIRST = dict(beside=False, zoom_parts=False, point=False, doubt=False)
STANDARD = dict(beside=2, zoom_parts=True, point=True, doubt=19)     # doubt=18 for some hours of 2026-12-26, results/font-2026-12.md; doubt=17 for some hours of 2026-12-26, results/signs-2026-12.md; doubt=16 until 2026-12-26, results/absent-2026-12.md; doubt=15 for some hours of 2026-12-25, results/whole-2026-12.md; doubt=14 for some hours of 2026-12-25, results/own-2026-12.md; doubt=13 for some hours of 2026-12-25, results/line-2026-12.md; doubt=12 for some hours of 2026-12-25, results/slant-2026-12.md; doubt=11 for some hours of 2026-12-25, results/pieces-2026-12.md; doubt=10 before, results/kin-2026-12.md; doubt=9 until 2026-12-25, results/unknown-2026-12.md; doubt=7 until 2026-12-24, results/around-2026-12.md

def read(pdf, table, th, thin=3, vertical=False, orient=True, info=None, fallback=None, scales=(1.0,), beside=None, zoom_parts=None, point=None, doubt=None):
    """Without beside, zoom_parts, point and doubt the page is read with STANDARD (since 2026-12-23, results/standard-2026-12.md), a vertical page with FIRST;
    **FIRST = the reading that was the default before. Build the table with standard.py (or run_other.extend), which leaves out wrong labels.
    info, if a dict, receives: turn (degrees the page was turned back), unknown_share, held.
    fallback (added 2026-12-02, off by default): called as fallback(bitmap, table_char or None) for
    every glyph; its return value is written instead of the table's character or "?".
    scales (added 2026-12-22): enlargements to try; the page is enlarged by the one under which the table accepts the most
    glyphs (a page printed on another paper size is the same page, shrunk). info["scale"] says which. Boxes are then in the
    enlarged page.
    beside (added 2026-12-22): small marks with no character beside them are written "?" (see `alone`). The share of "?" that
    decides whether the page is held is measured before that. beside=2 (added 2026-12-23): also `contents_rows` and `joined`.
    zoom_parts (added 2026-12-23): tables and charts pasted at another scale are read by `regions`; a page the table hardly knows is turned the way
    that fits best under any enlargement. The share of "?" for the hold is measured after that. info["zooms"] lists the enlargements;
    info["held2"] is the hold decided without `drawings`.
    point (added 2026-12-23): a dot between two digits is a decimal point (`points`), before the share of "?" is measured; info["points"] counts them;
    dots of a dotted rule under or over characters are not read either (`dotted_rules`).
    doubt (added 2026-12-23): with zoom_parts, a shape the table cannot tell apart at its printed size stays "?" (`regions`). doubt=2: also, on a page enlarged as a whole (scales), a character
    that depends on its size (SIZE_PAIRS) is "?", and so are the dots of a colon (`stacked`).
    doubt=3 (added 2026-12-23): `stacked` for dots only, and unread `dashes` of a chart's line do not count for info["held2"].
    doubt=4 (added 2026-12-23): a shape known as ambiguous at its printed size is never read under an enlargement (`regions`), and commas have their own height rule (`alone`).
    doubt=5 (added 2026-12-23): the two lines of an equals sign are not two dashes (`paired`).
    doubt=6 (added 2026-12-23): a kana with an unread mark at its upper right is not read as the plain kana (`unvoiced`).
    doubt=7 (added 2026-12-24): the two lines of a slanted ＝ are not two dashes either (`paired`).
    doubt=8 (added 2026-12-24): a bold line printed sideways is cut into characters (`cut`).
    doubt=9 (added 2026-12-24, the standard until the next day): the enlargement is looked for among one of each shape (`kinds`), then area by area (`regions`), and a dash or a marker (▲) touching a stroked line is not a character either (`joined`).
    doubt=10 (added 2026-12-24, the standard for a part of 2026-12-25, results/unknown-2026-12.md): so is a bullet of a symbol font (`MARKERS`); `strokes` and `RINGS` (2026-12-25).
    doubt=11 (added 2026-12-25, the standard for a part of that day, results/kin-2026-12.md): another entry of the same character may take a shape, and pieces are counted (`kin`); a ring above a kana (`unvoiced`); a straight page with slanted drawings is not tilted (`skew`).
    doubt=12 (added 2026-12-25, the standard for a part of that day, results/pieces-2026-12.md): one piece of an unread shape is not a character (`same_glyph`), nor is a piece of a frame drawn in pieces (`chained`).
    doubt=13 (added 2026-12-25, the standard for a part of that day, results/slant-2026-12.md): a shape of imitated bold that is like one character only needs the threshold alone (`only_like`), and parts of a shape
    turned down as a whole are not other characters (both at the printed size only).
    doubt=14 (added 2026-12-25, the standard for a part of that day, results/line-2026-12.md): characters told apart by their size are read under the enlargement of their line (`on_line`); needs a table with font sizes.
    doubt=15 (added 2026-12-25, the standard since that day, results/own-2026-12.md): when the search for enlargements has come to its end, it is done once more for what is still unread, now also with those most frequent by themselves (`best_zoom`, own).
    doubt=16 (added 2026-12-25, the standard for a day, results/whole-2026-12.md): a shape split into pieces none of which is read becomes one shape again when that search has ended (`one_character`), and is looked up under the enlargements.
    doubt=17 (added 2026-12-26, the standard for some hours, results/absent-2026-12.md): a glyph read at its printed size among enlarged ones is "?" only if the table has another character of the enlarged size, not when it has nothing like it; and the two outlines of 。, read apart, are "?".
    doubt=18 (added 2026-12-26, the standard for some hours of that day, results/signs-2026-12.md): minus signs by their place before a digit (`signs`), decimal points up to P_GAP18 of the digits' height away.
    doubt=19 (added 2026-12-26, the standard since that day, results/font-2026-12.md): , and ', 0 and O told apart by their place (`placed`); an l that is a plain bar needs a letter beside it (`bare`). Meant for tables built with LABELS=5."""
    base = FIRST if vertical else STANDARD; beside, zoom_parts, point, doubt = (base[k] if v is None else v for k, v in (("beside", beside), ("zoom_parts", zoom_parts), ("point", point), ("doubt", doubt)))
    if isinstance(table, Table):
        table.kin = doubt >= 11; table.whole = doubt >= 12; table.shear = False
        if not hasattr(table, "pieces"): table.pieces = {}      # a table stored before 2026-12-25
    fills, _ = glyphs.page_fills(pdf); rules = [glyphs.Fill([s]) for s in glyphs.page_rules(pdf)] if beside == 2 else []
    for r in rules: r.evenodd = False
    tilt = skew(fills, doubt >= 11) if orient else None
    if tilt is not None and abs(tilt) > SKEW_MIN_DEG: fills = rotate(fills, -tilt); rules = rotate(rules, -tilt)
    zoom = scales[0]
    if len(scales) > 1: zoom = max(scales, key=lambda z: accepted(table, enlarge(fills, z), th))    # a tie keeps the first
    if zoom != 1.0: fills = enlarge(fills, zoom); rules = enlarge(rules, zoom)
    deg = orientation(table, fills, th) if orient else 0
    if zoom_parts and orient and fills and accepted(table, turn(fills, deg), th) < 0.5 * min(len(fills), SAMPLE):
        some = [fl for fl in fills if 2.0 <= max(extent(fl)) < 40]
        if doubt >= 9: some = kinds(some)
        if some: deg = max(TURNS, key=lambda d: (best_zoom(table, turn(some, d), th)[0], d == deg))
    if deg: fills = turn(fills, deg); rules = turn(rules, deg)
    drawn = [s for fl in fills + rules for s in fl] if beside == 2 else []
    if beside == 2 and doubt >= 9:                      # the stroked lines too
        more = [glyphs.Fill([s]) for s in glyphs.page_lines(pdf)]
        if tilt is not None and abs(tilt) > SKEW_MIN_DEG: more = rotate(more, -tilt)
        if zoom != 1.0: more = enlarge(more, zoom)
        if deg: more = turn(more, deg)
        lines = [s for fl in more for s in fl]; drawn += lines
    if tilt is not None and abs(tilt) > SKEW_MIN_DEG:   # rules that were tilted are straight now
        kept = []
        for fl in fills:
            g = glyphs.Fill(sub for sub in fl if not glyphs.is_rule(sub)).like(fl)
            if g: kept.append(g)
        fills = kept
    items, src, runs, heavy, late = [], [], [], set(), []; table.shear = doubt >= 13      # at the printed size only: under an enlargement it would let other enlargements win (chart markers were read as ●)
    for subs in fills:
        whole, k = _draw(table, subs, th)
        if k >= 0 or (table.one_per_fill and not subs.line) or len(subs) == 1:
            parts = [(whole or (outline(subs) if zoom_parts else glyphs.bitmap(subs)), k)]
        else:
            parts = _split(table, subs, th)
            if subs.line: parts = whole_marks(table, parts); runs.append((len(items), len(parts), subs))
            elif doubt >= 16 and zoom_parts and len(parts) > 1 and all(j < 0 for _, j in parts) and one_character(subs): late.append((len(items), len(parts), whole or outline(subs), subs))      # nothing in it is known: later one shape, so that its enlargement can be tried
        if subs.bold and not subs.line and table.one_per_fill and len(subs) > 1 and k < 0:      # ".0" or "60" in imitated bold: one path, too narrow to be a line
            figs = _split(table, subs, th)
            if all(j >= 0 and unicodedata.normalize("NFKC", table[j][1]) in FIGURES for _, j in figs): parts = figs
            elif doubt >= 8 and len(P := cut(subs)) > 1: parts = [(b or glyphs.bitmap(g), j) for g in P for b, j in [_draw(table, g, th)]]      # a bold line printed sideways, or level on a page that was turned
        if subs.bold: heavy.update(range(len(items), len(items) + len(parts)))
        for b, k in parts:
            flag = False
            if k >= 0:
                s = glyphs.dice(table[k][0], b); flag = risky(table, b, k, s, thin)
            items.append((b, k, flag)); src.append(subs if len(parts) == 1 else None)
    if doubt >= 2 and zoom != 1.0: items = [(b, -1, False) if k >= 0 and table[k][1] in SIZE_PAIRS else (b, k, f) for b, k, f in items]
    table.shear = False
    where, gone = [], set(); zooms = regions(table, items, src, th, doubt, heavy, where, late, gone) if zoom_parts else []
    if zoom_parts and doubt >= 14: on_line(table, items, src, where, th, heavy)
    if zoom_parts and runs: zooms += bold_runs(table, items, runs, th)
    if gone: items = [t for i, t in enumerate(items) if i not in gone]
    if doubt >= 19: placed(table, items, th)
    n_points = len(points(table, items, P_GAP18 if doubt >= 18 else None)) if point else 0
    if doubt >= 19:
        for i in bare(table, items): items[i] = (items[i][0], -1, False)
    minus = set(signs(table, items)) if doubt >= 18 else ()
    if minus and beside == 2:
        for i in minus.intersection(joined([(b, None if k < 0 else table[k][1]) for b, k, _ in items], lines)): items[i] = (items[i][0], -1, False)      # a tick of a chart's axis touches the axis
    if doubt >= 2:
        for i in stacked(items, table if doubt >= 3 else None): items[i] = (items[i][0], -1, False)
    if doubt >= 5:
        for i in paired(items, table, SLANT if doubt >= 7 else 0.0): items[i] = (items[i][0], -1, False)
    if doubt >= 10:
        for i in strokes(items, table): items[i] = (items[i][0], -1, False)
    if doubt >= 12:
        for i in chained(items, table): items[i] = (items[i][0], -1, False)
    if doubt >= 6:
        for i in unvoiced(items, table, doubt >= 11): items[i] = (items[i][0], -1, False)
    unknown = sum(k < 0 for _, k, _ in items) / max(1, len(items)); n_drawn = len(drawings(items) | (dashes(items, fills) if doubt >= 3 else set())) if zoom_parts else 0
    unknown2 = (sum(k < 0 for _, k, _ in items) - n_drawn) / max(1, len(items) - n_drawn)
    if beside == 2 and doubt >= 9:
        for i in joined([(b, None if k < 0 else table[k][1]) for b, k, _ in items], lines, MARKERS if doubt >= 10 else MARKER): items[i] = (items[i][0], -1, False)
    if beside:
        for f in (lambda t: joined(t, drawn), lambda t: alone(t, True, point, doubt >= 4)) if beside == 2 else (alone,):
            for i in f([(b, None if k < 0 else table[k][1]) for b, k, _ in items]): items[i] = (items[i][0], -1, False)
    # rows top to bottom, each left to right; vertical writing: columns right to left, each top to bottom
    across = (lambda b: -(b[0] + b[2]) / 2) if vertical else (lambda b: -(b[1] + b[3]) / 2)
    along = (lambda b: -b[3]) if vertical else (lambda b: b[0])
    items.sort(key=lambda t: across(t[0]))
    rows, top = [], None
    for b, k, flag in items:
        c = across(b)
        if top is None or c - top > 6: rows.append([]); top = c
        rows[-1].append((b, k, flag))
    if info is not None:
        big = tilt is not None and abs(tilt) > SKEW_HOLD_DEG
        info.update(zooms=zooms, points=n_points, skew=None if tilt is None else round(tilt, 3), turn=deg, scale=round(zoom, 4), unknown_share=round(unknown, 4),
                    held=unknown > HOLD or big, drawings=n_drawn, unknown_share2=round(unknown2, 4), held2=unknown2 > HOLD or big)
    lines, flags = [], []
    for row in rows:
        line = ""
        for b, k, flag in sorted(row, key=lambda t: along(t[0])):
            if fallback is not None: line += fallback(b, None if k < 0 else table[k][1])
            else: line += "?" if k < 0 else table[k][1]
            if flag: flags.append(table[k][1])
        lines.append(line)
    return "\n".join(lines), flags
