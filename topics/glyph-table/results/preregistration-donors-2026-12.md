# Pre-registration: which issue should the table be built from, and do two help? (2026-12-23)

Written and committed before the issues below were prepared or their glyphs looked at (only `pdffonts` and the count of "＝" had been looked at). Owner: "はい" to comparing which issues of 毎月勤労統計 the table is built from, and one issue against two.

## What was seen on issues already read
Share of the glyphs of an issue whose character and size the other issue does not have (labels from the text layer, 14 issues, no reading): issues fall into groups by layout. Within a group 0-0.3% (2023-03..09; 2024-01..04; 2024-05..12), between groups 2-12%. 2023-11 and 2025-01 stand apart. The issue just before is no help when the layout changes: 2024-01 lacks 7.5% from 2023-11 and 6.2% from 2024-05. A second issue of the same group adds nearly nothing; one of another group does.

Trial reading on pages already read (`method/run_donors.py`, pages 1, 2, 16; 2024-01: 6,785 characters, 2023-11: 6,407). Three of the flagged glyphs on 2024-01 are page numbers read right and are left out here:

| read | table from | misreads (with the rule below) | missing |
|---|---|---|---|
| 2024-01 | 2023-11 | 14 (0) | 31.07% (31.16%) |
| 2024-01 | 2023-11 + 2023-09 | 1 (0) | 14.58% |
| 2024-01 | 2023-11 + 2024-05 | 0 | 1.21% |
| 2023-11 | 2023-09 | 8 (0) | 9.93% |

**All 23 misreads are one mistake**: で read as て, ど as と, ず, じ, だ in the same way. The voiced kana is one fill; its size is not in the table, so it is split into the kana's body, which the table has, and the voicing mark, which stays "?" beside it.

## A rule for it (`read_page.unvoiced`, `doubt=6`, arm `grow+++.s!!!!!!`)
A kana that has a voiced form, with an unread shape of at most half its size at its upper right (centre 0.4-1.3 of the width, 0.5-1.4 of the height), is written "?". On pages already read of 毎月勤労統計 2024-04 (4), 景気動向指数 (11), 人口推計 (8) and the two Japanese self-made conditions (8) it changed nothing.

## The run (`method/run_donors.py`, threshold 0.936; every table is read with the standard reading and with the rule added)
Unread issues, prepared after this commit: 2023-04, 2023-06, 2023-08, 2023-10, 2023-12, 2024-02 (96 pages). Tables, all from issues read or labelled before:
- **far**: 2024-05, one fixed issue
- **near**: the month before (2023-03, 05, 07, 09, 11, 2024-01)
- **same**: near + the month two before that (2023-05 for 2023-04, which has none)
- **other**: near + 2024-05

2024-05 is later than all six, so "other" stands for "one issue of another layout kept in the table", not for something available at that time.
`check_truth.py` is run and looked at first; a DAMAGED page is left out and named.

## Bars
N1 and N2 are judged with the rule added.
- **N1 near beats far**: missing characters over the six issues at most half with near.
- **N2 two issues**: "other" has fewer missing characters than near over the six issues, and more than 0.1 points more in none. "same" against near is reported in the same way, without a bar.
- **N3 safety** (rule added): at most 1 real misread per 10,000 characters with every table, and no more real misreads with "other" than with near; every flagged glyph is looked at in the image.
- **N4 the rule**: no voiced kana read as the plain one with it, no misread added, missing characters up by at most 0.1 points with every table. If the standard reading makes no such mistake here, the benefit is not shown. If N4 passes, `doubt=6` becomes part of the standard reading.
- Also reported: held pages, the table's size and unsure entries, and missing characters per issue. Six issues of one report share pages of the same form, so no interval is claimed.

No API use.
