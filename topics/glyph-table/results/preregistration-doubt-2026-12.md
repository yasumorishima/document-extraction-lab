# Pre-registration: a shape that is ambiguous at its printed size stays "?" (2026-12-23)

Written and committed before the scored issues below are prepared or read. Owner: "はい" to making this fix and evaluating it.

## The fault
GDP速報 (`results/fresh-2026-12.md`): 11 letters O were read as 0. The table had O and 0 as one ambiguous shape ("?") at that size, but the step that undoes the scale of pasted tables (`regions`) read the shape again, enlarged, as a 0 of another size.

## The change (`read(doubt=True)`, off by default)
In `regions`: a shape that matches an ambiguous entry at its printed size is not read under an enlargement as one of that entry's characters. It stays "?".

## On issues already read (not a result; `method/run_point.py`, arm "grow+++." without and "grow+++.!" with the change, same table)
| issue | misreads | missing characters |
|---|---|---|
| gdp 2026-02 | 1 → 0 | 7.3 → 8.2% |
| gdp 2026-03 | 10 → 0 | 25.3 → 25.7% |
| shouhi 2023-05, 06 | 0 → 0 | 5.4, 6.5% unchanged |
| jinkou 2026-07, 08 | 0 → 0 | unchanged |
| maikin 2025-06 | 3 → 3 | 6.0% unchanged |
| di 2024-11 | 0 → 0 | 6.7 → 6.7% (3,105 → 3,109) |

The cost in gdp is real: 305 zeros that were read correctly become "?" as well. gdp has no unread issue with every font embedded, so its effect can only be shown on these two issues, which the fix was made for.

## Held out (not read; only page counts, paper size, embedded fonts and the month on the cover were looked at)
| report | table from | read | pages |
|---|---|---|---|
| shouhi 消費動向調査 | 2022-04 | 2022-05, 06, 07 | 54 |
| maikin 毎月勤労統計 | 2025-02 | 2025-03, 04 | 34 |
| di 景気動向指数 | 2024-08 | 2024-09, 2025-11, 12 | 72 |

The table grows with each issue read. `check_truth.py` and `check_drawn.py` are looked at before the reading; an issue with DAMAGED or OTHER pages is dropped and that is reported.

## Hypotheses ("grow+++.!" against "grow+++.", per report)
- **D1 safety**: at most 1 real misread per 10,000 characters, and none that "grow+++." does not have. Every misread of "grow+++.!" is looked at in the image (a sample of 20 per kind if a kind has more than 40).
- **D2 cost**: the share of missing characters rises by at most 1 percentage point.
- **D3 pages**: no more held pages.

If the two arms read a report identically, D1-D3 say only that the change does no harm there, not that it helps; the number of shapes that changed is reported.

No API use.

## Addendum, before any of these issues was read
`check_truth.py`: no DAMAGED page. `check_drawn.py`: **every one of the 11 issues has pages marked OTHER**, so the rule above would drop them all. The rule was written without trying that check on these reports. Tried now on four issues that were already read well
(di 2024-11, maikin 2025-06, 2025-08, shouhi 2023-05), it marks pages there too, up to 10.0 / 14.8 / 15.4 / 9.0%. The marks come from the check, not from the pages:
- The "100%" pages of di differ from the original in size by 1 pixel (827x1170 and 827x1169); cut to the same size they are at 7.5% or less.
- The rest (at most 15.4%) are thin strokes that fall on either side of the black/white limit. Two pages were looked at as a difference picture (maikin 2025-03 p13, shouhi 2022-04 p8), and a part of four others side by side at 200 dpi
  (di 2025-12 p8, 2025-11 p21, shouhi 2022-05 p12, maikin 2025-04 p13): the same characters at the same places, a little heavier. The other marked pages were not looked at.

**Change to the plan**: OTHER pages are not dropped in this evaluation. All issues in the table above are read. Nothing else changes.
