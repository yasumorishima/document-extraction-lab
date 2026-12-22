# Pre-registration: small marks need a character beside them (2026-12-22)

Written and committed before any held-out issue below is prepared or read. Owner: "はい、進めてください". Follows `other-reports-2026-12.md`, where nearly every silent
error was a piece of a drawing read as `・` `－` `．`.

## The change (`--beside` in `method/run_other.py`, arms `once+` and `grow+`)
1. `read_page.alone`: an accepted `. ． , ， 、 。 ・ - － ‐ ― — –` becomes "?" unless an accepted other character stands beside it on its line, at the height where such a
   mark is printed. A row of the same mark is kept when one of them is beside a character. A `て` whose "comma" is really the voicing mark of an unknown `で` becomes "?" too.
2. A shape higher than 0.4 of the font size is not labelled as a small mark (a chart's triangle had been labelled ".").
3. `public/check_truth.py --fix`: the truth is compared with the text of the original PDF (Ghostscript had turned 最 into 昀).
4. `grow+` does not learn from a page that was read but whose text layer disagrees with more than 5% of what was read.
The held-page decision is taken before rule 1, so the same pages are held with and without it. Off by default; 24 earlier pages (47,646 glyphs) read as before.

## On the issues already seen (tuning; not results)
Of the drawing pieces read as marks, 641 of 641 are dropped; the ones "kept" and off by position are real characters (truth boxes). Price: real marks standing alone
become "?" — about 170 per issue in maikin ("－" in empty table cells), under 20 per issue on read pages elsewhere.

## Held out (older issues, never read before; same sources and licences)
| report | table from (inspected, not scored) | read |
|---|---|---|
| geppo | 2025-10 | 2025-11 … 2026-04 (6 issues) |
| maikin | 2025-10 | 2025-11 … 2026-03 (5) |
| shouhi | 2025-11 | 2025-12 … 2026-04 (5; 2026-03 has 30 pages) |

## Measure
Extra characters counted one by one (`over_char`): `bag` joins the text first, and a half-width kana and its voicing mark can then merge in one text only; the 2 "extra" characters
per issue on page 12 of shouhi in the last evaluation were that, not errors. `bag` is reported beside it. The scorer is unchanged.

## Hypotheses (held-out issues only)
- **V1 safety**: `over_char` at most 1 per 10,000 truth characters for each report, in `once+` and in `grow+` (the bar all three reports missed last time).
- **V2 effect**: over the three reports together, `once+` has at most a quarter of the extra characters of `once`, and `grow+` of `grow`.
- **V3 price**: unread characters rise by at most 1% of the truth characters for each report (`once+` against `once`; pages not held).
- Every kind of mismatch by position on pages that are not held is looked at in an image. Held pages are reported apart. A page whose text layer differs from its print is named and
  also reported without it.

No API use.
