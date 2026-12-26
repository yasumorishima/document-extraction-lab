# Pre-registration: sizes compared within a font, and `,` `'` `0` `O` by their place (`LABELS=5`, `doubt=19`)

Written 2026-12-26, before the pages below are read. No API. The code is that of the commit of this file; `git diff <this commit> -- topics/glyph-table/method` must be empty when the result is judged.

## Question
`unread-ssc-2026-12.md`: most of what stays unread in the corporate statistics comes from two weak points of the method. A trial on those pages brought missing from 4,433 to 1,134, but its first version made 3 silent errors, and it was fitted to those pages.

## The change
- **`LABELS=5`** (`run_other.same_font`), when a table is built: a label dropped because its size is odd among all fonts of the issue is kept if the character is seen at least 5 times in its own font and its width and height are within 25% of the medians there.
- **`doubt=19`** (`read_page.placed`, `read_page.bare`), when a page is read:
  - a shape the table knows as `,` or `'` is named by its height on the letters and digits beside it, all of which must agree;
  - a shape known as `0` or `O` is named by the nearest letter or digit on both sides; a digit on one side and a letter on the other leaves "?", and an undecided neighbour is waited for;
  - an `l` that is a plain bar needs a letter or digit beside it, otherwise it is "?" (a tick of a chart).

## Read (none read before)
| read | pages | table (labelled from its text layer) |
|---|---:|---|
| ssc (四半期別法人企業統計調査, MOF) 2021-04, 2024-01, 2025-01, 2025-03, 2025-04 (quarters) | 121 | ssc 2026-01 |
| gdp (四半期別GDP速報, Cabinet Office): `gaiyou` 2332, 2432 (p19-22), 2521 (12 pages), 2522 (p5, 6, 9), 2532 (15 pages), 2542, 2612 (p3), 2611 (p1-10), 2631 (p12, 17, 23, 24) | 54 | gdp 2531 |
| bos (法人企業景気予測調査, MOF) 2024-01, 2024-04, 2025-02 | 31 | bos 2025-01 |
| di (景気動向指数, Cabinet Office) 2021-03, 2021-09, 2022-04, pages 1, 2, 24 | 9 | di 2023-09, the same pages |

215 pages. Chosen by: not read before; every font of the page embedded; text layer sound (`check_truth.py`: ssc 2025-01 pages 2 and 3 are damaged and left out). ssc 2025-03, 04 and gdp were chosen because they hold many `l` and `i` in gothic fonts and `O` beside `0`: the gain there is not that of a report picked at random. ssc 2021-04 and 2024-01, bos and most of di have next to none. gdp 2332 and 2432 page 22: the truth holds about 150 characters that `pdftotext` does not print.

**Arms**: the standard (`LABELS=4`, `doubt=18`) and `LABELS=5` with `doubt=19`; same pages for the table, 7200 dpi, threshold 0.936.

## Bars
- **F1 safety**: no real misread that the standard does not make, not one, on held pages either. Looked at in the image: every flagged glyph that is new, every newly read glyph that stands on no character of the truth or on another one, and 200 of the other newly read glyphs (seed 20261231).
- **F2 useful**: at least 10% fewer characters missing in all.
- **F3 no harm**: no report misses more characters by over 0.2 points; at most 1 more page held in all; at most 0.1% of the glyphs read by the standard lost.
- **F4 samples** (20 conditions): no condition with more misreads. Run before this registration, see below.

All pass: both become the standard. Otherwise both stay off.

## Known before (pages already read)
| | pages | missing before | after | newly flagged |
|---|---:|---:|---:|---:|
| ssc 2026-02, 03 (what the change was made on) | 48 | 4,433 | 1,179 | 0 |
| juchu, 9 issues | 112 | 932 | 744 | 0 |
| gdp 2621, 2622, di 2022-12 | 45 | 4,490 | 4,209 | 0 |
| roudou, shouhi, with many charts | 138 | 3,095 | 3,095 | 0 |
| maikin, shouhi, di | 21 | 344 | 345 | 0 |
| geppo, jinsui | 52 | 3,063 | 3,063 | 0 |

- The first version of `same_font` allowed 0.5 to 1.8 times the median: "る。" run together in bold entered the table as る and geppo lost 73 glyphs. Hence the 25%.
- Samples: no misread more in any of the conditions finished so far (18 of 20); 0.2 to 0.4 points more missing in 11 of them, all `l` in codes such as `ll-71`, where only bars stand side by side. `bare` was then loosened a little (a bar counts as a neighbour when it has one itself); all 20 conditions are run again with the final code, and that run is what F4 is judged on.
- shukur was not looked at: its table pages were not all at hand.
