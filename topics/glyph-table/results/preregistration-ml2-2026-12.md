# Pre-registration: ML for "?" glyphs, round 2 (2026-12-02)

Written and committed before any round-2 result was seen. Round 1: `results/ml-2026-12.md`
(M1 safety failed: public +47, samples +35). Owner: try the two fixes named there.

## What changes (both chosen after seeing round 1's held-out errors)
- `method/ml_knn2.py` (round 1's `ml_knn.py` is kept unchanged):
  - **size back**: the round-1 feature plus beta·log(height in pt) and beta·log(width in pt);
  - **"not a character" class (NON)**: shapes of the first month that its own table leaves "?" and that no
    table group reaches at the threshold (at most 300, augmented like the rest). An ML answer NON is written "?".
    The self-made samples have none (checked on `jitter0.05` and `ja`: 0); the public report does.
- Everything else as round 1: training only on the first month's confirmed glyphs, nearest neighbour,
  accept when d1 ≤ D and d1 ≤ rho·d2, same arms, same silent-error measures (samples: substituted + extra;
  public: bag over, NFKC), scorer unchanged (`git diff` of `tools/score_text.py` against this commit must be empty).
- `method/run_ml2.py` records the table's answer and the ML answer for beta ∈ {0, 0.5, 1, 2};
  `method/check_ml2.py` scores.

## Data
- Dev (choose beta, D, rho): as round 1 — public 2026-01..05 pages 1–5; samples `jitter0.05`, `ja`.
- **Fresh held-out (primary; never scored before by any ML arm)**:
  - public 2026-06..11 **page 6** (6 pages; table built from all pages of 2025-12 as before);
  - four new self-made conditions made for this round, months 2–12: `jitter0.075` (English, ±0.075pt),
    `ja-jitter0.05` (Japanese IPAGothic, ±0.05pt), `dejavu-serif-jitter0.05`, `notes-jitter0.05`
    (English, 12 extra note lines, ±0.05pt) — `samples/make_sample.py outline-jitter` with those options.
- Seen held-out (secondary): round 1's held-out sets (public 2026-06..11 pages 1–5; 16 sample conditions).
  These shaped the fixes, so they are reported but carry less weight.
- Choosing on dev: grid beta {0, 0.5, 1, 2} × D {0.3, 0.4, 0.5, 0.6, 0.8, ∞} × rho {0.5, 0.6, 0.7, 0.8, 0.9};
  zero added silent errors on dev (summed) with the most "?" filled; ties → smaller rho, D, beta.
  If none has zero: fewest added, then most filled. The pick is committed before any held-out scoring.

## Hypotheses (fresh held-out, arm `ml_q_conf` at the frozen setting)
- **N1 safety**: added silent errors vs `table` ≤ 3 on the 6 public pages, and ≤ 5 summed over the 4 new sample conditions.
- **N2 useful**: "?" reduced by at least 30% vs `table`, summed over the 4 new sample conditions, and on the 6 public pages.
- **N3 ML alone is riskier**: `ml_all` (frozen beta) has more silent errors than `table` on the fresh sets summed.
- Reported, no threshold: the seen held-out sets at the frozen setting compared with round 1 (public +47, samples +35),
  `ml_q`, `ml_all_conf`, by character class and per set.
- No API is used.

## Addendum: setting chosen on dev (committed before any held-out scoring)
`method/check_ml2.py grid` → `results/method/ml2/dev-grid.json`. Table alone on dev: 0 silent errors.
NON shapes on the public report's first month: 388. **No setting reached zero added silent errors on dev**;
the fewest is beta = 2, D = 0.3, rho = 0.5 with +3 (public 0 for 43 "?" filled, `jitter0.05` +3 for 354,
`ja` 0 for 0). By the rule this is frozen: **beta = 2, D = 0.3, rho = 0.5**.
(Round 1's pick had +49 on the same dev data.)
