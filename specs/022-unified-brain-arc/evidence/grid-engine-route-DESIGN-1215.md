# Grid tasks through the engine: select held readers first, grow only if needed, keep every solved one -- DESIGN r1, 2026-12-15

Luan, 2026-12-15: "Do not train the brain for the benchmark but rather refine a solution using the engine to help it
solve problems dynamically" (21:58Z); "The goal is for the brain to be a step towards true AGI and Recursive Self
Improvement using the SNDL Engine" (22:00Z); on the card "Should grid tasks go through the engine's select, grow and
keep loop next?" he chose "Yes, design it next" (22:22Z). Earlier standing words this serves (Dec 6 19:18Z): "the brain
should be able to pick the neuron sets that would help solve a new problem set, if the problem cannot be solved with
existing neurons then it will grow more neurons to do so"; and never forgetting (P4b).

Builds on the grid interface (grid-io-DESIGN-1215.md r2, PR 108 9688ff7). Today each grid task gets a fresh reader
that keeps nothing (that design's section 10). This design is the smallest loop that lets one grid task's solution
help the next, with a measure of whether it does. Design only; nothing here is built or run.

Not a pre-registration: this file is a design; it registers no run, seed or counted read. The A-level reads are
pre-registered by the exam thread's prereg on PR 106. (Added 2026-12-21, reviewer D on 3be1d7fc.)

## 1. The loop (one task)

Held set H: the readers of grid tasks the brain solved before (each = ten readout neurons, beta width x 10, over the
reservoir arm's phi; the percept control never enters H). For a new task with demos D:

1. SELECT. Score every held reader on D (learning off): the count of demo cells it reproduces. If one reproduces
   every demo cell, answer with it. Nothing is learned and nothing grows ("selected", 0 passes). Ties go to the
   reader solved earliest (lowest index in H).
2. REFINE. Else start a NEW reader from a copy (`beta.clone()`) of the best-scoring held reader (warm start; H's
   reader itself is never moved: `learn` updates beta in place, so a shallow copy would move it), and teach it on D by the existing rule until D is reproduced or the budget ends ("refined").
   With H empty, or every held reader scoring 0 cells, the new reader starts at zero ("grown from zero").
3. KEEP. A new reader that reproduces D is appended to H with its record (section 3). A reader that does not reproduce
   D answers the tests but is not kept (an unsolved task leaves no reader; the task stays open, P4d). A select hit
   appends a USE record (task digest -> reader index) and no reader: provenance, and what a later sleep prune reads.
   If every test input is refused (shape), the loop runs no teach, keeps nothing and says so.
   Disclosed departure: KEEP is checked on the demos the reader was fitted on, not on held-out data as P4d's
   "solved" is. Each kept reader also records a leave-one-demo-out result (2 or more demos: refit from the same start
   on all but one demo, read the left-out one); it is reported, and whether it gates keeping is Luan's call.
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

H is part of the brain: on a persisted brain it is written to the one lake beside the reservoir, in the night persist
block and at close (`save_state("grid_readers.json", ...)`, a new `_T_STATE` name under the existing RETENTION label;
`_flush_reservoir`, brain.py:5850), and restored at boot after `_restore_reservoir` (brain.py:901). Persist off: both
are no-ops, as the reservoir's are. Each reader record: index, beta as `<f4` C-order bytes in hex with its shape, the
sha256 of exactly those bytes, the binding it was learned on (the whole `_reservoir_binding(pool, seed)` dict plus
`pool.n`, computed by the Brain and passed in; never `pool.fingerprint()`, which changes every tick), the demo digest
(sha256 of the canonical demo JSON), passes, start kind (selected / refined from index k / grown from zero), and the
leave-one-demo-out result. Use records: task digest, reader index.

Never deleted, by code (the lake replaces the whole named blob and consolidation prunes older ones, so storage alone
does not make H append-only): (a) the flush writes nothing when H is empty and nothing was restored, so a default
brain, the live daemon included, writes no grid record (red E9, as the input map's "default brain writes no record");
(b) the flush refuses to write an H with fewer reader records than were restored; (c) a record refused at boot (sha
mismatch, malformed) is carried under its own prefix through `_keep_refused` before the first overwrite, as the
reservoir's carried records are, so the next flush cannot drop the only copy (E5). Growth between sleeps (about 20 KB
per reader at n = 256, the whole blob rewritten per flush) is a named debt, owed to the sleep prune (section 6).
H is one object (not a list attribute), with a row in the CI1 store-audit table (instruments/ci1_store_audit.py).
(Review folds, Dec 21: a reader record kept through the Brain's carry also stores the task's N-5 source stamp
{stream, level, seed, sitting}, schema grid.held.v4; carry keeps tasks of the scored stream only, and a rebind
restores only records stamped from it; the G6 census disposes the set OUT, a retention store:
grid-held-rebind-DESIGN-1221.md, "Review folds (Dec 21, reviewer D + exam ruling)", D1 and E1-E3.)

Reservoir drift: a held reader reads phi of the pool it was learned on. If the brain's reservoir has changed since
(any field of the binding or `pool.n`: joins change params_crc and n, an encoder swap input_crc, a thread-count change
the host field, so conservatively every reader), that reader is NOT used for select or warm start (it would read a different
pool) and NOT deleted; it is counted as "held, unbound". Re-binding readers across reservoir change is owed
(section 6) and BLOCKS live G3 growth for grid readers: once joins run, every held reader goes unbound, and never
forget would hold only on paper.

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

Per task: solved demos (bool), passes to reproduce D, held-out exact. Headline: held-out exact and demos solved within budget, on tasks after the first. The claim "earlier tasks help
later ones" needs CARRIED above FRESH and above SHAM on the headline, and help on a related family (shared rule parts)
greater than on an unrelated family (ladder only; real ARC has no families). Passes are secondary (a select hit costs 0
passes, so passes flatter CARRIED); select hits and refine passes are reported apart (attribution, P8). Select hits
are reported binned by demo cell count (a 1x1 select can be a chance match). The CARRIED task order is pre-registered
(task id order unless the ladder fixes another). A single warm start is kept on purpose (Q1): trying a zero start too
and keeping the better would make CARRIED never worse than FRESH and the red unreachable.

## 5. Reds (each a test that can fail)

- E1 select: a task whose demos a held reader reproduces is answered by that reader with 0 passes and H unchanged.
- E2 never moved: every held reader's sha256, read back from the lake after the writer closed, is unchanged after any
  later task (select, refine or unsolved). Plant: a warm start that trains H's own reader instead of a clone turns E2
  red.
- E3 keep: a solved new task adds exactly one record; an unsolved one adds none.
- E4 warm start is from the best held reader (cell count, earliest on ties). A planted pair predicts passes from that
  start below passes from zero on a task one recolour away from a held one (an empirical prediction, labelled so).
- E5 lake round trip (pattern: tests/test_reservoir_restart.py, a subprocess with NORD_HOME=tmp_path and
  SNDL_LIVE_HOME_GUARD=1): a persisted brain closed and rebuilt restores H bit for bit and selects the same reader; a
  tampered beta is refused at boot by name, the rest of H loads, and the refused record survives the next flush.
- E6 unbound: after a reservoir change a held reader is skipped for select and warm start, still counted, never
  deleted.
- E7 sham: SHAM betas have the kept readers' norms and are not equal to them.
- E9 a default brain (H empty, nothing restored) writes no grid record at close; a brain that restored H and lost a
  reader in memory refuses the shorter flush.
- E10 no leak: rerunning a sequence with every test output scrambled leaves H byte-identical (same shas, same order),
  because only the demo check chooses what is kept.
- E11 chance select: a 1x1 task where a held reader matches the demo by chance is selected, answers the test wrong,
  and the report shows the select hit in its demo-size bin.
- E8 scratch: tests build brains only under a scratch NORD_HOME with SNDL_LIVE_HOME_GUARD=1; the live brain's lake
  receives no grid record until Luan's own yes (the first live write is a live-brain change).
  (Review folds, Dec 21: held by code too. `carry=True` on a brain that persists to the live home is refused,
  GRID_CARRY_LIVE, before anything is read, taught or kept, through the brain's one live-home reading (the shared
  guard); no flag lifts it. Reds rb29 and rb30; grid-held-rebind-DESIGN-1221.md, "Review folds (Dec 21, reviewer D +
  exam ruling)", D3.)

## 6. Owed, not in this row

0. Re-binding held readers across reservoir change (blocks live G3 growth for grid readers, section 3).
1. Composition of held readers' answers (a vote, rung C's C1 gate). 2. Growing reservoir units for grid tasks when a
readout cannot reproduce D (G3). 3. Re-binding held readers across reservoir change. 4. The P4d running-baseline
budget replacing MAX_PASSES. 5. Sleep: pruning or consolidating H (P4d "after a solve, sleep prunes and saves").

