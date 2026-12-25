# Pre-registration: whole characters from slanted lines (`LABELS=4`, `doubt=13`)

Written 2026-12-25, before the issues below are prepared or read. No API.

## What was wrong (`pieces-2026-12.md`, "found on the way")

ド read as ト (4) and だ as た (3) in slanted bold lines of geppo 2023, on pages not held.

1. **The labels.** The text layer gives a slanted character the upright box around it, and these boxes overlap (16 pt wide, 13 pt apart). An outline whose centre lies in two boxes was dropped without a word, and the rest was taught as the character: た without its left stroke, ド with one of its two dots, 続 without one stroke. (`pieces-2026-12.md` blamed the making of the table in general; ト in the table was whole, it was ド that was not.) A few upright characters lose outlines the same way (従 and others, about 10 in the yearly report 2017).
2. **The reading.** With whole entries ド was still ト: the slant differs between issues (0.33, 0.34), so ド is 0.956 like its entry, over the threshold (0.936), but the entry's own members are nearly identical and the rule that learns from them turned it down. Its body alone, which has the shape of ト, was then accepted.

## Changes

- `LABELS=4` (`read_page.labelled_glyphs`): an outline in several slanted boxes belongs to the last character whose slanted starting line lies left of it. A character that may have lost an outline in any other way is not taught.
- `doubt=13` (`read_page.read`): (a) a shape of imitated bold needs the threshold alone if no other character comes within 0.1 of it (`only_like`; not for look-alikes); (b) when some pieces together look like a character but are turned down, they are not read as other characters one by one.

## Seen on pages already read (so no verdict)

geppo, 14 issues, 140 pages: the seven misreads are gone, none is new; missing 2.6-11.4% -> 2.2-8.1% with the table of 2022-10, 2.4-5.3% -> 1.4-4.3% with that of 2025-04. Yearly reports (68 pages): unchanged. A first version (nearest slanted middle line, no reading rule) made a dot of 緩 a 、; that is why the starting line is used.

## Read (none read before)

| read | table |
|---|---|
| geppo 2022-04, 07, 08, 09 | geppo 2022-10, and once more with geppo 2025-04 |
| jinsui 2021-05, 2023-05, 2023-09, 2023-12 (slanted digits) | jinsui 2020-10 |
| yearly report on shuku (`shukur`) 2018 and 2020, pages 21-40 | the same pages of 2017 |

Pages with a font that is not embedded, pages without text and pages `check_truth.py` marks as damaged are left out before reading and listed. The third row has no slanted lines and is there for harm.

**Arms**: `LABELS=3`, `doubt=12` (the standard) and `LABELS=4`, `doubt=13`; same pages, 7200 dpi, threshold 0.936.

## Bars

- **S1 safety**: at most 1 real misread per 10,000 characters over all readings, and none that the standard does not make. Every flagged glyph of both arms is looked at in the image.
- **S2 useful**: on geppo, fewer characters missing with each of the two tables, and no real misread left of a character read as a part of itself (ド as ト, だ as た). If the standard makes none, say that this half is shown only on the pages the fix was made on.
- **S3 no harm**: no issue with any table misses more than 0.2 points more; at most 1 more page held in all.

All pass: `LABELS=4` with `doubt=13` becomes the standard. Otherwise nothing changes and the result is reported as it is.

If the pages already read or the self-made samples that are still being checked while this is written get worse, that is added here before any new issue is read.

## Addendum (2026-12-25, after preparing, before any reading of the new issues)

**Rule changed.** The other pages already read showed five new misreads (the round markers of a chart read as ●, shuku yearly 2016): `only_like` also worked while enlargements were being compared, and let another one win. Both parts of `doubt=13` now work at the printed size only, and `only_like` is for letters, digits, kana and kanji. The bars are unchanged.

**Seen with the final rule**: all 330 pages already read (383,017 characters; geppo, jinsui, juchu, kanko, shuku yearly, `shukur`): real misreads 7 -> 0, missing 21,173 -> 18,684, no document worse, pages held 25 -> 24. The 319 self-made pages, checked with the version before this change, read exactly as before.

**Prepared**
- No page has a font that is not embedded. `check_truth.py` has no line for geppo and jinsui; no page to be read is damaged.
- `shukur`, pages 30-40 are left out: 30 is blank, the others are printed lying down and the text layer comes out in another frame than the shapes, so places cannot be compared. Left: pages 21-29 of 2018 and 2020 (table: the same of 2017).
- No other page has more than 2% of its characters without a shape, none stands outside its page. `check_drawn.py` marks page 2 of jinsui 2023-05: looked at, the same print with bolder lines. It was tried on geppo 2022-08 too (nothing) and could not be run on `shukur` (it wants page 1).
- Characters: 84,189 on 74 pages (geppo 37,412 on 40, jinsui 42,143 on 16, `shukur` 4,634 on 18); geppo is read with two tables, so 121,601 characters are read in each arm.
