# Pre-registration: the full set of rules as the standard way to read (2026-12-23)

Written and committed before the run below. Owner: "はい" to making the set the standard, after checking that the self-made samples and the population estimates do not get worse.

## What changes if it passes
`read_page.read` without options reads with the whole set (`beside=2, zoom_parts=True, point=True, doubt=3`), and the standard table is built with its checks (`run_other.extend(..., True, True, True)`). The earlier evaluation scripts are given the earlier options by name, so that their stored results can still be reproduced.
Vertical writing (`vertical=True`) keeps the earlier reading: the rules look for neighbours to the left and right. It is run and reported, but does not count.

## The run (`method/run_standard.py`)
Old reading and full set on the same pages, each with its own table from the same first pages, threshold and size tolerance picked from those pages as before. Truth: the generator's input (samples), the text layer (population estimates).
- Self-made samples: 17 conditions, months 2-12 (187 pages); three of them (outline, ja, jitter0.05) also turned by 90, 180 and 270 degrees and tilted by 2 degrees (132 pages); vertical Japanese (11 pages, for information).
- 人口推計 (Population Estimates): table from 2025-12, 2026-01 to 2026-11, pages 1-6 (66 pages).

All of these pages were read before, with the old reading. This is a check for damage, not a test on unread pages. Five pages were read with the full set while the script was written (outline, outline-merged, vertical and jitter0.05 of 2026-02, and the last one turned by 180 degrees): no misread, missing +0.6 points in the first two, +4 in vertical.

## Bars, per condition (population estimates: all pages together)
- **S1 safety**: no more misreads by place (upright pages), and no more characters that the page does not have (`over_char`, all pages).
- **S2 cost**: missing characters rise by at most 1 percentage point.
- **S3 hold**: no more held pages (each reading by its own rule).

The set becomes the standard only if S1 passes everywhere. If S2 or S3 fails somewhere, the switch is not made without asking the owner.

No API use.
