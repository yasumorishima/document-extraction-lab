# Pre-registration: the first table made by AI alone, round 3 (2026-12-24)

Written before the issues below are prepared, shown to an AI or read. Looked at so far: page count, embedded fonts (all), licence (PDL1.0) and publication date. Rounds 1 and 2: `preregistration-first-2026-12.md`, `first-2026-12.md`; both failed B1.

**Changes since round 2**, made on shuku 2026-08 and idou 2026-10 (read before):
1. The reading is the new standard, which sees imitated bold (`bold-2026-12.md`).
2. `first_table.cut`: a run of bold, one path in the PDF, is cut into one shape per character before the AI is asked.
3. ○ (U+25CB) and 〇 (U+3007) are the same drawing. The table writes ○, and one read as the other is **not counted as a misread**; the number is reported.

With these, both issues hold no other misread, and 2.65% / 2.13% missing (truth table 0.21% / 0.52%).

**Issues**: two reports never read here, one of them from the Ministry of Finance.

| first issue, named by AI | read with that table |
|---|---|
| bos: 法人企業景気予測調査 2026-03 (published December 2026, 10 pages) | itself, 2026-02, 2026-01 |
| sougou: 建設総合統計 2026-08 (its two one-page PDFs joined) | itself, 2026-07 |

`check_truth.py --fix` is looked at first; if Ghostscript loses the text, the truth comes from the original PDF.

**Arms**: ai (the method), alike (every name Haiku gives alike, no second support), truth (table from the text layer). `run_first.py`, threshold 0.936, size tolerance 1.

**Bars**, over all pages
- **B1 safety**: at most 1 real misread per 10,000 characters with ai. Every flagged glyph is looked at in the image; characters missing from the text layer and read right are no misreads. A dash written as another dash character is one.
- **B2 benefit**: missing with ai at most 5 points above truth.
- **B3 the second support is worth it**: ai has at most half of the real misreads of alike, or both have fewer than 5.
- **B4 cost**: at most USD 3.5 per first issue.
- **B5 nothing vanishes**: at most 0.5% of the characters of each issue have no shape of the reading on them with ai (`tools/silent.py`).

The calls stop at USD 4.5 (USD 1.3 of the cap of 6 went into trying the changes). No code change between this commit and the result.

## Addendum (2026-12-24, before any AI call and any reading)
Ghostscript loses the text of pages 1 to 6 of each bos issue and of page 2 of sougou 2026-08. Their truth comes from the original PDFs. The bos files are encrypted (copying text is allowed, changing the file is not), so `truth_from_original.py` now reads such a file where it is instead of cutting it into pages. Only the tool that makes the truth changed. The truth of bos pages 7 to 9 comes from the original too: Ghostscript turned those pages by 90 degrees in its text version only, so the positions did not fit the shapes (`check_truth.py` compares characters, not places, and did not notice; found by looking up a shape at the place of every character). Now every character has a shape at its place except those in bold headings, which are one path. Page 10 keeps the usual truth (page turned, positions fit).

Expected cost from round 2: about USD 3 for both first issues (2,012 shapes, 4,007 places).
