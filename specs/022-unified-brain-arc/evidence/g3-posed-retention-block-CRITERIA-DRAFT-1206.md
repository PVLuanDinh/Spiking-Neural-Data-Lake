# DRAFT pre-data criteria (N2): the posed retention block, the Brain's posed path

**Status: r1, 2026-12-06, PRE-DATA, CONFIRMED by A and B as the criteria text (relay 04:07Z); frozen once its gates are met. NOT RUNNABLE. Nothing is built for it beyond what section 2 cites, no
seed is claimed, nothing has run.** Author: the G3 runners thread (PR 23). r1 folds reviewers A and B's
round 1 on r0 (e3604626; relay 04:05Z; both read r0 in full, shape accepted; union taken, stricter form
where they differ; section 7 lists the changes). Goes back to A and B through the coordinator.
Companion of g3-retention-fresh-block-PLAN-DRAFT-1205.md (r2, the ARM path). This block runs BESIDE
the arm block, on its own seeds (Q3, decided). r2's report-only posed cell P is removed by the dated
amendment at the end of that file, so there is one posed cell. Lines reused from r2 are marked
"as r2".

## 1. Question and claim scope

The setting is the Brain's posed path: a PosedActor reader, a CanonicalGrowthAdapter on the gated loop
route, and the return port live. One problem (i.S0C0) is held: solved, with a snapshot taken. The
question is whether a second problem (c1d) gets grown and taught with:
- (R) zero held items lost at every signed read point, read on **i.S0C0's items only**;
- (L) learning of c1d no worse than when it is taught alone.

c1d's HELD BY STRUCTURE label applies to c1d's own items, never to the retention claim.

**Claim scope (B):** "held answers as the posed reader reads them; not a pass of the reservoir route".
Protection is the binding safety line in every cell (gate 10).

This is a fixture-home measurement: nothing runs on, reads or writes Luan's live home. The first use of
the port on a live home stays Luan's own yes.

## 2. Gates

All gates block. Each is named and checked by the runner's preflight before the first row, except gate 1,
which runs before any seed is claimed.

