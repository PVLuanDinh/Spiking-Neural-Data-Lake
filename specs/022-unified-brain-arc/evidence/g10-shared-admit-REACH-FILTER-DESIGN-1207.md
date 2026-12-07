# SHARED-ADMIT REACH FILTER: skip a solved actor's staged read only on a proof (DESIGN r1, 2026-12-07; r0 CONFIRMED for r1 by A+B 09:18Z, folds in sec 9)

Owner: G3 (PR 23). Draft only; nothing is built until A+B confirm. First-use item 3 of the shared-admit
row (g10-shared-admit-DESIGN-1207.md sec 7, Q1 answer in sec 9): owed before any large-population run.
Code read at 8aace25d.

## 1. What step 3 costs today, and what it reads

`Brain._g9_shared_admit_judge` re-reads EVERY solved actor on the staged objects: its held items (a plain
actor) or its composite probe, plus its held_out.v1 record, live and staged. Each held read is a full
`_effect` on a reset reservoir fork (2,048 lines at the wide width). With S solved actors of about 8 items
that is about 32 S full reads per admit (16 S each side). It is linear in S, and S grows with every solved
problem. At thousands of solved problems, every admit costs thousands of reservoir runs.

## 2. Why most of those reads cannot change (the proof the filter uses)

Every path from an admitted unit u into actor A's held read goes through u's own spike:

1. `_turn_features`: `phi = segment_psp(units, ranks, tau, t_post_g, afferents)` gives 0.0 for a unit that
   never crosses (`latency` is None). The feed is `sum(w * p for w, p in zip(row, phi))` in population
   order, and u is appended last (append order = id order, `_with_units` guard).
2. Python's `sum` starts from int 0, so a feed row sum is never -0.0 (round-to-nearest gives +0.0 for
   x + (-x)). Then x + (+/-0.0) == x bit for bit. Python 3.12+ sums floats with Neumaier compensation;
   an appended zero term leaves both the running sum and the compensation unchanged. Checked on this
   build (3.14t): 200,000 random rows with an appended +/-0.0 term, including +/-0.0, 1e300 and 1e-300
   entries, 0 bit differences. A silent u adds exact zeros: the feed, the pool features, the label
   drives and the answer are byte-identical. (This is why red 11 holds at 2,048 lines, 8aace25d.)
3. Port rows the admit adds all target u (`attachments` for u, learned rows with target u). They change u's
   afferents only, so they reach A only through u's spike.
4. A composite's read also takes its parts' held answers (`parts=` in `read_held`, `parts_list` in
   held_out.v1, `_g9_composite_probe`). Those are the parts' own held reads on the parts' texts, so u
   reaches the composite if it fires on any part's texts, solved or not.

5. Scope (unit-source a2, merged from PR 23; B 22:45Z) can only NARROW reach, never widen it.
   - `posed_problem.scoped_feed` (posed_problem.py:1767-1768, `keep = [s is None or actor in s ...]`,
     then `v if k else 0.0`) only replaces feed entries with 0.0. It never adds a column or a non-zero
     entry. `_turn_features` applies it at posed_problem.py:2597.
   - `scoped_afferents` (posed_problem.py:1771) only drops afferent entries.
   - So a unit silent on reach(A) stays silent and adds exact zeros, scoped or not.
   - Until R-B has a scoped-population variant (owed: 64 draws at 256 and 2,048 with a2 units present,
     both halves byte-identical, at least half skipped), the filter does not skip on a scoped
     population. `enable_reach_filter` refuses (REACH_FILTER_SCOPED), and a filter already on reads
     every actor for any admit while a scoped unit exists, or for a scoped admit (counted). A and B
     22:45Z; reds in tests/test_g10_reach_filter.py.

So: if u provably never crosses on any text any of A's step-3 reads presents, under any afferent state
those reads can produce, A's staged read is byte-identical to its live read. Step 3 cannot change its
answer or its held_out record for A.

## 3. The rule

