# Pre-registration: read each pasted table at its own scale (2026-12-23)

Written and committed before any scored issue below is prepared or read. Owner: "はい、進めてください" to undoing the scale per table, to cut the held pages of the consumer confidence survey (消費動向調査, shouhi).

## Why
In this report every table and chart is pasted at its own scale, another one every month, and width and height are stretched separately (e.g. 0.95 × 1.01). The table of known glyphs is per size, so such a table reads as "?" and the page is held.

## The change (`read(beside=2, zoom_parts=True)`, arms `once+++` and `grow+++`; `++` are the rules of `touch-2026-12.md`; off by default)
1. The enlargement (width and height apart, 0.6 to 1.7) under which most of the unread glyphs of a page are accepted is looked for, repeatedly. The acceptance threshold itself (0.936) is unchanged.
2. A glyph is read under it only if at least 3 of its 8 nearest glyphs are accepted under it too, those already read as the same character.
3. A character that is another one at another size (っ/つ, c/C, 一/ー, l/I, ロ/口 …; `SIZE_PAIRS`) stays "?" when read under an enlargement, and when most glyphs around it are not read at the printed size.
4. A glyph read at its printed size amid an enlarged table is "?" if the table's enlargement gives another character.
5. A page the table hardly knows is turned the way that fits best under any enlargement (pages had been turned wrongly).
A person or program is never told the scale; the text layer is not used for it.

## On the issues already seen (tuning; not results), first table, `++` → `+++`
Consumer confidence, 5 issues: held 42 → 22 of 87 pages, misreads 24 → 9. All 9 were ー read as 一 at the printed size, on held pages; rule 3's second half was added for them (0 on the pages re-read since).
Labour survey 3 issues: held 6 → 0. Monthly economic report 1 issue: "?" 8,315 → 3,399, held 10 → 10. Monthly labour survey 2 issues: held 10 → 8, "?" 7,732 → 6,691, misreads 2 → 0. (These were measured before the second half of rule 3; 18 pages re-read since: 1 to 25 more "?" on 7 of them, no new misread.)

## Held out
| key | report | table from (not scored) | read |
|---|---|---|---|
| shouhi | 消費動向調査 | 2025-04 | 2025-05 … 10 (6 issues, 114 pages) |
| roudou | 労働力調査 | 2021-06 | 2021-07 … 12 (6 issues, 30 pages) |

Only page counts, paper size and character counts of these issues were looked at. The truth is the text layer, compared with the original PDF (`check_truth.py --fix`).

## Hypotheses
- **Y1 safety** (each report, `once+++` and `grow+++`): `misread` at most 1 per 10,000 truth characters, held pages included.
- **Y2 effect** (shouhi): `grow+++` holds at most half as many pages as `grow++`, and `once+++` at most half as many as `once++`.
- **Y3 useful** (shouhi, `grow+++`): at most 20% of the pages held and at most 10% of the characters unread.
- **Y4 no harm** (roudou, both arms): not more pages held and not more characters unread than `++`.

Every misread is looked at in an image. A page whose text layer differs from its print is named and also reported without it. No API use. Both reports have been used for making the rules (other issues); this is not a test on a new report.

## Result (added after the run, 2026-12-23; code of `93b61ab`, `results/method/scale/round1-*.json`)
| | shouhi `once++` → `once+++` | `grow++` → `grow+++` | roudou `once++` → `once+++` | `grow++` → `grow+++` |
|---|---|---|---|---|
| held pages | 19 → 6 of 114 | 17 → 6 | 12 → 0 of 30 | 2 → 0 |
| unread characters | 19.2 → 6.4% | 16.6 → 4.9% | 19.6 → 7.7% | 5.6 → 3.5% |
| misreads | 903 → **824** | 901 → **825** | 1 → 1 | 23 → **23** |
| per 10,000 | 71.3 → 65.1 | 71.2 → 65.2 | 0.2 → 0.2 | 4.8 → 4.8 |

**Y1 safety fails** (shouhi both arms, roudou `grow+++`). Y2, Y3 and Y4 pass. All 824 are one mistake: a round marker of a chart on page 7 read as る. Where the table was built, such a marker
lay inside the box of a る, so the automatic labelling gave it that label. The 22 "1" of roudou are tick marks labelled the same way. The older arms have the same labels. Round 2: `preregistration-scale2-2026-12.md`.
