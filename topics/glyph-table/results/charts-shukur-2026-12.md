# Why the yearly shuku report misses 22-39% (2026-12-25)

Pages already read (21-29 of 2015, 2024 and 2025), so no verdict. The reading was not changed. Truth from the text layer, 7200 dpi, `doubt=14`. No API.

**Short answer: the charts of pages 28 and 29 are pictures in the issue the table was made from (2017), and text in 2015 and 2024. The table never saw their characters.** Adding one issue whose charts are text repairs those two issues. In 2025 it does harm, through a fault in how the enlargement is looked for.

## Where the missing characters are

| issue | pages 21-27 | pages 28-29 |
|---|---:|---:|
| 2015 | 327 of 2,190 | 1,857 of 3,525 |
| 2024 | 256 of 2,186 | 1,520 of 3,462 |
| 2025 | 68 of 588 | 123 of 271 |

`pdfimages` and the text layer agree: on pages 28-29 of 2016-2020 the charts, with their notes, are images and the only text is the 10.5 pt titles; in 2015 and 2021-2024 the letters are text. In 2025 the charts are images again but the notes below them are text (8 pt). Letters inside an image are out of reach of this method: they are neither read nor counted as missing.

`why_unread.py`, table of 2017:

| cause | 2015 (5 pages) | 2024 (5 pages) | 2025 (3 pages) |
|---|---:|---:|---:|
| not in the table at any size (そ, 他, 中, 台, 湾, 韓, 港 ...) | 837 | 735 | 89 |
| size not found (mostly `,` `%` の) | 673 | 490 | 1 |
| size found, neighbours do not confirm | 248 | 198 | 12 |
| part of a fill (都, 川, 北, 外 ...) | 227 | 189 | 31 |
| other | 36 | 23 | 15 |

## Trial: a second issue in the table

| read | table 2017 | 2017 + one issue with charts as text | flagged | held pages |
|---|---:|---:|---:|---:|
| 2015 (5,715 characters) | 2,184 (38.2%) | 719 (12.6%), with 2024 | 0 -> 0 | 9 -> 7 |
| 2024 (5,648) | 1,776 (31.4%) | 427 (7.6%), with 2015 | 0 -> 0 | 4 -> 0 |
| 2025 (859) | 191 (22.2%) | **237 (27.6%)**, with 2024 | 0 -> 0 | 3 -> 5 |

## Why 2025 gets worse

2025 is printed 0.5% larger than the table (enlargement 0.995). On page 24 (6 -> 43 missing) that enlargement is no longer found with the larger table. `best_zoom` first makes a list of candidates from the measures alone and then tries the best 40 (`Z_TOP`). A candidate's place on the list depends on the sum over it and its 8 neighbours:

| table | sizes in the table | the right enlargement alone | its place on the list | fills it reads when tried |
|---|---:|---|---:|---:|
| 2017 | 305 | most frequent of all | 1 | 24 of 44 |
| 2017 + 2024 | 805 | most frequent of all | 85, not tried | 12 of 20 (first call) |

With more sizes, chance agreements far from 1 (around 0.65) fill the neighbourhoods and push the sharp, right one off the list. The one tried in its place read 4. So a bigger table can hide a print size on a page with little text. Seen on one page by watching the search; pages 21 and 25 also got worse and were not traced.

Not tried: always trying the candidates that are most frequent on their own as well.

## Left

- Pages 21-27 of 2015 still miss 288 of 2,190 with both issues in the table. On pages 22, 24 and 27: 78 of 139 are parts of a fill (福, 川, 外, 知, 都), 32 are digits of 5.6 pt drawn differently. Not looked into.

Files: `results/method/shukur/`.
