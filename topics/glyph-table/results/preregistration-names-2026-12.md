# Pre-registration: an AI names the shapes the table does not know, once per shape (2026-12-24)

Written and committed before the issues below were prepared or read (only `pdffonts` and the page count had been looked at). Owner: "はい" to the evaluation with the API, up to USD 2. Trials on issues already read cost USD 0.67; the run below stops at USD 1.30.

## The question
`needs_table.py` says when an issue should be added to the table. Until now its names came from the text layer. A PDF without text has none, so who names the shapes?

## The method (`method/name_shapes.py`)
1. The issue is read with the table. Shapes the table does not know at their printed size are grouped by form.
2. A shape the table read under an enlargement (`regions`) keeps that character. No AI.
3. Any other shape is shown to Haiku 5.5 at up to 2 places, marked with a red triangle in its line. It is asked what the character is and is **not told** any candidate.
4. The name enters the table only if both places got the same single character **and** it is among the 3 nearest glyphs of the table's issue. Dashes of all code points count as one; ー and 一 are not accepted when a similar line is also a candidate; nor is a shape over 1.6 times as large as any such character in the table's issue.
5. Everything else stays "?". Characters the table's issue does not contain therefore cannot be learned.

## What was seen on issues already read (the rules were chosen on these)
| table → issue | places asked | USD | missing before | after | names from the text (upper bound) |
|---|---:|---:|---:|---:|---:|
| 機械受注 2024-04 → 2024-12 | 381 | 0.05 | 8.02% | 2.26% | 0.96% |
| 人口推計 2023-01 → 2022-07 | 329 | 0.06 | 9.74% | 3.29% | 1.73% |
| 毎月勤労統計 2023-11 → 2024-01 | 1,088 | 0.23 | 8.50% | 1.40% | 1.12% |
| 労働力調査 2021-03 → 2022-01 | 1,600 | 0.30 | 28.47% | 15.12% | 12.61% |

These readings were made before the last two conditions of step 4 were added, which remove the 3 real misreads that were seen. With them, of 2,363 names 0 are wrong; taking every name Haiku gave alike at all places, without the candidates, dozens of drawings and other characters get a name.

## The run
Every font embedded, never read. Table issues were labelled before.

| table | issue named by the AI | issues then read with that table |
|---|---|---|
| 機械受注 2024-04 | 2024-06 | 2024-09, 2023-09 |
| 機械受注 2025-01 | 2023-11 | 2023-08, 2023-05 |
| 人口推計 2023-01 | 2022-08 | 2022-09 |
| 人口推計 2020-10 | 2021-08 | 2021-09 |
| 人口推計 2019-10 | 2020-05 | 2020-06 |
| 毎月勤労統計 2024-05 | 2022-06 | 2022-05, 2022-08 |
| 労働力調査 2021-03 | 2020-02 | (none left) |

`check_truth.py` is run and looked at first; a DAMAGED page is left out and named. An issue below the limit of `needs_table.py` is not shown to the AI and is reported. Tables compared (`method/run_names.py`): base; own (step 2 only); both (the method); ai (every name Haiku gave alike at all places); truth (names from the text layer).

## Bars, for "both"
- **A1 safety**: at most 1 real misread per 10,000 characters that base does not have, over the named and the reused issues each. Every flagged glyph is looked at in the image; page numbers read right are no misreads.
- **A2 use**: over the named issues, at least 70% of the missing characters that "truth" recovers are recovered.
- **A3 reuse**: the same over the issues that were not shown to the AI, at least 60%.
- **A4 cost**: at most USD 0.35 per named issue.
- **A5 hold**: no more held pages than base.
- Reported: "ai" and "own" against "both", broken replies (excluded and counted), places asked, what is still missing.

Text of these public reports may have been in the model's training data; the picture shows a line of context, so the model may partly know the text. That would help the AI here and not on a private document.

## Addendum (2026-12-24, before any page was read or shown to the AI)
`check_truth.py` lists all 48 pages of 毎月勤労統計 2022-05, 2022-06 and 2022-08 as DAMAGED: Ghostscript loses the text information of these files (made with JUST PDF 3), so there is nothing to check the reading against. They are replaced by issues whose pages are not damaged: the AI names **2022-12**, and **2023-01** and **2023-02** are then read. Table (2024-05), rules and bars are unchanged.
