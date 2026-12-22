# Pre-registration: table → ML suggestion → AI check, end to end (2026-12-22)

Written and committed before any page below is read by the table, the ML reader or the checker. Owner: "はい、進めてください".
Background: `results/ml-2026-12.md`. Filling "?" with the ML reader fails the safety bar; as suggestions, Haiku 5.5 caught 8 of 8 wrong ones
(set C, 60 items). Here the whole chain runs on pages not used so far, and the output text is scored.

## Data (none used before)
- **Public report**: issues 2026-12 and 2025-04 … 2025-11, pages 1–5 (45 pages). Table, threshold, size tolerance and ML training from all pages of
  2025-12, as before. The 2025 issues are older than the table's month; that is only a change of direction, no setting depends on them.
- **Self-made samples** (12 months each, table and ML from 2026-01, months 2–12 scored): three new conditions, `jitter0.06` (Liberation Sans),
  `liberation-serif-jitter0.06`, `ja-jitter0.06`. They hold the look-alikes that failed before (I/l, 一/ー).

## Chain (all settings already frozen elsewhere)
1. Table. A glyph the table reads is never changed.
2. For each "?": round-2 ML reader, beta = 2, best character (no distance limit). "Not a character" → stays "?".
3. Haiku 5.5 checks that suggestion: `tools/check_ml_api.py`, same picture (400 dpi, red bars), same prompt as set C, effort high, one call per glyph,
   one run. "ok" → the suggestion is used. "wrong", a broken reply or no reply → stays "?".
- The page number at the foot (glyphs inside x 285–315 pt, y under 35 pt) stays "?" in every arm: its font is not embedded and the truth leaves it out.

## Arms
`table`; `ml` (step 2 without a check); **`checked`** (the chain above, primary); `checked_fix` (as `checked`, but a one-character correction by Haiku is
used where it says "wrong"; secondary).

## Hypotheses (arm `checked`)
- **P1 safety**: added silent errors vs `table` ≤ 3 over the 45 public pages (order-free extra characters, `bag` over, loose, as the public report) and
  ≤ 5 summed over the 3 sample conditions (substituted + extra, NFKC for Japanese). Same bars as N1.
- **P2 useful**: "?" reduced by at least 50% vs `table`, on the public pages and summed over the samples.
- **P3 the check matters**: fewer added silent errors than `ml`, public and samples summed.
- Reported, no threshold: `checked_fix`; per issue and per condition; every wrong glyph by position (`truth_char`, as in `make_check_set.py`), because `bag` can
  hide two errors that cancel; share of "?" left; cost and broken replies.
- Label errors found by looking at an image are reported beside the score, not corrected in it.

## Cost
Cap USD 6 (list price), expected about 2. Order: samples, 2026-12, then 2025-11 back to 2025-04. If the cap is reached, only finished sets are scored and the
rest are named as not run.