`reach(A)`: the set of texts A's step-3 reads present to units. It is one function, and step 3's own read
set is derived from it (one source of truth):
- a plain actor: every turn text of `teach_epochs(seed, 1)` (held items and held_out.v1 use this epoch);
- a composite: its own epoch's texts, plus `reach(P)` for every part P (the parts are read on their own
  first teach epoch, and the probe's index is taken modulo its length, so every part episode can appear).

Skip A at step 3 if and only if all of these hold:
- S1. A is solved and A is not the admitting actor (the admitting actor is unsolved by rule anyway).
- S2. Every admitted unit is silent on every text in `reach(A)` under the warm bound
  (`may_fire_on_taught` form, `afferent_bound` of the admit's attachments). The texts are `reach(A)`,
  not A's taught texts alone.
- S3. The staged population differs from the live one only by the appended entries
  (`population_prefix_holds`, already run), and A's own reader, segment and port view are restaged
  unchanged (`admitted_onto` for a non-owner).
- S4. No code path outside sec 2's list touches A's read. This is pinned by a red (R-C below), not
  assumed.

Any actor that fails one condition is read in full, as today. If the filter cannot decide (an exception,
an unknown actor kind), the actor is read: fail closed.

What changes for today's step 2: nothing. Step 2 already refuses any unit loud on a solved actor's TAUGHT
texts. For a plain solved actor, S2 is therefore implied by step 2. It is new only for a composite (part
texts) and for any actor whose `reach` is wider than its taught texts. The consequence is that, once the
filter is on, step 3 reads only the actors where step 2's proof does not reach (composites with an
unsolved or unjudged part, and any kind the filter does not know).

## 4. Findings while writing this (for A+B)

- F1. `afferent_bound`'s docstring says the 1.0 spacing of arrivals is ONE actor's clock and asks for a
  restated red "when shared admit is lifted". Shared admit is lifted now (d9ed86ea). For held reads the
  premise still holds: `read_held` resets the port context, and one held read is one actor's episode. For
  carried (live) reads on a shared population it is not proven. The filter only needs held reads, but the
  restatement red is owed by the shared-admit row itself. Recommended: a red that two actors' events on
  one shared row cannot arrive closer than 1.0 within a HELD read (reset context), and an open line for
  carried reads.
- F2. A composite's held read depends on unsolved parts' reads. Step 2 judges a composite on its own cue
  texts only, so a unit loud on an unsolved part's text passes step 2 and is caught only by step 3's probe.
  The filter must never skip such a composite (red R-A2 below).
- F3. Rows that learn after the admit are not bounded (`afferent_bound` docstring). This is not a filter
  question: step 3 judges the admit moment only. Later drift is the retention reads' job.

## 5. Reds (written first, when the build is confirmed)

- R-A (A: a planted reachable actor is never skipped).
  - R-A1. A unit that crosses cold on a solved plain actor's text: the filter returns that actor as READ
    (called directly, so step 2 does not refuse first).
  - R-A2. A composite Q whose part P is unsolved; the unit is silent on Q's cue texts and loud on P's
    text: Q is READ.
  - R-A3. Silent cold, loud only under the warm bound: READ.
  - R-A4. An unknown actor kind (a planted factory key the filter does not list): READ.
- R-B (B: a skipped actor keeps a byte-identical staged read). Audit mode: for every actor the filter
  skips, step 3's full read still runs, and the held items, the composite probe answers and the
  held_out.v1 record must be byte-identical live vs staged. Run at 256 and 2,048 lines, over the existing
  shared-admit fixtures and a seeded sweep of 64 random quiet units (weights drawn below and just under
  threshold, plus an exact-threshold edge).
- R-C (coverage, pins S4). During step 3's reads, record every text `ip.ranks` is called on and every unit
  id whose latency is computed. The text set must be a subset of `reach(A)`. The planted channel of red 4
  (`_g9_held`) must make the audit FAIL: a skipped actor whose planted read moves is reported, never passed.
- R-D (fail closed). An exception inside the filter: every solved actor is read.
- R-E (identity). With the filter on, a shared admit's row, population and every carrier are
  byte-identical to the filter-off build (the `trial.judged` field lists only actors actually read, so
  that field differs by design. A new `trial.skipped` list names the rest, and its field set is a one-way
  door like `population_admit`).