1. **Growth must actually fire (certificate-only screen; A+B, main).** Gate 10 reads every kind
   UNRESOLVED on rank.v0 today (ii.xor, ii.twin, c1d; 0 and 3 units). Run as built, the block would grow
   nothing, and C1 would read R as UNREAD.
   - The screen runs before any seed is claimed, on exposed fixture seeds that its own dated text names
     (never board seeds, never this block's seeds).
   - The screen's seeds become EXPOSED by the screen (A, freeze wording). They are named on the board
     census line with the screen's sha, and this block's claimed seeds exclude them.
   - It runs under the ADOPTED reader encoding, so it waits on gate 7(b).
   - It passes iff `diagnose_posed` returns **CAPACITY** for c1d with i.S0C0 held, on every screen seed
     (B's form; stricter than A's "at least not UNRESOLVED").
   - If the screen misses, the block is NOT run and reads **REFUSED / UNREAD**, never a retention
     finding. The screen's labels are reported as they are.
2. **H merged into PR 23** (judged reads cold, read_v 2). DONE: b79cb56f, confirmed by A and B 04:01Z.
   Preflight asserts `posed_problem.live_read_ok` exists, and that the census reds
   (`test_census_every_in_tree_read_literal_carries_read_v_2`,
   `test_census_door_calls_pass_literals_and_no_dynamic_read_builder`) pass at the run's sha.
3. **Held problem really held (B's form, stricter).** Built so far: the loop-route solve snapshot,
   4f87d456 + c524476a. Preflight requires, for i.S0C0:
   - a `taught_solve_snapshot` row before c1d's first attempt;
   - `items_false` equal to 0 on that row.
   Any false item means the problem is not held: the block refuses for that seed (a crashed row, never
   re-run) and reports it. The retention baseline is the snapshot (A).
4. **POSED-PENDING-BOUND** (docs/handoff/BATTERY-OWED-f32.md, PR 48 a5d75483; it expires at the earlier
   of the first long or counted posed teaching run and 2026-12-31).
   - `GrownReturnPort.pending` is bounded before this block, which is a counted posed teaching run.
   - Until the bound lands, every posed teaching row, including the screen's, records the pending length
     per episode.

   Notes for whoever builds the prune (A+B 03:39Z):
   - `_psp` is exactly `exp(-dt/tau)`, with no prefactor.
   - In IEEE doubles it is exactly 0.0 only past dt/tau of about 745.14, so dropping those terms is
     byte-identical on taught floats. The build states its own bound on the list length (about 23 events
     at tau 8, as relayed).
   - dt is measured from the event's earliest step at which the drive can be evaluated (t = 1).
   - Pruning changes the port's `state_dict` and any carried-context digest, though not taught floats.
     Held reads digest the empty context, so gate 10 is unaffected.
   - The byte-identical red compares TAUGHT OUTPUTS over many episodes, not port bytes.
   - Any earlier cutoff moves taught floats. It then needs its own dated note, a before/after red, a float
     re-pin and the held-silence bound re-derived.
5. **Cold-only licence stated.** The held-silence admission check (62d731b8, bab94619, 26d38347) licenses
   COLD protection on TAUGHT items only. Its bound is the worst case w/(1-e^-1/tau) over positive rows,
   with the weights at admission. This block's held reads are cold, so the licence covers them. Any warm
   read of a solved actor is out of scope, and proposing one first needs the warm-fire fixture report
   (owed; its criteria are not written).
6. **Board seeds.** The board thread claims a block through the coordinator. The block goes in here with
   its board line and board sha before the first row. I propose no numbers. Excluded: 9800-9899,
   9920/9921, every spent block, the arm block 9440-9455, and the screen's fixture seeds.
7. **Inherited waits, with what each binds.**
   - (a) **G2's stack and the C16 re-run are not a gate for this block (A).** The posed reader's learner
     carries `stack` None as built, and the block reads no stacked learner. Preflight asserts
     `actor.reader.learner.stack is None` for every actor; if any actor has a stack, the block refuses.
     The stack-ON limit (STACK_LIMIT) therefore does not apply (B). C0 is this block's own positive
     control (section 3).
   - (b) **The reader decision.** The c1d / i.S0C1 eligibility screen is re-run under whichever reader
     encoding is adopted (C+D dependency, Dec 5 19:26Z). No encoding is adopted today. Gate 1 runs under
     the adopted one.
   - (c) **Written go.** A and B give it on the final text. Luan's machine slot and yes are needed only
     if the run needs his machine.
8. **Recurrence labels.** i.S0C0 is three-turn: its held reads REACH LINES, and its answers are NOT READ
   as a reservoir result. c1d is one-turn: HELD BY STRUCTURE (C+D 20:14Z). Both labels are written beside
   every reading. Neither turns R into a pass of the reservoir route (claim scope, section 1).
9. **Shared admission (Q1, decided: wait).** The block needs `Brain(multi_problem_port=True)`, which is
   opt-in, on fixture homes only, with P3 expiry 2026-12-31.
   - It also needs **PORT-ADMIT-SHARED** built, with its red, and confirmed. Admission onto a shared
     population is refused today, and the block does not run until that row lands.
   - A second problem grown on its own actor beside frozen shared units is a different question
     (neighbour teaching with no shared admission). At most it gets its own report-only rung later.
10. **Protection on the posed path (A).** Section 1 makes fork-and-commit binding in every cell. On the
   posed path that protection is NOT BUILT. one-grower-t6-fold-1205.md section 34 names the Brain form
   of the trial fork as a blocker before any Brain use:
   - a staged posed actor cannot be taught as a trial today: every op is append-first, and admission
     writes immortal birth rows;
   - item 1 is still owed: atomic commit (handle swap or the port's overlay atomicity) plus the written
     crash rule for "commit row exists, state not saved".

   Gate: the posed-path trial fork is built with its reds (the section 34/35 red list carried to the Brain
   form) and confirmed by A and B. Until then the block does not run.
11. **Gate 10 refusal.** A counted run with diagnosis on and a CanonicalGrowthAdapter refuses unless
    `uncounted=True` (growth_loop.py:634). Preflight asserts:
    - every counted diagnosis row carries POSED_LICENCE;
    - no row is marked uncounted.
12. **Chat-teach hazard (A+B).**
    - R-CHAT-OFF holds on the multi-problem port path (`test_chat_deposits_are_off_and_chat_drives_unchanged`,
      tests/test_multi_problem_port_2b.py: a chat deposit moves no port unit by default).
    - SOLVED-SYNC-GATE is DECIDED, form B (BATTERY-OWED-f32.md), and NOT BUILT. Until it is built, the
      block's runner sends no chat turn. A preflight red asserts that no chat sync (`sync_actor_context`)
      reaches a solved actor during the block.
    - The chat learner's state digest is recorded at every signed read point. Any change between two
      points voids that seed's rows from the change on (crashed, never re-run) and names the writer if it
      is known.

## 3. Reads (written before any row)

As r2 section 6: signed read points come straight after each admit (report-only), at each attempt's end
= commit (binding), and at the run's end. Retention reads go through
`CanonicalGrowthAdapter._retention_read` (cold, read_v 2) and are compared with the i.S0C0 snapshot.

Report-only beside them:
- per item and per epoch end, the i.S0C0 items that read wrong;
- the pending length per episode (gate 4);
- `posed_port_report()` in every row: admit refusals by held silence, unsolved cold fires, bound-only refusals;
- the diagnosis label and licence per turn;
- the chat learner's state digest at each signed point (gate 12);
- units born, retired and kept.

The following are as r2, wording unchanged: R (on i.S0C0's items only, section 1), L, the positive
control line (C0 solves c1d on at least 6 of 8), the route control (C1 shows at least one
retention-refused trial or R is UNREAD), the named middle outcome, and the stop rule (amendment (i)).

## 4. Problems and cells

- Pair (Q2, decided): i.S0C0 held, c1d second, with both labels stated (gate 8).
- Cells:
  - C0: c1d alone on a fresh posed actor;
  - C1: as found;
  - F: the firing form, which is the held-silence admission check now IN the Brain's admit path, so F is
    the posed path as built.
- r2's (a), (b) and L are arm-side source variants with no posed counterpart; they are not run here.

## 5. Sample size (P1)

- Measured SD: none on the posed path. No posed retention row exists, and the arm fixture's spread does
  not transfer.
- Effect: counts lines only, carried from r2. R: zero retention-refused trials on all seeds. L: r2's
  per-seed form, with at most one exception.
- Bound line (A): zero lost on 8 of 8 seeds bounds the per-seed loss rate below about 31% (95%,
  1 - 0.05^(1/8) = 0.312). The wording "no forgetting" is never used.
- Target: 8 seeds read and 8 held in reserve, as r2. The reserve is used only for r2 section 7's
  secondary interval, sized from C0 alone.
- Looks: one. Spending: none (no interim look). Futility: none (counts line). Cap: 16 seeds.

## 6. What is not decided here

- The screen's fixture seeds and its dated text, written when gate 7(b) settles.
- The posed-path trial fork's design (gate 10), which is its own design row.
- PORT-ADMIT-SHARED (gate 9), which is its own row.

## 7. Changes from r0 (A+B round 1, relay 04:05Z)

- Q1: wait for PORT-ADMIT-SHARED. Q2: keep the pair, with R on i.S0C0's items (A) and B's claim scope.
  Q3: run beside the arm block; cell P removed from r2 by dated amendment.
- New gate 1 (the certificate screen, B's CAPACITY form).
- New gate 10 (posed-path protection, A).
- New gate 12 (chat hazard: R-CHAT-OFF cited, SOLVED-SYNC-GATE preflight red, chat digest at every
  signed point).
- Gate 3 is B's stricter form (`items_false` = 0, or the block refuses for that seed).
- Gate 7(a): the stack wait is dropped because it binds nothing, with a preflight assert and the
  statement that STACK_LIMIT does not apply.
- Sample size: A's 31% bound line added; "no forgetting" is never written.

- **DATED CONDITION 2026-12-06 (A, relay 06:18Z; not a re-freeze).** Any reader that counts or reports
  UNSOLVED splits out the rows whose reason is "budget spent under concurrency" and never pools them
  into a plain UNSOLVED count: result readers, campaign summaries, and this block's R / L tallies. The
  block reads problem outcomes from the ledger fold's `ProblemRecord.outcome` (UNSOLVED_UNDER_CONCURRENCY
  apart from UNSOLVED), never from `state`. Red:
  tests/test_posed_trial_grower.py `test_a_budget_spent_under_concurrency_never_reads_as_a_plain_unsolved`.
  The block's driver is not built; it must tally by `outcome`.
- **DATED CONDITION 2026-12-06 (A+B, relay 06:38Z; not a re-freeze; gap (i) margin erosion).** Report only,
  beside the binary R at every signed read point: the smallest held margin per item, where an item's margin
  is the taught label's drive minus the largest other label's drive on that held read (cold, read_v 2).
  Nothing is judged on it yet. Commit and snapshot rows also carry `max_abs_out` (largest |grown out| per
  unit), report only. Every claim row names the held set it read; the claim covers only those problems
  (gap (ii), owed before first live use of the fork).

