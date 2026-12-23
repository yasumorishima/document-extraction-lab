# Pre-registration: two reports that played no part in making the rules (2026-12-23)

Written and committed before any scored issue is prepared or read. Owner: "はい、進めてください" to a fourth public report. Two are used, because one alone says little.

## Frozen
Nothing is tuned here: `method/`, `tools/` and `public/` stay exactly as merged in PR #68 (threshold 0.936, size tolerance 1 px, `--beside`). If the program stops on something
new, the fix is recorded as an addendum and the reports are also described as "failed as it was".

## Reports (first look at both; PDFs not committed)
| key | report | publisher, terms | pages | table from (not scored) | read |
|---|---|---|---:|---|---|
| roudou | 労働力調査（基本集計）結果の概要 | Statistics Bureau; PDL1.0 on its terms page | 5 | 2023-01 | 2023-02 … 07 (6 issues) |
| juchu | 機械受注統計調査報告（本文） | Cabinet Office (ESRI); PDL1.0 on the cao.go.jp terms page, no separate terms page found for ESRI | 8 | 2026-04 | 2026-05 … 10 (6 issues) |

Chosen by: a public licence, at least 7 consecutive monthly PDFs with a text layer and embedded fonts, not used before. roudou: the newest archive the site links is 2023.
Of the table issues only the first and last text lines of each page and the character counts were looked at. Page numbers are kept; the truth is compared with the original PDF (`check_truth.py --fix`).

## Hypotheses (arms `once+` and `grow+`)
- **W1 safety**: `over_char` at most 1 per 10,000 truth characters, for each report, in both arms, **held pages included** (the bar shouhi missed).
- **W2 safety on read pages**: the same bar on pages not held.
- **W3 useful**: with the growing table, over the six issues of each report, at most 20% of the pages are held and at most 10% of the characters are unread.
- Reported without a bar: `once` and `grow` (without the neighbour rule), `bag`, new shapes per issue.
- Every kind of mismatch by position on pages not held is looked at in an image (up to 3 of each). A page whose text layer differs from its print is named and also reported without it.

No API use.
