# Grid tasks through the engine: select held readers first, grow only if needed, keep every solved one -- DESIGN r0, 2026-12-15

Luan, 2026-12-15: "Do not train the brain for the benchmark but rather refine a solution using the engine to help it
solve problems dynamically" (21:58Z); "The goal is for the brain to be a step towards true AGI and Recursive Self
Improvement using the SNDL Engine" (22:00Z); on the card "Should grid tasks go through the engine's select, grow and
keep loop next?" he chose "Yes, design it next" (22:22Z). Earlier standing words this serves (Dec 6 19:18Z): "the brain
should be able to pick the neuron sets that would help solve a new problem set, if the problem cannot be solved with
existing neurons then it will grow more neurons to do so"; and never forgetting (P4b).

Builds on the grid interface (grid-io-DESIGN-1215.md r2, PR 108 9688ff7). Today each grid task gets a fresh reader
that keeps nothing (that design's section 10). This design is the smallest loop that lets one grid task's solution
help the next, with a measure of whether it does. Design only; nothing here is built or run.

## 1. The loop (one task)

Held set H: the readers of grid tasks the brain solved before (each = ten readout neurons, beta width x 10, over the
reservoir arm's phi; the percept control never enters H). For a new task with demos D:

1. SELECT. Score every held reader on D (learning off): the count of demo cells it reproduces. If one reproduces
   every demo cell, answer with it. Nothing is learned and nothing grows ("selected", 0 passes). Ties go to the
   reader solved earliest (lowest index in H).
2. REFINE. Else start a NEW reader from a copy of the best-scoring held reader (warm start; H's reader itself is never
   moved), and teach it on D by the existing rule until D is reproduced or the budget ends ("refined").
   With H empty, or every held reader scoring 0 cells, the new reader starts at zero ("grown from zero").
3. KEEP. A new reader that reproduces D is appended to H with its record (section 3). A reader that does not reproduce
   D answers the tests but is not kept (an unsolved task leaves no reader; the task stays open, P4d).
4. ANSWER. The test inputs are read once, learning off, by the reader the loop ended with (attempts as built).

Why warm start and not a vote of held readers: the warm start is the one place earlier knowledge enters a new
solution, and it is measurable (passes from a held start vs from zero). A vote across readers is composition of
answers (G10 rung C's C1); it is owed here as a later step (section 6) because its gate is rung C's, not this row's.

Honest naming: a new reader is ten new READOUT neurons, not grown reservoir units (P4d's grown columns, G3). When no
readout over the frame can reproduce D (the bottleneck case, grid-io R3: identical frames, different answers), more
readout neurons cannot help; growing reservoir units for grid tasks is G3's, owed (section 6).

## 2. What is fixed before any data (no benchmark fitting)

Nothing is chosen on ARC or ladder tasks. The select rule (all cells reproduced), the tie rule (earliest solved), the
warm start (best cell count, earliest on ties), the keep rule (D reproduced) and the budget (grid_answer.MAX_PASSES,
the named P1 debt) are written here before any run. The held set grows only from tasks the brain itself solved,
in the order it met them; no task is added by hand.

## 3. Keeping (P4b, never forget)

H is part of the brain: on a persisted brain it is written to the one lake with the reservoir at the night flush and
at close (`save_state("grid_readers.json", ...)`, beside `RESERVOIR_STATE`), and restored at boot. Each record: index,
beta (float32, exact bits as hex), its sha256, the reservoir binding it was learned on (`_reservoir_binding`
fingerprint and width n), the demo digest (sha256 of the canonical demo JSON), passes, start kind
(selected / refined from index k / grown from zero). Records are append-only: a held reader is never moved,
replaced or deleted by this loop.

Reservoir drift: a held reader reads phi of the pool it was learned on. If the brain's reservoir has changed since
(joins, a new params fingerprint), that reader is NOT used for select or warm start (it would read a different
pool) and NOT deleted; it is counted as "held, unbound". Re-binding readers across reservoir change is owed
(section 6); it is the same question G3 owes for grown units across joins.

Persist off (tests, scratch homes): H lives in memory for the brain's life and nothing is written.

## 4. Measuring whether it helps (the self-improvement read)

The ladder (PR 106) owns runs, seeds and pre-registration; this design names the read it needs:

- CARRIED: one brain meets tasks T1..Tn in a fixed order; H grows as it solves.
- FRESH: the same tasks, each on a brain with H empty (today's interface).
- SHAM: the same order, but each kept reader's beta is replaced by a seeded random beta of the same norm before
  it enters H (control for "any non-zero start helps").

Binding from the ladder (Luan's card 22:14:47Z "Clean score first, practice beside", re-cut design section 18 and
N-5, PR 106): every real-ARC read has a CLEAN arm (a brain carrying nothing from ARC-shaped tasks; the headline) and
the CARRIED arm beside it. What the loop keeps is chosen only by the brain's own demo-reproduced check (section 1
step 3), never by the scorer's verdict on a test output; and every task the CARRIED arm carries from is itself a
scored read (no unscored warm-up tasks).

Per task: solved demos (bool), passes to reproduce D, held-out exact. The claim "earlier tasks help later ones" needs
CARRIED below FRESH in passes AND above SHAM, on tasks after the first, with the held-out exact rate not lower than
FRESH. A related-task family (shared rule parts) and an unrelated family are both read; help on the unrelated family
is not expected and is reported, not hidden.

## 5. Reds (each a test that can fail)

- E1 select: a task whose demos a held reader reproduces is answered by that reader with 0 passes and H unchanged.
- E2 never moved: every held reader's sha256 is unchanged after any later task (select, refine or unsolved).
- E3 keep: a solved new task adds exactly one record; an unsolved one adds none.
- E4 warm start is from the best held reader (cell count, earliest on ties); a planted pair shows passes from that
  start below passes from zero on a task one recolour away from a held one.
- E5 lake round trip: a persisted brain closed and rebuilt under the same scratch home restores H bit for bit and
  selects the same reader; a tampered beta (sha mismatch) is refused at boot by name and the rest of H still loads.
- E6 unbound: after a reservoir change a held reader is skipped for select and warm start, still counted, never
  deleted.
- E7 sham: SHAM betas have the kept readers' norms and are not equal to them.
- E8 scratch: tests build brains only under a scratch NORD_HOME with SNDL_LIVE_HOME_GUARD=1; the live brain's lake
  receives no grid record until Luan's own yes (the first live write is a live-brain change).

## 6. Owed, not in this row

1. Composition of held readers' answers (a vote, rung C's C1 gate). 2. Growing reservoir units for grid tasks when a
readout cannot reproduce D (G3). 3. Re-binding held readers across reservoir change. 4. The P4d running-baseline
budget replacing MAX_PASSES. 5. Sleep: pruning or consolidating H (P4d "after a solve, sleep prunes and saves").

## 7. What it changes and does not

Adds to `readout/grid_answer.py` (held set, select/refine/keep, record and restore) and to `Brain.answer_grid_task`
(uses the brain's H; flush and boot hooks beside the reservoir's). Touches no brainstem file, no posed reader, no frozen
prereg, no POLICIES text. It adds a new lake record kind: on a persisted (live) brain that is a new write to the
lake, so switching it on for the live brain is Luan's separate yes (E8).

## 8. Questions for the lenses

Q1 Is warm start (copy of the best held reader) the right "refine", or should refine also try the zero start and keep
whichever reproduces D in fewer passes? Q2 Is "every demo cell reproduced" the right select rule, given one held
reader may reproduce D by chance on tiny demos (1x1)? Q3 Does a new lake record kind need its own POLICIES or plan
line, or does GB's row cover it? Q4 Is SHAM the right control, or should it be "a held reader from an unrelated family"?
