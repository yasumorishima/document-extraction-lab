# Pre-registration: nothing of that size in the table is no contradiction (`doubt=17`)

Written 2026-12-26, before the pages below are read. No API. What the change is and how it did on pages already read: `absent-2026-12.md`. The code is that of the commit of this file; `git diff <this commit> -- topics/glyph-table/method` must be empty when the result is judged.

## Read (none read before)

| read | table | why |
|---|---|---|
| roudou 2017-04 to 2017-10, 7 issues, 49 pages | roudou 2017-03 | charts and tables pasted at another scale: the kind the changed step was made for |
| juchu 2021-07, 2024-05 and the quarterly issues 2021-03, 06, 09, 12, 2022-03, 06, 09, 12, 10 issues, 124 pages | juchu 2020-07 | the quarterly issues have pages the table never saw |
| yearly shuku report (`shukur`) 2012, 2013, 2014, pages 31, 46, 58, 70, 80 (15 pages, printed lying down) | 2017 and 2024 together | where the 539 glyphs came from |
| yearly report on spending by foreign visitors (`shohi`) 2023, 2024 (6 pages) | kanko 2023-11 (quarterly report of the same survey) | another report |
| jinsui 2025-04, 05, 07, 08, 09, 11, 12, page 6 (7 pages) | jinsui 2023-05 | the pages of these issues whose fonts are all embedded |

201 pages in each arm. They were chosen by three conditions only: not read before, every font of the page embedded, text layer sound. Three pages of `shohi` 2025 were left out (`check_truth.py`: damaged text layer). On the rest `check_truth.py` lists voicing marks written apart in roudou (ヒ + ゛ for ビ, 4 or 5 on two pages of each issue) and a few "-" in shukur, nothing else.

roudou 2017-03 has no table yet; it is made from the issue itself with the standard labelling. The other tables are the stored ones of earlier runs.

**Arms**: `doubt=16` (the standard) and `doubt=17`, same tables, 7200 dpi, threshold 0.936.

## Bars

- **A1 safety**: no real misread that the standard does not make, not one, on held pages either. All flagged glyphs of both arms are looked at in the image, and 200 of the newly read glyphs (seed 20261229; all if fewer).
- **A2 useful**: fewer characters missing in all, by at least 5%.
- **A3 no harm**: no issue misses more characters than with the standard by over 0.2 points; at most 1 more page held in all.
- **A4 samples** (319 pages, 20 conditions): no condition with more misreads. Checked before this registration: the same misreads in every condition.

All pass: `doubt=17` becomes the standard. Otherwise it stays off.
