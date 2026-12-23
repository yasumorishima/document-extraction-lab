# Pre-registration: telling, without the text, that an issue must be added to the table (2026-12-23)

Written and committed before the issues below were prepared or read (only `pdffonts` and the page count had been looked at). Owner: "はい" to a check that says when an issue should be added to the table.

## The check (`method/needs_table.py`)
The share of an issue's glyphs, drawings left out, that were not read and stand right beside a read glyph of about the same height. At **1.0% or more**: add this issue to the table.

## What was seen on issues already read
"Gain" = missing characters (in % of the issue's characters) that disappear when the issue itself is added to the table.
- 機械受注, 労働力調査, 人口推計, 17 pairs of table and issue: gain 0.3-0.7 → share 0.3-0.5%; gain 2.7-17.0 → share 1.4-7.7%. Three issues read with their own table: 0.0-0.7%.
- 毎月勤労統計, 12 pairs: table of the month before 0.19-0.59% (missing 1.1-1.6%), distant table 1.61-5.77% (missing 5.8-14.8%).
- The plain share of "?" does not work with one limit: 労働力調査 has 11.5% with its own table (parts of charts), 機械受注 4.4% where adding helps. Counting the characters whose size the table lacks does not work either: 人口推計 2023-06 lacks 0.5% and leaves 14.5% unread, because its pages are printed 1-2% larger.

The limit was chosen on these.

## The run
Unread issues, every font embedded, prepared after this commit; standard reading, threshold 0.936. Each issue is read with the table, and with the table plus the issue itself.

| report | table from | issues read |
|---|---|---|
| 人口推計 | 2019-10 | 2020-01, 2020-04, 2020-10, 2021-04 |
| | 2020-10 | 2020-07, 2021-01, 2021-07 |
| | 2022-01 | 2021-10, 2022-04, 2022-10 |
| | 2023-01 | 2022-07, 2023-04, 2024-01 |
| 労働力調査 | 2020-03 | 2020-01, 2020-04, 2020-05, 2020-06 |
| | 2021-03 | 2021-02, 2021-04, 2021-05, 2022-01 |
| | 2020-01 | 2021-05 |
| 機械受注 | 2024-04 | 2024-07, 2024-10, 2024-12 |
| | 2025-01 | 2025-02, 2025-03 |
| | 2026-02 | 2026-01, 2026-03, 2025-12 |
| | 2025-03 | 2024-12 |

31 pairs. `check_truth.py` is run and looked at first; a DAMAGED page is left out and named.

## Bars
Should be added: gain of 2.0 points or more. Need not: under 1.0. In between: reported, not judged.
- **K1**: at least 90% of the pairs that should be added are flagged.
- **K2**: at least 90% of the pairs that need not are not flagged.
- **K3**: with the issue added, at least 90% of the 31 are not flagged (the alarm goes quiet when it has been answered).
- K1 or K2 with fewer than 5 pairs is reported as undecided.
- For comparison: the plain share of "?" with the limit that does best on these same pairs, which favours it.
- Real misreads are not the question here and are not looked at one by one; the counts by program are reported.

Issues of one report resemble each other, so 31 pairs are fewer than 31 independent cases. No API use.
