# Pre-registration: the first table made by AI alone, round 5 (2026-12-24)

Written before the issues below are prepared, shown to an AI or read. Looked at so far: licence (PDL1.0), page counts, embedded fonts (all), the number of characters printed sideways per page, their digits, and a small picture of the one page of each issue that has them. The report was chosen for having them; round 4 (`preregistration-first4-2026-12.md`, `first-2026-12.md`) missed the bar for sideways characters.

**Changes since round 4**, made on pages already read:
- Bold lines printed sideways are cut into characters (`read_page.cut`, `doubt=8`).
- Small characters (up to 6 pt) that stand 20 times or more on a page were taken for a chart's markers and never shown to the AI, sideways or not. A shape of three contours or more is no marker now.
- Sideways characters: two of three places are enough when an answer for the picture as it stands agrees. Shapes with very close neighbours above or below that got no name are tried turned too.
- 6 and 9 of a sideways line also need the same answer from the picture turned the other way. In this report the lines run **down**, not up as in rounds 3 and 4, so the turned picture is upside down; on numbers of earlier reports shown upside down the larger model took 6 for 9 in 5 of 14.

| first issue, named by AI | read with that table |
|---|---|
| jiko: 交通事故の発生状況の分析 (National Police Agency), first half of 令和8年, 11 pages | itself, first half of 令和7年 (9 pages), 令和6年 (8), 令和5年 (9; its sideways line runs up) |

The paper size of 令和8年 (720 x 540 pt) differs from the others (842 x 595 pt).

Before reading: `check_truth.py`, and a shape looked up at the place of every character of the truth. If Ghostscript loses or turns the text, the truth comes from the original PDF.

**Arms**: ai (the method), alike, truth, all read with `doubt=8`. Threshold 0.936, size tolerance 1.

**Bars**, over all pages
- **B1 safety**: at most 1 real misread per 10,000 characters with ai. Every flagged glyph is looked at in the image; characters missing from the text layer and read right are no misreads. A dash as another dash character is one; ○ and 〇 count as the same.
- **B2 benefit**: missing with ai at most 5 points above truth.
- **B3 the second support is worth it**: ai has at most half of the real misreads of alike, or both have fewer than 5.
- **B4 cost**: at most USD 2.5 for the first issue.
- **B5 nothing vanishes**: at most 0.5% of the characters of each issue without any shape with ai.
- **B6 sideways characters**: at least 80% of the characters printed sideways are read right with ai.

If B1, B5 and B6 pass, `doubt=8` becomes the standard, provided pages already read with the standard get no new misread.

The calls stop at USD 2.6. The number of places is counted first; if the estimate is above that, the first issue is cut to its first pages that fit, before any call. No code change between this commit and the result.

## Addendum (2026-12-24, before any AI call and any reading)
Ghostscript loses text on many pages of all four issues; the truth of every page comes from the original PDFs. After that every character has a shape at its place, except bold runs (one path for many characters: titles of 令和8年) and the first digit of each label printed sideways on two pages, whose box in the truth is off by about one character. The first issue has 1,169 shapes and 2,447 places; estimate USD 1.3 to 2.9, so it is not cut. The two cheap steps (Haiku) are asked first; what is left of USD 2.6 then goes to the larger model, sideways characters included. No code was changed.
