# Pre-registration: scorer fix for shifted substitutions (2026-11-28)

Written and committed before the change is run. Follows `results/scorer-selfcheck-2026-11.md`.

## Change
A new option `realign=True` in `tools/score_text.py` (CLI `--realign`); the default stays off, so
every earlier number is reproduced unchanged. With it, a window "1-character insert, equal run of
1-3 characters, 1-character delete" (either order) is compared position by position (truth window
vs output window, same length). If at most 2 positions differ, the window is scored as that many
substitutions (the rest correct) instead of 1 missing + 1 extra. Otherwise it stays as it is
(a genuine reordering such as a moved decimal point).

## Checks (pass criteria)
- R1: with `realign=False`, every stored summary is reproduced exactly (scorer self-check JSON, AI, method, docling, public).
- R2: with `realign=True`, injection cases T1-T5 are exact in 240/240 each, and T6 scores 10 substitutions in 240/240.
- R3: with `realign=True`, stored outputs change only on pages where a shift pattern was found; report every changed count.
