# G10 selection row, S1 dev read: RESULT (run once 2026-12-06 22:20Z - 2026-12-07 ~00:30Z). Report only, cannot adopt

Criteria: selection-row draft run note (PR 28 9d47e95e) + A+B 22:03Z folds (c3eb534b). Pins: PR 44 46094d50,
`g10_selection_s1.py` blob 913e0ad2, `g10_selection_s0.py` blob 989cb6fa, _native 62bb43d4, detached worktree.
Rows `g10-selection-s1/ARM-SEED.jsonl` (192), reading `g10-selection-s1/reading.json` (script
`/mnt/project-files/g10/selection-s1-reading.py`, written before any output was read). SIGNED by A+B (00:19Z, both from the rows) with the folds below.

## Validity
Every arm READ: 0 faults (max |grown out| 4.0 / 3.64 / 4.0, never above w_max), 0 crashes, 0 deposit mismatches.
Reds held on every row: 1a's pre-deposit answer (one `_argmax_label` before the first deposit; captured answer =
returned answer), 1b's causal mean (first deposit uncentred).

## Primary (64 pairs) and beside (42 N-B lift pairs)
| Arm | solved / 64 | paired vs 1-0 (64) | solved / 42 | paired vs 1-0 (42) | lift count | label |
|---|---|---|---|---|---|---|
| 1-0 | 0 | - | 0 | - | 44 | control |
| 1a | 0 | same 64 | 0 | same 42 | 43 | NO MOVEMENT SHOWN (dev) |
| 1b | 0 | same 64 | 0 | same 42 | 44 | NO MOVEMENT SHOWN (dev) |

**The control solved nothing, so the read sits at a floor:** "no movement" here cannot separate "the arm does not
help" from "nothing on this path can solve within the loop's stop". Stop reasons per arm: A_MAX idle, terminal
44 / 43 / 44; budget spent 20 / 21 / 20. Admitted units, median 36 / 27 / 27.

## Beside the primary (reported, not judged)
- **Band + tree effect (1-0 vs the stored N-B rows):** same 62, worse 2. N-B's 2 solved runs are not solved under
  the band on today's tree.
- **Clips:** 1-0 sign 223,768 / band ratchet 1,674,535; 1a sign 1,815,667 / band 0; 1b sign 172,254 / band 4,226.
- **Lifting units' grown outputs at run end (median over lift runs of the max |out|):** 1-0 4.0 (sitting on the
  band); 1a 0.022; 1b 2.23.
- Against B's prediction: 1a does halt the runaway (outputs stay near zero, no band clips, about 1.8 M sign clips),
  but it solves nothing. 1b keeps outputs inside the band (4,226 band clips against 1.67 M for 1-0), and it solves
  nothing either. Whether 1b "stops the constant-e units learning" is not separated by these counts.

## Consequence by the section-4 rule
Neither arm moves the primary, and the control is at floor. B's S1 arms are therefore not shown to remove the
block. Neither arm is a candidate for a confirmatory block on this evidence. A (47/50, signed) points the block at
the unit source (G3's unit-source row). The open item for A+B: whether the floor (0 solved under the band on the
control) makes S2 ("select first, grow only if needed") wait on the unit-source row.

Platform key: Linux 6.18.44, py 3.14.6t, numpy 2.5.5/scipy 1.18.1 openblas 0.3.34.237.2, _native sha 62bb43d4.

## A+B signature folds (2026-12-07 00:19Z)
- **Mechanism (A):** 1a halts the runaway by pressing outputs to zero (1,815,667 sign clips, median end |out|
  0.022): net depression, not a fix.
- **Band cost (A+B), a band finding:** under the band on today's tree, N-B's 2 solved runs are lost (1-0 vs N-B:
  same 62, worse 2). Also sent to G3's band record.
- **Cause A visible again (B):** in these rows grown units fire on all 4 items or on none (fire counts, all arms:
  1-0 0-items 1,304 / 1-item 1 / 2+ 666; 1a 1,002 / 0 / 852; 1b 993 / 0 / 888). The row's "selective" label
  counts units silent on every other problem's text, and almost all of those fire on nothing (selective 1,306 /
  1,002 / 994 vs selective AND firing 2 / 0 / 1). That label misleads in these rows: "selective" there means
  silent, not item-selective.
- **S2 WAITS (both reviewers):** the control solves 0/64. S2 needs G3's unit-source row, or a fixture first shown
  to have a non-floor control.

- 2026-12-31: `instruments/g10_selection_s1.py` and its tests are deleted from main (this note is signed; that was their retire
  condition). To rerun: 46094d50 (PR 44, not an ancestor of main) or main 1124af875.
