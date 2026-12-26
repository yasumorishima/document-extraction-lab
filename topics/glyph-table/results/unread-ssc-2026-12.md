# Why the corporate statistics (ssc) still miss 4.4% (2026-12-26)

Pages already read (`signs-2026-12.md`): 四半期別法人企業統計調査 (Ministry of Finance), 2026-02 and 2026-03, 48 pages, 100,130 characters, table from 2026-01. **No verdict here, and the standard reading is unchanged.** No API.

**Result: most of it is two weak points of the method, not of the PDFs.** With three changes, tried on the same pages, missing falls from 4,433 to 1,134 (4.4 -> 1.1%), with no newly flagged glyph.

## Causes
| cause | characters | what happens |
|---|---:|---|
| `,` and `'` have the same shape | about 1,680 | in MS-Mincho at 7 pt a comma and an apostrophe are one outline; only the height on the line differs. The table says "?" for both |
| **labels thrown out while the table is built** | about 1,210 | see below: i 690, l 293, `-` 156, M 72 |
| `0` and `O` have the same shape | about 510 | MS-Gothic at 9 pt, mostly in the tables of pages 23 and 24 |
| the rest | about 1,030 | the first page of 2026-02 is printed at 73% of the size it has in 2026-01 and 2026-03 (232); Century at 7 pt on page 16 of 2026-03, not in the table (160); marks ・ － - . (about 300); others |

**The labels thrown out.** `run_other.strangers` drops a label whose size is odd for its character, because a chart's marker inside a る's box had once been labelled る. It compares with the median over ALL fonts of the issue. Here l and i in Century have serifs and are wide; in MS-Gothic they are a bare stem, less than half as wide. So every i (345), l (151) of the two Gothic fonts, and every `-` (61) and M (19) of Century, was taken for a stranger and entered the table as "?". In Gothic headings these letters could never be read.

Other tables have the same fault, but small: labels that would be kept if compared within their font: roudou 9 (`1`), juchu 26 (`-`), shukur 10 (`1`), maikin, shohi, jinsui 0.

## Trial on the same 48 pages (`tools/try_ssc.py`)
- A: an odd label is kept if it is not odd within its own font, seen at least 5 times there.
- B: `,` or `'` by height against the neighbours on the line; all neighbours must agree.
- C: `0` or `O` by the neighbours; a digit on one side and a letter on the other leaves "?".

| | before | after |
|---|---:|---:|
| missing | 4,433 (4.4%) | **1,134 (1.1%)** |
| flagged glyphs | 4 (letters of a formula, right in the image) | the same 4 |
| pages held | 0 | 0 |

3,326 glyphs read anew, 27 lost (not looked into).

**The first version of B and C added 3 silent errors**: a comma as `'` twice (it compared with the header line above) and the 0 of `-20.0` as O (an "I" of the next column stood nearer than the 2). The version above was changed after seeing them.

## What this does not show
- B and C were fitted to these pages, and their first version went wrong. They need unread pages, bars set before, and pages with many apostrophes and mixed codes such as `O2` or `A0`.
- A lets thin bars into the table as l. A tick or a line of a chart is a thin bar too. None was read as l here, but these pages have few charts: roudou and shouhi must be tried first.
- No other report was read with the three changes.
- `results/method/ssc/`: the causes per page of 2026-03 (`tools/why_unread.py`) and the trial per page.
