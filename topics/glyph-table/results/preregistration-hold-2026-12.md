# Pre-registration: the hold does not count drawings; a new report full of charts (2026-12-23)

Written and committed before any scored issue below is prepared or read. Owner: "はい、進めてください" to a hold rule that does not count a chart's repeated markers, and to a check on a new report.

## The change (reading is the same; only which pages are held)
A page is held when more than 30% of its shapes are unread. Unread shapes that are no characters are now left out of both sides of that share (`read_page.drawings`, `held2`):
lines (12 pt or more, 12 times as long as wide), shapes of 40 pt or more, and markers or dots: squarish, at most 6 pt, at least 20 unread ones of one size on the page, at least half of the 4 nearest shapes of that same size.
An unread decimal point stands between digits and still counts. The text output is not changed: those shapes stay "?".

## On pages already seen (tuning; not results), 23 pages, 19 of them held
Held 19 → 8. The new share follows the characters really missing from the text (e.g. maikin 2026-01 page 2: 0.9% / 1.0%, page 11: 21.8% / 21.6%, page 12: 18.9% / 18.6%); the chart pages of shouhi (page 7) are released, pages with 35 to 40% unread stay held.
Counting unread characters by place (`q_character`) is too high on pages with dotted or long lines, because a line through a character's box counts as that character. So the share of truth characters
missing from the output (`short` / `truth_chars`) is used below.

## Held out
| key | report | table from (not scored) | read |
|---|---|---|---|
| shouhi | 消費動向調査 | 2023-10 | 2023-11 … 2024-04 (6 issues, 119 pages) |
| di | **景気動向指数** (Cabinet Office, monthly report), never used before, full of charts | 2025-01 | 2025-02 … 06 (5 issues, 120 pages) |

Of the table issues the first line of each page and the character counts were looked at, of the others only page counts, paper size and character counts. di has a font that is not embedded (drawn with this machine's substitute).
Nothing is tuned for di. Arms `++`, `+++` (`run_other.py --regions`, tables without impossible labels as in `scale-2026-12.md`).

## Hypotheses (arms `once+++` and `grow+++`)
- **H1 safety** (each report): `misread` at most 1 per 10,000 truth characters, held pages included.
- **H2 effect** (shouhi): `held2` holds at most half as many pages as `held`, in both arms.
- **H3 no careless release** (both reports): on every page released (`held` but not `held2`) at most 30% of the truth characters are missing from the output, and there are at most 1 misreads per 10,000 on the released pages together.
- **H4 useful** (each report, `grow+++`): at most 20% of the pages held by `held2` and at most 10% of the characters missing from the output.

Every misread is looked at in an image (a sample of 20 if there are more). A crash counts as "stopped as it was" and is reported. No API use.
