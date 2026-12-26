# Pre-registration: minus signs and decimal points by their place (`doubt=18`)

Written 2026-12-26, before the pages below are read. No API. The code is that of the commit of this file; `git diff <this commit> -- topics/glyph-table/method` must be empty when the result is judged.

## Question
`unread2-2026-12.md`: 28% of the characters still missing are dashes and dots, 1,348 of them the minus sign of a number. A dash is told from "－", "ー", "一" or a line only by its size, and a dot from "・" likewise, so they stay "?". Next to a digit their place tells what they are.

## The change
- `points`: a decimal point may be 0.75 of the digits' height away from them (was 0.6; full-width settings print "3. 5" with 0.62).
- `signs` (new): an unread flat bar is "-" when a digit read by the table follows it closely at its middle height, its length and thickness fit that digit, and it stands free: nothing to its left but an opening bracket, nothing right above or below it, no bar like it on its line, and it touches no other line. All later safety rules still apply to it.

Limits set on pages already read: 164 pages with a table holding one more issue 3,074 -> 1,558 missing, 196 pages with the tables of the last round 7,413 -> 6,067, 0 flagged, nothing lost. First version: any frame around the table counted as "something beside it", so it did nothing in juchu; found on one page and fixed before this file.

## Read (none read before)

| read | table |
|---|---|
| juchu 2020-03, 06, 09, 12, 2023-01, 02, 03, 04, 2024-03 (112 pages) | juchu 2020-07 + 2021-03 |
| yearly shuku report (`shukur`) page 33 of 2014-2025 and 35 of 2015-2025 (23 pages: rates of change, printed lying down) | 2017 + 2024 (pages 21-29) |
| ssc (四半期別法人企業統計調査, Ministry of Finance, a report never read) 2026-02, 03 (48 pages) | ssc 2026-01, its other issue, labelled from the text layer |
| maikin 2022-11 (16 pages, charts) | maikin 2023-10 |
| jinsui 2022-02 (4 pages) | jinsui 2023-05 |

203 pages in each arm, chosen by: not read before, all fonts embedded, text layer sound (`check_truth.py`: no page damaged; maikin 2022-09 was left out because its text is lost in the preparation). `check_truth.py` lists voicing marks written apart on a few pages and page numbers of maikin that are not in the truth.

**Arms**: `doubt=17` (the standard) and `doubt=18`, same tables, 7200 dpi, threshold 0.936.

## Bars
- **B1 safety**: no real misread that the standard does not make, not one, on held pages either. Looked at in the image: all flagged glyphs that are new, **all newly read glyphs that stand on no character of the truth** (a line of a chart read as a minus would be one), and 200 of the other newly read glyphs (seed 20261230).
- **B2 useful**: at least 10% fewer characters missing in all.
- **B3 no harm**: no issue misses more characters by over 0.2 points; at most 1 more page held in all; at most 0.1% of the glyphs read by the standard lost.
- **B4 samples** (319 pages, 20 conditions): no condition with more misreads. Run before this registration: the same misreads in every condition, and nothing read anew, so they show no harm and no benefit. The same on 211 pages of reports with many charts (shouhi, roudou, maikin, di, geppo, jinsui): 153 glyphs read anew, 0 flagged anew.

All pass: `doubt=18` becomes the standard. Otherwise it stays off.

**Addendum (before any page was read)**: the first commit of this file (`e62053a`) had a line of the docstring outside its quotes, so the code did not load and nothing was read. Only that line was moved. The commit of this addendum is the one the code is compared with.
