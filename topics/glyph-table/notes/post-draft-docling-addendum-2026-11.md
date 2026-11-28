# Draft: short follow-up on docling #2963 (not posted; needs the owner's OK on the exact text)

Target: https://github.com/docling-project/docling/issues/2963 (follow-up to comment 7120958919).

---

A small correction to the English numbers in my comment above. Our scorer counted a swap of two neighbouring characters (for example `lI` read as `Il`, or a date `06/09` read as `60/90`) as one extra plus one missing character, not as two substitutions. I re-checked the stored outputs, and the English substitution counts are lower bounds:

| | was | re-checked |
|---|---|---|
| default engine (RapidOCR) | 113 | up to 127 (7 dates with the two digits swapped, e.g. `06/09` → `60/90`) |
| EasyOCR | 157 | 160 |
| Tesseract, scale 3.0 | 137 | 139 |

The Japanese numbers do not change. The conclusion is also the same: full-page OCR still swaps look-alike characters without any warning, so these counts are slightly higher than I first wrote. How the check was done: https://github.com/yasumorishima/document-extraction-lab/blob/main/topics/glyph-table/results/scorer-selfcheck-2026-11.md
