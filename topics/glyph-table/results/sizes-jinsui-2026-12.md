# Why the population estimates still miss 8-10% (2026-12-25)

Pages already read, so no verdict; the reading is unchanged. `tools/why_unread.py` on jinsui 2021-05 and 2023-09 with the table of 2020-10, and a trial with other tables. No API.

**Cause: the issues are printed 2-4% apart in size, and most of what is missing are characters that are told apart by their size.** The tables of pages 2 and 3 are set in 7.5 pt in 2020-10, 7.38 pt in 2021-05 and 7.8 pt from 2023-05 on; page 1 has steps of its own (8.34, 8.04, 8.34, 8.22 pt). A shape in a size the table lacks is read under an enlargement, and there s/S, o/O, c/C, p/P, l/I, 口/ロ and the dashes stay "?" on purpose: an enlarged s is an S.

| | 2021-05 | 2023-09 |
|---|---:|---:|
| Missing | 1,031 of 10,855 | 1,027 of 10,446 |
| of these, characters that depend on their size | 783 (76%) | 857 (83%) |
| of these, "-" (minus signs of the tables) | 213 | 218 |

| Read | Table | Missing | Flagged |
|---|---|---:|---:|
| 2023-09 | 2020-10 | 9.83% | 0 |
| 2023-09 | 2021-05 | 9.78% | 0 |
| 2023-09 | **2023-05** (same size on pages 2-4) | **2.51%** | 0 |
| 2023-12 | 2020-10 | 9.79% | 0 |
| 2023-12 | **2023-05** | **2.50%** | 0 |
| 2023-12 | 2020-10 and 2023-05 | 3.28% | 0 |

What works today: build the table from an issue printed in the same size. Two tables together do a little worse than the right one alone (not looked into).

An idea, not tried: when the characters around it on the same line are read under one and the same small enlargement, an s could be told from an S by that enlargement. The danger is exactly the one the rule guards against (s as S, "-" as another dash), so it needs its own pre-registration.
