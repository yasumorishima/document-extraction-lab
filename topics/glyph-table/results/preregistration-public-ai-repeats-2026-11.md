# Pre-registration: repeat AI runs on the public report (2026-11-28)

Written and committed before the run. Practice item "Paired comparison for AI arms" (3 or more runs).

- Same setup as the stored runs: pages 1-5 of the 11 issues already scored (55 pages), Ghostscript-outlined,
  150 dpi, prompt `plain`, `tools/ai_batch.py`. New runs: Opus 5.5 run 3, Sonnet 5.5 runs 2-3, Haiku 5.5 runs 2-3
  (Fable 5.2 left out: cost and time). Estimated cost about USD 8 (list price, from the stored runs).
- Scoring: `public/summarize_public.py --loose --pages=1,2,3,4,5`, scorer unchanged (realign off). Main measure: "extra
  characters" (bag over); also missing and "?", per run.
- Paired comparison: per page, the mean over runs of bag over, for each model pair; 95% bootstrap interval
  (10,000 resamples of pages, seed 0) of the mean per-page difference. A difference is claimed only when
  the interval excludes 0.
- Broken replies (API error, empty, `max_tokens`) are flagged, excluded and counted.
