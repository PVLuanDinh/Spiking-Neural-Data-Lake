# D-1 pre-registration: new teaching for the standing percept problem (dated 2026-12-05)

STATUS: PRE-DATA, r4 CONFIRMED by reviewers A and B at 3a3d547d (low points folded in r4.1, section 12). Written before any T5 code exists and before any budget row for the percept problem is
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

**Unchanged.** Every taught problem keeps k_max = 3. No other problem id is exempt. The exemption is one named
module constant in growth_loop.py holding exactly `{"percept"}`, read only by `new_teaching`; a static red
fails if the set gains a second id or if any other function reads it (section 5, D1-R7).

**What still bounds growth (r2, reviewer B point 2).** Removing the lifetime cap makes lifetime BIRTHS
unlimited; it does not make the ACTIVE percept population unlimited. `NGSNN.fit` derives l_max from the
training rows (l_max = n_tr) and grows only while W has fewer rows than l_max, inherited units included, so
the active percept network stays capped near the training rows of one refit (buffer_cap minus the holdout,
under 1,000 at the default buffer_cap of 1000). Under this rule growth past that point is prune-and-regrow
churn: each event can admit up to its allowance (at most 60 units at a full buffer), pruning removes units
from the active network, and every birth row stays in the lake for good (about 64 floats per unit). Per
episode: the allowance and the whole-batch stop. Per unit: earn-your-place pruning at refit and the
commit-or-prune at the next sleep (section 4). Across problems: the retention check at every commit.
**Owed, separate decision (not taken here):** moving the active cap (buffer_cap, or how l_max is derived)
is what would let the active percept network grow toward the owner's scale target; it is named as owed and
goes to Luan as a scale question. Lake growth from churn (birth rows per turnover) is read in the OD-1
trace below.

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
4. A candidate still PENDING at a restart is restored as PENDING, exactly (design T5 red), including a
   candidate that has stayed PENDING across two or more sleeps. The birth sleep id and the pseq
   high-water mark live on the birth row, so PENDING state survives the watermark reinstall path (a unit
   born after the watermark is rebuilt from its birth row).
5. **Order at sleep k' (r2, reviewer A condition B).** The commit-or-prune of earlier candidates runs
   BEFORE the refit of sleep k'. The k' refit's fit and readout solve take in the same post-birth
   transitions that judge the earlier candidates, so judging after it would judge them on data that fit
   the network around them.
6. **Empty or tiny slice (r2, reviewer A condition C).** A verdict needs a post-birth slice of at least
   10 transitions: `heldout_prune`'s own window is n_val = max(8, 0.2 N) held-out rows plus at least 2
   training rows, so 10 is the smallest N at which it can judge at all (derived from the code, fixed here
   before data, not tuned). Below 10, and whenever `heldout_prune` returns its "too few rows" result
   (PruneResult(None, 0)), the candidate gets NO verdict: it stays PENDING, no `sleep_save` row is
   written, and its spend stays counted. "Too few rows" is never read as "kept".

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
| OC-R3 | a restart with PENDING candidates (one sleep old, and two sleeps old; born before and after the watermark) restores a different set or state | exact |
| OC-R4 | a planted order runs the k' refit before the prune of sleep k's candidates | refused |
| OC-R5 | a post-birth slice under 10 transitions, or heldout_prune's "too few rows", writes a verdict | no verdict, PENDING, spend counted |
| D1-R7 | static: the exemption set gains a second id, or a function other than new_teaching reads it | gate red |
| D1-R8 | restart, then refit: a teach row is written | no row (section 6, A) |
| D1-R9 | the same transition stream with and without restarts (throwaway homes; one restart, and two or more): the restarted run has more chances to open (boundary crossings), or more openings on a stream whose solved/unsolved reading is the same in both runs; planted case: a boundary crossed while SOLVED, a restart, the same boundary reached again while UNSOLVED | restarted <= uninterrupted in every case |
| D1-R9b | B's case: last opening at C = 9, a stale blob, 250 transitions unsaved, restart, 100 unsolved transitions | at most one event |
| D1-R9c | a restart followed by fewer than 60 buffered transitions opens an event | nothing opens |
| D1-R10 | the restart-mode opening row lacks the REPORT-ONLY label, mode, R or c0; or any rule reads them (static) | labelled; no reader |

Controls (design T5 row): prune-random at matched count must lose held-out retention to the earned prune;
a no-grace arm (commit at the birth sleep) as the comparison for #3423's cost. The OD-1 trace runs beside
them, report-only. T5's endpoint (held-out accuracy and committed units per seed vs T1) is T5's own row and
is not set here; T5's measuring runs queue for Luan's machine.

## 6. Restarts before r21 build step 11 (r2: reviewers A and B, one rule)

r21 3.3a item 12 makes the restart-surviving count and its same-next-boundary red REQUIRED before plan step
T2. They are not built: at hydration the engine sets C to the buffer length (`transitions_buffered =
len(self._buf_x)`, capped at buffer_cap), so a restart re-phases the grid. T2 + T3 write no budget rows, so
it did not matter there; under D-1 the grid places every budget, and both reviewers showed it can CREATE
budgets, not only lapse one: a hydrated C can read the latest boundary as freshly crossed (A), and a small
or empty buffer at restart drops C into the dense early grid (9, 12, 16, 21 ...), so a restarting process
would open more events per transition than one that does not (B; growth would then depend on restart
frequency, against P4b). The one rule, until step 11 lands:

