# DRAFT pre-data criteria (N2): the posed retention block, the Brain's posed path

**Status: r0, 2026-12-06, PRE-DATA, NOT RUNNABLE. Nothing is built for it beyond what section 2 cites, no
seed is claimed, nothing has run.** Author: the G3 runners thread (PR 23). Goes to reviewers A and B
through the coordinator. Companion of g3-retention-fresh-block-PLAN-DRAFT-1205.md (r2, the ARM path,
which "makes no claim about the Brain's posed path"); this text is the posed-path counterpart and reuses
that plan's lines where they carry over (marked "as r2").

## 1. Question

On the Brain's posed path (PosedActor reader, CanonicalGrowthAdapter on the gated loop route, return
port live), with one problem held (solved, snapshot taken), does a second problem get grown and taught
with (R) zero held items lost at every signed read point and (L) learning of the second problem no worse
than taught alone? Protection (fork-and-commit) is the binding safety line in every cell, as r2. This is
a fixture-home measurement: nothing runs on, reads or writes Luan's live home.

## 2. Gates (all blocking; each named, each checked by the runner's preflight before the first row)

1. **H merged into PR 23** (judged reads cold, read_v 2). DONE: b79cb56f (A+B 04:01Z). Preflight asserts
   `posed_problem.live_read_ok` exists and the census reds pass at the run's sha.
2. **Loop-route solve snapshot** (held baseline = adapter `held_read` -> `read_held`, cold). DONE:
   4f87d456 + c524476a. Preflight: every held problem has a `taught_solve_snapshot` row before the second
   problem's first attempt; a pose row marked "no snapshot" refuses the block.
3. **POSED-PENDING-BOUND** (docs/handoff/BATTERY-OWED-f32.md, PR 48 a5d75483; expiry the earlier of the
   first long or counted posed teaching run and 2026-12-31). `GrownReturnPort.pending` is bounded before
   this block (a counted posed teaching run). Until it lands, every posed teaching row, including the
   dev rows of this block, records the pending length per episode. Notes for whoever builds the prune
   (A+B 03:39Z, recorded here so the block cites the same text):
   - `_psp` is exactly `exp(-dt/tau)`, no prefactor; in IEEE doubles it is exactly 0.0 only past
     dt/tau ~ 745.14, so dropping those terms is byte-identical on taught floats (about 23 events at
     tau 8 is the bound the coordinator relayed; the build states its own derivation).
   - dt is measured from the event's earliest step at which the drive can be evaluated (t = 1).
   - Pruning changes the port's `state_dict` and any carried-context digest (not taught floats). Held
     reads digest the empty context, so gate 10 is unaffected.
   - The byte-identical red compares TAUGHT OUTPUTS over many episodes, not port bytes.
   - Any earlier cutoff moves taught floats and needs its own dated note, a before/after red, a float
     re-pin and the held-silence bound re-derived.
4. **Cold-only licence stated.** The held-silence admission check (62d731b8, bab94619, 26d38347)
   licenses COLD protection on TAUGHT items only (worst-case bound w/(1-e^-1/tau), positive rows,
   weights at admission). This block's held reads are cold reads, so the licence covers them. Any warm
   read of a solved actor is out of scope; proposing one first needs the warm-fire fixture report
   (owed, criteria not written).
5. **Board seeds.** A block claimed by the board thread through the coordinator, entered here with its
   board line and board sha before the first row. I propose no numbers. Exclusions: 9800-9899,
   9920/9921, every spent block, and the arm block 9440-9455 (its own plan).
6. **Inherited from r2 section 2 / the retention block's waits** (same reasons, posed side):
   (a) G2's repaired plasticity stack landed and C16 re-run on it. PR 23 carries no diff to
   plasticity_rule_stack.py (decision P); the stack-ON certificate reads the stack as G2 lands it.
   (b) The reader decision: the c1d / i.S0C1 eligibility screen re-run under whichever reader encoding
   is adopted (C+D dependency, Dec 5 19:26Z). No encoding adopted today.
   (c) Written go from A+B on the final text, then Luan's machine slot and yes if the run needs his
   machine (a cloud fixture run needs only the written go).
