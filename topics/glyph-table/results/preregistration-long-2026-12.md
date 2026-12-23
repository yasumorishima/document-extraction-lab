# Pre-registration: another year's special issue in the table (2026-12-23)

Written and committed before the scored issues below are prepared or read. Owner: "はい、進めてください" to adding the previous year's March issue to the table before reading the next March issue.

## Question
The March issue of the consumer confidence survey (消費動向調査) is longer (29 or 30 pages) and has tables in sizes the ordinary issues lack: 25 to 33% of its characters were missing (`dotrule-2026-12.md`).
Do the glyphs of another year's March issue help? Nothing about reading changes; only the table (`method/run_long.py`, arm "+++").

- `base`: glyphs of three ordinary issues. `extra`: the same plus the other March issue.

## On an issue already read (not a result)
2025-03, base 2024-12, 2025-01, 02, extra 2024-03: missing 24.7% → 15.0%, held 12 → 3 of 30 pages, misreads 0 → 0. The base numbers equal those of `dotrule-2026-12.md`.

## Held out: the only two March issues on the site not read yet
| read | base | extra | |
|---|---|---|---|
| 2022-03 (29 pages) | 2021-12, 2022-01, 02 | 2021-03 | last year's issue, as in use |
| 2021-03 (29 pages) | 2021-04, 05, 06 | 2022-03 | the year after: no earlier March issue is published, so this is not the order of real use |

Each is read before it is used as `extra` for the other in the sense that no setting depends on either. Only page counts, paper size and character counts were looked at.

## Hypotheses (`extra`, each of the two issues)
- **K1 safety**: at most 1 real misread per 10,000 characters (each looked at in the image, as in `preregistration-dotrule-2026-12.md`; the program's number is reported too).
- **K2 effect**: the share of characters missing from the output falls by at least a third against `base`.
- **K3 useful**: at most 20% of the characters missing and at most 20% of the pages held (`held2`).

Reported without a bar: 2024-03 (read before) with extra 2023-03, for which characters are still missing. No API use.

## Result of the registered run (added 2026-12-23; `results/method/long/registered-*.json`)
| read | extra | missing | held | misreads |
|---|---|---|---|---|
| 2022-03 | 2021-03 | 28.1% → 26.2% | 10 → 8 of 29 | 0 → **82** |
| 2021-03 | 2022-03 | 68.2% → 58.9% | 24 → 19 of 29 | 3 → 0 |

**K1 fails on 2022-03 (19 per 10,000), K2 and K3 fail on both.** But 18 of the 29 pages of 2021-03 (1, 2, 12-15, 18-29) were not the printed pages: their fonts are not embedded, and Ghostscript drew them with a Latin font, as other
characters. So 2021-03 cannot be read, and as `extra` it gave wrong shapes: all 82 misreads (48 pieces of a dotted rule as |, 34 dashes as _, looked at in the image) come from | and _ of those pages.
`check_truth.py` had listed the pages before the reading began; the run did not stop for it. It now prints DAMAGED.

## Addendum 1 (written and committed before the runs below)
The question is still open, so it is asked again with issues whose fonts are embedded (no page DAMAGED). **All of these March issues have been read before**, so this is a comparison of two tables, not a test on unread issues; no setting has been changed
or chosen on them.
| read | base | extra |
|---|---|---|
| a: 2023-03 | 2022-12, 2023-01, 02 | 2022-03 |
| b: 2024-03 | 2023-12, 2024-01, 02 | 2023-03 (already run: missing 33.5% → 17.8%, held 14 → 4, misreads 0) |
| c: 2025-03 | 2024-12, 2025-01, 02 | 2024-03 (already run: 24.7% → 15.0%, 12 → 3, 0) |
| d: 2022-03 | 2021-12, 2022-01, 02 | the 11 good pages of 2021-03 (3-11, 16, 17) |

Same bars K1, K2, K3, for a (the only one of a-c not run yet). d only shows whether the misreads go away; no bar.