## 7. What it changes and does not

Adds to `readout/grid_answer.py` (held set, select/refine/keep, record and restore) and to `Brain.answer_grid_task`
(uses the brain's H; flush and boot hooks beside the reservoir's). Touches no brainstem file, no posed reader, no frozen
prereg, no POLICIES text. It adds a new `_T_STATE` name under the existing RETENTION label (no new record kind, no POLICIES line). A default
brain writes nothing (E9); the first grid record on the live brain is Luan's separate yes (E8).

Plan: grid-io section 10 named this loop a plan question (it touches G3, G10 rung C and P4b), and Luan's card of
22:22Z approved designing it. Building it needs a plan row (proposed text in section 9) and Luan's yes on the build.

## 8. Questions for the lenses

Q1 Is warm start (copy of the best held reader) the right "refine", or should refine also try the zero start and keep
whichever reproduces D in fewer passes? Q2 Is "every demo cell reproduced" the right select rule, given one held
reader may reproduce D by chance on tiny demos (1x1)? Q3 Does a new lake record kind need its own POLICIES or plan
line, or does GB's row cover it? Q4 Is SHAM the right control, or should it be "a held reader from an unrelated family"?

## 9. Proposed plan row (for the dated GA/GB/GC block on PR 106)

- **GD: grid tasks through the engine (select, refine, keep).** The brain answers a grid task first with a reader it
  already holds that reproduces every demo cell (select), else refines a copy of its best held reader on the demos,
  and keeps every reader that reproduces the demos in the one lake, never moved or deleted (P4b). It is read
  CARRIED vs FRESH vs SHAM on held-out exact (passes secondary), with a CLEAN arm as every real-ARC headline (Luan's
  card 22:14:47Z) and what is kept chosen only by the brain's own demo check. Owed before live use: re-binding across
  reservoir change, sleep prune, P4d budget. Design: `evidence/grid-engine-route-DESIGN-1215.md`.

