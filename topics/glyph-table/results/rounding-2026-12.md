# Why two reports kept 5-34% unread: print size and the conversion's resolution (2026-12-25)

Pages that had been read before, so this is an investigation: **no verdict, nothing registered**. No API. Standard reading (`LABELS=3`, `doubt=10`), table from the text layer of one issue.
Reports: kanko (インバウンド消費動向調査) and shuku yearly (宿泊旅行統計調査, yearly), plus chapter 1 of ghg as a cross-check.

## Findings
1. **The issues come in two print sizes, 1.08 apart.** kanko: 2024 Q3, 2025 Q1 and Q4 are large, 2024 Q1, Q2, Q4 and 2025 Q2, Q3 small. shuku yearly: 2021-2023 small, 2024 and 2025 large. With a table from one size, issues of the other size miss 19-34%, issues of the same size 5-12%.
2. **The characters are the same shapes, but our own preparation had moved their outlines.** Ghostscript at its default 720 dpi shifts them by 0.02-0.05 pt on average and up to 0.2 pt against 7200 dpi (`tools/outline_shift.py`). Within one print size the same shift repeats; across two sizes it does not, and the comparison falls under the limit of 0.936: of 183 characters present in both sizes of kanko, 97 are below it at 720 dpi and 43 of 184 at 7200.
3. **With 7200 dpi for both the table and the pages, most of it is read**, with the same method and the same one-issue table.

| Issue read | Table | Missing, 720 dpi | Missing, 7200 dpi | Pages held |
|---|---|---:|---:|---:|
| kanko 2024 Q1 | 2025 Q1 | 34.3% | 7.3% | 4 → 0 |
| kanko 2024 Q2 | 2025 Q1 | 33.1% | 6.5% | 4 → 0 |
| kanko 2025 Q2 | 2025 Q1 | 31.7% | 5.4% | 3 → 0 |
| kanko 2025 Q4 (same size) | 2025 Q1 | 5.0% | 3.6% | 0 → 0 |
| shuku 2024 | 2023 | 22.9% | 13.8% | 5 → 5 |
| shuku 2025 | 2023 | 19.0% | 13.5% | 3 → 3 |
| ghg-2024 chapter 1 | ghg-2023 chapter 1 | 18.6% | 5.7% | 2 → 1 |

Misreads: none at 7200 dpi. The program flagged 4 glyphs on kanko (a ･ the text layer has no character for) and 1,412 on ghg (blanks in the text layer, as before). The 4 and the 62 that are new on ghg were looked at in the image: all right.

4. **Adding an issue of the same print size also works**, without changing the resolution (all at 720 dpi):

| Issue read | Table | Missing, one issue | Missing, this table |
|---|---|---:|---:|
| kanko 2025 Q2 | + 2024 Q1 (small) | 31.7% | 9.9% |
| kanko 2025 Q3 | + 2025 Q2 (small) | 33.3% | 5.6% |
| kanko 2024 Q2 | + 2024 Q1 (small) | 33.1% | 6.7% |
| shuku 2025 | + 2024 (large) | 19.0% | 2.7% |
| shuku 2024 | + 2022 (**other** size) | 22.9% | 22.9% |

`needs_table.py` would have said "add this issue" for all 11 issues (2.5-11.0%, limit 1.0%).

5. **What did not help**: enlarging the whole page by 1.08 before reading (kanko 31.7-34.3% → 31.7-39.1%; shuku 22.9 → 16.6% and 19.0 → 14.9%), or letting sizes differ by 2 or 3 pixels (kanko 50.9 → 47.6-49.0% on three pages).

## What this means
- **It is the preparation that got better, not the method.** A PDF that arrives with its text already drawn as shapes keeps whatever outlines it has, and cannot be converted again. 7200 dpi applies when we run the conversion ourselves.
- The missing shares in earlier write-ups were measured at 720 dpi. Where the table and the page differ in print size they contain this effect. They are not rewritten; how much each would change has not been measured.
- `public/prepare.sh` takes `DPI` now (default 720, so that the earlier results can be reproduced). Table and pages must be made at the same value.

## Not known
- Which step in Ghostscript (10.02.1) moves the outlines. Switching off the fitting of TrueType outlines (`-dGridFitTT=0`) changes nothing. My first explanation, rounding to steps of 0.1 pt, was wrong: the coordinates are written with decimals.
- shuku yearly still misses 13-14% at 7200 dpi: on a sample of five pages of 2024, 60% of that is "size not found" and 20% "neighbours do not confirm", although the shapes are nearly identical (0.99) at the right enlargement.
- Whether 7200 dpi adds misreads on other reports. That needs unread pages and a registration.

Also fixed: `read_page.points` stopped with a division by zero on a page with a shape of no height.
