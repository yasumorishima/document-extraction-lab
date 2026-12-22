# Pre-registration: the table on three other public reports (2026-12-22)

Written and committed before any held-out issue below is read. Owner: "はい" to testing public documents other than the population report.

## Reports (all Public Data License 1.0 on the publishers' sites; PDFs not committed)
| key | report | publisher | pages | table from | tuning | held out |
|---|---|---|---:|---|---|---|
| geppo | 月例経済報告 `main.pdf` (mostly prose, rewritten monthly) | Cabinet Office | 10 | 2026-05 | 2026-06 | 2026-07 … 12 (6) |
| shouhi | 消費動向調査 `honbun*.pdf` (tables, charts, a questionnaire) | Cabinet Office (ESRI) | 19 | 2026-06 | 2026-05 | 2026-07 … 11 (5) |
| maikin | 毎月勤労統計 確報 (tables, dotted rules; made with Microsoft Print To PDF) | MHLW | 17 | 2026-04 | 2026-05 | 2026-06 … 09 (4) |

Prepared like the population report (`public/prepare.sh`: outlines with Ghostscript, truth from the text layer), page numbers kept.

## What the tuning issues showed, and what was changed because of it
The method as it was did **not** carry over. On the tuning issues:
1. Picking the threshold from the first issue collapsed on shouhi (two groups for the whole report, everything "?"). → Fixed values from the population report:
   threshold 0.936, size tolerance 1 px. Nothing is chosen per report.
2. maikin: **5,935 silent errors**: dots of dotted rules lay inside a character's box and were labelled "2", "均". → A plain rectangle (or a stack of them) can only
   be labelled as a character that can look like one (`BARS`).
3. A hole of an unknown "8" was read as "・". → A part inside an unmatched part is not a character.
4. The parser crashed on an inline image (a QR code), and charts with thousands of pieces took minutes. → Skipped; sizes no entry has are not drawn.
5. geppo is sometimes printed shrunk to another paper size (every glyph 94%). → `scales`: the page is enlarged by the ratio of the paper heights if the table then accepts more.
6. Sideways pages: the text version was turned upright by Ghostscript, the outlined one was not. → Turned the same way for labelling and scoring only.
With all of this, 24 pages / 47,646 glyphs of the earlier evaluations read exactly as before.
After the fixes the tuning issues give 3 (geppo), 2 (shouhi), 6 (maikin; the dashes of the page number, right but left out of the truth, now kept) extra characters.
Also found: page 16 of shouhi 2026-05 has a **broken text layer** (the printed address does not come out), so 2026-06 is the table issue instead.

## Arms (`method/run_other.py`)
`once`: the table of the first issue. `plain`: `once` without undoing the paper size. `grow`: after each issue its glyphs are confirmed and added (from the text layer: the upper
bound of a careful person). `new_shapes`: how many shapes a person would have to confirm after that issue.

## Hypotheses (held-out issues only)
- **U1 safety**: extra characters (`bag` over, loose) at most 1 per 10,000 truth characters, for each report, in `once` and in `grow`.
- **U2 useful when the table grows**: in the last held-out issue of each report, unread characters ("?" lying on a character) at most 10% of the truth characters, in `grow`.
- **U3 paper size**: over the held-out geppo issues whose paper differs from 2026-05, `once` leaves at most half the unread characters of `plain`.
- Reported without a bar: `once` per issue, new shapes per issue, held pages, "?" that lie on drawings, every kind of wrong character by position.
- `bag` can hide errors that cancel, so every kind of position mismatch is looked at in an image; label or truth errors are reported beside the score, not corrected in it.
  A page whose text layer differs from what is printed is named and also reported without it.

No API use.
