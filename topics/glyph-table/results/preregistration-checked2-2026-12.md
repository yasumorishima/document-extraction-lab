# Pre-registration: end to end, round 2: look-alikes stay "?", new mark (2026-12-22)

Written and committed before any page below is read by the table, the ML reader or the checker. Owner: "はい、進めてください".
Round 1 (`results/checked-2026-12.md`) failed the safety bar on the samples (+13, all look-alikes), and its red bars probably made Haiku reject right suggestions.

## Changes, and how they were chosen (only on the pages of round 1)
1. **Look-alikes stay "?"**: if the ML suggestion is in `LOOKALIKE` (`method/run_checked.py`), it is not used and not sent to the AI. The list: I l | !;
   一 ー and dashes, 二 ニ =, 三 ミ, ~; small kana and their large forms; 力カ 口ロ 夕タ 工エ 八ハ 卜ト ヘへ and ベペ. It was written after seeing round 1's errors.
   The digit 1 is **not** in it, because digits are what the public report needs most; so a 1 suggested for an I or l depends on the AI check.
   Upper/lower case pairs (O/o, S/s …) are not in it either (none was missed in round 1, and they would cost about 7 points of "?").
2. **Mark**: two marks were tried on 1,207 suggestions of round 1 (all 407 wrong ones outside the list, 800 right ones drawn with seed 20261223;
   `results/method/checked2/dev-marks.json`). Right ones rejected: red bars 55, surroundings greyed 2, **red triangle under the glyph 3**. Wrong ones accepted: 0, 1, **0**.
   The triangle is used. Only the sentence of the prompt that explains the mark changes.

On round 1's pages the list alone would have given 0 wrong and "?" −53% (samples), 0 wrong and −51% (public). These are fitted numbers, not results.

## Data (none used before)
- **Public report**: the 12 issues 2024-04 … 2025-03, all pages (4 each, 48 pages). Table and ML from all pages of 2025-12, as before.
- **Self-made samples**: `make_sample.py --seed=20261223` (new option; other amounts and other noise, because the old samples shared one noise sequence), ±0.06 pt:
  `s2-sans` (Liberation Sans), `s2-serif` (Liberation Serif), `s2-dejavu` (DejaVu Serif), `s2-ja` (IPAGothic, Japanese). Table and ML from month 1, months 2–12 scored.
  The wording of the lines is the generator's, so it is the same as before; only amounts, choices and shapes are new.

## Arms
`table`; `ml`; `rule` (suggestions outside the list, no AI); **`checked`** (list + Haiku 5.5, one run, primary); `checked_fix` (secondary).

## Hypotheses (arm `checked`)
- **Q1 safety**: added silent errors vs `table` ≤ 3 on the public pages (`bag` over, loose) and ≤ 5 summed over the 4 sample conditions. Same bars as round 1.
- **Q2 useful**: "?" reduced by at least 40%, on the public pages and summed over the samples. (Round 1 used 50%; lower because look-alikes now stay "?".)
  If the public "?" are mostly shapes the ML reader calls "not a character", Q2 can fail there without any fault of the check; that share is reported.
- **Q3 the check still matters**: fewer added silent errors than `rule`, public and samples summed.
- **Q4 the mark**: Haiku says "wrong" for at most 3% of the right suggestions (by position), public and samples together (round 1's bars: 55 of 800).
- Reported without a bar: `checked_fix`, per issue and condition, every wrong glyph by position, cost, broken replies. Label errors are reported beside the score.

## Cost
Cap USD 4, expected 1–2. Order: samples, then 2025-03 back to 2024-04. If the cap is reached, only finished sets are scored and the rest are named as not run.

## Addendum: cap and order (2026-12-22, after the samples and part of the public pages were scored)
- The public "?" were about ten times what was expected (89,877; the 2024 issues print the tables in other sizes than 2025-12), so the cap of USD 4 stopped the run
  with **no issue finished**. Checking all 12 would cost about USD 13.
- The order was not kept: to save time, four processes ran at once, each starting with its first issue (2025-03, 2024-12, 2024-09, 2024-06), and each stopped inside it.
- Seen before this addendum: all sample results, and on pages 1, 2 and part of 3 of those four issues 0 added silent errors.
- Change: the cap is raised by USD 1.2 to finish exactly those four issues (6,455 suggestions left). Only they are scored; the other eight are "not run" for the check.
  They were picked by the order of the processes, not by a result. Bars unchanged.