## 6. Live canary (unknown channels)

Every K-th admit (proposed K = 16, pre-data) runs the full step 3 on the actors the filter skipped. A
mismatch refuses that admit ("reach filter unsound: <actor>"), turns the filter off for the session, and
counts `admit_shared_reach_unsound_session_only`. This costs about 1/K of today's step 3.

## 7. Scale (millions of units, thousands of solved problems)

S2 itself is linear in S x |reach| x window per admitted unit. That is still far cheaper than a reservoir
read, but it grows. The sound shortcut is an envelope:
- For a text set T, E+[i][t] = max over T of psp(t - rank_i), and E-[i][t] = min over T. A unit's drive at
  t is at most sum_i (w_i > 0 ? w_i E+ : w_i E-) [i][t]. If that plus the bound stays under threshold at
  every t, the unit is silent on every text in T.
- Keep one envelope per solved actor (over `reach(A)`), and a tree of merged envelopes over groups of
  actors (the root covers every solved actor). A unit silent at a node skips the whole subtree in one
  check of 52 x window terms. The common case (a quiet unit) costs O(log S); a unit near threshold descends
  to the actors it may reach, and those are judged by the exact S2, then read.
- Envelopes are derived data: rebuilt from the solve rows and the problems' texts at boot, never
  journaled. A red checks that an envelope-silent unit is exact-S2 silent on every leaf (soundness of the
  bound).

## 8. Open for A+B

- Q1. Accept the proof in sec 2 (exact zeros from a silent unit) as the skip basis, with R-B and R-C as its
  pins?
- Q2. `trial.skipped` as a new row field (one-way door), or keep the row byte-identical and put skips in
  session counters only? Recommended: the row field. A later audit should see what was not read.
- Q3. Canary K = 16 (pre-data), or another value?
- Q4. F1: does the restated `afferent_bound` red belong to this row or to the shared-admit row's owed list?
  Recommended: the shared-admit row's owed list (it is about the bound, not the filter).
- Q5. Envelope tree (sec 7) now, or only the exact filter now and the tree before the first run past
  10^3 solved actors? Recommended: exact filter first, tree as its own small row.

## 9. r1 (A+B 09:18Z: r0 CONFIRMED for r1 with changes). Folds

### 9.1 MEDIUM 1 (A+B): every reduction from u's spike to A's answer and held_out record
Each step on the held-read path is either a Python `sum` in population order (u last), or has a length
that does not depend on the population. Lines are as read at 4922a7b7.

| # | Step (file:function) | Reduction | Population-dependent length? |
|---|---|---|---|
| 1 | `grown_code.latency` / `_drive` | sum over the unit's own 52 inputs, plus its own afferent arrivals | no (one unit) |
| 2 | `grown_code.segment_psp` | none: one entry per unit, sorted by id; a non-crossing unit gives 0.0 | entries only, independent |
| 3 | `posed_problem.PosedActor._turn_features`, the `feed` line | `sum(w * p for w, p in zip(row, phi))`, one per pool line, population order, u last | yes: Python sum, sec 2 argument |
| 4 | same, the zero padding to `pool.n` | none | no |
| 5 | `g5_readout_cells.pool_features` -> `pool.percept_fed(x, feed)` | pool dynamics over `pool.n` lines; feed enters per line | no (pool width) |
| 6 | `OwnedPartDReader.lines` | selection of the learner's lines | no |
| 7 | `SpikingInteractionLearner.encode` / `_drive` / `respond` | `v += w[i] * psp(...)` over the code (n_in) | no |
| 8 | out_v1 composite: `_g9_posed_out` -> `grown_drives` | sum over the COMPOSITE's own segment units only | no for a non-owner A (u is not in A's segment) |
| 9 | `PosedActor.held_output` | copies the last drives (`_g9_capture`) | no |
| 10 | composite `parts=` / `parts_list` | the parts' own held reads (rows 1-9 for each part) | as rows 1-9 |
| 11 | `GrownReturnPort.context` (afferents) | per target unit; new rows target u only | reaches A only through u (row 1) |

