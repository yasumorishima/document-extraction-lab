# Pre-registration: how often the scorer's "shift" under-count appears in stored outputs (2026-11-28)

Written and committed before the run. Follows `results/scorer-selfcheck-2026-11.md` (T6: two
adjacent substitutions where the new 2nd character equals the old 1st are scored as one
insert + one delete = 1 silent error instead of 2).

## Inputs
The stored AI outputs in `results/ai/models/` (4 models × 3 runs × months 2-12 × EN/JA, 264 pages),
scored with the unchanged `tools/score_text.py` (strict) against the generator's truth.
Sanity check first: the per-run totals must equal `results/ai/summary-months2-12.json`;
if they do not, stop and report.

## Measure (descriptive, no pass criterion)
- P: "shift patterns" in the alignment: a 1-character insert and a 1-character delete separated by
  an equal run of 1-3 characters (either order). Each such pattern scores as 1 silent error, but may be
  2 substitutions (T6) or a genuine reordering. Report P per model and language, and list every pattern
  with its context, so each can be read by hand.
- Upper bound for the under-count = P (if every pattern were T6). Report silent errors as reported and
  reported + P.

## Addendum (2026-11-28, written before the second run)
Same measure P on the other stored text outputs whose truth can be regenerated with
`samples/make_variants.sh` (into a scratch folder):
- `results/ai/conditions/` (Opus 5.5 on 8 visual conditions; sanity against `summary-months2-12.json`),
- `results/method/text/` (glyph-table method, first_only and cumulative; sanity against `results/method/<prefix>-12months.json`),
- `results/ocrmypdf-12m/`, `results/ocrmypdf-ja/`, `results/oss/ocrmypdf-conditions/` (no stored counts; scored strict and with `--nfkc`).
Not included: docling and public-report outputs (truth or format needs other steps).
If a sanity check fails for a set, its P is still reported but marked.
