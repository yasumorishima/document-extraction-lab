# Pre-registration: four weak points of the reading (`doubt=11`) on unread issues (2026-12-25)

Written before the issues below are prepared or read. Looked at so far: page counts and embedded fonts (all embedded). No API.

**Causes**, each traced on the single glyph (pages of `dpi-2026-12.md`, 7200 dpi):
1. *"1" lost* (juchu, 52 per issue): a "1" 22 px wide lay between two printed sizes of the table (21 and 23 px). The nearest entry (0.962) turned it down, because its own members had been closer together than that, and the other "1" (0.955), which would have taken it, was never asked.
2. *シ read as ジ*: a bold シ enlarged is 0.93 like a bold ジ; the table had no bold シ. The shapes have 3 and 5 separate pieces.
3. *プ read as フ*: the rule for a mark at the upper right of a kana (`unvoiced`) looked at unread marks only. The ring had been read as 。
4. *Straight pages judged tilted* (0.4-1.9 degrees): on a page of slanted chart shapes the median angle was one that 0.3% of the pairs have, while 16% have 0.

**Rules** (`read(doubt=11)`, off by default): `kin` (1, 2), `unvoiced(marks=True)` (3), `skew(level=True)` (4). `run_other.read_one` now turns places back on tilted pages, for both arms.

**Seen on pages already read** (139 pages): real misreads 2 -> 0 (and 1,093 false flags of pages judged tilted, gone with the places turned back), missing 12,894 -> 11,826, no page newly held, nothing misread that was not before. 72 further pages of kanko, shuku yearly and ghg: missing 6,813 -> 6,788, no misread added. The 319 self-made pages in 20 conditions: no misread added, missing the same or a little lower in every condition. 36 pages turned by 0.1 to 9 degrees: the new `skew` gives the same angle as the old one.

**Arms.** `doubt=10` (the standard) and `doubt=11`, same tables (`LABELS=3`), same pages, `DPI=7200`, threshold 0.936, size tolerance 1.

| read | table |
|---|---|
| shuku yearly 2014, 2015, 2016 (45 pages) | shuku yearly 2017 |
| juchu 2020-01, 02, 04, 05 (40 pages) | juchu 2020-07 |
| jinsui 2020-02, 03, 08, 09, 11, 12, 2021-02, 03 (32 pages) | jinsui 2020-10 |
| kanko 2019 Q3 (5 pages) | kanko 2023 Q1 |

Before reading: all lines of `check_truth.py`; a document whose text Ghostscript damages gets its truth from the original PDF, or is dropped if its fonts are drawn as others.

**Bars**
- **K1 safety**: with `doubt=11` at most 1 real misread per 10,000 characters over all, and none that `doubt=10` does not make. Every flagged glyph of both arms is looked at in the image.
- **K2 no harm**: in no document are more than 0.2 points more characters missing, and no page is held that was not.
- **K3 useful**: fewer characters missing over all. The size of the gain is reported, not judged.
- **K4 tilt**: every page read here, turned by 0.3, -0.8, 1.5, -4 and 9 degrees, is measured within 0.05 degrees of that by the new `skew` wherever the old one does; every page as it is gives 0 within 0.05.

If all pass, `doubt=11` becomes the standard. How often each of the four rules changed something is reported; a rule that changed nothing here is shown only on the pages it was made on. No code is changed between this commit and the result.

## Addendum (2026-12-25, after preparing, before any reading)
- Ghostscript damages the text of every page of shuku yearly 2014, 2015 and 2016. Their truth comes from the original PDF; `check_truth.py` then marks no page (page 4 of 2015 and 2016: six voicing marks counted apart). The other issues have no line at all.
- No character stands outside its page, and on no page do more than 2% of the characters lack a shape at their place.
- `check_drawn.py` (five issues tried) marks page 10 of juchu 2020-04 (7.8%), as it did before for these thin-lined tables.
- Characters in the truth: 159,009 on 122 pages (shukuy 34,143, juchu 33,155, jinsui 84,903, kanko 6,808).
