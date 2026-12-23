"""Does this issue need to be added to the table? (added 2026-12-23, results/preregistration-needs-2026-12.md)
Judged without the issue's text, from how it reads with the table: the share of glyphs that were not read and stand in a line of text, that is, right beside
a glyph that was read and is about as tall. Unread parts of charts seldom do, so one limit serves reports with many charts and with none.
Usage: python needs_table.py <table.json> <page.pdf> ...     the table comes from standard.py; prints the share, the verdict and the pages with most of them
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import read_page
LIMIT = 1.0                                    # per cent of the issue's glyphs, drawings left out
GAP, TALL, OVERLAP, SIZE = 0.6, 2.0, 0.5, (3.0, 30.0)

def in_line(items):
    """items: [(box, character or None)]. Positions of the unread ones with a read glyph beside them: at most GAP of the taller one's size away, at most TALL
    times as tall or as small, sharing at least OVERLAP of the lower one's height."""
    cell = lambda b: (int((b[0] + b[2]) / 2 // 20), int((b[1] + b[3]) / 2 // 20)); grid, out = {}, []
    for b, c in items:
        if c is not None: grid.setdefault(cell(b), []).append(b)
    for i, (b, c) in enumerate(items):
        s = max(b[2] - b[0], b[3] - b[1])
        if c is not None or not SIZE[0] <= s <= SIZE[1]: continue
        x, y = cell(b)
        for n in (n for p in (-1, 0, 1) for q in (-1, 0, 1) for n in grid.get((x + p, y + q), ())):
            t = max(n[2] - n[0], n[3] - n[1])
            if max(n[0] - b[2], b[0] - n[2]) <= GAP * max(s, t) and 1 / TALL <= s / t <= TALL and min(b[3], n[3]) - max(b[1], n[1]) >= OVERLAP * min(b[3] - b[1], n[3] - n[1]): out.append(i); break
    return out

def count(items):
    """(glyphs that are no drawing, unread ones among them, unread ones in a line of text) of one page"""
    skip = read_page.drawings([(b, -1 if c is None else 0, False) for b, c in items])
    return len(items) - len(skip), sum(c is None for i, (_, c) in enumerate(items) if i not in skip), sum(i not in skip for i in in_line(items))

def page(pdf, table, th, **opts):
    items = []; read_page.read(pdf, table, th, fallback=lambda b, c: (items.append((b, c)), c or "?")[1], **opts); return count(items)

def share(counts): return 100 * sum(c[2] for c in counts) / max(1, sum(c[0] for c in counts))

if __name__ == "__main__":
    import standard
    table, th = standard.load(sys.argv[1]); rows = [(p, page(p, table, th)) for p in sys.argv[2:]]; s = share([c for _, c in rows])
    print(f"unread in lines of text: {s:.2f}% (limit {LIMIT}%) -> {'ADD this issue to the table' if s >= LIMIT else 'the table is enough'}")
    for p, c in sorted(rows, key=lambda r: -r[1][2])[:5]: print(f"  {c[2]:5d} of {c[0]:5d}  {Path(p).name}")