Only row 3 sums over the population, and it is a Python `sum` in population order with u appended last.
- Python version: the sec 2 argument (Neumaier compensation, no -0.0 from an int-0 start) holds for
  CPython >= 3.12. The filter asserts `sys.version_info >= (3, 12)` at construction (fail closed: the
  filter is off below it). Red: a patched version below 3.12 turns the filter off.
- Static pin (red R-PIN): a test hashes the source (`inspect.getsource`) of every function in rows 1-11.
  Any change fails it. The filter refuses to run (off, counted) until R-B and R-C have been re-run at 256
  and 2,048 lines and the pin updated in the same commit as their results.
- R-B and R-C run at both 256 and 2,048 lines (`_wide` fixture, 8aace25d).

### 9.2 MEDIUM 2 (B): canary mismatch
On a canary mismatch the filter:
1. refuses that admit (nothing written; the ticket is not consumed, as any refusal);
2. turns itself off for the session and reports a named FAULT `REACH_FILTER_UNSOUND: <actor>`;
3. never adjusts K;
4. immediately runs a full retention read of EVERY solved actor: held items and held_out.v1 against its
   snapshot, or against the OR baseline where one is recorded. Any loss is reported as
   "retention loss found: <actor> <items>".

Red: a planted mismatch triggers all four, and a planted earlier loss is reported by step 4.

### 9.3 LOW (B): F2 reworded
F2. A composite Q is skipped only if u is silent on Q's own texts AND on every part's texts (`reach(Q)`).
Red R-A2 pins the loud case: u is silent on Q's cue and loud on an unsolved part's text, so Q is READ.

### 9.4 Answers
- Q1: yes, with the pins in 9.1.
- Q2: the `trial.skipped` row field, a one-way door (an older build refuses the row by field set:
  git-show red, as `population_admit`).
- Q3: K = 16, pre-data. Every run that used the filter reports the canary count beside its result.
- Q4: the restated `afferent_bound` red goes on the shared-admit owed list and must land BEFORE the
  filter is used. Red (R-GATE): the filter refuses to turn on while that red is absent (a named marker
  the red's commit sets).
- Q5: exact filter now. The envelope tree is its own row before the first run past 10^3 solved actors,
  with a soundness red: envelope-silent implies exact-silent on every leaf.

### 9.5 Build order (when built)
1. The restated `afferent_bound` red (Q4 gate), on the shared-admit owed list.
2. Reds R-A1..A4, R-B, R-C (both widths), R-D, R-E, R-PIN, R-GATE, the version red and the canary red,
   in their own commit.
3. The filter, off by default, then on behind R-GATE.

### 9.6 A+B 09:30Z: CONFIRMED FOR BUILD. Scale add (A, not blocking)
The one population-spanning reduction (9.1 row 3, the feed line sum) costs O(population) per pool line on
every held read, and on every read and teach. Later narrowing row: a per-line partial sum cached per bind
or admit, or computed incrementally. It needs a red that holds it BYTE-equal to the full Python sum
(Neumaier state included) at 256 and 2,048 lines, over every admit, retire and bind in the shared-admit
reds. It belongs with the envelope tree, before the first run past 10^3 solved actors.

## 10. Build record (A+B confirmed r1 for build 09:30Z)
- Step 1, 8b678836: `tests/test_g10_shared_afferent_bound.py`, the afferent_bound premise restated for a
  shared population. It pins three things: each actor's return queue is its own (another actor's teach
  never enters it); arrivals on every row stay at least 1.0 apart under interleaved teaching on both
  actors; a held read's afferents are the reset context whatever the other actor did. It passed on the
  build as is: a pin, with no code change.
