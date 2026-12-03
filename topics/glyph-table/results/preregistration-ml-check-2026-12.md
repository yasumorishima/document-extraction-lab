# Pre-registration: a person checking ML suggestions (2026-12-03)

Written and committed before the check set is built and before anyone answers.
Background: `results/ml-2026-12.md` — filling "?" automatically with the round-2 ML reader fails the
safety bar; as suggestions for a person, about 1.2% of them are wrong on the public report (bag measure).
Owner: measure the real checking effort ("はい", 2026-12-03).

## Pool
- Public report 2026-06..11, pages 1–5 (30 pages; table from all pages of 2025-12, as before).
- Glyphs the table leaves "?" for which the round-2 reader (frozen setting beta = 2) gives a character
  (not "not a character"). These are the "table + ML (all)" suggestions.
- Each glyph is labelled from the truth by position (`method/make_check_set.py`): the truth character whose box
  holds the glyph's centre, if exactly one does, else "not a character". A suggestion is right when it equals
  that character up to NFKC (as the scorer counts).

## Check set (seed 20261203, `method/make_check_set.py`)
- 32 suggestions drawn at random from the right ones and 8 from the wrong ones (all, if fewer than 8);
- 20 "type it" items drawn at random from labelled "?" glyphs of the pool, shown without a suggestion;
- 60 items in one shuffled order. The checker is told only that some suggestions may be wrong.
- Each item shows a crop of the page (the outlined PDF, as a person would see it) with the glyph boxed.
  Suggestion items: "合っている" / "違う" (and, if wrong, the right character or "字ではない" when known).
  Type items: type the character, or "字ではない" / "分からない".
- The page holds no truth; the answer key stays out of the page until scoring. Time per item is measured
  from showing the item to the answer.
- Checker: the owner, one sitting, without seeing the truth or any output other than the suggestion.

## Hypotheses
- **C1 catches wrong suggestions**: at least 7 of the 8 wrong suggestions answered "違う".
- **C2 few false alarms**: at most 2 of the 32 right suggestions answered "違う".
- **C3 faster than typing**: median seconds per suggestion item below the median per type item.
- Reported, no threshold: typed accuracy; time per item; an extrapolation to all suggestions in the pool
  (count × median time; expected wrong ones left = wrong count × share of wrong ones missed), stated as a
  rough estimate from one person and 60 items.
- Not claimed: anything about other checkers, other documents, or the self-made samples. No API is used.
