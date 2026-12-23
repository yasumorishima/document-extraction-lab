# Pre-registration, round 2: the full set of rules as the standard way to read (2026-12-23)

Written and committed before the samples below were made and the reports below were prepared. Round 1 failed (`standard-2026-12.md`). Owner: "はい" to fixing the three causes, evaluating on new samples and unread issues, and switching if it passes.

## The fixes (`doubt=4`, arm `grow+++.s!!!!`)
1. **6 read as 5** (`regions`): a shape that the table knows as ambiguous at its printed size (0, 6 and 9 alike) is not read as any character under an enlargement; and under an enlargement at least 0.85 likeness is needed (`Z_TH`), because many sizes are tried. The second part matters only when the threshold is lower than that.
2. **i** (`add`, `bars=2`): an i drawn as two rectangles keeps its label.
3. **Comma** (`alone`): a comma stands beside a character at least 1.7 times as high as itself (`COMMA_RATIO`; other marks keep 2.5). In Liberation Mono a digit is 2.05 times as high as the comma. The wide spacing, which I had guessed as the cause, is not it.

Checked on pages already read: the samples of round 1 (11 conditions; jitter0.1 25 misreads as with the old reading, missing at most 1.0 points up) and 82 pages of gdp, maikin, shouhi and di (the same as with `doubt=3` but for one more comma read).

## The run (`method/run_standard.py`, `ARM="grow+++.s!!!!"`), old reading against the new set, each with its own table from the same pages
- **New self-made samples**: the 17 conditions of round 1 with `--seed=20261224` (other amounts, items and noise), months 2-12, 187 pages; outline, ja and jitter0.05 also turned by 90, 180, 270 degrees and tilted by 2 degrees, 132 pages.
- **Unread issues of reports**, prepared after this commit:
  - 人口推計: table 2023-05; 2023-06, 2023-09, 2023-12, 2024-02, 2024-03 (all pages; threshold picked from the table's pages).
  - 毎月勤労統計: 2024-04 (table 2024-05), 2025-01 (table 2024-12), 2025-09 (table 2025-08); threshold 0.936 as in the earlier evaluations.
- `check_truth.py` is run and looked at before reading; a page it calls DAMAGED is left out and named.

## Bars
- **S1 safety**, per sample condition and per report: no more misreads by place and no more characters that the page does not have than with the old reading. For the reports also at most 1 real misread per 10,000 characters (every flagged glyph is looked at in the image).
- **S2 cost**, per condition and per report: missing characters rise by at most 1 percentage point.
- **S3 hold**, per condition and per report: no more held pages.

## If all pass
`read_page.read` without options reads with the set (`beside=2, zoom_parts=True, point=True, doubt=4`), a standard table builder with the same checks is added, and the earlier evaluation scripts are given the earlier options by name. After the switch, the earlier scripts' output on a few stored pages must be the same as before it. Vertical writing (`vertical=True`) keeps the earlier reading. If a bar fails, the default stays as it is.

No API use.
