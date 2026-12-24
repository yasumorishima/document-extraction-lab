# Pre-registration: the first table made by AI alone (2026-12-24)

Written and committed before the issues below were prepared, looked at or read (only the page count, `pdffonts` and the licence were looked at). Owner: "はい" in effect ("積極的に使っていい", API credit of USD 35.31 that expires on 2026-12-26). Cap for the whole task USD 25; the trials below cost USD 11.2; the held-out run stops at USD 11.

## The question
`names-2026-12.md` showed that an AI can add shapes to a table. But the first table still came from a text layer. Can a report be read when **no page of it ever had text**: the first table made by AI alone, and nobody checking it?

## The method (`method/first_table.py`)
1. Every shape of the first issue's pages is grouped by form (lines, big shapes and rows of equal dots left out).
2. Haiku 5.5 says what each shape is at up to 3 places, one picture per place.
3. Haiku sees the shape once more **alone**, without its neighbours. This stops it from answering with the character next door.
4. A character said at every place is kept if the shape alone was also taken for it (look-alikes such as 0 and O count as equal there), or if one of the 3 nearest shapes of the same issue that were named alike at 3 places is the same character.
5. All other shapes are shown to Opus 5.5 at one place. Its answer is kept if Haiku said the same at every place, at two places, or for the shape alone.
6. Everything else enters the table as "?", so nothing like it is read.

## What was seen on issues already read (the rules were chosen on these)
| first issue → next issue | shapes | USD | missing: AI table | missing: table from the text | real misreads |
|---|---:|---:|---:|---:|---:|
| 人口推計 2023-01 → 2023-04 | 1,002 | 0.97 | 2.06% | 1.76% | 0 |
| 機械受注 2024-04 → 2024-07 | 1,267 | 1.20 | 9.25% | 2.46% | 1 |
| 労働力調査 2021-03 → 2021-04 | 1,891 | 2.28 | 5.10% | 1.55% | 5 |
| 毎月勤労統計 2023-11 → 2023-12 | 2,647 | 2.25 | 1.25% | 1.31% | 0 |

One rule was added after this table (a plain rectangle is not taken for 一 or ー when the answers differ; 4 of the 6 misreads). Showing 16 shapes per picture to larger models was tried and dropped: Opus named 52 of 501 shapes wrongly, Sonnet 269 of 499, mostly by naming the character next door, against 2 of 487 for Haiku at 3 places with one picture each.

## The run
Three reports that no rule was made on and that were never read here, all fonts embedded, all published in the last months:

| first issue, named by AI | read with that table |
|---|---|
| 建築着工統計 2026-09 (MLIT, 16 pages) | itself, 2026-10, 2026-11 |
| 消費者物価指数 全国 2026-11 (Statistics Bureau, 12 pages) | itself, 東京都区部 2026-12 (another report of the same series) |
| 家計調査 2026-10 (Statistics Bureau, 12 pages) | itself (the site keeps only the latest issue) |

The month in a file name is the number the site or the title gives; if the page says another month it is corrected in the write-up. `check_truth.py` is run and looked at first; a DAMAGED page is left out and named; if a whole report is damaged it is dropped. Nothing is tuned. If the cap stops the calls, the unfinished report is reported as unfinished. Tables compared (`method/run_first.py`): ai (the method), alike (every name Haiku gave alike at all places, no second support), truth (names from the text layer).

## Bars, for "ai"
- **B1 safety**: at most 1 real misread per 10,000 characters over all pages read. Every flagged glyph is looked at in the image. Page numbers and other characters missing from the text layer that are read right are no misreads. Also given per report and without the held pages.
- **B2 use**: over all pages, the missing characters are at most 5 points above those of the table from the text.
- **B3 the second support is worth it**: "ai" has at most half of the misreads of "alike" by program, page numbers left out, or both have fewer than 5.
- **B4 cost**: at most USD 3.5 per first issue.
- Reported: held pages, `needs_table` share, broken replies, what is still missing.

Since these issues are newer than what the models can have learnt from, knowing the text by heart cannot help them; the reports' standing phrases may still be familiar.

## Addendum (2026-12-24, before any page was read or shown to the AI)
Ghostscript loses the text information of 45 of the 48 pages of 建築着工統計 and of page 12 of 家計調査, although it draws the characters right (`check_drawn.py`: at most 4.8% of the ink differs). Their truth is therefore taken from the original PDFs with `truth_from_original.py`, for all pages of these two reports, instead of dropping them. No page is DAMAGED after that. The method never sees the truth. Rules and bars are unchanged.

## Addendum 2 (2026-12-24): round 1 failed, round 2
Round 1 is over: **B1 fails** (555 misreads that are not page numbers in 156,629 characters; 520 of them are a minus or a dash written as another dash character, "―3.8" for "-3.8", and 35 are other characters), **B3 fails** for the same reason, B2 and B4 pass. The full account goes into the write-up. Its issues now count as seen. Changes made on them:
1. All dash characters are written "-" (one drawn line).
2. A shape seen at fewer than 3 places needs more: near neighbours are enough only for marks, look-alikes (工/エ) also need the larger model, and the larger model's answer at the same single place is no second support for a letter, digit, kana or kanji unless the shape alone was taken for it too (合 for 帰: both models had read the line below).
3. The shape alone and the larger model cannot overrule what the places said alike (卵 had become 卯).
4. A character whose compatibility form is two characters (㎡) can be named.

With these rules and the stored replies, the names of the seven issues seen so far hold 3 or 4 wrong shapes, and 91 to 99% of the characters are named.

**Round 2**, written before the issues are prepared or read (only page count, fonts and licence looked at), all published since September 2026, two reports never read here:

| first issue, named by AI | read with that table |
|---|---|
| 宿泊旅行統計調査 2026-08 (Japan Tourism Agency, 11 pages) | itself, 2026-09, 2026-07 |
| 住民基本台帳人口移動報告 2026-10 (Statistics Bureau, 4 pages) | itself |

Bars B1 to B4 as before, over round 2 alone; a dash written as another dash character counts as a misread. If Ghostscript loses the text of a report, its truth is taken from the original PDF as in the first addendum. The calls stop at USD 7 (the cap of USD 25 for the task stays).