- Step 2, 1c7b0dda: `tests/test_g10_reach_filter.py`, 19 reds. Changed after that commit (disclosed):
  - R-A4's planted key is now `planted_kind`: `trace` is a real fixture key, a per-event eligibility
    marker read only by the learning path, and was added to REACH_KNOWN_KEYS.
  - R-C's spy now takes `ip.ranks`'s extra arguments.
  - R-A2 uses (part texts - Q's own texts), with a silent control: in the fixture ii.twin's texts are a
    subset of ii.xor's.
  - The enable comes before any plant on the pinned path (`_live_true` replaces `Brain._g9_held`, a
    pinned function, so R-PIN rightly kept the filter off).
- Step 3 (this commit), `engine/brain.py`:
  - Module level: REACH_FILTER_GATE (names the step 1 test), REACH_FILTER_K = 16, REACH_KNOWN_KEYS,
    REACH_PATH_PIN (sha256 over 20 path functions), `reach_path_digest`, `_reach_python_ok`,
    `_reach_loud`.
  - Brain: `enable_reach_filter()` (off by default; refuses on gate, version or pin, then takes the
    retention baseline), `reach_filter_report()`, `_g9_reach_texts`, `_g9_reach_skips`,
    `_g9_reach_fault`.
  - In `_g9_shared_admit_judge`: skips are computed fail-closed; only the actors read take a live
    record; the canary reads the skipped actors on every K-th filtered admit; a mismatch goes to
    `_g9_reach_fault` (named FAULT, off for the session, a full retention read against the baseline
    with "retention loss found", refused).
  - The row's `trial.skipped` appears only with the filter on.
  - `posed_problem.posed_source` accepts `trial.skipped` (a list of str, disjoint from `judged`).
    d9ed86ea's build refuses it (red).
- R-B ran 64 quiet draws at 256 lines and 8 at 2,048. The "exact-threshold edge" draw is the upper
  quiet weight (0.0094 x U), not a constructed edge: disclosed.
- No live caller turns the filter on. A driver opts in per session with `enable_reach_filter()` and
  reports `reach_filter_report()` beside its result.

## 11. A+B 09:53Z: build CONFIRMED with changes (it may merge into the branch). Before any caller enables the filter
- (1) A MEDIUM, built: a retention loss found by the canary's drift check or by the FAULT's full read
  came from admits already committed, so it is a P4b breach that has already happened.
  - At every canary, each skipped actor's live record is compared with its last full read (baseline). A
    mismatch is a FAULT.
  - The FAULT's retention read writes a durable `reach_retention_loss` row to the owner goal store
    (`_g9_store.append_event`, IMMORTAL class). The row holds the actor, the item indices (or
    "drives"), the skipped admits since that actor's last full read (owner + unit ids; an upper bound,
    because a later check of an admit may still refuse it), and the fault.
  - `reach_filter_report()` counts it (`retention_loss` this session, `retention_loss_rows` on the
    lake, also with the filter off), and every boot names each row ("REACH_RETENTION_LOSS on the lake
    ... P4b breach, Luan's ruling owed").
  - Red: a planted drift under a skipped admit; the canary admit writes the row, and the next boot names
    it.
- (2) A LOW, built: the canary counts only admits that skip (`skipping`), not every admit. Red: admits
  that alternate skipping and reading, with K = 4; one canary at the 4th skipping admit.
- (3) B, owed: before the first run that enables the filter at 2,048 lines or more, either raise R-B's
  2,048 sweep to 64 draws, or that run's record names 8 draws as the coverage.
  BUILT (A+B 11:21Z: the 64-draw version): R-B at 2,048 now runs 64 quiet draws, the same as at
  256. Every skipped actor's held items and held_out.v1 record are byte-identical live vs staged, and at
  least half the draws skip. Cloud wall time 152 s (256 at 64: 33 s). The exact-threshold edge is still
  the upper quiet weight (0.0094 x U), not a constructed edge (disclosed, as before).
- A 11:26Z, constructed reach boundary (before the live enabling ask), at 256 and 2,048 lines. Red
  `test_reach_boundary_one_ulp_inside_is_skipped_soundly_one_ulp_outside_is_read`.
  - The unit has a real drive (weights 0.01) and a real warm bound. Its peak M = max(drive + bound)
    over reach(ii.xor) is computed with `_reach_loud`'s expression.
  - Threshold nextafter(M, +inf), one ulp inside: ii.xor is skipped, and the skip is sound (full
    step-3 audit byte-identical live vs staged).
  - Threshold M, on the boundary: ii.xor is read.
  - Mutation check: `>=` changed to `>` in `_reach_loud` makes the red fail (the boundary unit is then
    skipped). This replaces the disclosed approximation for the edge.
  - B 11:32Z: the docstring cites why "exactly at" is read: the crossing rule is `>=`
    (`grown_code.latency`), the same comparison as the silence bound (`may_fire_on_taught`,
    `_reach_loud`).
- Merge of PR 23 head ba6017b4 (d32d490d) changed one pinned function, `PosedActor._effect_read_teach`
  (its teach gate now reads `READER_TEACH_GATED`, the base's posed-reader rule; the read half is
  unchanged). As the pin rule requires: R-B (64 draws at both 256 and 2,048) and R-C were re-run on the
  merged code and pass, then REACH_PATH_PIN moved b3993c93... -> 4275408b... in the same commit.
- Merge of PR 23's unit-source scopes (85f1978f, Dec 7 22:3xZ) changed the held-read path again:
  - `PosedActor._turn_features` now reads `scoped_feed` rows when the population has scopes;
  - `Brain.held_output_record` now runs `_g9_scope_tripwire` on a scoped population.
  - Both new functions joined `_reach_path` (`posed_problem.scoped_feed`, `Brain._g9_scope_tripwire`),
    since they are now on the held-read path.
  - R-B (64 draws at 256 and at 2,048), R-C and the boundary red were re-run on the merged code, and
    they pass. Then REACH_PATH_PIN moved 4275408b... -> 8b8d4bec... in the same commit.
  - The filter's skip basis is unchanged: on an unscoped population `scoped_feed` is not called, and on
    a scoped one it only zeroes columns. A silent admitted unit still adds exact zeros. Scoped
    populations themselves are not yet covered by R-B (disclosed).
  - In the conflict resolution, `_g9_scope_tripwire(staged[0])` runs before the reach filter's
    trial bookkeeping, as on the base, so a scope refusal leaves every reach counter untouched.
- (4) B: the h5py failure is on BATTERY-OWED-PR23.md with its cause.
- The first enabling run states that it enables the filter and reports `reach_filter_report()` (canary
  count included). Enabling it live is Luan's call.
- (B, 22:55Z, with the scoped fold 72a3bd66) The first enabling run's record also carries
  `_g9_reach_skips`' scoped read-all counter (`reach_scoped_read_all_session_only`) beside the canary
  count.

### 11.1 A+B 09:58Z: d45d9cc3 confirmed; three lines closed
- (2) One-way door. A goal-store row of a new kind is passed through by design
  (`learning_progress` "unknown-kind PASS-THROUGH"), so an older build would have skipped it and hidden
  the breach. The record therefore moved from the goal store to a POSED JOURNAL MARK,
  `posed_problem.REACH_LOSS_OP = "reach_retention_loss"`, with an exact field set. Replay checks every
  posed row through `posed_source` (`_g9_replay_event`: "noncanonical persisted posed source"), and the
  build before the mark (d45d9cc3) refuses the op ("unknown typed posed operation"): git-show red. An
  older boot refuses the lake, never skips the mark. The door refuses the op from any other writer
  (red). Replay collects every mark in the lake into `_g9_reach_marks`, before or after the checkpoint,
  and every boot names each one.
- (1) Durability. The mark goes through the door's common writer (`_g9_mark_append` ->
  `_append_learner_event`, the write-ahead journal) before the admit is refused. Kill-style red: the
  home's bytes are copied the instant the fault returns (no close, no flush, plants still on), and a
  brain booted on that copy names the mark. The earlier no-flush restart red went through a clean
  `close()`, so on its own it did not prove durability at the fault; the kill-style red does.
- The filter runs on LIVE admits only: with a trial or bracket open, every solved actor is read (an
  untagged mark inside an open bracket would be refused by `bracket_scan`).
- The reds were written with this change (same commit), not before it. The one-way door red fails on
  d45d9cc3's code; the kill-style red would also pass with the earlier goal-store row (that append was
  write-ahead as well).
