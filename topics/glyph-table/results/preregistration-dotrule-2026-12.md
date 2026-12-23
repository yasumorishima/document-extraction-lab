# Pre-registration: a dot among dots is not read when a table's scale is undone (2026-12-23)

Written and committed before any scored issue below is prepared or read. Owner: "はい、進めてください" to fixing the dotted-rule bug of `hold-2026-12.md` and checking it on unread issues.

## The change (`read_page.regions`, only with `zoom_parts=True`; still off by default)
A shape of 3 pt or less that is about as wide as high is never read under an enlargement when at least half of its 4 nearest shapes are of its size. Before, the dots of a dotted rule vouched for each other.

## On pages already seen (tuning; not results)
14 pages of 2024-03 and 2023-11 with the first table: misreads 383 → 0, unread characters unchanged (7,420), the other 12 pages compared are identical (one page with a changed paper size was not compared).

## Held out
| key | report | table from (not scored) | read |
|---|---|---|---|
| shouhi-a | 消費動向調査 | 2022-12 | 2023-01 … 03 (3 issues, 65 pages; 2023-03 is the long yearly issue) |
| shouhi-b | 消費動向調査 | 2024-12 | 2025-01 … 03 (3 issues, 66 pages; 2025-03 is the long yearly issue) |
| di | 景気動向指数 | 2025-06 (read before) | 2025-07 … 10 (4 issues, 96 pages) |

Only page counts, paper size and character counts of these issues were looked at.

## Counting
The program's `misread` compares with the text layer. Last time most of di's were characters that are printed and read right but missing from the text layer. So every distinct misread is looked at in the image of the page
(same place on the page, same character and same issue series: one look each per issue) and called **real** or **text layer gap**; a gap needs the printed character to be plainly the one read. Both numbers are reported; the bars use the real ones.
Who looks is Claude, who knows what was read; that is a weakness and is reported.

## Hypotheses (arms `once+++` and `grow+++`)
- **I1 safety** (each of the three): at most 1 real misread per 10,000 truth characters, held pages included.
- **I2 the bug is gone**: no dot of a dotted rule or chart marker is read as a character in any of the pages.
- **I3 no harm** (each): not more characters missing from the output than in `once++` / `grow++`.
- Reported without a bar: held pages by `held2`, the long issues apart from the others.

A crash is reported as "stopped as it was". No API use.
