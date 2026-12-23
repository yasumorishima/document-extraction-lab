# Pre-registration: chart dashes and the hold rule; the colon rule for dots only (2026-12-23)

Written and committed before the scored issues below are prepared or read. Owner: "はい" to (a) leaving chart dashes out of the share of "?" that holds a page and (b) keeping right small Latin letters.

## A correction first
`results/three-2026-12.md` blamed the lost Latin letters of di page 24 (183 per issue) on the table rule `rivals`. **That was wrong and had not been checked.** In the di table `rivals` threw out 10 shapes, none of them Latin. The cause is the colon rule: `stacked` took any small shape for a dot, so an s right above an s became "?". So (b) is a fix of `stacked`, not of `rivals`.

## The changes (`doubt=3`, arm "grow+++.s!!!" of `method/run_point.py`; off by default)
1. `read_page.dashes`: an unread slanted straight bar (square or round ends, at most 12 pt long, 1.4 to 6 times as long as wide), one of at least 5 of its size on the page, does not count when the page's share of "?" is compared with the limit of 30%. It is still written as "?".
2. `read_page.stacked`: only shapes read as a dot (. ． ・ ･) count.

What is read as a character can only change through change 2, from "?" back to the letter the table says (and through the table, which grows from pages that were not held).

## On issues already read (not a result; the fixes were made on the first two)
"before" is the arm of `results/three-2026-12.md`, "grow+++.s!!".
| issue | real misreads | missing | held |
|---|---|---|---|
| maikin 2024-10 | 0 → 0 | 345 → 336 (1.1%) | 2 → 0 |
| di 2024-05, pages 15-24 | 0 → 0 | 880 → 693 (5.7 → 4.5%) | 1 → 1 |
| shouhi 2022-05, pages 7-18 | 0 → 0 | 1,615 → 1,599 (9.4 → 9.3%) | 1 → 1 |

The two pages released in maikin miss 4 of 452 and 11 of 362 characters. "grow+++.!" holds 1 page of maikin 2024-10 and misses 693 characters on the pages of di.

## Held out (not read; only page counts, embedded fonts and the month on the cover were looked at)
| report | table from | read | pages |
|---|---|---|---|
| maikin 毎月勤労統計 | 2024-05 | 2024-06, 07, 08 | 51 |
| di 景気動向指数 | 2023-07 | 2023-09, 2024-02 | 48 |
| shouhi 消費動向調査 | 2023-08 | 2023-09 | 18 |

di: the issues between these have an Arial font that is not embedded and are left out for that reason. `check_truth.py` is looked at before the reading; an issue with DAMAGED pages is dropped and that is reported.

## Hypotheses ("grow+++.s!!!" against "grow+++.s!!"; "grow+++.!", without any of the last fixes, is read beside them)
- **F1 safety**, per report: at most 1 real misread per 10,000 characters, and none that "grow+++.s!!" does not have. Every flagged glyph is looked at in the image (a sample of 20 per kind if a kind has more than 40).
- **F2 hold**: in maikin, no more held pages than "grow+++.!" (the bar missed last time was 2 more). Every page released by change 1 misses at most 10% of its characters and has no real misread.
- **F3 letters**: in di, the missing characters are at most 0.1 percentage points above "grow+++.!".
- **F4 no harm**, per report: missing characters do not rise by more than 0.1 percentage points against "grow+++.s!!", and no more pages are held.
- Every shape taken for a dash on 3 randomly chosen released pages (seed 20261223; all if fewer) is looked at in the image; none may be a character.

No API use.
