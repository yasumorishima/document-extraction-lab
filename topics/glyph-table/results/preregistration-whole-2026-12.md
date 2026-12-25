# Pre-registration: a shape none of whose pieces is known stays one shape (`doubt=16`)

Written 2026-12-25, before the pages below are read. No API.

## Why

`split-2026-12.md`: when a table has seen one drawn shape hold two characters (`one_per_fill` off), every shape of several outlines that does not fit as a whole is split, to find the characters in it. If the page is printed 0.6% larger than the table, 泊, 別 and 運 do not fit, their pieces fit nothing, and the enlargement is never tried on the whole character.

## Change

- After splitting, when no piece is read, the shape is kept as one item, if it may be one character (`one_character`: thicker than a point, some outline of 2 points or more, no wider than 1.6 times its height and no higher than 5 times its width; so not a dotted rule and not a run of characters). Runs of imitated bold are left out.
- The pieces stay as they are until the search for enlargements has come to its end, exactly as in `doubt=15`. Only then does each such shape become one item, and the search goes on, first under the enlargements the page is known to have. Nothing read before that is changed by it, but for the last step, which was there before: a glyph read at its printed size among enlarged ones is "?" when that size contradicts it.

The trial in `split-2026-12.md` made one item of them from the start. Pages lost characters, for three reasons, each looked at on the glyphs themselves: the additional shapes made another enlargement win first; a dotted underline drawn as one shape had become a neighbour that agreed with nothing; and fewer "?" around a glyph changed which enlargement its neighbours confirmed (227 commas on one page). A version that only kept them out of the search still had the third fault.

## Seen on pages already read (so no verdict)

384 readings, 418,994 characters: no misread added (12 flagged in both), missing 32,481 -> 23,173 (-28.7%), no page worse, held pages 93 -> 47. Of these, 342 readings use a table with several characters in one shape somewhere (30,590 -> 21,282 of 359,700; four issues of `shukur` with a table made from pages that have none are the same to the character), and 42 pages of 6 reports use a table the rule cannot touch: identical counts.

Samples, 20 conditions, 319 pages: the counts of both arms are the same in every condition, so they show no harm and no benefit.

## Read (none read before)

| read | table |
|---|---|
| yearly shuku report (`shukur`) 2012, 2013, 2014, pages 5-7, 9-27, 29 (69 pages) | 2017; 2017 and 2024 together |
| the same report 2021, 2022, 2023, pages 31, 40, 46, 52, 58, 65, 70 (21 pages, tables of figures) | the same two |
| maikin 2026-10, first report, 17 pages | maikin 2023-10 |

The rule does nothing with a table that has `one_per_fill` on, so only reports whose table has it off are read.

Left out before any reading: 2011 (the text layer of the original is damaged, `check_truth.py`), 2010 and earlier (fonts not embedded); a report on the economic effects of tourism (`keizai`, damaged text layer, and its own table has `one_per_fill` on); pages 8 and 28 of `shukur` (blank). `check_truth.py` on the rest: only "-" and page numbers differ, and on page 29 of 2012-2014 about 60 characters stand in the prepared text layer that `pdftotext` does not show for the original. No page is marked as damaged. Every font is embedded.

**Arms**: `doubt=15` (the standard) and `doubt=16`, same tables, 7200 dpi, threshold 0.936.

## Bars

- **W1 safety**: no real misread that the standard does not make, not one. All flagged glyphs of both arms are looked at in the image, and 200 of the newly read glyphs (seed 20261228; all if fewer).
- **W2 useful**: fewer characters missing in all, by at least 5%.
- **W3 no harm**: no issue with any table misses more characters than with the standard by over 0.2 points; at most 1 more page held in all.
- **W4 samples** (319 pages, 20 conditions): no condition with more misreads. Checked before this registration.

All pass, and no misread is added on the pages already read: `doubt=16` becomes the standard. Otherwise it stays off.

## Addendum (2026-12-25, before any reading)

- 107 pages, prepared and checked before the registration; 90 of them are read with two tables, so 197 readings in each arm.
- The tables are the stored ones of `own-2026-12.md` (2017 and 2024) and of the earlier maikin runs (2023-10).
- The code is that of the registration commit (`aea34e4`).
