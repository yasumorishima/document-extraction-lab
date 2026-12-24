# Pre-registration: finding the size of a chart's characters (`doubt=9`), on unread documents (2026-12-24)

Written before the documents below are prepared or read. Looked at so far: page counts and embedded fonts (all embedded). No AI call is made.

**Why.** Round 6 of the first table (`first-2026-12.md`) failed: 36.7% of the sideways characters were read. The write-up said that their sizes were not in the table. That was only part of it: the enlargement of a chart was looked for in a sample of 100 of the page's fills, and the chart's markers, repeated hundreds of times, left too few digits in it.

**Changes, made on pages already read** (`read_page.read(doubt=9)`; the standard, `doubt=7`, is unchanged: 45 pages, 56,917 shapes, no difference):
- `kinds`: the enlargement is looked for among one of each shape, then area by area (60 pt), then among all as before.
- Around each enlargement found, up to 2% more or less is tried, because a narrow shape ("1", ",") fits only within a percent or so. Not for a shape that the table cannot tell apart under one of the enlargements found (O and 0).
- A character read at its printed size is no longer dropped because its region's enlargement is within 5% of 1, or because it fits only a little beside it (not for 0 and O).
- `joined`: a dash touching a stroked line is no dash (before: filled shapes only).
- `doubt=9` contains `doubt=8` (bold lines printed sideways are cut).
- `first_table.names`: a turned answer does not replace another upright one when the larger model was not asked; brackets printed sideways are "?" (an opening one in a line running up is a closing one in a line running down); « and » are written ≪ and ≫.
- Same results, faster: `glyphs.bitmap` edge by edge (9,504 bitmaps equal), packed rows for tables from a json file (2,978 pairs equal).

**Documents**

| set | table | read with it |
|---|---|---|
| A | round 6's table made by AI alone (8 pages of ghg-202421; the stored answers, named by the code above) | ghg-202324, ghg-202326, ghg-202424, ghg-202426 (chapters 2.4 and 2.6 of fiscal 2023 and 2024, 75 pages) |
| B | text layer: juchu-202404, kencha-202609, jinsui-202301 | juchu-202306, 07, 10, 12, 202401, 02, 08, 11 (86 pages); kencha-202608 (16); jinsui-202302, 202311 (8) |

Before reading: `check_truth.py`; a document whose text Ghostscript damages gets its truth from the original PDF, or is dropped if its fonts are drawn as others.

**Arms**: `doubt=7` (the standard) and `doubt=9`. Threshold 0.936, size tolerance 1.

**Bars**
- **C1 safety**: with `doubt=9` at most 1 real misread per 10,000 characters in A and in B. Every flagged glyph is looked at in the image. A small 2 for ₂ is reported apart and not counted: the print does not tell them apart. Dashes, and ○ and 〇, as in round 6.
- **C2 nothing added**: `doubt=9` has at most 2 real misreads more than `doubt=7` over all pages.
- **C3 useful**: missing characters at least 10 points lower than with `doubt=7` in A, and not higher in B.
- **C4 no harm**: in no document are more than 1 point more characters missing, and not more pages are held in all.

If all pass, `doubt=9` becomes the standard. No code is changed between this commit and the result.

## Addendum (2026-12-24, after preparing, before any reading)
- In ghg-202424 and ghg-202426, 1,043 characters of the text layer stand outside the page and are not printed. They are taken out of the truth, for both arms.
- Ghostscript damages the text of every page of the kencha issue: its truth comes from the original PDF (`truth_from_original.py`).
- The kencha issues were named with the wrong year from round 1 of the first table on: the file is the issue of August 2024 (kencha-202608 here), the earlier ones are September to November 2024. The names are kept so that the stored results can be found.
- A shape was looked up at the place of every character of the truth; no other page lacks more than 2%.

## Round 2 (2026-12-24, written after round 1 and before the documents below are prepared or read)
**Round 1 fails on C1 in A**: 30 real misreads and one ² read as 2 (5.5 per 10,000), all of them also made by the standard (`doubt=7`: 36 and none): 28 triangles that mark a chart's line read as ▲, 2 未 read as 末 under an enlargement of 1.29. C2, C3 and C4 pass (missing in A 39.1 → 28.3%, in B 3.8 → 3.5%).

**Changes, made on those pages** (`doubt=9` only):
- `MARKER`: ▲ and its like are no characters where they touch a stroked line (`joined`, as for dashes).
- `TWINS`: 未/末, 土/士 and 己/已/巳 are not read under an enlargement.

**Documents** (looked at so far: titles, page counts, embedded fonts)

| set | table | read with it |
|---|---|---|
| A2 | the same AI table | ghg-202423, ghg-202425, ghg-202325 (chapters 2.3 and 2.5 of fiscal 2024, 2.5 of fiscal 2023; 72 pages) |
| B2 | text layer: juchu-202305, roudou-202103 | juchu-202201, 02, 04, 05, 07, 08, 10, 11 (80 pages); roudou-202202 to 202205 (20) |

Checks before reading, arms and bars C1 to C4 as in round 1. Characters outside the page are taken out of the truth. A small 2 for ₂ or ² is reported apart and not counted. If all pass, `doubt=9` becomes the standard.
