# D-1 pre-registration: new teaching for the standing percept problem (dated 2026-12-05)

STATUS: PRE-DATA. Written before any T5 code exists and before any budget row for the percept problem is
written in any home, throwaway or live. Nothing here has been run; no data has been read for it. For a
confirming read by cloud reviewers A and B before T5 runs (design T5 row: "D-1 pre-registered").
Branch claude/project-thread-sc86l2 (draft PR 23, UNCERTIFIED, not to merge). No certification record.

Sources read for this record: the one-grower design (docs/handoff/ONE-GROWER-DESIGN-1016.md on PR 21, the
D-1 line and the T5 row); GAP4 PREREG r21 (docs/handoff/gap4/ on PR 18) sections 3.3, 3.3a items 1-12,
3.4; growth/ng_snn.py `refit_holdout`, `episode_boundary`; growth/growth_loop.py `Ledger.new_teaching`;
growth/growth_stop.py `should_grow_problem`; growth/neurogenesis_engine.py `transitions_buffered`; the
owner-ruling write-up /mnt/project-files/g3/ONE-GROWER-RULINGS-1205.md (sections O-C and D-1).

## 1. The owner's ruling (verbatim)

Luan, 2026-12-05 02:43Z, in reply to the coordinator's question whether "I approve all as recommended"
also covered O-C and D-1:

> "All as recommended cover drawing percept candidates as sleep and counting new teaching on the existing
> episode with no lifetime cap"

What was recommended (ONE-GROWER-RULINGS-1205.md): O-C "Yes (draw at sleep k, judge at sleep k+1)"; D-1
option A, "Use GAP4's episode-boundary grid: each boundary is new teaching", and "the percept problem
renews at every boundary without that cap". This record writes those two answers down as rules. It adds
no value the ruling does not carry; where a mechanical detail is needed and neither the ruling nor r21
fixes it, it is marked AUTHOR READING and put to the reviewers (section 7).

## 2. The rule: what "new teaching" is for the percept problem

Scope: the one standing problem, problem id `percept` (growth/grower.py `PERCEPT_PROBLEM`). Taught problems
are not touched by anything in this record.

1. **The counter.** C = `NeurogenesisSelfImprove.transitions_buffered`, the count of transitions actually
   buffered (incremented at the append; r21 3.3a item 1). Not `observed`.
2. **The grid.** Boundaries B(k) = `ng_snn.episode_boundary(k, buffer_cap)`: 9, 12, 16, 21, 28, 37, 49, 65,
   86, 114, 152, 202, 262, then every 60 (r21 3.3a item 8; holds for buffer_cap >= 180; the engine default
   is 1000). A pure function of C and the cap.
3. **A new-teaching event.** The percept problem receives new teaching at the FIRST REFIT AT OR AFTER a
   boundary, read with that refit's pre-fit predicate (r21 3.3a item 2). The refit runs inside the sleep
   tick (`_sleep_tick -> neuro.tick() -> _refit`), so every event is read at a sleep.
4. **Solved boundaries draw nothing.** Turnovers are counted whether the predicate reads solved or not
   (r21 3.3); a boundary read while the predicate reads SOLVED opens no episode and writes no row (r21
   red 5a). The predicate is r21 section 1 as it stands (held-out accuracy > max(majority, persistence);
   no margin in the first build, r21 1.4 / OD-7). This record does not change it.
5. **One fresh budget per event.** An event opens one episode and draws one fresh budget through
   `Ledger.new_teaching("percept")`. The allowance is `refit_holdout(n)` at the opening refit's n (r21
   3.3a item 3; at most 60 units), written into the opening row together with C at opening (r21 3.9).
6. **Spend.** The allowance binds on cumulative episode spend (r21 3.3a item 4) through
   `GrowthStop.should_grow_problem`: a batch that would cross it is refused whole. Spend counts candidate
   units admitted (birth rows written). A candidate pruned at its commit sleep does NOT refund spend.
7. **Lapse.** Unspent allowance lapses at the next boundary; nothing carries over (r21 3.3a item 5).
8. **This names r21 3.3a item 6(b).** r21 says a paused episode retrying at the next unsolved turnover
   "is neither sleep nor teaching unless a turnover is read as new teaching for a standing problem; that
   reading must be named". The owner's ruling names it: **a grid boundary crossed while unsolved IS new
   teaching for the standing percept problem** (P4d 578-579's "retry after ... new teaching").

## 3. The rule change: no lifetime cap for the percept problem (owner ruling)

**Before.** G3 2.6 / O2: at most K = 3 fresh budgets per problem lifetime, enforced in one place,
`Ledger.new_teaching` (growth_loop.py `k_max: int = 3  # (O2)`; raises at the fourth draw). r21 3.4 / OD-1
exempted "the standing family" from k_max only "for builds on throwaway homes", by the orchestrator's
decision row D-720a, whose authority (D-680) r21 itself tags HYPOTHESIS in scope.

**After (this record, owner ruling 2026-12-05).** The standing percept problem has **no lifetime cap**:
`new_teaching("percept")` draws a fresh budget at every event of section 2, without limit, on every home,
the live lake included (the live lake follows from O-B, ruled 01:19Z the same day). This is a change to an
owner-tagged value (O2) for one problem, made by the owner. It replaces D-720a's throwaway-home exemption
with the owner's own word; D-720a's HYPOTHESIS tag on scope is moot for this problem.

**Unchanged.** Every taught problem keeps k_max = 3. No other problem id is exempt. The exemption is a named
constant set holding the one id, not a parameter.

**What still bounds growth.** Per episode: the allowance (at most 60 units per boundary at a full buffer)
and the whole-batch stop. Per unit: earn-your-place pruning at refit and the commit-or-prune at the next
sleep (section 4). Across problems: the retention check at every commit (design, Retention). There is no
ceiling on lifetime units, which is the owner's stated target (millions to billions of neurons).

**Consequences named.** (a) r21 3.4's option (c), "a derived bound", is no longer owed as a lifetime bound:
the owner ruled the cap out. (b) r21 3.4's per-turnover unit trace (OD-1, retained / added / pruned /
birth rows per turnover) stays owed, REPORT-ONLY, triggering nothing, and runs on the gated engine at T5
(it is the natural read-out of this rule). (c) The provisional problem id `percept` (record
one-grower-t2t3-admission-1205.md section 6; grower.py comment) is SETTLED: its only open question was that
K = 3 would stop percept growth for good. One standing id, `percept`, stays. The PROVISIONAL comment is
removed in the T5 commit that builds this rule.