## 10. Lens folds (r0 -> r1)

A1 plan row + build yes (section 7, 9); "new record kind" corrected. A2 headline held-out exact, passes secondary,
SHAM and unrelated-family reads, attribution. A3 leak red E10. A4 E2 plant and read-back. A5 fitted-data KEEP
disclosed, leave-one-demo-out recorded. A6 use records. A7 chance-select red E11 and demo-size bins. A8 re-binding
blocks G3 for grid readers. A9 pre-registered order; families ladder-only. B1 binding = whole dict + n, never
pool.fingerprint, threads note. B2 no write on empty H (E9), shorter-H refusal. B3 refused records carried. B4 `<f4`
bytes + shape, clone on warm start. B5 restore after the reservoir, flush in both places, Brain passes the binding.
B6 all-tests-refused case. B7 CI1 store-audit row. B8 growth between sleeps named a debt. B9 E5 on the restart-test
pattern. Q1 single warm start; Q2 keep "every demo cell" (no new constant), E11; Q3 no POLICIES line, a plan row;
Q4 keep SHAM, unrelated family binding.

## 11. Which G3 limits this loop needs and which it avoids (coordinator relay, 22:25Z)

Carry here goes through readout weights only (a held reader selected, or cloned as a warm start), read over the
reservoir's phi of a fixed pool. It does not join units into the reservoir, write grown units to a G3 ledger, form a
composite or use a posed reader. So it AVOIDS: whether joined-unit carry reaches a later problem (G3's F5 read, PR 102: a null on
ii.xor -> ii.twin at one brain seed, while other fixture pairs do move a later reader's features; fixture-scoped, and
moving features is reach, not a shown benefit; this loop carries nothing through joined units), one composite per
ledger, BETA unset, and gate 10's held_silence / O4 scoped units (none of them is on this path). It NEEDS: the
reservoir unchanged between the tasks a reader is carried across (any join or encoder swap unbinds every held reader,
section 3), so it cannot yet run beside live G3 growth; and the reservoir arm's few-shot gap (grid-io section 4) is
inherited: carried readers over phi may help little if phi itself is hard to read from a few demos. When G3's reach read shows
joined-unit carry helps, growing reservoir units for grid tasks (section 6 item 2) becomes the second
carry channel, read with its own arm.

