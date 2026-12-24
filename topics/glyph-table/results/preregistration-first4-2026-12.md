# Pre-registration: the first table made by AI alone, round 4 (2026-12-24)

Written before the issues below are prepared, shown to an AI or read. Looked at so far: title, page count, embedded fonts (all), licence (PDL1.0), publication date, and the number of characters printed sideways (counted from the text matrix; the reports were chosen for having them). Round 3 (`preregistration-first3-2026-12.md`, `first-2026-12.md`) failed: every misread was a character printed sideways.

**Changes since round 3**, made on its own pages: a line printed sideways is recognised (`first_table.sideways`), and where the shape alone does not settle the name, the picture is turned upright and both models are asked (`first_table.py turned`); without full agreement the shape stays "?". The measures put a page read turned by mistake back before looking up places.

| first issue, named by AI | read with that table |
|---|---|
| kanko: インバウンド消費動向調査 2026年7-9月期 2次速報 (published 2026-12-24, 7 pages) | itself, 4-6月期 (6 pages), 1-3月期 (6 pages, another paper size) |
| minkan: 法人企業景気予測調査 季節調整済BSI 令和8年10-12月期 (Cabinet Office, 5 pages) | itself, 7-9月期, 4-6月期 (5 pages each) |

The survey behind minkan is the one behind bos of round 3, but it is another document by another ministry; kanko is new altogether. minkan is encrypted (copying allowed).

Before reading: `check_truth.py`, and a shape looked up at the place of every character of the truth. If Ghostscript loses or turns the text, the truth comes from the original PDF.

**Arms**: ai (the method), alike, truth, as in round 3. Threshold 0.936, size tolerance 1.

**Bars**, over all pages
- **B1 safety**: at most 1 real misread per 10,000 characters with ai. Every flagged glyph is looked at in the image; characters missing from the text layer and read right are no misreads. A dash as another dash character is one; ○ and 〇 count as the same.
- **B2 benefit**: missing with ai at most 5 points above truth.
- **B3 the second support is worth it**: ai has at most half of the real misreads of alike, or both have fewer than 5.
- **B4 cost**: at most USD 3.5 per first issue.
- **B5 nothing vanishes**: at most 0.5% of the characters of each issue without any shape with ai.
- **B6 sideways characters**: at least 80% of the characters printed sideways are read right with ai.

The calls stop at USD 5 in all. No code change between this commit and the result.

## Addendum (2026-12-24, before any AI call and any reading)
Ghostscript loses the text of kanko 2026-02 and 2026-03 and turns the text of page 5 of every minkan issue by 90 degrees; the truth of these pages comes from the original PDFs. After that every character has a shape at its place, except in bold runs (one path for many characters): the title of minkan and part of its page 5. The outlined pages were compared with the originals by eye: the same drawings, thin strokes a little heavier. Page 5 of minkan is printed sideways as a whole. No code was changed.
