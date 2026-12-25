# Pre-registration: one piece of a shape is not a character (`doubt=12`) on unread issues (2026-12-25)

Written before the issues below are prepared or read. Looked at so far: titles, page counts, page sizes and embedded fonts (all embedded). No API.

**Causes**, traced on the nine real misreads of `kin-2026-12.md`:
1. *○ read as ●* (5), *三 as 一*, *調 as "-"*: the character was in no size of the table, so its fill was taken apart, and one piece that looks like a character alone was accepted (the outer line of ○ is a filled disc) while the pieces over, under or inside it were not.
2. *Two "." that are no dots*: a table frame drawn in pieces; a 0.6 pt square stands end to end with a piece of the same width.

**Rules** (`read(doubt=12)`, off by default): `same_glyph` in `_split`: an accepted part is "?" when an unread part of the same fill covers at least half of the narrower one's width and is at most 0.3 of their common size above or below; `chained`: a small mark or dash that stands end to end with a shape of exactly its width or height is "?".

**Seen on pages already read** (333 pages, 415,737 characters): the nine misreads are gone and none is new; missing 28,025 -> 27,910 (never more than 0.04 points more in one issue), held pages 33 -> 32. The 319 self-made pages in 20 conditions read exactly as before.

**Arms.** `doubt=11` (the standard) and `doubt=12`, same tables (`LABELS=3`), same pages, `DPI=7200`, threshold 0.936, size tolerance 1.

| read | table |
|---|---|
| geppo 2024-07, 09, 10, 11, 12, 2025-01, 02, 03 (80 pages; not read before) | geppo 2025-04 |
| the full yearly report on shuku (`shukur`, 323 pages a year, a document not read before), pages 1-20 of 2015, 2016, 2019, 2024 (80 pages) | pages 1-20 of 2017 |

The full yearly report was chosen because it sets the same matter as the press release in other sizes and with large headings, where characters missing from the table are likely. Pages without text are left out.

Before reading: all lines of `check_truth.py`; a document whose text Ghostscript damages gets its truth from the original PDF, or is dropped if its fonts are drawn as others.

**Bars**
- **P1 safety**: with `doubt=12` at most 1 real misread per 10,000 characters over all, and none that `doubt=11` does not make. Every flagged glyph of both arms is looked at in the image.
- **P2 useful**: if `doubt=11` makes misreads of the two kinds above, `doubt=12` makes at most a quarter of them. If it makes none, the rules are shown only on the pages they were made on, and the write-up says so.
- **P3 no harm**: in no document are more than 0.2 points more characters missing, and at most 1 page more is held in all.

If all pass, `doubt=12` becomes the standard. No code is changed between this commit and the result.

## Addendum (2026-12-25, after preparing, before any reading)
- `check_truth.py`: no line for geppo. For the yearly reports a few characters a page are counted apart (six on page 3 that the PDF stores in another way, up to 31 "-" on pages 16 and 19); no page of an issue to be read is damaged.
- Pages 2, 4 and 8 of every year are blank and left out. Page 1 of 2017 (table) is left out too: its spine text lies outside the visible page and has no shape.
- No other page has more than 2% of its characters without a shape at their place, and no character stands outside its page.
- `check_drawn.py` (three documents tried) marks pages 3, 19 and 20 of the yearly report: looked at, the same print with bolder lines.
- Characters: 172,306 on 148 pages (geppo 75,337 on 80, yearly reports 96,969 on 68).

## Result of round 1 (2026-12-25)
148 pages, 172,306 characters. **P3 fails**: geppo 2025-01 misses 19 characters more (0.203 points, bar 0.2); every geppo issue loses 15-19, nearly all of them 続 and 影. P1 passes: no real misread in either arm (two parentheses flagged, right in the image). P2: `doubt=11` made no misread of the two kinds here, so nothing is shown about the benefit. `doubt=12` stays off.

Cause: in lines of imitated bold 続 is read from its outlines with one stroke left over, and the rule took the whole character for a piece of that stroke. A character made of many outlines does not match by chance; in the seven misreads this rule was made for, the accepted part was always one single outline.

# Round 2, registered before its issues are prepared or read

**Rule changed**: `same_glyph` is asked only for an accepted part that is one single outline. `chained` is unchanged.

**Seen on pages already read**: the 148 pages of round 1 miss exactly as many characters as with `doubt=11` (7,796), with no misread; on 107 pages of shuku and kanko the nine misreads are still gone, none is new, missing 10,505 -> 10,386 (at most 0.04 points more in one issue).

**Read** (none read before; fonts all embedded):

| read | table |
|---|---|
| geppo 2022-11, 2023-01, 02, 03, 04, 07 (60 pages) | geppo 2022-10 |
| the full yearly report on shuku (`shukur`), pages 1-20 of 2018, 2020, 2025 without the blank ones | shuku yearly 2017, **the press release** |

The second table is a deliberately poor one: it comes from another document, so many characters are in no size of the table and their fills are taken apart. That is where the misreads of the first kind arise. Its missing characters say nothing about normal use.

**Arms, bars and checks before reading** as in round 1 (P1, P2, P3), P1 and P3 with the same numbers. All real misreads of `doubt=11` on these pages are listed by kind.

## Addendum to round 2 (after preparing, before any reading)
- `check_truth.py`: no line for geppo; the yearly reports as in round 1. Page 1 of 2018 is left out as page 1 of 2017 was (spine text outside the visible page), and so are the blank pages 2, 4 and 8.
- No other page has more than 2% of its characters without a shape at their place; none stands outside its page. `check_drawn.py` marks pages 19 and 20 of the yearly report, as in round 1 (bolder lines).
- Characters: 125,083 on 110 pages (geppo 51,698 on 60, yearly reports 73,385 on 50).