## 12. As built (2026-12-15, after Luan's card "Yes, build it", 22:56Z)

Built on PR 108 (`readout/grid_answer.py` HeldSet / `_solve`; `Brain.answer_grid_task(carry=...)`,
`_restore_grid_held`, `_flush_grid_held`; reds `tests/test_grid_engine_route.py`). Scratch homes only; nothing run on
the live brain. Code-as-built lens (B) read: CONFIRM WITH CHANGES, all folded:
- A corrupt or unreadable lake record is carried under `grid_readers.refused.*`, never read as "absent"; a lake read
  that raises locks the held set (this brain never writes it). Red: corrupt bytes carried.
- `carry` defaults to False: no default call writes a grid record (E8 held by code, not only by tests). The CARRIED
  arm passes carry=True; `tools/arc_score.py --engine` scores the CLEAN arm.
  (Review folds, Dec 21: carry itself now needs the task's scored source stamp and is refused on the live home;
  arc_score is unchanged, it passes carry=False: grid-held-rebind-DESIGN-1221.md, "Review folds (Dec 21, reviewer D +
  exam ruling)".)
- The flush refuses unless the held set's head is exactly the restored (index, sha256) list (a replaced reader at the
  same count is refused too). Red: replace.
- `state()` shows `grid_held_restore`, `grid_held_readers`, `grid_held_flush_failed`.
- Refused readers' indexes are never reused. Reds added: best by cell count over index, LOO recorded, wake ticks keep
  the binding (a fingerprint binding turns it red), E2 checks every earlier record after every step.
- E2's plant as written is vacuous by construction (H holds bytes and rebuilds readers per task); the planted fault
  "KEEP overwrites the warm-start record" turns E2 red instead. Other planted faults confirmed red: no select, keep
  when unsolved, no shorter-flush refusal, no refused-record carry.

E4's empirical prediction on its fixture (6 x 6 recolour, 4 demos, one recolour away; one pool seed, toy, not a
measurement): from the held start 1 pass vs 2 from zero. On 3 x 3 grids every task fits in 1-2 passes from zero, so
passes cannot show warm-start help there; the read belongs to the ladder (held-out exact headline).

## Review folds (Dec 22: red predictor sensed run on 80fc5cb6; reviewer C on 80fc5cb6, CONFIRMS WITH FOLDS)

