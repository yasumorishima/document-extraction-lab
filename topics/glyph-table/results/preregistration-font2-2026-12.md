# Pre-registration, round 2: a `,` is never read as `'` by its shape alone, and a chart's marker has no name

Written 2026-12-26, before the pages below are read. No API. `git diff <this commit> -- topics/glyph-table/method` must be empty when the result is judged.

## Why
Round 1 (`font-2026-12.md`) failed: 3 rules of a table read as `l`, and too small a gain. The same pages showed that the standard itself makes 1,859 real misreads (`,` as `'`, a diamond as 7, `O` as `0`). So the aim changes: **first remove misreads**, reading more comes second.

## The change to round 1 (still `LABELS=5`, `doubt=19`)
- `placed`: a `,` or `'` that the table reads is looked at too; the place wins, and a `'` without support is "?". A `0` the table reads with letters only right beside it (0.45 of its height), or an `O` with digits only, is "?".
- `bare`: an `l` that is a plain bar needs a **latin letter** beside it; a kanji or a digit is not enough.
- table: a shape dropped at one place for its odd size and labelled at another where its size is not the usual one of the font either (a marker in the box of a 7) has no name ("?").

## Read (none read before)
| read | pages | table |
|---|---:|---|
| ssc 2022-03, 2023-02, 2024-04, 2025-02 | 98 | ssc 2026-01 |
| bos 2023-02, 2025-03 | 20 | bos 2025-01 |

118 pages. Chosen because the misreads were found in these two reports: whether they are gone can only be seen there. It says little about other reports; for those there are the pages read before, below. Arms: the standard and `LABELS=5` with `doubt=19`, 7200 dpi, threshold 0.936.

## Bars
- **G1 safety**: no real misread that the standard does not make, not one, on held pages either. Looked at in the image: every new flagged glyph, every newly read glyph that stands on no character of the truth or on another one, and 200 of the others (seed 20261231).
- **G2 useful**: of the misreads of the standard of the three kinds above, at least 90% gone, and at least one kind present in the standard's reading; characters missing in all not more than before.
- **G3 no harm**: no report misses more characters by over 1.5 points (bos lost 0.9 in the trial); at most 1 more page held in all.
- **G4**: on the pages read before and the 20 sample conditions, no misread added. Run before this registration, below.

The bars differ from round 1 because the aim does; the 10% bar for missing characters is dropped knowingly, and lost glyphs are allowed up to G3 because a diamond that is no longer 7 counts as lost.

All pass: both become the standard. Otherwise both stay off.

## Known before (pages already read, final code)
| read | pages | missing before | after | flagged (before -> after) | newly flagged |
|---|---:|---:|---:|---|---:|
| the 215 pages of round 1 (what the change was made on) | 215 | 33,356 | 30,928 | 4,314 -> 2,264 | 0 |
| ssc 2026-02, 03 | 48 | 4,433 | 1,128 | 4 -> 4 | 0 |
| juchu, 9 issues; jinsui | 116 | 1,063 | 875 | 0 -> 0 | 0 |
| gdp 2621, 2622, di 2022-12 | 45 | 4,490 | 4,209 | 1 -> 0 | 0 |
| roudou, shouhi, with many charts | 138 | 3,095 | 3,095 | 0 -> 0 | 0 |
| maikin, shouhi, di | 21 | 344 | 347 | 10 -> 10 | 0 |
| geppo | 20 | 595 | 595 | 0 -> 0 | 0 |
| geppo, jinsui | 32 | 2,468 | 2,468 | 0 -> 0 | 0 |

Samples (20 conditions, 319 pages): the same misreads in each. **Up to 2.1 points more missing** (1.5 -> 3.6%): the made-up codes mix look-alikes on purpose (`O0-539`, `Ol-726`, `ll-71`), and a `0` or `O` with the wrong kind of neighbour is "?" now. That is a real cost for documents with such codes.
