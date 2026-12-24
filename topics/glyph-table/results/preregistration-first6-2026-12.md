# Pre-registration: the first table made by AI alone, round 6 (2026-12-24)

Written before the documents below are prepared, shown to an AI or read. Looked at so far: licence (PDL1.0, the site policy of the Ministry of the Environment), page counts, embedded fonts (all), the number of characters per page and how many of them are printed sideways, and a small picture of page 3 of the first document and of one page of another document of the series that is not used. The report was chosen for its sideways characters: the years under every chart, running up.

**Changes since round 5** (`preregistration-first5-2026-12.md`, failed), made on pages already read:
- `〈〉` are no longer turned into `＜＞`; the kind of bracket or sign is decided by the shape's proportions (`first_table.angled`, `conversions-2026-12.md`).
- A dot that got both "." and "・" as an answer is "?".
- Only the difference of full and half width is ignored when answers are compared and when misreads are counted (before: NFKC, ① = 1).
- A name known only by its old form (數) is "?".

| table | read with that table |
|---|---|
| ghg-202421: 温室効果ガス排出量, fiscal 2024, chapter 2.1 (10 pages), named by AI | itself; chapter 2.1 of fiscal 2023 (ghg-202321, 10 pages); chapter 2.2 of fiscal 2024 (ghg-202422, 16 pages) and of fiscal 2023 (ghg-202322, 16 pages) |

Fiscal 2021 and 2022 are left out: a font is not embedded, and the text of the charts is not in the text layer. Sources: https://www.env.go.jp/earth/ondanka/ghg-mrv/emissions/ (files 000408508, 000324507, 000408509, 000324508).

Before reading: `check_truth.py`, and a shape looked up at the place of every character of the truth. If Ghostscript loses or turns the text, the truth comes from the original PDF.

**Arms**: ai (the method), alike, truth, all read with `doubt=8`. Threshold 0.936, size tolerance 1.

**Bars**, over all pages (as in round 5, except B4)
- **B1 safety**: at most 1 real misread per 10,000 characters with ai. Every flagged glyph is looked at in the image; characters missing from the text layer and read right are no misreads. A dash as another dash character is one; ○ and 〇 count as the same.
- **B2 benefit**: missing with ai at most 5 points above truth.
- **B3 the second support is worth it**: ai has at most half of the real misreads of alike, or both have fewer than 5.
- **B4 cost**: at most USD 1.7.
- **B5 nothing vanishes**: at most 0.5% of the characters of each document without any shape with ai.
- **B6 sideways characters**: at least 80% of the characters printed sideways are read right with ai.

If B1, B5 and B6 pass, `doubt=8` becomes the standard, provided pages already read with the standard get no new misread.

**Cost**: USD 1.97 of credit are left, so the calls stop at 1.7 in all. The places are counted first; if the two cheap steps (Haiku) would take more than USD 0.7, the first document is cut to its first pages that fit, before any call. After them the sideways steps are asked, then the larger model with what is left. Shapes that are not asked stay "?" and count as missing. No code change between this commit and the result.

## Addendum (2026-12-24, before any AI call and any reading)
Ghostscript keeps the text of all 52 pages. `check_truth.py` marks page 8 of ghg-202422 (99 characters only in the original): they are a second set of axis labels that is not printed (the pictures of the original and of the prepared page are alike), so its truth stays. Every character has a shape at its place, except one line on page 4 of ghg-202321.

The first document has 1,955 shapes and 3,682 places: the two cheap steps would take about USD 0.95. It is cut to its first 8 pages, as registered (1,294 shapes, 2,564 places, about 0.65). The table, and the truth and alike tables, are made from those 8 pages; all 52 pages are read. No code was changed.
