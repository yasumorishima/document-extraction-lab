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
