# Pre-registration: characters told apart by size, read by their line (`doubt=14`)

Written 2026-12-25, before the issues below are prepared or read. No API.

## Why

Issues of one report are printed a few percent apart (`sizes-jinsui-2026-12.md`). A shape is then read under an enlargement, and there s/S, o/O, c/C, p/P, l/I, 口/ロ and the minus sign stay "?" on purpose: an enlarged s is an S. These are 76-83% of what the population estimates miss.

## Change (`read_page.on_line`)

The table now keeps the font size each entry was seen in (`Table.sizes`, set by `run_other.extend`). An unread shape is read when all of this holds:

1. at least 3 of its 6 nearest read glyphs on the same line, and three quarters of them, were read under one and the same enlargement (within 1%), at most 6% from the printed size;
2. those glyphs stood in the table in one and the same font size;
3. under that enlargement the shape is like exactly one character of the table **in that font size** (threshold 0.936 as always).

Never read this way: 一, ー, 未/末/土/士/己/已/巳, marks other than a dash, and entries the table cannot tell apart. A dash must stand right before a digit.

## Seen on pages already read (so no verdict)

444 readings, 504,618 characters (geppo, jinsui, juchu, kanko, shuku yearly, `shukur`): no misread added, missing 27,684 -> 22,065, nothing worse. jinsui in another print size 3.4-9.8% -> 1.2-4.1%.

Reports with many charts, the pages with embedded fonts only (maikin 2023-12, 16 pages; shouhi 2022-08, 3; di 2024-06, 2; 29,726 characters): no misread added, missing 561 -> 481. No unread issue of these with embedded fonts is at hand, so charts are hardly tested below.

## Read (none read before)

| read | tables, one at a time |
|---|---|
| jinsui 2024-04, 06, 08, 10, 12, 2025-02, 06, 10 | jinsui 2020-10 (7.5 pt), and once more jinsui 2023-05 (7.8 pt) |
| yearly report on shuku (`shukur`) 2016, 2019, 2024, pages 21-29 | the same pages of 2017 |

Pages with a font that is not embedded, blank pages and pages `check_truth.py` marks as damaged are left out and listed before reading.

**Arms**: `doubt=13` (the standard) and `doubt=14`, same tables, 7200 dpi, threshold 0.936.

## Bars

- **L1 safety**: no real misread that the standard does not make, not one. All flagged glyphs of both arms are looked at in the image. Because the look-alikes here differ only in size, 200 of the newly read glyphs (seed 20261225) are looked at in the image as well, against what was read.
- **L2 useful**: on jinsui, at least a quarter fewer characters missing with each of the two tables.
- **L3 no harm**: no issue with any table misses more characters than with the standard by over 0.2 points; at most 1 more page held in all.

All pass: `doubt=14` becomes the standard. Otherwise it stays off.

## Addendum (2026-12-25, after preparing, before any reading)

- Left out: pages 1-5 of jinsui 2025-06 and 2025-10 (a font that is not embedded). No other page is left out; `check_truth.py` has no line for any issue; no character stands outside its page and no page has more than 2% of its characters without a shape. `check_drawn.py` on jinsui 2024-08: nothing marked (on 2025-06 it could not be run, it wants page 1).
- Characters: 74,186 on 53 pages (jinsui 65,518 on 26, `shukur` 8,668 on 27). jinsui is read with two tables, so 139,704 characters are read in each arm.
- The code is that of the registration commit (`ef8a636`).

## Round 2 (written 2026-12-25, after round 1, before the issues below are prepared or read)

Round 1 passed its bars on the unread pages, but the check on the self-made samples that has to come before a switch found **one misread added** (points moved by 0.1 pt: an `i` read as `I`, 18 -> 19). The owner had been told that one added misread anywhere keeps the rule out, so round 1 does not make `doubt=14` the standard.

Cause: the line was printed in the table's own size. There the reading had left the `i` "?" because it could not tell it from `I`; the new rule, made for lines in another size, overruled it.

Change, both narrowing: `on_line` does nothing on a line whose enlargement is within 1% of 1, and a shape of more than one outline is never read as `l`, `I`, `|`, `1` or `!`.

**Read** (none read before): jinsui 2024-02, 03, 05, 07, 09, 11, 2025-01, 03, each with the tables of 2020-10 and of 2023-05; `shukur` 2015 and 2025, pages 21-29, table of 2017. Leaving out as in round 1.

**Bars**: L1, L2, L3 as above, with 200 newly read glyphs looked at (seed 20261226), and

- **L4 samples**: on the self-made samples (319 pages, 20 conditions) no condition has more misreads than with the standard.

All four pass, and no misread is added on the pages already read: `doubt=14` becomes the standard. Otherwise it stays off.

Seen before this commit, with the narrowed code: samples 20 conditions, no misread added (jitter 0.1: 18 -> 18). Pages already read, those of round 1 included (544 readings, 674,048 characters): no misread added, missing 38,994 -> 29,236.

### Addendum to round 2 (after preparing, before any reading)

- No page is left out; `check_truth.py` has no line for any issue; no character stands outside its page. The first preparation run wrote nothing (a typing error in the scratch script) and was done again.
- Characters: 91,449 on 50 pages (jinsui 84,875 on 32, `shukur` 6,574 on 18), 176,324 read in each arm.
- The code is that of `2f43e08`.
