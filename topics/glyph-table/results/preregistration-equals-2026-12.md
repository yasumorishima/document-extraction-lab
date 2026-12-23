# Pre-registration: the two lines of an equals sign are not two dashes (2026-12-23)

Written and committed before the issues below were prepared. Owner: "はい" to fixing ＝ read as two － and evaluating on unread issues.

## The cause
In 毎月勤労統計 2024-04, 6 of the 8 real misreads were the two lines of a ＝, each read as －. The table had ＝ in two sizes (6.04 and 4.83 pt wide), the page printed it in a third (6.26 pt), so the shape was not matched whole, was split into its two lines, and each line is a －.

## The rule (`read_page.paired`, `doubt=5`, arm `grow+++.s!!!!!`)
Two shapes read as a dash, with the same left and right ends (within 0.15 pt), one above the other at most 0.6 of their length apart, are both written "?". It does not guess ＝.

Pages already read: the rule was made on 2024-04 pages 9-11; there the 6 lines became "?" and nothing else changed. On 11 other pages of 毎月勤労統計 and GDP (2024-04 page 1, 2025-09, 2026-02), 11 pages of 景気動向指数 2024-05 and 68 pages of the 17 self-made conditions the reading did not change.

## The run (`method/run_standard.py`, `OLD="grow+++.s!!!!" ARM="grow+++.s!!!!!"`, threshold 0.936): the standard reading against the same with the rule, same table
Unread issues of 毎月勤労統計, prepared after this commit; every one has ＝ on several pages:
- table 2024-05 (read before): 2024-03, 2024-01, 2023-11, 2023-09
- table 2023-07 (only labelled): 2023-05, 2023-03

`check_truth.py` is run and looked at first; a DAMAGED page is left out and named.

## Bars
- **G1 effect**: no line of a ＝ is read as a dash with the rule. If the standard reading does not misread any ＝ in these issues either, the benefit is not shown, and the write-up says so.
- **G2 safety**: at most 1 real misread per 10,000 characters over all the issues, none added; every flagged glyph of the new arm is looked at in the image.
- **G3 cost**: missing characters rise by at most 0.1 points; every dash newly written "?" is listed, and those that are not lines of a ＝ are counted.
- **G4 hold**: no more held pages.

If all pass, `doubt=5` becomes part of the standard reading. No API use.
