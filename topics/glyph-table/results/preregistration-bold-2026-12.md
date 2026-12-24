# Pre-registration: characters painted with fill-and-stroke (2026-12-24)

Written before the pages below are prepared or read. Looked at so far: number of pages and whether the fonts are embedded (all are).

**Problem.** Imitated bold is filled and stroked by one operator (`B`). `glyphs.py` took only `f`, so such characters were left out without a "?" (`first-2026-12.md`; 6 to 10% of the characters of shuku and idou, by the new `tools/silent.py`).

**The change** (made on di 2023-07/09, shuku 2026-07..09, idou 2026-10, all read before):
1. `glyphs.FILL_AND_STROKE` on: `B`, `B*`, `b`, `b*` count as fills; stroked lines without area are dropped.
2. A run of bold text is one path. It is split with the table (`Fill.line`), and says nothing about "one glyph per fill" for the rest. A narrow one (".0", "60") is split only into figures.
3. In such a run a small mark beside an unread piece, or inside another character's box, is "?" (`whole_marks`). A slanted run teaches the table nothing.
4. Sizes seen only in bold give no candidates for the enlargement (`glyphs.Bold`).
5. `doubt=7`: the two lines of a slanted ＝ are not two dashes (`paired`).

**Arms.** old: `FILL_AND_STROKE=0`, `grow+++.s!!!!!!` (today's standard; reproduces the stored results of 26 pages). new: `FILL_AND_STROKE=1`, `grow+++.s!!!!!!!`. Threshold 0.936, size tolerance 1; tables from the text layer.

**Unread issues** (`run_donors.py`)
| report | table | read |
|---|---|---|
| shuku | 2026-03 | 2026-04, 05, 06 |
| geppo | 2025-04 | 2025-05, 06, 07 |
| di | 2023-07 (read before) | 2022-12 |

`check_truth.py --fix` is looked at first; an issue it calls DAMAGED gets its truth from the original PDF, or is left out and named.

**Bars**
- **D1 safety**: new adds no real misread over old, and has at most 1 real misread per 10,000 characters, over all pages. Every flagged glyph is looked at in the image; characters missing from the text layer and read right are no misreads, page numbers neither.
- **D2 nothing vanishes**: at most 0.5% of the characters of each issue have no shape of the reading on them (`tools/silent.py`).
- **D3 benefit**: missing characters over all pages of shuku fall by at least a third.
- **D4 no harm**: missing rises by more than 0.5 points in no issue; at most 3 more held pages in all (bold text that was not seen before can now be "?").

All pass: the change stays the standard. D1 fails: it is switched off again. No code change between this commit and the result. No API.
