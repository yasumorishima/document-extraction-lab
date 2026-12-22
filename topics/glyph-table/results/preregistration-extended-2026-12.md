# Pre-registration: add a new print size to the table, or ask the AI about every "?" (2026-12-22)

Written and committed after building the extended tables and before any target page is read with them. Owner: "はい、進めてください".
Background: `results/checked-2026-12.md`, round 2. When an issue prints its tables in another size, checking every "?" costs USD 1.1–1.3 per issue.
Claude told the owner that extending the table "should be cheaper"; that was a guess.

## The extension (`method/run_extended.py`)
- Table month 2025-12, as before. **Donor issues: 2024-06 and 2024-12**, all pages: one of each new size family (main tables 7.62 pt and 7.68 pt).
- The donors' "?" (15,875 glyphs) are grouped by shape with the table's own threshold: **777 groups** (counted before this was written).
- The AI's answers are Haiku's stored replies on the donors, so the run costs nothing new. The calls that a real run would need are counted, at USD 0.00016 each.
- Look-alikes (`LOOKALIKE`) were not asked in round 2, so their groups are not added by the AI arms.

## Arms
- `base`: the table as it is. `checked`: base + Haiku on every "?" (round 2; exists for 2025-03 and 2024-09).
- `ai1`: a group enters if the check of its first glyph was "ok" (698 calls, 648 groups added).
- **`ai3`** (primary): the first up to 3 glyphs all "ok" with the same character (1,687 calls, 642 groups added).
- `truth`: all donor glyphs confirmed from the text layer: what a careful person would give (633 groups added). Upper bound, not a measurement of a person.

## Targets (never read with an extended table)
- **Head to head**: 2025-03 (7.62) and 2024-09 (7.68): the same pages as `checked`.
- **Same sizes, other issues**: 2024-05, 2024-07 (7.62); 2024-10, 2024-11, 2025-01, 2025-02 (7.68; 2024-11 has other heading sizes).
- **A size with no donor**: 2024-04, 2024-08 (7.8). Reported, no bar.
- **Old size, does the extension hurt**: 2025-04, 2025-11, pages 1–5.
The base arm's results on all of these are known from round 2; the extended arms' are not.

## Hypotheses (arm `ai3`; silent = `bag` over, loose, as before)
- **T1 safety**: at most 3 added silent errors vs `base`, summed over the 8 same-size issues (32 pages).
- **T2 as useful as asking every time**: on the 2 head-to-head issues, "?" left ≤ 1.5 × `checked`.
- **T3 generalises**: over the other 6 same-size issues, "?" reduced by at least 80%.
- **T4 cheaper**: calls to extend ≤ one third of the calls `checked` needed for the 2 head-to-head issues.
- **T5 no harm**: 0 added silent errors on 2025-04 and 2025-11.
- Reported without a bar: `ai1`, `truth`, the no-donor issues, wrong glyphs by position, wrong groups in the table (a wrong entry repeats in every issue).
