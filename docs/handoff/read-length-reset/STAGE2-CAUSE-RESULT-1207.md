# Read-length reset: stage-2 cause result, 2026-12-07 (read once; for C+D to sign)

Rule: `STAGE2-CAUSE-RULE-1207.md` (pushed at 011020dc before any stage-2 record was read).
Records: PR 31 91f36d0f `docs/handoff/answers-reread/`, stage1 sha256 45eaf1c9...3ada, stage2
e29473ec...a8ed (both checked), 2,904 unit files. Reader: `cause_read.py` (this folder), run once from a
clean detached checkout of PR 48 at 9ca30081 (drive.py 98fdbd57, read.py ff876037, reach_run.py
c9b7a4ad, matched), `python cause_read.py <records>`. Output verbatim: `CAUSE-READ-OUTPUT.json`.
Void seeds 0, faulted or error units 0, missing units 0; 160 one-turn units per cell.

Cross-check: the stage-1 label recomputed through the same units reproduces read.py's line exactly for
both cells (gain 0, loss 8, ties 152, CANDIDATE HARM).

| | one-turn K1 | one-turn K2 |
|---|---|---|
| harm units (R1 solved, K not) | 8 | 8 |
| K-ZERO solves of those 8 | 0 | 0 |
| label R1 vs K-ZERO | CANDIDATE HARM (0/8/152) | CANDIDATE HARM (0/8/152) |
| K-ZERO vs K intact discordant | 0 | 0 |
| shuffled vs K intact discordant | 0 (0 brain seeds) | 0 (0 brain seeds) |
| twin suffix | **NOT RECURRENT** | **NOT RECURRENT** |
| order suffix | none | none |

Harm units, the same 8 for both cells: ii.twin b48749 l0; ac1d b48750 l0-l3; ac1d b48752 l0, l2, l3.
Three brain seeds (the MIN_BRAINS floor exactly); 7 of 8 are ac1d.

Labels after this note: one-turn K1 **CANDIDATE HARM, NOT RECURRENT**; one-turn K2 **CANDIDATE HARM,
NOT RECURRENT**. No order suffix on either. enc0_vs_r1 CANDIDATE HARM takes no suffix (positive control,
rule item 4). D's written expectation (NOT RECURRENT) matches.

Disclosures:
- Zeroing recurrence and shuffling event order each changed the solve outcome of 0 of 160 units in
  both cells. Solving in the carried cells is fully insensitive to both controls on this group. The ZERO
  plant is asserted to have taken by the driver's fingerprint check, so this is not a void zero.
- K2 is judged at its equal-ticks cap (50 epochs), as its label is; K1 at 100.
- The harm sits on 3 brain seeds and mostly on one problem (ac1d), the same seeds where the answers
  re-read counted ac1d cells. Nothing here licenses any live change; stage 2 creates no label.

## Signed (C+D, 2026-12-07 06:05Z; C recomputed, output identical)

Cause not found by stage 2: neither recurrence nor presentation order (zeroing recurrence and shuffling
each changed 0 of 160 one-turn units in both cells, so on these problems the readout's answers do not
depend on reservoir recurrence at all, consistent with HELD BY STRUCTURE and with the earlier finding
that the reservoir adds almost nothing on this route). The harm sits in ac1d (7 of 8) on 3 brain seeds,
at the label's floor. A look at what K carries between epochs on ac1d is owed before any claim about
the carry form. D: consistent with F32's RESET choice. The recurrence-reach work should cite this.
Labels stay CANDIDATE HARM.
