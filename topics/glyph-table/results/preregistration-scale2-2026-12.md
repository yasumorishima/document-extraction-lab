# Pre-registration: scale per table, round 2: no labels of an impossible size (2026-12-23)

Written and committed before any scored issue below is prepared or read. Round 1 failed on safety because of wrong labels in the table, not because of the scale (`preregistration-scale-2026-12.md`).

## The change (only the tables of the arms `once+++` and `grow+++`; reading is unchanged since `93b61ab`)
`run_other.strangers`: when an issue's glyphs are labelled, the width and height of each (in font sizes) are compared with the median of the same character in that issue. Below half or above 1.8 times (only
where the median is at least a quarter of the font size), or a letter, digit, kana or kanji under 0.35 of its size both ways: the shape is entered as "?" instead. It uses only what the person or text layer
confirms anyway.

On issues already seen it drops 11 of 20,833, 9 of 19,248, 6 of 7,883, 4 of 7,843, 4 of 7,848, 0 of 8,293 and 16 of 5,684 labels, by their sizes markers, ticks, frames and a few fused pairs, and 786 of 33,736 in the
monthly labour survey (flat bars of about 0.1 of the font size labelled as digits). The 13 pages re-read of round 1: misreads 817 → 1 (the "1" is 11 → 0; 1 "－" remains), 4 pages held that were not, 65 to 140 more "?" on page 7. Those numbers are tuning, not results.

## Held out
| key | report | table from (not scored) | read |
|---|---|---|---|
| shouhi | 消費動向調査 | 2024-05 | 2024-06 … 11 (6 issues, 108 pages) |
| roudou | 労働力調査 | 2020-07 | 2020-08 … 2021-01 (6 issues, 30 pages) |

Only page counts, paper size and character counts were looked at. Truth, measures and arms as in round 1.

## Hypotheses (the same bars as round 1)
- **Z1 safety** (each report, `once+++` and `grow+++`): `misread` at most 1 per 10,000 truth characters, held pages included.
- **Z2 effect** (shouhi): `+++` holds at most half as many pages as `++`, in both `once` and `grow`.
- **Z3 useful** (shouhi, `grow+++`): at most 20% of the pages held and at most 10% of the characters unread.
- **Z4 no harm** (roudou, both arms): not more pages held and not more characters unread than `++`.

Every misread is looked at in an image. No API use.
