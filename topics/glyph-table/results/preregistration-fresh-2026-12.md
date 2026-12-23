# Pre-registration: two reports never seen, every rule on, nothing tuned (2026-12-23)

Written and committed before any page of these reports is prepared, looked at or read. Owner: "はい" to testing one or two public reports never seen before, without changing the rules.

## Reports (Public Data License 1.0; PDFs not committed)
| name | report | table from | read (oldest first) | pages read |
|---|---|---|---|---|
| watcher | 景気ウォッチャー調査 (Cabinet Office), `keizai3/2026/MMDDwatcher/watcher1.pdf` | published 2026-06 | 2026-07, 08, 09 | 84 |
| jinkou | 人口動態統計速報 (MHLW), `geppo/s2026/dl/YYYYMM.pdf` | 2026-06 | 2026-07, 08, 09, 10 | 16 |

Known so far: page counts, paper size, character counts of the text layer, and that watcher has 5 to 7 fonts that are not embedded (jinkou none). METI reports were left out because the site refuses automated downloads.
`check_truth.py` is looked at before the reading. Pages it marks DAMAGED (drawn with a substitute font by Ghostscript) are left out of the table and of the reading, and listed.

## Method
`method/run_point.py`, code and settings as on main (`920bdd2`): arm "grow+++." = `read(beside=2, zoom_parts=True, point=True)`, the table grows with each issue read. Beside it "grow+++" (without the decimal point and dotted rule checks).
Labels and truth come from the text layer. If the program stops on a page, the smallest fix is made, recorded, and both reports are run again.

## Hypotheses, per report (arm "grow+++.")
- **R1 safety**: at most 1 real misread per 10,000 characters. Every misread is looked at in the image (a random 20 per kind if a kind has more than 40).
- **R2 useful**: in the last issue, at most 10% of the characters missing and at most 20% of the pages held (`held2`).
- **R3 point rules**: no real misread that "grow+++" does not have, no page missing more characters except where they were misreads.

Failures are reported as they are; no rule is changed in this evaluation. No API use.

## Addendum 1 (written and committed after preparing the pages, before any page was read by the method)
`check_truth.py` marked every page of both reports DAMAGED. One page of watcher and two of jinkou were looked at beside the original:
- **watcher is dropped.** Its text fonts (MS Gothic, MS Mincho) are not embedded, and Ghostscript draws other characters. The method cannot be tested on it here, and a real user would face the same: what is drawn depends on the machine.
  The registration knew the fonts were missing; it should have ruled the report out at that point.
- **jinkou is kept.** The characters are drawn right; only the text information of Ghostscript's copy is damaged. Its truth and labels are taken from the original PDF's own pages (`public/truth_from_original.py`).
- Instead of watcher: **gdp**, 四半期別GDP速報 公表資料 (Cabinet Office, ESRI, `gaiyouYYQN.pdf`), never used before. Of 31 issues (2023 to 2026) only 3 have every font embedded, so these are used:
  table from 2025 Q3 first (`gdp-202503`, 24 pages), read 2026 Q2 first (`gdp-202602`, 24) and second (`gdp-202603`, 18). Known so far: page counts, paper size, fonts, character counts.
- New check before the reading: `public/check_drawn.py` compares the ink of each outlined page with the original. A page with more than 5% difference is left out and listed. DAMAGED now only means that the truth must come from the original.
  If gdp's text information is damaged too, `truth_from_original.py` is used for it as well.

Hypotheses R1 to R3 and all settings are unchanged. gdp has only 2 issues to read, so its "last issue" is read with a table from 2 issues.
