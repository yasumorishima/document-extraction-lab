# Pre-registration: enlargements that are frequent by themselves (`doubt=15`)

Written 2026-12-25, before the issues below are prepared or read. No API.

## Why

An issue printed a little larger or smaller than the table's is read under an enlargement that has to be found first (`best_zoom`). It lists candidates from the measures alone and tries the best 40, ranked by the sum over a candidate and its neighbours, at steps of 1%. With a table of two issues the right one can fall off that list (`charts-shukur-2026-12.md`: place 85), or lie between two steps (0.995) where neither step reads much.

## Change

When the search has come to its end, it is done once more for what is still unread, now also with the 10 candidates that are most frequent by themselves, each at the median of what was measured (`Z_OWN`). Everything found before is kept as it was.

A first version tried them from the start. It added no misread, but three issues of jinsui lost 1.3 points (shapes that were read later before were settled too early), so it was changed before this registration.

## Seen on pages already read (so no verdict)

653 readings, 862,594 characters: no misread added (12 flagged in both), missing 37,462 -> 35,175 (-6.1%), no issue over 0.2 points worse, held pages 74 -> 68. The page this was made on (2025, table of 2017 and 2024): 237 -> 99 of 859. Samples, 20 conditions: no misread added.

## Read (none read before)

| read | tables, one at a time |
|---|---|
| yearly shuku report (`shukur`) 2021, 2022, 2023, pages 5-9, 11-25, 27-29 | the same report 2017; 2017 and 2024 together |
| jinsui 2023-06 | jinsui 2020-10; 2020-10 and 2023-05 together |

Pages with a font that is not embedded, blank pages and pages `check_truth.py` marks as damaged are left out and listed before reading. The tables are made from the pages 5-29 that can be used.

**Arms**: `doubt=14` (the standard) and `doubt=15`, same tables, 7200 dpi, threshold 0.936.

## Bars

- **O1 safety**: no real misread that the standard does not make, not one. All flagged glyphs of both arms are looked at in the image, and 200 of the newly read glyphs (seed 20261227; all if fewer).
- **O2 useful**: fewer characters missing in all, by at least 5%.
- **O3 no harm**: no issue with any table misses more characters than with the standard by over 0.2 points; at most 1 more page held in all.
- **O4 samples** (319 pages, 20 conditions): no condition with more misreads. Checked before this registration.

All pass, and no misread is added on the pages already read: `doubt=15` becomes the standard. Otherwise it stays off.

## Addendum (2026-12-25, after preparing, before any reading)

- Left out: page 8 of the three yearly issues (blank).
- `check_truth.py`: page 16 of each yearly issue has 31 "-" in the prepared text layer that the original's does not show; pages 28 and 29 of 2021 lack 3 digits each that the original's has. Nothing is marked as damaged; no character stands outside its page.
- Characters: 95,377 on 70 pages (`shukur` 84,987 on 66, jinsui 10,390 on 4), 190,754 read in each arm.
- The tables: 2017 from 25 pages, 2024 from 26.
- The code is that of the registration commit (`c20c0bc`).