A. **After a restart, a fixed spacing of 60, not the grid (r4, reviewer B).** r2 and r3 read the grid on a
   lower-bound count (C_d1). That was wrong: the grid is dense early (gaps 3, 4, 5 ...) and sparse late
   (gaps of 60), so any count BELOW the true one crosses MORE boundaries per transition while it is under
   262. B's example: last opening row at C = 9, 250 transitions while solved, a restart; over the next 100
   transitions C_d1 runs 9 -> 109 and crosses 8 boundaries while the true count runs 259 -> 359 and crosses
   2. r3's blob-saved count only narrows this to lagging saves (a hard kill, a crash, a swallowed save), and
   after one such lag every later save carries the lower count, so the excess persists. r2 and r3's rule is
   WITHDRAWN.
   **The rule, until step 11 lands.** A process is in RESTART MODE when r21 3.3 Rule B's unreadable-origin
   event fires (a hydrated buffer, or an earlier process's opening row in the ledger) or when the ledger
   holds any percept row at all. The test is read ONCE, at construction (the ledger fold), so the mode
   cannot flip mid-process: a first process that opens its own first episode stays on the grid. Once a home
   has grown, every later process on it uses restart mode until step 11; T5's runs on fresh throwaway homes
   use the grid, so T5's results describe grid-mode growth (disclosed). In restart mode the D-1 opening rule ignores the grid and any carried
   count: it reads R = transitions buffered since the restart (counted from 0 at construction), and opens
   at most one event per 60 transitions buffered since the restart or since the last event, the first at
   R >= 60, only while the problem reads unsolved, and still at most one event per refit (section 7 item 1).
   60 is the grid's largest gap (refit_holdout = min(60, n // 3)), derived, not tuned; in code the spacing
   is refit_holdout's cap itself (one constant read by both), so the two cannot differ. Since every gap of the uninterrupted grid is at most 60, each window of 60
   consecutive transitions contains at least one true boundary, and the windows are disjoint across events
   and across restarts, so a restarted process never crosses more boundaries than an uninterrupted one on
   the same stream; it may cross fewer (under-growth, disclosed: on a buffer under 180 the true gaps are
   below 60). At the restart R = 0, so the restart itself opens nothing (reviewer A's condition A), and no
   persisted count is needed (the r3 blob member is dropped; the hard-kill residual of r3 goes with it).
   **Opening rows** in restart mode record, labelled REPORT-ONLY: the mode, R, and c0 (the last opening
   row's count, a lower bound); no rule reads any of them. The open episode's unspent allowance lapses at the restart
   (r21 3.3a item 10).
   **Cost, disclosed.** A home that restarts more often than once per 60 buffered transitions never grows
   the percept problem. That is acceptable only because 6 C keeps the live brain at zero percept budget rows
   until GAP4 step 11 lands, which retires this interim rule.
B. **Departure named.** For the opening count only, this replaces r21 3.3a item 10's C := len(buffer) with
   the restart-mode spacing above. It is an interim rule that step 11 (a restart-surviving C and its
   same-next-boundary red) retires.
C. **Where it may run.** T5's code, and throwaway-home runs with restarts (D1-R8, D1-R9), may go ahead under
   A. **No percept budget row is written on the live brain's home until step 11 lands** (reviewer A): the
   live brain restarts, and A is under-growth there by construction. (The live brain is also still behind
   the legacy-migration hard stop: Luan's go and a brain_lake.bin backup first.)

## 7. Author readings (CONFIRMED by reviewers A and B on d80a13f6)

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

## 9. r2 change log (reviewer reads of d80a13f6, 2026-12-05)

- Reviewer A: CONFIRM with conditions A, B, C; the three author readings confirmed; the exemption made a
  static red. Folded: section 3 (D1-R7), section 4 items 4-6, section 5 (OC-R3 widened, OC-R4, OC-R5,
  D1-R7, D1-R8), section 6.
- Reviewer B: CHALLENGE 1 (restart frequency must not change growth): folded as section 6 A, reconciled with
  A's condition A into one rule, red D1-R9. CHALLENGE 2 (the active population is capped by NGSNN's
  l_max = n_tr, not unlimited): section 3 rewritten; moving the active cap named as a separate, owed
  decision for Luan.
- Reviewer A's C1 leftover (a lake read fault at construction left growth open) is fixed in code at
  176b3a9e with a brain-level red; not part of this record.

## 10. r3 change log (reviewer A on cd3dd67c)

- CONFIRM on 176b3a9e, conditions B and C, D1-R7 and the active-cap rewrite. Noted: a slice of 10 is
  judgeable, not powered; the prune-random control will show the noise.
- CHALLENGE on section 6 A, folded: (1) every restart dropped C_d1 back to c0, so a boundary crossed while
  solved (no row) could be crossed again; c0 now also takes C_d1 saved in the growth blob (a new optional blob
  member, same additive contract as the T3 members), and D1-R9 plants that case. (2) Opening rows record
  C_d1, red D1-R10.
- r3 confirmed by reviewer A at 397657da; the hard-kill residual added to section 6 A as a disclosure.

## 11. r4 change log (reviewer B on cd3dd67c, weighed against r3)

- B's CHALLENGE on section 6 A holds against r3 too: a lower-bound count crosses more of the dense early grid,
  and r3's blob-saved count only narrows the window to lagging saves, after which the deficit persists.
  Section 6 A is replaced by B's fix: in restart mode, one event per 60 transitions since the restart, first at
  60; no grid, no carried count, no blob member. Reviewer A withdrew the r3 CONFIRM on 6 A and agreed; r4
  follows A's four-point list: the rule above (unsolved only, one event per refit), the r3 blob member dropped
  and opening-row counts REPORT-ONLY (D1-R10 checks the label and that nothing reads them), reds D1-R9
  (crossings, or openings on matched solved readings), D1-R9b (B's case), D1-R9c (under 60 opens nothing),
  and the cost disclosure. Reviewer A's condition A and the r3 hard-kill residual are both covered.

## 12. r4.1 (both reviewers CONFIRM r4 at 3a3d547d; low points folded, no rule change)

- A: once a home has grown, restart mode holds on it until step 11; T5's fresh-home runs describe grid mode.
- B1: the restart-mode test is read once, at construction.
- B2: the spacing of 60 is refit_holdout's cap constant in code, not a second literal.

## 13. T5 as built (2026-12-05, PR 23; code, no data)

**O-C (section 4)** in growth/grower.py `commit_percept`, called at the start of every refit, before the fit:
- A sleep starts at the first `tick()` after an `observe()` (`_sleep_n`, never reused: a restart folds the
  ledger's highest birth sleep / verdict sleep). In the harness (observe, tick, 1:1) every refit is a new sleep;
  in the live brain several refits can share one sleep, and their candidates share its number.
- Each admitted unit is PENDING with its birth sleep (on the birth row, `birth_sleep`) and the process append
  count at birth. A later sleep judges the due candidates on the rows buffered after the latest of their births
  (`heldout_prune` with `eligible` = the candidates only; every other unit's removal is +inf). A restored
  PENDING candidate's mark is 0: only rows buffered after the restart count as post-birth.
- Under MIN_VERDICT_SLICE = 10 post-birth rows, `heldout_prune`'s own "too few rows", or a slice holding a
  category the model was never solved for: no verdict, still PENDING, no row.
- The refit's earn-your-place prune may not drop a PENDING candidate (`prune_unearned(protect=...)`).
- Rows, ledger-bound, in G6's A12 order: `sleep_mask_prepared` (sleep_mask_apply.prepare), one `sleep_save` per
  candidate {problem_id, unit_id, sleep_id, sleep_n, mask_digest, verdict}, `unit_retire` for the pruned (the
  apply), `sleep_mask_commit`. Restore reads a verdict only when its mask is committed (mask_committed). Disclosed:
  a crash after the retire rows and before the commit leaves those units retired (restart honours retirements)
  with uncommitted verdicts.
- `commit_percept` is the third writer of the live model (unit_label_gate `_MODEL_WRITERS`).
- Retention (design, Retention): `engine.retention_probe(kept ids) -> bool`; a breach prunes all due candidates.
  None today: the grower holds no other solved problem until T6 (vacuous, disclosed).
- Birth rows written before T5 carry no birth sleep and are read as committed. A bare engine (no ledger) keeps
  PENDING in memory only; its restore has nothing to restore it from.
- sleep_mask_apply's dormancy EXEMPT row is retired under its own retire condition (mask rows on the live sleep
  path); the module census declares it (tests/test_grower.py `_RECLASSIFIED_EXEMPT_TO_REACHABLE`).

**GAP4 step 5 (section 3)** in growth/growth_loop.py: `STANDING_PROBLEMS = {"percept"}`, read only by
`new_teaching`; a standing episode passes its allowance (`budget=`) and report fields; its first episode writes
the "open" row; the fold reads each teach row's allowance; taught problems keep k_max and may not pass a budget.
Dated P3 row in code: expires 2026-12-31 (no production caller until GAP4 step 10).

**Reds built:** OC-R1, OC-R2, OC-R3, OC-R4 (with its planted wrong order), OC-R5, the retention red, D1-R1,
D1-R1c, r21 red 5b-step5 (fold and lapse), D1-R7 (static, with its planted reader): tests/test_one_grower_t5_
commit.py.

**Not built in T5, owed:** the refit-side opening rule and budget pause (GAP4 steps 8 and 10: the pre-fit
predicate ask, turnover renewal at the refit, restart mode), so D1-R2..R6 and D1-R8..R10 wait on them; the
design's two controls (prune-random at matched count, no-grace) as measuring arms; T5's runs vs T1 (Luan's
machine). Fingerprints moved (candidates now wait a sleep), so every pinned percept fingerprint needs re-pinning
on Luan's machine with the T0/T1 re-pin already owed.

## 14. T5 review folds (reviewers A and B on 07cd0337)

- A C1 / B 1 (write-ahead): `commit_percept` now builds the kept W, b, beta and their digests aside, checks
  them against the journal, writes every row (prepared, sleep_save, retire, commit), and only then installs.
  `_refit` wraps the call: any exception closes growth (`growth_refused`) before Brain._sleep_tick's fault
  catch could leave it open. Red: a planted fault on the sleep_save write leaves model, ids, journal and
  pending unchanged, growth closed, and no further row written.
- B 2 (per-group slices): each birth-sleep group is judged on the rows after its own birth; one mask row
  covers every group judged at that sleep. Red: an older group with 23 post-birth rows gets its verdict while
  a newer group with 3 stays PENDING.
- A C2 (scale): restore finds committed verdicts in one pass over the rows (a set of committed
  (sleep_id, mask_digest) pairs), not one lake scan per verdict. Logged for journal piece 2's list of
  whole-lake walks.
- Noted for later, no rule change: pending age (sleeps since birth) is reported in the OD-1 trace; D1-R6
  (a prune refunds no spend) lands with GAP4 steps 8 and 10; retirements applied but uncommitted (a crash
  between the retire rows and the commit row) are disclosed beside G6's check_applied_mask for whoever
  wires R2's import.
- A F1 (folded): a closed grower (`growth_refused` set) writes no growth record (`growth_state_bytes` returns
  None; `Brain._flush_growth` skips the save). A commit that failed after its retire rows, or a refused
  restore, therefore leaves the last good record in place; its later rows are honoured at the next restart,
  so ledger and brain agree again with no repair row. Reds: a planted crash before the commit row, then a
  restart from the last good record installs without the retired units, growth open; a closed brain grower
  flushes nothing.
- Disclosed, both reviewers (narrow exceptions to section 4 item 5, bias toward pruning, so under-growth):
  (a) each birth group is judged with the other groups' units present (ineligible, not removed), so groups
  judged in one sleep do not see each other's verdicts, the same single-pass ceiling `prune_unearned`
  documents; (b) a group that waits past one sleep is judged partly on rows that an in-between refit has
  already used to fit newer units and solve the readout (the candidates' own input rows are untouched).

## 15. GAP4 steps 8 and 10 as built (2026-12-05, PR 23; code, no data)

Both live in `growth/grower.PerceptProblem` (the object that holds the engine, r21 1.3), installed as the engine's
admission slot by `install()`. The slot is OPT-IN: nothing in the Brain installs it, and `install()` refuses over
the brain's owner store (the live home) until GAP4 step 11 lands (section 6 C). Fingerprints of engines with no
slot are unchanged by steps 8 and 10 (the no-slot path only gained the per-refit record list).

**Step 8 (predicate half).** `percept_reading`: SOLVED iff the last trajectory row's accuracy is strictly above the
larger floor of the floors row with the same tick; UNSOLVED with no trajectory; UNMATCHED (OD-9 (b)) when no floors
row matches. The refit consults the existing growth gate first, then asks the slot at every refit that reaches the
floors append; either refusal takes the one measurement-only branch. The pre-fit ask goes through
`GrowthStop.should_grow_problem`. Per-refit records (step 7's instrument, built here): added, pruned (the T5 commit
included), cause, retained, replaced, n_tr, held. The Ledger refuses SOLVED rows for the standing problem (r21 1.2,
red 5d); STANDING_PROBLEMS' reader set widens to new_teaching plus those two writers (D1-R7 updated). The problem id
stays `percept` (r21 1.1 left the id string to the opening commit; section 3 (c) settles it).

**Step 10 (budget half), D-1 rule.** Grid mode / restart mode as in section 6 A (decided once, at the first pre-fit
ask: hydrated buffer, a restored model, or any percept row in the ledger). Opening rows via `new_teaching` carry
mode, `c_at_open` and `lapsed_unopened` (grid) or a `report_only` block {since_restart, c0_lower_bound} (restart).
The post-fit ask refuses a batch that would cross the remaining allowance, whole (cause "budget"); spend is written
for each admitted batch and a prune refunds nothing. RESTART_SPACING is `refit_holdout`'s cap read from the function.

**Reds built** (tests/test_standing_problem_pause.py): red 1, red 2, red 3 with its mutant, the OD-9 planted and
restored-engine reds, 5d, the records' planted red; D1-R2, red 5a, D1-R4 + D1-R5 (cumulative binding), the
planted-allowance refusal, D1-R6, D1-R8 + D1-R9c, D1-R9 (one and three restarts) + D1-R9b, D1-R10 (static), and the
live-brain guard.

**Owed, not built:** r21 step 9's flip-rate report and the red-3 pass over the existence block 18000-18016 (runs,
Luan's machine); step 7's starvation existence check, so the starvation-detector positive control and negative twin
(r21 4) are not built; OD-9 (d) (the floors tick as a blob member, r21 step 7, required before T2; built in section
16); step 11; the budget-binding search of r21 8.4.

## 16. Steps 8 and 10 review folds (reviewers A and B on 3ce3d80a; both CONFIRM, two fixes, two notes)

**A G1 (fixed): the step-11 guard is keyed on the lake.** `install()` refused any owner-store ledger, so a Brain in
a throwaway home could not install the slot, and the guard named the store kind, not the home. It now resolves the
owner store's lake file and runs THE shared guard (`assert_not_live_home`) on its directory; a LiveHomeRefused
becomes AdmissionRefused. An explicit-path Ledger is already refused on the live home at construction
(`_refuse_path`). Reds: a Brain on a throwaway home installs; an owner store on the live home refuses (the live home
pointed at the Brain's home); an explicit-path Ledger on the live home refuses.

**B note 1 (fixed): OD-9 (d), the floors tick rides in the blob.** `growth_state_bytes` writes the floors row's
own tick as an OPTIONAL member (`floors_tick`, same additive contract, no format bump). Restore stamps the floors
row with it when it names a restored trajectory tick; a member naming no trajectory tick is refused
(`floors_tick_refused` holds it, the member is not trusted, the save tick is used and OD-9 (b) applies, as for an
old blob). Reds: an off-refit save restores a matched pair, and restore then refit reads SOLVED or UNSOLVED, never
UNMATCHED; a planted floors tick is refused and reads UNMATCHED; the existing restored-engine red now runs on an old
blob (member stripped) and still takes (b). This lands before any restart-mode run.

**B note 4 (fixed): the restart report's c0 is read once.** `_decide_mode`'s one walk caches the last open's
`c_at_open` (`_c0`); the restart branch no longer walks the ledger per event. It is report only.

**B2 (disclosed, not moved): spend is written at the post ask, before labelling.** A batch that the slot admits is
spent before the units are labelled and journaled; a unit refused after that (label gate, or a later commit prune)
refunds nothing. The error direction is UNDER-growth within an episode (the allowance is used up by units that never
enter, or leave), never over-growth. Moving the spend after labelling would split the admission across two sites;
kept as built, named here for the T5 runs to read.

**A's lows (disclosed).** (a) The mode is decided at the first PRE-FIT ask, not at install: a percept row or a
restored model that appears before that ask turns restart mode on (conservative: restart mode opens no more than
grid mode). (b) The opening rule runs on refits whose growth gate is closed, so an episode can open and lapse with
zero spend; those rows are expected, not a fault. (c) `refit_records` is an unbounded in-memory list, and
`_decide_mode` plus the T5 fold walk the ledger rows: both go on piece 2's list (journal out of memory) with the
other row walks, and neither is acceptable at the millions-of-units scale as is.


### 16a. Second fold (reviewers A and B on f83b6e39; both CONFIRM; build changed, no test claim changed)

**The growth gate is read once per refit, before the T5 commit, and a closed gate skips the commit.** The consult
moved above `commit_percept` (after the refit's pure early returns, which read only the buffer, so a stateful gate
is still consulted exactly where it was); the commit and the measurement-only branch act on that one reading. Under
a closed gate due candidates stay PENDING and nothing in the substrate changes (T047: a closed gate freezes units,
measurement continues). When the gate reopens each birth group is judged on every buffered row since its birth.
**Causes of waiting** (disclosed): a closed gate; a refit that returns early (too few rows or one category), which
now also skips the commit; a slice under MIN_VERDICT_SLICE; a category the model was never solved for. A wait longer
than buffer_cap rows loses the oldest post-birth rows to eviction (the slice is capped by the buffer). Pending count
and pending age in sleeps ride in every per-refit record (`pending`, `pending_max_age`), the field the OD-1
per-turnover trace reads once it is built. A never-grown engine still ignores a closed gate. Reds: a closed gate
writes no commit rows and leaves the pending set unchanged while the age grows; the reopened gate judges full
post-birth slices; the never-grown rule holds. `test_growth_stop_wire`'s closed-gate claim passes unchanged.

**B low note (fixed).** The save carries the floors row whose tick is trajectory[-1]'s (the row `percept_reading`
reads), with an empty `floors_tick` when none matches; restore checks against trajectory[-1] only. Red: a floors row
with no trajectory row after the last refit still saves and restores a matched pair.

**THE BATTERY ON THIS BRANCH IS RED.** Traced by re-running at earlier commits (cloud machine, code only):
- `test_online_readout` delta margin (L1c section 2.0c, online > batch-only + 0.05 on seeds 0 and 1): seed 1 reads
  +0.043. Not T5 (identical before and after T5 on seeds 0-3; seed 4 moved +0.024 by a T5 prune, now gone under the
  closed-gate skip). It comes from c2418a74 (each refit seeded from (seed, batch id)). Seeds 0-5 at 0c99e9c8:
  +0.131 +0.128 +0.286 +0.162 +0.316 +0.259 (mean 0.214); at c2418a74: +0.243 +0.043 +0.295 +0.078 +0.240 +0.212
  (mean 0.185). Two seeds up, four down; one fixed-seed red now misses. Not loosened; owed a reviewer ruling.
- `test_memory_diagnostic`: rb6 is already red on the PR 18 base here (not this branch's). The writing-tap red is
  refused by T2's guard 2 before the diagnostic's own check runs; guard 2 runs against the in-memory journal, so a
  non-persisting engine does not avoid it. The two late-tap tests and the last-but-one causality cut come from
  c2418a74: their fixture relied on the refit at event 20 leaving W unchanged (it replayed the same candidate
  stream, the bug c2418a74 fixed); now every refit moves W (late offsets 4-19 all move it), and a mutated last
  event no longer reaches the final W. The fixture changes are owed a reviewer ruling, not chosen here.
No battery or certification on this branch until these pass.

*Dated 2026-12-05 (reviewer A on 3f3bacb3):* `test_memory_diagnostic::test_rb6_through_replay_reads_both_learners_as_the_design_probes_did`
fails at merge base 304b40f3 ON THE CLOUD MACHINE ONLY: it passes in full on the owner's machine at the landing head
c4e693c0 (88 passed), which differs from 304b40f3 only in test_grower. *Corrected 2026-12-05:* an ENVIRONMENT red of
the cloud machine (assertion on the e1 / e1-0 readings: cloud 0.589 / 0.7362 against pinned 0.5551 / 0.5519), not a
base red; it is not this branch's and is not touched on PR 23. Guard 2 digests each row's W and b only, so a write to the
grower's readout (beta) is invisible to it and still reaches the diagnostic's own tap check.

*Dated 2026-12-05, written before the change is run (reviewers A and B agree on the writing tap):* the writing-tap red
splits in two. (a) The W-writing tap (`_writing_tap`, 1e-3 on the incumbent's W[0, 0]) is now refused by T2's guard
2 at the next admission: `test_the_tap_is_read_only_and_a_writing_tap_is_not` asserts that refusal, guard 2 named as
the first catcher (the claim "a writing tap never passes" holds more strictly). (b) `check_tap_read_only`'s own red
plants a write guard 2 does not digest: a new fault `_writing_beta_tap` adds 1e-3 to the incumbent's beta[0, 0] at
the tap, declared in GRADIENT_CLAIM like `_corrupt_w`. The frozen G1C text (g1c-carried-state.md, Transport: "a
writing tap must change R-b8's equality") names no element, so no pre-data note is owed there; W[0, 0] is named
only in code. pool_selection.FAULTS keeps `writing_tap` (no campaign job runs it; one that did would now stop on
guard 2).


*Dated 2026-12-05 ~05:05Z, results of the three rulings above (cloud machine, code only):*
- **Writing tap (b) is not reachable through beta.** The beta[0, 0] tap was built and run before commit: it changes
  none of GROWER_KEYS, because arm (a)'s outputs read the grower's rates (W, b), not its beta, and the next refit
  re-solves beta. The beta fault was withdrawn (not committed). Every write that reaches arm (a) between refits is
  to W or b, which guard 2 digests, so on this fixture `check_tap_read_only`'s own red is DORMANT behind guard 2.
  Committed: the test asserts guard 2's refusal of the W-writing tap; its `check_tap_read_only` line stays red
  until the reviewers choose between a P3 dormancy row for the diagnostic's red and another plant.
- **Late taps (built):** the test derives late from the replay's own refit schedule (the largest offset with no
  refit in (b, b + late], 3 on this fixture, refits at events 12, 16, 20, ...) and asserts the gap is refit-free;
  claims unchanged; both pass.
- **Cut 47 bound is not derivable as stated.** The final refit is at event 48, after every event's transition is
  buffered, so "a cut after the last event buffered before the final refit" refuses nothing here. Measured: a
  mutated suffix from cut c changes the final W for c in {40, 41, 44} and not for {42, 43, 45, 46, 47} — not
  monotone in c, so it depends on the drawn mutation (seed + cut), not on buffering. Not built; back to reviewers.
- **L1c Amendment 4:** seed 1001 missed (section 6 of l1c-online-readout.md); the claim goes to the owner.

*Dated 2026-12-05 ~05:03Z, the reviewers' agreed rules, written before the changes run:*
- **Writing tap:** `check_tap_read_only`'s own red plants a write to the grower's BUFFERED INPUT
  (`_writing_input_tap`: `_buf_x[-1][0] += 1e-3` at b, declared in GRADIENT_CLAIM as `_corrupt_buffer`). The next
  refit fits on the changed row and journals its rows as admitted, so guard 2 stays quiet while the outputs move
  (scratch probe: fingerprint and refits change). The W-writing tap keeps its test as guard 2's refusal. No P3 row.
- **Cut 47:** `check_transport_causality` records per cut whether the mutated stream's final W fingerprint differs
  from the honest one; a cut where it does not is "did not reach" and counts toward neither the pass nor the
  leaky-tap red. A REGISTERED call (`registered=True`, the instrument's own 24/32/40) refuses a cut that does not
  reach (checked before any data). The "last event but one" test now asserts 47 did not reach on this fixture; it
  reached before c2418a74 (refits replayed one candidate stream), which is history, not a claim.

## 17. The starvation existence check and its two controls (r21 3.3, section 10 row 10; method condition 2), built 2026-12-05

`grower.starvation_seen(refit_records)`: True iff some refit of the run was refused for the budget on an
engine with no retained model at a recorded n of `STARVATION_N` or more (180, derived as the smallest n at
which `refit_holdout` reaches its cap). One source change: the per-refit record gains `n` (the buffer
size at the refit); the check needs the recorded n, and `n_tr` cannot give it back exactly (n = 179 and
n = 180 both leave 120 training rows). An instrument: no rule reads it.
- Positive control: a never-grown engine whose planted allowance (0.5) refuses every refit reads "not
  seen" while every refusal is below n = 180 and "seen" once driven past it.
- Negative twin: an engine that grew a model under the real allowance, then the same planted refusal: it
  meets budget refusals at n >= 180 with a retained model and reads "not seen"; flipping that one field
  on its record reads "seen", and n = 179 reads "not seen".
Both pass in the cloud (tests/test_standing_problem_pause.py). **No registered run has been read for
starvation.** That read (per registered seed and condition, on the step 10 engine, and once on a hydrated
full buffer before T2) belongs with step 9's runs on Luan's machine. Disposition if seen stays r21's: the
budget half is held for engines with no retained model and the state-keyed form goes to the panel.

## 18. GAP4 step 11 (a restart-surviving C): the settled rule and the build lines (2026-12-05; built, see 18a)

Waits on the read-only refusal count from a copy of the real lake (tool:
`gap4_step11_refusal_count_1205.py`, same folder; reviewers A and B, 18:37Z). Nothing below is code.

**Measured so far (code reading and the step 7a test, no real lake).** The boot pass is the strict
whole-history scan (`scan_learner_events(strict=True)` over every episode; it refuses to omit kinds or
sessions), so today the fold sees the start of history. Step 7a: fold total = live count on a
refusal-free stream; after an unclean stop the fold runs below the live count by the unflushed tail.
`stale_proto` depends on what the booting process holds (n_units, current_session), so the fold total
is not a pure function of the journal (B).

**The rule (A and B, settled 18:40Z to 18:41Z).**
1. C at a boot = the corrected count of the last resync row + the pairs folded from percept events AFTER
   that row's key; with no resync row, the fold's total over the whole history.
2. Detection at every boot: C as read below the C on the last opening row = the journal lost a tail. That
   process runs in restart mode (the confirmed 60-spacing) and writes ONE resync row: the corrected count
   (the larger of the two) and the key of the last percept event the fold saw (session + sequence
   number). A kill before the row is written is harmless: the next boot detects again.
3. Later boots read from the resync row, so C never goes down and grid mode returns at the next clean
   boot. Refusals before the key are absorbed by the corrected count; a refusal after the key makes C
   unreadable (restart mode).
4. A's pins: a resync key that is not found in the journal = unreadable: restart mode and a NEW resync
   row, never a count from the start. A pair that straddles the key (the event at the key and the first
   event after it) is counted ONCE: it belongs to the events after the key, and the corrected count
   holds only pairs whose later event is at or before the key. The red plants exactly that pair.
   Wording (B): when the opening row's C was the larger of the two, the corrected count is "C as of the
   key", a carried number, not a count of pairs found in the journal. Build note (B): the fold reads the
   key event itself as the first half of the straddling pair and counts no pair that ENDS at the key.
5. The mode (grid or restart), the starting C and the reason for a fallback are decided once, at
   construction of the slot's first ask, written on a row, and never change inside a process (A).
6. In grid mode after a restart: every boundary C has already reached is behind the process; the one the
   last opening row sits on is the running episode (allowance and spend folded from the ledger); any
   later one counts as used up.


**Folds after the confirmation of this section (A and B, 18:46Z).**
- Rule 3a (A's fix, signed by B 18:47Z; the count form settled by both 18:48Z). With no resync row C is
  the whole-history fold, so one old refusal anywhere would make C unreadable at every boot with nothing
  writing a resync row: restart mode for good. So EVERY unreadable boot writes a resync row, in restart
  mode, whatever made it unreadable (at most one per boot); the next clean boot reads from it.
  Corrected count, B's preferred form with A's pins, the form to BUILD:
  corrected = max(the C on the last opening row; C as read at this boot + 2 per refused event AFTER the
  last resync key), where C as read = the last corrected count + the pairs folded after its key (with no
  resync row: the whole-history fold and every refusal in it). Never the fold alone: a refusal only
  removes pairs, so the fold is at or below the true count, and one refused event breaks at most the
  pair before it and the pair after it. Over-counting is the safe side: a C too high passes over
  boundaries (each a growth episode the brain never gets) and can never mint one; this closes the
  residual for the refusal case, which stays open only for a lost tail. Pin 1 (A): only refusals after
  the last key count; those before it are already absorbed, else each new resync adds 2 again per old
  refusal and C drifts upward. Red: two resyncs in a row with one old refusal add its 2 once. Pin 2 (A):
  the resync row records how many boundaries the correction passed over; if a long refused stretch
  makes that large, the tighter count is allowed (a run of k refused events in a row breaks k + 1 pairs,
  not 2k). The refusal-count tool's reading line says "a refusal means the first boot resyncs", not "the
  fold cannot be the home".
- The `percept_resync` row lives on the standing problem's ledger (confirmed by both), on these
  conditions: its record class is declared where the kind is introduced, as POLICIES requires (IMMORTAL
  recommended by B: later boots count from it); at most ONE resync row per boot (A); a red that every
  existing fold and every strict reader of that ledger knows or ignores the new kind BEFORE the first row
  can exist (both); an older build meeting this kind is a one-way door, stated here (B): once a home
  holds a resync row, a build from before this step must not be booted on it; the first write on the live
  home belongs in Luan's single live-restart ask (not reachable today: `install()` refuses the live
  owner store).
- Starvation check (section 17), condition before any registered read (A): each read also reports how
  many refits were eligible (recorded n >= 180, no retained model); zero eligible reads NOT EXERCISED,
  never "not seen". Built as `grower.starvation_reading`. The new `n` field against the fingerprints is
  owed on Luan's machine.

**Disclosed residual (A, B agrees).** A lost tail holding only a boundary crossed while SOLVED leaves no
row, so that boundary can be crossed once more.
**Losing positions, recorded.** A: C = max(fold total, last opening row's C) with grid mode continuing.
B alone: a fold total below the last opening row's C = permanent restart mode after one unclean stop.
**Fallback** if the resync row proves too much for this step: B's rule alone, stated, with the share of
boots per mode reported. **Option (B, not a condition):** opening rows carry the same two fields, so
every opening is a sync point; a ledger field, back to A and B before building.

**Build lines.** `hydrate_transitions` returns the total and, per admitted pair, its later event's key,
and takes an optional "count after this key" argument; `restore_transitions` sets C and a readable flag;
`PerceptProblem` decides the mode once, folds the running episode, writes the resync row (a new
`percept_resync` kind on the standing problem's ledger, conditions in the folds above);
C stays out of `state()`; no brain.py edit; `install()` keeps refusing the live owner store.
**Reds, own commit:** same-next-boundary against an uninterrupted twin with refusals == {} as its own
control; tail lost with the opening row durable: the hard-killed twin opens no more episodes than the
uninterrupted one; kill, restart, clean restart: the third process is in grid mode and no boundary is
opened twice; the same with the kill also leaving a hindsight refusal; a missing resync key; the
straddling pair; the old-blob lapse; the hydrated OD-9 variant at engine level.
**Owed, dated 2026-12-05:** when a boot stops walking the whole history (bounded boot PR 20, checkpoint
boot PR 42), the fold must know whether its events start at the start of history or at a resync key and
read unreadable otherwise; the window it is given must INCLUDE the key event (the first half of the
straddling pair); the count since the key becomes a checkpoint member, with a red that a
checkpointed boot gives the same C as a full walk.
**Not in scope:** any percept budget row on the live home (Luan's own yes), fingerprints.
An uncommitted first draft (plain fold total, no resync row) is set aside at
/mnt/project-files/g3/gap4-step11-WIP-not-reviewed.patch; it is not this rule.

## 18a. Step 11 as built (2026-12-05 ~19:10Z; for reviewers A and B)

**The measure-first count, read NOT EXERCISED.** The tool (r2, at ccb72b5e) ran on the read-only copy of
the real lake (3,456,242,033 bytes, sha256 prefix 695d01cfd0f3ae2c, unchanged by the run): 7,998,985
frames, no torn tail, learner events sleep 119,917 and turn 3,421, ZERO percept events, no scan refusal.
With no percept event the fold starts at C = 0 by construction, so "refuses nothing" says nothing about
real percept history: the reading is NOT EXERCISED, not "no refusals". Under rule 3a a refusal does not
change the home, so the build went ahead (A and B, no objection, 18:55Z).
**Owed, dated 2026-12-05:** repeat the count when the live home first holds percept events.

**Built.**
- `hydrate_transitions(..., after=None)` also returns `total` (every admitted pair), `key` ([session, seq]
  of the last percept event that passed its own checks) and `since` = {pairs, refused} over the events
  after the key `after`, or None when that key is not in the events. A pair belongs to its later event,
  so the straddling pair is counted after the key, once. `refused` counts refused percept events (the
  rows a session-level witness conflict refuses are counted as rows; a repeated id or a sequence
  regression counts as one event and breaks no pair).
- `restore_transitions` reads the last `percept_resync` row from the engine's ledger (bound before this
  pass by `Brain._make_neuro`; no brain.py edit) and sets C AS READ = that row's corrected count + the
  pairs after its key (no row: the whole-history fold). `transition_origin` holds what was read; it is
  kept out of `state()`. CLAIM CHANGED: step 3b pinned C after hydration to the capped buffer length;
  three tests that pinned it now pin the pair count and say so.
- `PerceptProblem._decide_mode`, once, at the first pre-fit ask: a first process is grid; a readable boot
  (key found, no refused event after it, C as read not below the C on the last opening row that carries
  one) is grid from C as read, with rule 6 (boundaries reached at boot are behind; the running episode's
  allowance and spend come from the ledger; `resumed_at_c` on the next opening row); an unreadable boot
  is restart mode and writes ONE `percept_resync` row {corrected, key, reason, c_read, c_last_open,
  refused_after_key, boundaries_passed, tick} through `Ledger.record_event`.
  corrected = max(C on the last opening row, C as read + 2 x refused events after the key).
- `RESYNC_KIND` is declared in neurogenesis_engine.py with its record class: a row on GoalStore's
  _T_GOAL class, IMMORTAL, no new lake tag; the one-way door is stated there.
- `install()` still refuses the live owner store. Nothing ran on or wrote a real lake.

**Choices this build made that the rule did not fix (for the reviewers to rule).**
1. A resync key not found: C as read = the last corrected count alone (no pair can be counted after a
   key that is not there), so corrected = max(last opening row's C, last corrected count). This can run
   BELOW the true count (the unsafe side: a boundary crossed while SOLVED can be crossed once more, the
   disclosed residual's kind). The alternative, adding the whole fold total, over-counts by the whole
   history before the key. Left as the lower form, flagged.
2. A restart with NO fold at all (hydration did not run or raised) is restart mode with NO resync row:
   nothing was read, and a row with a null key would make the next boot count the whole history on top
   of the corrected count.
3. The tighter k + 1 count for a run of refused events is NOT built (pin 2 allows it; 2 per event is the
   form in code).
4. "C on the last opening row" = the last opening row that CARRIES a C (restart-mode rows carry none).
5. A clean restart runs one pair behind the uninterrupted twin (the pair that would join the two
   processes is never formed: a session's first percept has no predecessor). Same boundaries opened in
   the test; the offset is one per restart and is on the late side.

**Reds (tests/test_gap4_step11_resync.py, 9, fixture ledger, reading held UNSOLVED):** clean restart
opens the same boundaries as the uninterrupted twin with refusals == {} as its control; a restart inside
an episode keeps its allowance and spend; a lost tail under a durable opening row resyncs once and never
opens more than the twin; kill, restart, clean restart is back on the grid with no boundary opened twice;
a refusal after the key adds 2 once and is absorbed at the next boot; a missing key never counts from the
start; the straddling pair; every fold of the ledger ignores a resync row; no row for a first process or
a restart with no fold.
**Not built / owed:** the old-blob lapse red and the hydrated OD-9 variant at engine level named in the
build lines; the windowed-boot line (PR 20 / PR 42); the fingerprints.
**Found, not from this build:** `test_restart_hydrated_buffer_and_next_refit_equal_the_uninterrupted_twin`
(tests/test_r2_p3_percept_transitions.py) fails in the cloud with and without this change.

## 18b. Step 11 folds after the reviewers' read of 94060427 (A and B, 19:09Z to 19:14Z)

Both confirmed the build against the settled rule; choices 2 to 5 of 18a stand as built. Changed:
1. **Key not found (choice 1, settled after three rounds).** Each resync row also records the fold's
   whole total (`fold_total`) and whole refused-event count (`fold_refused`) when it is written. With the
   key missing: corrected = the largest of (the last opening row's C; the last corrected count; the last
   corrected count + (fold total now - that row's recorded total) + 2 per refused event beyond that row's
   recorded count). That is the last corrected count plus the journal's growth since that row, the count
   a found key would have given; the same at every boot; from the last row alone; no refusal counted
   twice. A's pin, narrowed: never the start count alone. If the total now is BELOW the recorded total
   the journal lost data: the form holds at the last corrected count, the pairs after the lost key are
   an unrecoverable under-count, and the row says so (`journal_lost_pairs`, both totals on it).
   Losing positions: A's bare largest-of-three, B's additive form, B's sum over all resync rows.
   18a's choice 1 (the lower form) is REPLACED by this.
2. **No usable key, no row (A; B yes).** A fold in which no percept event passed its checks has no key:
   restart mode, no resync row (a row with a null key would make the next boot count the whole history
   on top). Red: such a home boots twice, C does not move.
3. **Trailing refused events (B, A's refinement).** The row stores how many refused events trail its own
   key (`refused_trailing`). At a later boot those are not counted again, whether or not the key has
   moved on: a boot with no refused event beyond them is READABLE (grid mode, no row, C unmoved). Red:
   two idle boots in a row, then the key moving on, then one refusal more.
4. **The superseded claim, dated 2026-12-05.** GAP4 build step 3b's line "restore_transitions sets C to
   the hydrated buffer length" is superseded by r21-FROZEN 3.3a item 12 and build order step 11 (a
   restart-surviving C: the count an uninterrupted process would hold). The four tests that pinned the
   capped length (three in tests/test_gap4_append_counter.py, one in tests/test_gap4_fold_count.py) now
   pin the pair count and name this section.
Confirmed by A and B at ea42ddf7 (19:28Z), item 3's wider subtraction included. Two lines added with
the confirmation: (A) if one of the trailing refused events later PASSES its checks, the count runs a
few pairs high, the safe side. (B) Resync rows written by the earlier build b58e9f10 lack `fold_total` /
`fold_refused`, and the key-missing branch would fail on them; no home holds such a row, since
`install()` still refuses the live store and that build never ran outside fixtures.
Still owed on step 11 (A's list): the old-blob red, the hydrated OD-9 variant, the checkpoint member for
windowed boots, the fingerprints on Luan's machine, and Luan's own yes before any first write on the
live lake.
**Owed, dated 2026-12-05:** (i) a closed form for the boundary counter before scale (it walks one step
per boundary from zero after a resync); (ii) the tighter k + 1 count, to be built at the first resync row
with boundaries_passed >= 2; (iii) `test_restart_hydrated_buffer_and_next_refit_equal_the_uninterrupted_twin`
(K1g twin, tests/test_r2_p3_percept_transitions.py) is red in the cloud with and without step 11: it goes
to its owner (the R2 instrument's thread) with a check on Luan's machine; not skipped, not re-pinned here.
Tests: tests/test_gap4_step11_resync.py now holds 13.

*Dated 2026-12-11 (reviewers A and B, relayed; G3 runners thread):* the writing-input tap red was found DORMANT
behind the causality assert: `ng_snn.marginal_holdout` picks by recency, so the newest buffered row (where the
05:03Z plant writes) is always in the next refit's held-out slice and the write never reaches a fit. The plant is
kept; `check_tap_read_only` now judges a byte digest of the grower's buffer and reports the downstream keys beside
it (memory-diagnostic-causality-red-DESIGN-1211.md sec 8). The causality red is fixed in the same note (secs 3, 6).

**Dated line 2026-12-23 (reviewers A and B; owner G3): CLOSED as a pre-registration.** The code it registers is built. No
counted read was taken under it. The reads it still names (step 9's flip-rate report, the red-3 pass over 18000-18016 and
the starvation read with its section 18 condition) are carried by GAP4's list, docs/handoff/gap4/README.md, "Owed reads".
