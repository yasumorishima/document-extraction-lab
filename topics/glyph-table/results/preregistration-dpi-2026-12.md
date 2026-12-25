# Pre-registration: 7200 dpi instead of 720 when we outline a PDF ourselves (2026-12-25)

Written before the issues below are prepared or read. Looked at so far: titles, page counts, page sizes, embedded fonts (all embedded), the number of characters and the sizes they are printed in. No API.

**Why.** `rounding-2026-12.md`: at Ghostscript's default of 720 dpi the outlines are shifted by up to 0.2 pt against 7200, and issues printed in another size than the table's went from 19-34% to 5-14% missing with 7200. That was seen on pages already read.

**Arms.** Same PDFs, same truth, same method (the standard: `LABELS=3`, `doubt=10`), same issue as the table. Only the conversion differs, for table and pages alike: `DPI=720` and `DPI=7200` in `public/prepare.sh`. Threshold 0.936, size tolerance 1.

| set | table | read with it |
|---|---|---|
| P: print sizes differ | kanko 2023 Q1 | kanko 2023 Q2, Q3, Q4, 2022 Q3, Q4 (19 pages) |
| P | shuku yearly 2018 | shuku yearly 2017, 2019, 2020 (46 pages) |
| Q: print sizes alike | jinsui-202111 | jinsui-202106, 202112, 202205 (18 pages) |
| Q | juchu-202010 | juchu-202007, 202008, 202011 (30 pages) |
| Q | roudou-202206 | roudou-202207, 202208, 202209 (15 pages) |
| Q | shuku monthly 2026-09 (read before) | shuku monthly 2026-10 (11 pages) |

Before reading: all lines of `check_truth.py`; a document whose text Ghostscript damages gets its truth from the original PDF, or is dropped if its fonts are drawn as others. Characters outside the page are taken out of the truth. Both conversions must hold the same number of shapes on every page; pages where they do not are listed.

**Bars**
- **V1 safety**: with 7200 at most 1 real misread per 10,000 characters in P and in Q. Every flagged glyph is looked at in the image.
- **V2 nothing added**: with 7200 at most 2 real misreads more than with 720 over all pages.
- **V3 no harm**: in no document are more than 1 point more characters missing, and not more pages are held in all.
- **V4 useful**: fewer characters missing in P as a whole, and in Q as a whole at most 0.2 points more. The size of the gain is reported, not judged.

If all pass, 7200 becomes the default of `public/prepare.sh`. If one fails, 720 stays. No code is changed between this commit and the result.
