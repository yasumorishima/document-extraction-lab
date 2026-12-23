# Pre-registration: three causes of misreads (2026-12-23)

Written and committed before the scored issues below are prepared or read. Owner: "はい" to fixing the three causes found in `results/doubt-2026-12.md` and evaluating the fixes on unread issues.

## The changes (arm "grow+++.s!!" of `method/run_point.py`; all off by default)
1. **Table** (`run_other.rivals`): when two different shapes lie in one character's box, only one is the character. A shape keeps the label only if the issue also has it under the same label in a box of its own; otherwise it enters as "?". (A dash of a chart in a 7's box had been labelled 7.)
2. **Paper size**: a page is no longer enlarged or shrunk as a whole. `regions` undoes scales part by part and already keeps characters that depend on their size (一/ー, っ/つ) at "?".
   The other way tried, keeping the page scale and making those characters "?" there (arm "grow+++.!!"), had the same misreads and missed more characters (shouhi 2022-05: 1,953 against 1,837), so it is not used.
3. **Colon** (`read_page.stacked`, `doubt=2`): dots of one size right above one another, at most 6 of their size apart, are not read as full stops.

## On issues already read (not a result; the fixes were made on the first two)
Real misreads and missing characters, without ("grow+++.!") and with the three changes.
| issue | real misreads | missing |
|---|---|---|
| maikin 2025-03 | 15 → 0 | 11.5 → 11.7% |
| shouhi 2022-05 | 6 → 0 | 7.7 → 8.4% |
| shouhi 2022-07, pages 7-18 | 0 → 0 | 8.4 → 8.5% |
| di 2024-09 | 1 → 1 | 4.9 → 5.3% |
| gdp 2026-02 | 0 → 0 | 8.2 → 8.7% |

The cost comes mostly from change 1: small Latin letters whose neighbour reaches into their box are thrown out too.

## Held out (not read; only page counts, paper sizes, embedded fonts and the month on the cover were looked at)
| report | table from | read | pages |
|---|---|---|---|
| shouhi 消費動向調査 | 2022-08 | 2022-09, 10, 11 | 54 |
| maikin 毎月勤労統計 | 2024-09 | 2024-10, 11, 12 | 51 |
| di 景気動向指数 | 2024-04 | 2024-05, 06, 07 | 72 |

2022-10, 2022-11 and di 2024-05 have one page each on larger paper. The table grows with each issue read, one table per arm. `check_truth.py` is looked at before the reading; an issue with DAMAGED pages is dropped and that is reported. `check_drawn.py` is not a condition: it gives false alarms on these reports.

## Hypotheses ("grow+++.s!!" against "grow+++.!")
- **E1 safety**, per report: at most 1 real misread per 10,000 characters, and none that "grow+++.!" does not have. Every flagged glyph of both arms is looked at in the image (a sample of 20 per kind if a kind has more than 40). Held pages count too.
- **E2 effect**, the three reports together: real misreads fall by at least half. If "grow+++.!" has fewer than 4, this cannot be judged and is reported so.
- **E3 cost**, per report: the share of missing characters rises by at most 1 percentage point, and at most 2 more pages are held.

No API use.
