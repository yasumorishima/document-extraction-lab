# Pre-registration: machine learning for the glyphs the table leaves as "?" (2026-12-02)

Written and committed before any ML result was seen. Owner: "would adding machine learning raise accuracy? — try it".

## Question
The glyph table never guesses: a shape it does not accept is written "?". Its known weak spots are
coordinate jitter ±0.1pt (`jitter0.1`, many "?" and 25 wrong) and the public report's November issue
(digit sizes changed, the page is mostly "?"). Can a small machine-learning reader, trained only on the
same confirmed first-month glyphs as the table, fill the "?" without adding silent errors? And does
reading every glyph with ML instead of the table add silent errors (as said to the owner before the run)?

## Method (fixed now)
- `method/ml_knn.py`: nearest neighbour on a size-free feature (bitmap in a square of its longer side,
  averaged to 20×20, length 1, plus 0.5·log(width/height)). Training: the first month's confirmed glyphs
  (truth by position, as for the table), at most 30 per character, each with 4 augmented copies (random
  resize 0.6–1.25, boundary pixels flipped with p = 0.1, seed 0). Returns the nearest character, its
  distance d1 and the distance d2 of the nearest different character (NFKC).
- Confidence rule: accept when d1 ≤ D and d1 ≤ rho·d2.
- `method/read_page.py` gets an optional `fallback` (off by default). Check before use: with it on and
  the table's own answers written back, the 11 `jitter0.05` pages are byte-identical to the stored
  `results/method/text/jitter0.05-first_only-*.txt` (done: 11/11).
- `method/run_ml.py` records, per glyph, the table's answer and the ML answer; `method/check_ml.py`
  builds the arms. Table and threshold exactly as `run_method.py` (samples, built from 2026-01, read
  2026-02..12, first_only) and `run_pages.py` (public, built from all pages of 2025-12, pages 1–5 read).
- Arms: `table` (as before), `ml_q` (ML answer for every "?"), `ml_q_conf` (ML answer for a "?" only
  when accepted), `ml_all` (ML answer for every glyph), `ml_all_conf` (ML for every glyph when accepted, else "?").
- Silent errors: sample sets = `score` substituted + extra (as in `evaluation-2026-11.md`); public = bag
  "over" (its headline; NFKC, not `--loose`). Both measures are reported for every set. "?" = bag unassigned.
  Scorer unchanged (`git diff` of `tools/score_text.py` against this commit must be empty).

## Data split
- Dev (used only to choose D and rho): public 2026-01..05 pages 1–5 (25 pages); samples `jitter0.05`, `ja`.
- Held-out: public 2026-06..11 pages 1–5 (30 pages, includes November); samples `outline`, `outline-merged`,
  `gs-outline`, `jitter0.02`, `jitter0.1`, `dejavu-serif`, `liberation-mono`, `liberation-serif`, `ja-merged`,
  `ja-vertical` (read vertically), `rules-separate`, `rules-merged`, `tight`, `tight-merged`, `quotes`,
  `quotes-merged` (16 conditions, months 2–12).
- Choosing on dev: grid D ∈ {0.3, 0.4, 0.5, 0.6, 0.8, ∞} × rho ∈ {0.5, 0.6, 0.7, 0.8, 0.9}; take the
  setting with zero added silent errors on dev (summed over the three dev sets) that fills the most "?";
  ties → smaller rho, then smaller D. If none has zero, the fewest added errors, then most filled.
  The pick is committed before the held-out run.

## Hypotheses (held-out, arm `ml_q_conf` at the frozen setting unless named)
- **M1 safety**: added silent errors vs `table` ≤ 10 on the public held-out pages, and ≤ 10 summed over the 16 sample conditions.
- **M2 useful**: "?" reduced by at least 50% vs `table` on public 2026-11 pages 1–5, and on `jitter0.1`.
- **M3 ML alone is riskier**: `ml_all` has more silent errors than `table` on the public held-out pages and on the 16 sample conditions summed.
- Reported, no threshold: `ml_q` (how often the ML's first answer for a "?" is right, i.e. its use as a suggestion
  for the person), `ml_all_conf`, substitutions by character class (digit, Latin, kana, kanji, other), per set.
- No API is used.

## Addendum: setting chosen on dev (committed before the held-out run)
`method/check_ml.py grid` → `results/method/ml/dev-grid.json`. Table alone on dev: 0 silent errors
(public 2,237 "?", `jitter0.05` 601, `ja` 314). **No setting reached zero added silent errors on dev**:
the fewest is D = 0.3, rho = 0.5 with +49 (public +40 for 138 "?" filled, `jitter0.05` +9 for 386,
`ja` 0 for 30). By the rule above this setting is frozen for the held-out run: **D = 0.3, rho = 0.5**.
Before the run, the public "?" records were checked byte-identical to the stored table output (55/55 pages).