7. **Recurrence reach.** One-turn posed problems read HELD BY STRUCTURE (recurrence does not reach a
   one-tick read). Three-turn problems read REACHES LINES, answers NOT READ (C+D 20:14Z). This block reads
   held items through the posed reader as built. A held-item result on a one-turn problem therefore
   holds by structure: it is never a judged pass of the reservoir route. The problem choice in section 4
   names which label applies.
8. **Multi-problem port.** A second problem on one posed population needs `Brain(multi_problem_port=True)`
   (opt-in, P3 expiry 2026-12-31). Fixture homes only. First Brain use of the port on a live home stays
   Luan's yes. Admission onto a shared population is refused today (row PORT-ADMIT-SHARED); this block
   cannot grow the second problem onto the held problem's population until that row is built and
   confirmed. **This is the gate most likely to decide the shape of the block (open point Q1).**
9. **Gate 10 refusal.** A counted run with diagnosis on and a CanonicalGrowthAdapter refuses unless
   `uncounted=True` (growth_loop.py:634). The block's counted rows therefore need the posed licence path
   (bound adapter, diagnose_posed, POSED_LICENCE on the diagnosis log). Preflight asserts every counted
   diagnosis row carries the licence and no row is marked uncounted.

## 3. Reads (written before any row)

As r2 section 6: signed read points after each admit (report-only), at each attempt's end = commit
(binding), and at the run's end. Retention reads go through `CanonicalGrowthAdapter._retention_read`
(cold, read_v 2) and are compared with the solve snapshot. Report-only beside them:
- per item and per epoch end, the held items that read wrong;
- the pending length per episode (gate 3);
- `posed_port_report()` written into every row: admit refusals by held silence, unsolved cold fires, bound-only refusals;
- the diagnosis label and licence per turn;
- `stack_fingerprint` and `stack_stale` per reading;
- units born, retired and kept.
- R, L, the route control (C1 shows at least one retention-refused trial or R is UNREAD), the named middle
  outcome and the positive control line: as r2, unchanged in wording.
- The stop rule: as r2 (amendment (i), two retention-refused trials in a row).

## 4. Problems and cells (r0 proposal; open)

Held / second pair: the r2 pair (i.S0C0 held, c1d second) is the default. Its labels on this path are:
- i.S0C0 is three-turn, so its held reads REACH LINES and its answers are NOT READ;
- c1d is one-turn, so it is HELD BY STRUCTURE.
Cells: C0 (c1d alone on a fresh posed actor), C1 (as found), F (firing form = the held-silence admission
check, which is now IN the Brain's admit path, so F is the posed path as built). r2's (a), (b), L and P
are arm-side source variants with no posed counterpart built; they are not run here.

## 5. Sample size (P1)

- Measured SD: none on the posed path. No posed retention row exists (the arm fixture's spread does not
  transfer).
- Effect: counts lines only (R: zero refused trials on all seeds; L: the per-seed form of r2, at most one
  exception).
- Target: 8 seeds read, 8 reserve, as r2. The reserve is used only for r2 section 7's secondary interval,
  sized from C0 alone.
- Looks: one. Spending: none (no interim look). Futility: none (counts line). Cap: 16 seeds.

## 6. Open points for A and B

- Q1: gate 8. Either (i) the block waits for PORT-ADMIT-SHARED (build, red, confirm), or (ii) the second
  problem grows on its own actor with the held problem's units frozen and shared read-only, which tests a
  different question (held items under a neighbour's teaching, no shared admission). My lean is (i):
  (ii) is not the growth question.
- Q2: the pair. i.S0C0 + c1d mixes a REACHES LINES held read with a HELD BY STRUCTURE second problem. A
  fully three-turn pair would make every held read a reach read, but no registered three-turn pair
  shares no word (r2 section 4). Keep the r2 pair with the labels stated?
- Q3: whether this block replaces r2's posed-door cell P (report-only there) or runs beside the arm block.
