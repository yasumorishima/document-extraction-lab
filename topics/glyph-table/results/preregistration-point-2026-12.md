# Pre-registration: decimal points between digits (2026-12-23)

Written and committed before the scored issues below are prepared or read. Owner: "はい、進めてください" to finding out why decimal points stay unread and fixing it.

## Why they stay unread
At many sizes "." and "・" are the same round dot. The table tells characters apart by shape only, so a dot confirmed as both is "?" (2023-03 of 消費動向調査, page 6: all 180 unread points).

## The change (`read(point=True)`, off by default)
1. `points`: an unread dot at the foot of a digit read by the table, with another digit or an unread shape of the same height on its other side, is ".". A dot with another of its size close by stays "?".
2. `dotted_rules`: a row of at least 5 equal marks, of which at least 3 stand right under, over or in a character, is a dotted rule; none of it is read. Found on an issue already read: 毎月勤労統計 2026-02 page 10 had 1,812 dots
   of a rule read as "." by `--regions`, also without change 1.

## On issues already read (not a result; the rules were made on these)
`method/run_point.py`, the same pages and table with and without. Missing characters: shouhi 2023-03 9.8 → 7.7%, maikin 2026-02 5.8 → 2.1%, di 2025-09 20.2 → 18.6%, roudou 2022-08 8.6 → 7.7%, 2022-09 4.2 → 3.0%,
service 2024-09 0.8 → 0.8%, geppo 2026-02 and juchu 2025-09 unchanged (no unread points). Added misreads 0; removed 1,812 (maikin). No page misses more characters than before.

## Held out (not read; only page counts, paper size, character counts, embedded fonts and the month on the cover were looked at)
| report | table from | read | pages |
|---|---|---|---|
| shouhi 消費動向調査 | 2023-04 | 2023-05, 06, 07 | 54 |
| maikin 毎月勤労統計 | 2025-05 | 2025-06, 07, 08 | 51 |
| di 景気動向指数 | 2024-10 | 2024-11, 12 | 48 |

The table grows with each issue read. `check_truth.py` is looked at before the reading; an issue with DAMAGED pages is replaced by the next one (2023-08, 2025-09, 2024-09) and the replacement is reported.

## Hypotheses (arm "grow+++." against "grow+++", per report)
- **L1 safety**: at most 1 real misread per 10,000 characters, and no real misread that "grow+++" does not have. Every misread of "grow+++." is looked at in the image (a sample of 20 per kind if a kind has more than 40).
- **L2 effect**: missing characters fall by at least 20% in shouhi and in maikin, and by at least 5% in di.
- **L3 no harm**: no page misses more characters than before, except where the characters lost were misreads; no more held pages.

No API use.
