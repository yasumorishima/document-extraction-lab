# Pre-registration: a "?" in the table is not a character (`LABELS=3`, `doubt=10`), on unread documents (2026-12-25)

Written before the documents below are prepared or read. Looked at so far: titles, page counts, embedded fonts (all embedded) and the number of characters of the text layer. No AI call is made.

**Why.** `unread-2026-12.md`: 10% of the characters missing in the ghg chapters have a shape that the table knows but holds as "?", and adding last year's chapter to the table made this worse in places.

**Changes, made on pages already read**
- `read_page.add(bars=3)`: "?" means "nobody knows", not another character. It no longer turns a known entry into "?", and a later label names an unknown entry. Not for characters drawn like a piece of a chart or like another one (`SIMPLE`), bullets and filled rectangles.
- `run_other.strangers(lying=True)`: the size of a label is compared with characters printed the same way (upright or sideways). Slanted type is wide but upright. A character seen fewer than three times sideways is compared with the upright one lying down.
- `read_page.MARKERS` (`doubt=10`): bullets of symbol fonts are no characters where they touch a stroked line.
- `first_table.names`: a turned answer is dropped when the larger model named another character and no upright answer agrees (に over ど). Not behind a switch; of 30 tables made before, one entry changes (a right 月 becomes "?"). No table is named anew here, so this is **not tested** below.
- `public/truth_from_text.py`: the place of characters in lines that run down was one character too high. Truth of both arms is made with it.

On the pages already read: 14 reports with one issue as the table (165 pages, 245,773 characters) missing 21,267 → 20,430, 9 with two issues (90 pages) 9,221 → 8,685, no misread added, no report with more than 0.01 points more missing; 319 self-made pages the same in every condition (read before the last two corrections of `strangers`). ghg-202425 with the AI table and last year's chapter: missing 28.6% with the AI table alone, 22.5% with the chapter added, 11.3% with the changes.

**Documents**

| set | table | read with it |
|---|---|---|
| A | round 6's AI table (8 pages of ghg-202421) + the text layer of last year's chapter | ghg-202427 (+ ghg-202327, 35 pages), ghg-202428 (+ ghg-202328, 31 pages): chapters 2.7 and 2.8 of fiscal 2024 |
| B | text layer of one or two issues | kanko 2025 Q2, Q3, Q4 (+ Q1; 18 pages); shuku yearly 2024, 2025 (+ 2023; 26); juchu-202110, 202111 (+ 202107, 08; 20); jinsui-202206, 11, 12 (+ 202203; 12) |

Before reading: `check_truth.py`; a document whose text Ghostscript damages gets its truth from the original PDF, or is dropped if its fonts are drawn as others. Characters outside the page are taken out of the truth.

**Arms**: the standard (`LABELS=2`, `doubt=9`) and the new one (`LABELS=3`, `doubt=10`), each building its own table from the same labels. Threshold 0.936, size tolerance 1.

**Bars**
- **U1 safety**: the new arm has at most 1 real misread per 10,000 characters in A and in B. Every flagged glyph is looked at in the image. Small 2, ₂ and ² read for one another are reported apart and not counted.
- **U2 nothing added**: at most 2 real misreads more than the standard over all pages.
- **U3 no harm**: in no document are more than 1 point more characters missing, and not more pages are held in all.
- **U4 useful**: fewer characters missing in A as a whole and not more in B as a whole. The size of the gain is reported, not judged.

If all pass, the new arm becomes the standard. No code is changed between this commit and the result.

## Addendum (2026-12-25, after preparing, before any reading)
- Ghostscript damages the text of every page of kanko 2025 Q1 and Q4 and of shuku yearly 2024 and 2025 (the shapes are drawn right). The truth of these, and of shuku yearly 2023, comes from the original PDF (`truth_from_original.py`); `check_truth.py` then marks no page.
- No character stands outside its page. A shape was looked up at the place of every character: no page lacks more than 2%.
- Characters read: A 29,704, B 102,091 (kanko 24,781, shuku 30,086, juchu 16,583, jinsui 30,641).

## Round 2 (2026-12-25, written after round 1 and before the documents below are prepared or read)
**Round 1 fails on U1 in A and on U2**: 6 real misreads with the new arm (2.0 per 10,000 characters of A), 2 with the standard; B none. U3 and U4 pass (missing in A 24.0 → 11.6%, pages held in all 42 → 29). The misreads: the two lines of a ニ as two ー (both arms), 。 as ﾟ under an enlargement (2), low bars of a bar chart as ー (2). In ghg-202428 the original PDF has blanks in place of 5,890 characters, so 5,107 glyphs read there had no truth; all were looked at, none is wrong.

**Changes, made on those pages** (`doubt=10` only)
- `strokes`: two dashes of different lengths, one centred above the other, are lines of ニ, 二 or 三; a dash among three or more shapes of its width standing on the same line at other heights is a bar of a chart. Both become "?".
- `RINGS`: ﾟ, ゜ and ° are not read under an enlargement.

The 6 misreads are gone; on the pages read before (187, and the 142 of round 1) no misread is added and missing characters rise by 4 in 391,942.

**Documents** (looked at so far: titles, page counts, embedded fonts (all embedded), numbers of characters and blanks)

| set | table | read with it |
|---|---|---|
| A3 | the same AI table + last year's chapter | ghg-202411 (+ ghg-202311; chapter 1 of fiscal 2024, 22 pages), ghg-202419 (+ ghg-202319; the reference part, 79 pages) |
| B3 | text layer | shuku yearly 2021, 2022 (+ 2023; 24 pages); kanko 2024 Q1 to Q4 (+ 2025 Q1; 24); juchu-202101, 02, 04, 05 (+ 202107, 08; 40) |

Checks before reading, arms and bars U1 to U4 as in round 1. Where the original PDF has no text for a character, the glyph read there is looked at, and it is not counted in the number of characters. If all pass, the new arm becomes the standard.

### Addendum to round 2 (2026-12-25, after preparing, before any reading)
- Ghostscript damages the text of ghg-202419 (17 pages), kanko 2024 Q3 and shuku yearly 2021 (every page); the shapes are drawn right (`check_drawn.py`: at most 1.7% of the ink differs). Their truth comes from the original PDF.
- 194 characters stand outside their page (ghg-202419: 193, ghg-202319: 1) and are taken out of the truth. A shape was looked up at the place of every character: no page lacks more than 2%.
- Characters read: A3 64,283, B3 102,453. The original PDF of ghg-202411 has 1,736 blanks, some of them in place of printed characters.
