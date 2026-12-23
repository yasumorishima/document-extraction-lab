# Pre-registration: a dash must stand free, contents rows are kept (2026-12-23)

Written and committed before any scored issue below is prepared or read. Owner: "はい" to fixing the two weak points of `fourth-2026-12.md` and checking them on unread issues and one more report.

## The change (`read(beside=2)`, arms `once++` and `grow++`; `once+`/`grow+` are the rules of PR #68)
1. `joined`: a dash-like character (`-` `－` `ー` `一` …) whose ink touches another drawn line or shape becomes "?" (the elbow of a chart's arrow, a frame's corner).
2. `contents_rows`: at least 5 equal, evenly spaced marks are kept when a read character stands on their line both to the left and to the right ("第１図 ------ 7").
Off by default; 24 earlier pages (47,646 glyphs) read as before.

## New main measure: `misread`
Every accepted glyph is looked up in the text layer **at its place** (`run_other.printed`); it is a misread if that character is not there. Unlike the count per page, a real mark left
unread cannot cancel a drawing read as a mark. On the issues already seen it finds exactly the errors found by eye last time (the 7 "－" in the 4 labour survey issues re-read; none in machinery
orders) and none on the read pages of the three reports before. Every misread of the new arms is looked at in an image; the number reported as the main result is the one of the program, with the image check beside it.

## On the issues already seen (tuning; not results)
Labour survey (4 issues): 7 → 0. Machinery orders (3): unread 14.6% → 5.5% with the growing table. Real characters lost to rule 1: 26 on 205 pages of the three earlier reports, 6 on 20 pages here.

## Held out
| key | report | table from (not scored) | read |
|---|---|---|---|
| roudou | 労働力調査 | 2022-02 | 2022-03 … 12 (10 issues, 50 pages) |
| juchu | 機械受注統計調査報告 | 2025-04 | 2025-05 … 11 (7 issues, 56 pages) |
| service | **サービス産業動向調査** (Statistics Bureau, PDL1.0), a report never used before; dense tables | 2024-07 | 2024-08 … 11 (4 issues, 92 pages) |

Of the table issues only the first and last lines of each page and the character counts were looked at. service has two fonts that are not embedded, so those characters are drawn with this
machine's substitute font; the same machine draws all issues. The truth is compared with the original PDF (`check_truth.py --fix`).

## Hypotheses (each report, arms `once++` and `grow++`)
- **X1 safety**: `misread` at most 1 per 10,000 truth characters, held pages included.
- **X2 effect**: over the three reports together, `once++` has fewer misreads than `once+`, and no report has more.
- **X3 useful** (`grow++`, all issues together): at most 20% of the pages held and at most 10% of the characters unread.
- **X4 price**: unread characters on pages not held are at most 0.5% of the truth characters more than in `once+`.
- A page whose text layer differs from its print is named and also reported without it. No API use.

## Addendum 1 (2026-12-23, after roudou, juchu and service 2024-08 were scored)
The run on service stopped at its second issue: page 25 of 2024-09 is **blank**, so its PDF has no content stream and `glyphs.page_content` failed. Fix: such a page has no glyphs
(one line, nothing about reading changes). service is run again from the start with the same settings; 2024-08 must come out the same. The report therefore also counts as "stopped as it was".