1. Reservoir site registry (tests/test_join_leave.py static red, found by the sensed run): the four Brain sites
   that touch the reservoir for grid reading (`answer_grid_task`, `_grid_binding`, `rebind_grid_held`,
   `_grid_held_pending`) are listed in `growth/feed_readout.py::RESERVOIR_READ_SITES` with their dispositions:
   held grid readers are bound to `_grid_binding` and are NOT in `read_held`, so a join or leave does not judge
   them; a reservoir change owes `rebind_grid_held(None)` (the live G3 join's call, owed).
2. Rule census (rule_composer self-check, found by the sensed run): `GridReader.learn` (GRADIENT_CLAIM LOCAL)
   joins `_CENSUS_ADJUDICATED` as "delegated" (it forwards to `OnlineReadout.learn`); `tools/rule_census.json`
   regenerated through `--regen-census` (116 rows, 58 undispositioned, unchanged).
3. Reviewer C, P3: `carry=True` and `augment=True` have no non-test caller. Dated P3 DISPOSITION in
   `Brain.answer_grid_task` (trigger: the exam thread's carried arm / a pre-registered views arm; expires
   2026-12-31, removed on lapse with history kept); static red
   `tests/test_grid_engine_route.py::test_carry_and_augment_have_no_live_caller` (allowed: the module's own
   `_views_self_check`; planted `carry=True` in tools/arc_score.py: red; removed: green).
4. Reviewer C, note (no code): the six size maps (grid-size-DESIGN-1221.md) are hand-written priors; any report of
   solve counts labels them so, and a new map needs an engine reason, not a task score (N-2).
The other eight cloud reds of the sensed run (grower_gram_refit S1, kernel_recflag t1 and golden e/f, memory_diagnostic
rb6, plus the platform-pin and shallow-clone reds) fail identically on main b4480db3 in the cloud: not this PR's.
5. Reviewer D lows on item 3's red (folded in the same red): it also reads positional arguments (module function:
   `held` 5th, `augment` 7th; Brain method: `carry` 4th, `augment` 5th) and flags `held` not None (the module-level
   form of carrying); the allowed set names the self-checks (`_views_self_check`, `main`) and the two forwards
   (`Brain.answer_grid_task`, `_answer_with_views`). Planted method-positional carry, module-positional augment and
   module-positional held in tools/arc_score.py: each red; removed: green.
6. Main 28dfb929 merged (Dec 22, clean; main's tools/policy_certification.json kept). Main's G6 legacy adapters
   (`instruments/g6_legacy_adapters.py`) mask every REQUIRED_UNMAPPED population, and the census now holds
   `Brain._grid_held` as one: `GridHeldOverlay` masks a held reader (unit = record index) by giving its record a zero
   beta with its sha256 recomputed for the overlay, the record dict kept and its bytes restored after (a write inside
   refused); no held set = zero units. It has no JUDGED_BY old task, so with held readers present main's
   all-eligible arm refuses (as for any unjudged population with units); the live lake holds none. Reds:
   `tests/test_g6_legacy_adapters.py` (builder coverage; the real-brain overlay test now carries one toy grid task on
   a scratch home; a constructed overlay test).
7. Reviewer D lows on GridHeldOverlay (019ccc8f): (1) while an overlay is open it sets `held.overlay_open` and
   `Brain._flush_grid_held` writes nothing, so a zero beta never reaches grid_readers.json (red: a persisted scratch
   brain carries a toy task, flush inside the overlay returns False, after it True; planted guard removed: red);
   (2) the write check digests the whole `HeldSet.record()` (uses, marks, logs too; red: a use appended inside is
   refused). Also: rb31's toucher set and the census row's reason/note now name the G6 adapter builder (rb31 had gone
   red at 019ccc8f; the census reason no longer says no adapter exists).
8. Reviewer C F1 + reviewer D very low (6d11f6ba): `held.overlay_open` is a count, not a flag, so a second overlay
   on the same held set closing while the first is open leaves the flush refused (C's planted case wrote a zeroed
   beta through the single flag); every flush skipped for an open overlay counts at
   `state()["grid_held_flush_skipped"]`, so a night that kept nothing shows. Red (tests/test_g6_legacy_adapters.py):
   the nested case refuses with the zero beta in place and the skip count reads 1 then 2; planted single-flag reset:
   red.
9. PC battery red on landing batch 1 (bdb988499, Dec 22; `test_grower.py::test_brain_five_arm_matches_t0`): `state()`
   carried seven `grid_held_*` keys for a brain that never held a grid reader. They now come from
   `Brain._grid_held_state()`, empty while there is nothing to report (none held, none refused, the lake read, no
   flush failed or skipped), else all seven. The t0 capture and its `_ADDED_KEYS` list are not touched. Red: rb32.
   Reviewer D on 156f56749: a flush keeps a copy of a refused record and empties the carried list with no failure
   counted, so the keys vanished while the note still said "refused: ...; kept: ...". A note that starts with
   "refused" now shows all seven too (rb32: a corrupt record in the lake, a real flush; planted without it: red).