## 4. O-C: candidates drawn at sleep, judged at a later sleep (owner ruling)

Owner rule #3423 (as the design quotes it): a unit is committed or pruned only by a sleep that did not
birth it, on data that did not fit it. Under O-C, for the percept problem:

1. At sleep k the refit draws the candidates (NGSNN.fit on the buffer = the wake journal before sleep k),
   and the admission of T2 + T3 labels, tickets and journals them write-ahead. Each birth row carries the
   birth sleep id and the fit's high-water `pseq` (new fields, T5).
2. Between sleeps the candidates are active but unjudged (grace); they are scored live on the following
   wake percepts (none of which entered their fit).
3. At the next sleep k' > k, `candidate_lifecycle.heldout_prune` runs on the post-birth slice only
   (transitions with pseq above the birth high-water mark) and writes one `sleep_save` row per candidate,
   `{sleep_id, mask_digest, verdict: kept|pruned}` (the first `sleep_save` writer in src). A pruned unit
   leaves the active network through a `unit_retire` row; its birth row stays (P4d).
4. A candidate still PENDING at a restart is restored as PENDING, exactly (design T5 red).

## 5. Reachable reds (P8 item 1) and controls

Each red is a test that goes red on a planted violation and green on the rule; all run on throwaway homes.

| # | Red | Green |
|---|-----|-------|
| D1-R1 | the percept problem draws a 4th and a 50th budget (base raises at the 4th) | draws succeed, one `teach` row each |
| D1-R1c | control: a taught problem still refused at its 4th draw | LedgerError, no row |
| D1-R2 | drive C across B(k) unsolved: no `teach` row, or two rows from two refits in one episode | exactly one opening row with allowance = refit_holdout(n) and C at opening |
| D1-R3 | a boundary read while SOLVED writes a row (r21 red 5a) | no row |
| D1-R4 | unspent allowance carried into the next episode | next allowance = refit_holdout(n) alone |
| D1-R5 | a batch crossing the allowance is admitted | refused whole (should_grow_problem) |
| D1-R6 | a pruned candidate refunds spend | spend unchanged by the prune |
| OC-R1 | a candidate committed or pruned by its own birth sleep | refused |
| OC-R2 | a candidate judged on a slice containing pseq <= its birth high-water mark | refused |
| OC-R3 | a restart with PENDING candidates restores a different set or state | exact |

Controls (design T5 row): prune-random at matched count must lose held-out retention to the earned prune;
a no-grace arm (commit at the birth sleep) as the comparison for #3423's cost. The OD-1 trace runs beside
them, report-only. T5's endpoint (held-out accuracy and committed units per seed vs T1) is T5's own row and
is not set here; T5's measuring runs queue for Luan's machine.

## 6. Prerequisite named: the restart-surviving C (r21 build step 11)

r21 3.3a item 12 makes the restart-surviving count and its same-next-boundary red REQUIRED before plan step
T2. They are not built: at hydration the engine sets C to the buffer length
(neurogenesis_engine.py, `transitions_buffered = len(self._buf_x)`), so a restart re-phases the grid. T2 + T3
were built without it; that is harmless there, because T2 + T3 write no budget rows. Under D-1 the grid
places every budget, so **step 11 must land before the first percept budget row on any home that
restarts**. Until it lands, r21's lapse fallback (3.3a item 10) applies at the first slot-reaching refit of
a restarted process: the open episode lapses and counting restarts from the buffer. This is disclosed, not
fixed here; the reviewers are asked whether T5 may land with the lapse fallback only (it starves growth on
a home that restarts more often than once per turnover, r21 3.3a item 12 "not verified").

## 7. Author readings put to the reviewers (not ruled by the owner, not fixed by r21)

1. **Several boundaries between two refits.** At a small buffer (9, 12, 16, 21 ...) one wake can cross
   more than one boundary before the next refit. Reading: one event per refit at most; the boundaries
   skipped inside one inter-refit gap open no episode and are counted as lapsed in the opening row. The
   alternative (one draw per boundary crossed, all opened at the same refit) would stack allowances, which
   r21 3.3a item 5 exists to prevent.
2. **Spend = admitted candidates, no refund on prune** (section 2 item 6). The alternative (spend = units
   committed) would let a problem that never commits draw unbounded candidates inside one episode.
3. **Where the exemption lives.** One named module constant in growth_loop.py next to k_max, holding
   `{"percept"}`, read only by `new_teaching`.

## 8. What this record does not do

It runs nothing, writes no lake row, changes no frozen text other than naming the rule change of section 3,
and decides nothing about the legacy migration (still a hard stop: Luan's go and a brain_lake.bin backup
first) or about which reservoir. G3 2.6 / O2 is amended for the percept problem only, by the owner's ruling
quoted in section 1; a dated note in the G3 file pointing here is owed with the T5 commit.
