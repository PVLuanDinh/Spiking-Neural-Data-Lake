# Evidence excerpts: records found on 2026-12-10 after draft d2.1

Byte-exact excerpts of records that the engine design (draft d2.2) and the connection-picking note (r2.2) cite and
that the two earlier excerpt files do not carry. Reviewers cannot read other branches, so they are copied here. Each
block names its source, its line range and its commit. Block ids start with Y so that they collide with no id used
inside the records (plan rows G0 to G11, the join design's C1 to C6 and R0 to R6, the note's D1 to D6).

Pull request 31 is the join thread's own branch, `claude/project-thread-a4e6s9`. Its blocks here are read at commit
f55cbc925, fetched on 2026-12-10 at 6:44 PM CST (2026-12-11 00:44Z). That branch moved four times in the hour before,
so a later head may differ. It is a draft pull request, its own description says "UNCERTIFIED, NOT TO MERGE", and
nothing of it is on `main`.

Why part 5 exists. The earlier file `EXCERPTS-join-picking-1210.md` took its join blocks C3 to C7 from another
thread's branch, `claude/project-thread-20muvq` at commit 59a8d09aa. That branch holds the join thread's files as they
stood on 2026-12-05 at about 09:12Z. The join thread's own branch holds everything it wrote after that: the frozen
contrast and its hold, the pool-level reads and their results, and the recurrence-reach result. Draft d2.1 and note
r2.1 were written without them.

Who decided what, so no excerpt is read above its authority:

- Blocks Y1 and Y2 (the G3 pre-registration, on `main`): the owner's answer of 2026-10-29, relayed by the launcher,
  and what the file calls "the launcher's binding reading" of it. The reading is the launcher's. The owner's words are
  the one quoted sentence.
- Block Y3 (the join design note on pull request 31): reviewer-level records of 2026-12-05, rounds r6 to r8. The copy
  in `EXCERPTS-join-picking-1210.md`, block C6, ends inside r6, and it has neither r7 nor r8.
- Blocks Y4 to Y9 and Y27 to Y28 (the join thread's records of 2026-12-11): its checks of the connection-picking
  note, rulings by its reviewers C and D, an amendment and two pre-data texts that C and D signed, and the code that
  carries the rulings. The tests named there "pass in the cloud"; the full battery is owed.
- Block Y10: commit subjects, and lines of pull request 31's own description, typed from the GitHub connector's
  answer on 2026-12-10 at 6:29 PM CST (not a git blob).
- Blocks Y11 to Y13 (the G9 campaign draft, on `main`): the owner's two answers of 2026-10-29, each marked verbatim,
  with the integrator's and the launcher's readings beside them, which are marked as not the owner's words. The file
  is a draft ("The draft stays pre-freeze"), and the G9 re-cut on another branch is newer.
- Blocks Y14 to Y17 (the pre-registrations of rows G3, G2, G5 and G6, on `main`): the questions those files keep open
  for the owner. They are dated October. This thread did not check which of them a later record answers.
- Blocks Y18 to Y26 and Y29 to Y33 (the join thread's records of 2026-12-05 and 12-06): reviewer-level decisions by C
  and D "under Luan's standing debate rule of 2026-12-05 08:39Z", and the results of reads on throwaway pools and
  scratch brains. Block Y30 shows how two records word that rule. This thread has not read the message that set it.
  No result here is a project claim: by the reads' own text, "No outcome licenses the live join, which stays Luan's
  own yes."

---

# Part 1: the growth target for the arm past 256 units (on main)

## Y1. The arm in the G3 pre-registration, annotated as answered

Source: `origin/main:specs/022-unified-brain-arc/evidence/g3-growth-loop.md`, lines 518,520 (commit 6380fd807).

````text
  Red: fed does not beat direct and random feed (U, paired). A further arm lets a fed unit
  become a reservoir unit (N > 256); it re-runs the pool's determinism red at the new N and waits for the owner to
  ratify a growth target inside the reservoir (POLICIES P4d). [ANSWERED 2026-10-29: see DATED ADDENDUM 2026-10-29 (owner growth target) at the end of this file.]
````

## Y2. DATED ADDENDUM 2026-10-29 (owner growth target), whole section

Source: `origin/main:specs/022-unified-brain-arc/evidence/g3-growth-loop.md`, lines 1235,1259 (commit 6380fd807).

````text
## DATED ADDENDUM 2026-10-29 (owner growth target for the N > 256 arm; pre-data; no G3 data read)

- **Owner answer, verbatim** (relayed by the launcher from the owner's chat, transcript e49a47ce, 2026-10-29): "Grow steadily to build new
  neurons to eventually gain cognition and consciousness". It answers the open owner question of 2.16 (annotated there) and rules the N > 256
  arm of 2.8 (:518-520, "waits for the owner to ratify a growth target inside the reservoir").
- **Ruling (the launcher's binding reading).** The target is STEADY growth with NO CEILING. Reservoir growth is not capped at any N.
- **Tested N values are measurement points, not caps.** Today no test BUILDS or admits a pool above 256. The tests that fix N around the gate are
  `tests/test_feed_readout.py:143-159` and `:162-178` (a planted declared size of 257 only; no larger pool is built or admitted) and
  `:181-195` (N = 256, the bound at which the size gate passes). They pin the CURRENT refusal gate `growth/feed_readout.py:89-90`
  (`pool.n > 256`), not a measurement point. Why those N: 256 is the engine's existing pool size (`reservoir/recurrent_pool.py:73`), the last
  N whose determinism red has been run; 257 is the smallest N above it, the minimal probe that the gate fires. The N values the arm will MEASURE
  at are named by the building session in a further dated line in this file BEFORE any seed runs, with the reason for each; none is named here.
  `tests/test_g3_arms.py` fixes no N.
- **Determinism red.** The pool's own determinism red (C15, :421) re-runs at EVERY tested N, not only the first.
- **Pacing (POLICIES P4d, docs/POLICIES.md:575-577 at this branch's base 8fe7bf57).** "Pause at a budget (owner decision): each problem's
  growth spends a budget relative to a persisted running baseline (P1); at the limit the brain reports UNSOLVED, stops growing, and keeps the
  problem OPEN to retry after sleep or new teaching." The budget paces growth per problem and pauses it; it is not a ceiling on the reservoir.
- **No code may treat a tested N as a maximum.** A measurement point is a place the arm looks, never a bound the pool may not pass.
- **Owed to the integrator (P3 / P4d conflict).** The refusal `growth/feed_readout.py:89-90` is a hard maximum on N, and its message
  ('N>256 growth target unratified') is now false; its two tests above pin it. They are NOT changed here (docs only); they are listed in the g3-arms REPORT.md, Round 3, as OWED for the build that admits N > 256.
- **Measurement points, named before any seed (g3-grow, claude/g3-grow-1029@19bc62b2, #7127; recorded by the integrator).** N = 257, the
  smallest N above the engine's 256 (reservoir/recurrent_pool.py:73), and N = 512, the first doubling of the last determinism-checked
  size. Neither is a cap. The refusal at growth/feed_readout.py:89-90 is REMOVED at 19bc62b2 with its three pinning tests re-pointed in
  that commit. Still OWED: the fed-unit-joins-the-reservoir build (design options A-E in lanes/engine-1024/g3-grow-row/REPORT.md, under
  the owner's research-and-debate order) and a second hard N = 256 in reservoir/recurrent_pool.py _encoder_shaped (:185-189).
````

---

# Part 2: the join design note as it stands on pull request 31

## Y3. Round r6 with its last bullet, then r7 and r8

Source: `pull request 31:docs/handoff/JOIN-CALLER-DESIGN-1205.md`, lines 314,353 (commit f55cbc925).

````text
## r6, 2026-12-05 09:12Z: option (c) row built; a named gap with P4d's wiring rules

- `feed_readout.inherited_encoder_row(unit, pool)` builds option (c): the unit's 52 input weights zero-padded to 64
  and scaled to the born encoder rows' mean L2 norm (`rescale_rows` to `mean_row_norm` over rows of units that did not
  join; fixed, never tuned). A unit with no input is REFUSED. Fixture red in tests/test_join_leave.py. It is a
  candidate value for the contrast's V-R, not wired into any live path.
- **Named gap (reviewer C, read of the G5 Part C draft, relayed 09:11Z): P4d says wiring follows rules (layer target,
  distance, shared partners), but `KernelLsmPool.draw_join` draws a uniform random row with a sign and no layer.** The
  join design as built and decided does not meet that owner decision. The draw is not changed here: changing it needs
  its own debated design. The coordinator reports the gap to Luan.
- **Related, found while recording the gap:** docs/POLICIES.md:51 (P4d, owner decision C, 2026-09-25) says "growth INTO
  the reservoir awaits an owner-ratified target". A join is growth into the reservoir. No repo text found here records
  that ratification. If none exists, a live join also waits on it; the contrast (dev seeds, campaign homes, never the
  live lake) does not.

## r7, 2026-12-05 09:16Z: for the ask to Luan before any live join

Two owner-level items stand between the decided design and a live join. Neither blocks the dev-seed contrast.
1. docs/POLICIES.md:51 (P4d, owner decision C, 2026-09-25): "growth INTO the reservoir awaits an owner-ratified
   target". No ratification was found in the repo.
2. `draw_join` is layer-blind (a uniform random signed row: no layer target, distance or shared partners), against
   P4d's wiring rules.
Also fixed since r6: `_FloatTwin.step` (the R-b3 red's twin) now passes its drive through the same left-unit mask
(`KernelLsmPool._masked`), so a twin of a pool with leaves cannot diverge for that reason (reviewer D).
- dormancy_gate EXEMPT["feed_readout"] now names `leave_joined_unit` (the G3 thread declined the edit because the
  function exists only on this branch).
- Owed when a non-LIF model first exists on a pool (Phase B thread, PR 33): `apply_leave` rests every extra
  KernelState field of the leaving unit, "every state array except thr, sign and model is set to the field's rest
  value". No change now: a LIF pool has none.

## r8, 2026-12-05 09:30Z: CORRECTION to r6/r7 item 1

r6 and r7 said no ratification of "growth INTO the reservoir awaits an owner-ratified target" (POLICIES.md:51) was
found. That was wrong. specs/022-unified-brain-arc/evidence/g3-growth-loop.md, DATED ADDENDUM 2026-10-29 (owner growth
target for the N > 256 arm), records the owner's answer verbatim ("Grow steadily to build new neurons to eventually gain
cognition and consciousness", transcript e49a47ce) and the launcher's binding reading: steady growth, no ceiling on N;
tested N values are measurement points; the pool's determinism red re-runs at every tested N. It annotates the 2.10 arm
"a fed unit becomes a reservoir unit". So item 1 of r7 is not an open owner item. Still owed under that addendum: the N
values the arm measures at, named in a dated line before any seed runs, and the determinism red at each. POLICIES.md:51's
own text was not updated to point at the addendum. Item 2 (the layer-blind draw against P4d's wiring rules) stands.
````

---

# Part 3: the join thread on 2026-12-11 (pull request 31; not on main)

## Y4. Checks of the connection-picking note, whole file

Source: `pull request 31:docs/handoff/join-scale/CONNECTION-PICKING-CHECKS-1211.md`, lines 1,49 (commit c919c1839).

````text
# Checks of the connection-picking note (PR 65 acef352fa, r2.1), 2026-12-11

Report only. Code is PR 31 at 91f36d0f; dev fixture (`tests/test_recurrent_pool.py` `_born`, `_join_to`,
the test's COL 8:1 sign mix, JOIN_SEED). Nothing here is a claim seed, and nothing touches the live brain.

## D2: the coin under the 8:1 mix leaves the drawing law (CONFIRMED)

The coin moves each existing entry whose weight sign matches the joining unit's sign. Amendment 1 forces
entries that point at joined (signed, mostly +) units to that unit's sign. So the + share of entries grows
with N, and a + join re-points about 2k * (+ share) entries, not k.

| pool N | + share of entries | entries re-pointed at the new unit (seeds) | law N*k/(N+1) | 64-seed tolerance |
|---|---|---|---|---|
| 511 | 0.553 | 8.94 (64) | 7.98 | 1.41 |
| 1023 | 0.653 | 10.44 exact expectation (5,346 matched x 2/1024); 9.88 and 10.16 on two 256-seed draws, 9.30 on the test's 64 | 7.99 | 1.41 |

At 1,023 the expected count, 10.44, sits 2.45 above the law, outside the test's 1.41. The test's own 64
seeds happened to read 9.30, inside tolerance by luck (about 3 standard errors low). So
`test_join_pre_law_matches_fresh_draw_at_n_plus_1` run at 1,024 would not be a reliable red today. Scripts:
`coin_law_check_1211.py`, `coin_law_check_1211b.py`.

## D5/D6: the spectrum past 512 (CONFIRMED, with one correction)

| N | mean abs J, coin as built | top eigenvalue, coin as built | top eigenvalue, coin off |
|---|---|---|---|
| 512 | 0.0122 | 0.421 | 0.410 |
| 1,024 | 0.0377 | 0.522 | 0.410 |
| 2,048 | 0.0595 | 0.619 | 0.410 |
| 4,096 | 0.0743 | 0.694 | 0.410 |

Lines: drift 0.051 (crossed between 1,024 and 2,048), outlier 1.5 x bulk = 0.612 (crossed by 2,048).
With the coin off the top eigenvalue stays at the born bulk, so the outlier comes from re-pointing.
Correction to the note's reading: the mean weight is the SAME with the coin on or off (re-pointing keeps
weights), so the drift-line crossing comes from Amendment 1's sign forcing under the 8:1 mix, not from
re-pointing. Script: `spectrum_check_1211.py` (about 2.5 min on 4 cores).

## R6: how the join transaction works today (feed_readout.join_in_transaction, as built)

- (i) The retention check is per join, before and after: each judged reader's held items are read on a
  copy before the join and on a staged copy after it. Any item right before and wrong after is a loss,
  and the join is held. Nothing is compared against a score taken at save.
- (ii) A held join is retried only when its retry key changes: the before-read, any reader's
  `state_mark`, or the staged params. The draw is keyed by (unit id, N). So a retry at the same N
  draws the same join, and a retry after the pool has grown draws a new one.
- (iii) Refusals are not reported per pool size. A `join_hold` row carries the params fingerprint, not
  N. This is owed (one field, `n`).
- (iv) There is one transaction per unit. When one sleep joins several units, each join is read
  against the pool as left by the joins before it, so only the join whose own read loses an item is
  held. The order is the caller's, and no live caller is wired (joins are off).
````

## Y5. Join coin rescale amendment, r1, signed by C and D, whole file

Source: `pull request 31:docs/handoff/JOIN-COIN-RESCALE-AMENDMENT-1211.md`, lines 1,92 (commit f55cbc925).

````text
# Join coin rescale: dated pre-data amendment (r1, 2026-12-11, SIGNED by C and D)

Status: SIGNED by reviewers C and D on 2026-12-11 (~00:17Z) with three conditions, folded below
(r0 was the draft; everything else in r0 was accepted as written). Built after the signature. This amends the join
coin of G3 amendment (d) r2 (PR 23 c393a312), the coin of RULING item A4 as built in
`KernelLsmPool.draw_join` / `_retarget_p`, under AMENDMENT 1's sign forcing. Ordered by C+D on
2026-12-11 (item 2 of their ruling on PR 31 c919c183).

## Why

The coin moves each existing entry whose weight sign matches the joining unit's sign with probability
2/(N+1). That keeps the drawing law (each entry ends at pre = N with probability 1/(N+1)) only while
half the entries match. Under COL's 8:1 mix, AMENDMENT 1 forces entries from joined units to their
(mostly +) sign, so the matched share drifts: 0.553 at N = 511 and 0.653 at 1,023. A + join then
re-points an expected 10.44 entries at 1,023 against the law's 7.99
(docs/handoff/join-scale/CONNECTION-PICKING-CHECKS-1211.md).

## The amended law

1. At each join, with sign s and pool size N (before the join), let M = the number of existing entries
   whose weight sign is s, computed from the pool at join time (np.sign(w) == s over all N rows and k
   slots). Then the coin probability is p = (1 / (N + 1)) / (M / (N k)) = N k / ((N + 1) M).
   Disclosure (C+D condition 2): the rescale restores the EXPECTED COUNT of re-pointed entries,
   N k / (N + 1), not the per-entry law. Only sign-matched entries move, each at p, not every entry
   at 1/(N+1).
2. The join row journals M as `matched` and p as `coin_p`, beside the row's `n` (C+D condition 3). apply_join recomputes M from the pool and
   refuses a row whose `matched` differs (so a replay or rebuild uses the same M, and a pool that
   diverged is refused by name). The stream draws are unchanged in order: row N first, then one
   uniform per matched entry, rows then slots.
3. p > 1 (0 < M < N k / (N + 1)) is REFUSED before any write, by name; a guard, not a cap.
   M = 0 (build fold, CONFIRMED by C+D 2026-12-11 ~00:32Z with conditions): a FIXTURE-ONLY case,
   not a general exemption. Live re-pointing is off and TUNED pools never reach M = 0; Phase B's
   fixtures join such pools (9 tests). The row journals coin_p 0, coin_reason "no_matched_entries"
   and law_met false (every other row law_met true), and replays byte for byte (red
   test_a_zero_match_join_is_named_not_law_met_and_replays_bytewise). Any read counts law_met false
   joins separately or refuses them; it never pools them with law-meeting joins.
4. The coin stays OFF on the live path until read (b) attributes a gain to re-pointing (REPOINT_RULE,
   C+D 2026-12-11). This amendment governs every coin that is tossed: the contrast arms, read (a), the
   test fixtures, and a future live coin if one is ever ruled in.
5. Timing (C+D condition (d)): gated on joins, not size. The rescaled coin lands before the first live
   join at any size above 256, and before any read that tosses the coin past N = 256.

## The reds (C+D condition (c)): they must not pass by luck

- R-EXACT (deterministic; r1 per C+D condition 1, since r0's form held by algebra): on pools grown
  under the test's 8:1 mix (`_join_to`) to N = 512, 1,024 and 2,048, M counted by the TEST from the
  pool's stored w (entries > 0 for a + join, < 0 for a - join, so a zero weight never matches) times
  p read from the code (the journaled `coin_p`) is N k / (N + 1) within 0.05, for a + and a - join,
  and the journaled `matched` equals the test's M. Reds: a planted mutant that miscounts M (born rows
  only, skipping joined rows) fails; the old coin (2/(N+1)) fails (0.87 off at 511, more than 1.0
  past it).
- R-SAMPLED (the law test, re-sized): at N = 512, 1,024 and 2,048, the mean count of old entries
  re-pointed at the new unit over S = 256 join seeds is within tol = 4 sqrt(m / S) of
  m = N k / (N + 1) (tol = 0.707 at m = 8). Power: a deviation of 1.0 fails with probability
  Phi((1 - 0.707) / 0.177) = 0.951 >= 0.95; the false-alarm rate under the law is 6e-5 per size.
  Positive controls on the same seeds: fresh `_lsm_draw` at N + 1 passes; `_BiasedCoin` (twice the
  rescaled p) fails at every size; the coin as built today fails at 1,024 and 2,048.
- R-REPLAY: a row whose `matched` is edited by one is refused by apply_join; a rebuild from journaled
  rows reproduces the pool byte for byte.
- The existing N + 1 law test stays (64 seeds at 257), unchanged.

## Built (2026-12-11)

`KernelLsmPool._matched(sign)`, `_retarget_p(matched)`, `draw_join` journals `matched` and `coin_p`,
`apply_join` refuses a row whose `matched` differs from the pool's. Reds in
`tests/test_recurrent_pool.py` (`test_r_exact_*`, `test_r_sampled_*`, `test_r_replay_*`). A2's
feed-column law (`feed_readout.join_law_feed_column`, `expected_out_degree`) is a frozen law of the
on-hold contrast and keeps A4's 2/(N+1) as its own named coin, `feed_readout._feed_p` (CONFIRMED by
C+D); changing it needs its own amendment, and the contrast cannot run above 256 units without one.
Dated line, digests that move (2026-12-11): none of the cloud-runnable join suites
(recurrent_pool, join_leave, feed_readout, joined_restore, incremental_compile, pool_structure_root,
join_batched_rebuild, record_v4, join_law_feed, phase_b_models, kernel_tick, g9_posed_actor,
kernel_recflag's join tests) pins a value that moved; they pass, except
test_the_header_agrees_across_two_fresh_processes, red on the base too in the cloud (its subprocess
imports another checkout). Pins that run only on Luan's machine were not checked here and go in the
owed log.

## What moves

At the born pool M is close to, but not exactly, N k / 2, so p moves slightly from 2/257 and some coin
outcomes change for a given (unit, N). Every join row drawn after this lands differs from one drawn
before it, and pinned digests over drawn joins move. The builder lists every pinned digest that moves,
by test and value, in a dated line in the same commit, before any other change. No stored row on any
real lake exists (no join has ever been live), so no stored row is invalidated. Rows drawn before the
amendment (no `matched` key) stay readable: apply_join checks `matched` only where the row has it.

## Not changed here

AMENDMENT 1's sign forcing and the mean |J| drift it causes (an owed ruling of its own; live joins stop
at JOIN_GROWTH_LIMIT = 1,024 until it has one); the geometric-skip sampler (LATER, after R-SAMPLED
passes; it needs its own exact-expectation red, a distribution test and a dated line naming every
pinned digest that moves).
````

## Y6. The owed log's lines of 2026-12-11

Source: `pull request 31:docs/handoff/JOIN-CALLER-BATTERY-OWED.md`, lines 112,134 (commit f55cbc925).

````text
- 2026-12-11 (C+D rulings on the connection-picking checks, c919c183), built in one commit: the live
  caller (join_in_transaction) joins with the coin OFF and each row carries REPOINT_RULE; join_hold and
  leave_hold rows carry n; join_in_transaction refuses past JOIN_GROWTH_LIMIT = 1,024; join_sleep_batch
  joins one sleep's units in unit id order, ascending, recording sleep_order on each row; the spectrum
  finding test runs at 1,024 / 2,048 / 4,096 too. Join/feed-readout/joined-restore and the
  recurrent-pool join and spectrum tests pass in the cloud; full battery owed.
- OWED (C+D 2026-12-11), the first-live-join ask to Luan must say in plain words: joins go live WITHOUT
  the coin until read (b) (the NOCOIN arm) says otherwise, so a joined unit gets only its feed's place
  and its own drawn row, and NO incoming recurrent entries.
- OWED (C+D 2026-12-11), drift ruling: mean |J| drift from AMENDMENT 1's sign forcing under COL's 8:1
  mix crosses 0.051 between 1,024 and 2,048 units (the coin rescale does not touch it). Live joins stop
  at JOIN_GROWTH_LIMIT = 1,024 until a ruling: change the sign forcing under 8:1, or accept it on a
  measured read of mean weight vs N that shows no harm.
- OWED (C+D 2026-12-11): coin rescale to (1/(N+1)) / matched share under its own dated pre-data
  amendment (draft docs/handoff/JOIN-COIN-RESCALE-AMENDMENT-1211.md), signed by C+D before code;
  lands before the first live join at any size above 256. Then pre-data texts for the retention dose
  read (a) and the NOCOIN contrast arm (b). LATER: the geometric-skip sampler, after the rescale's law
  red passes (exact-expectation red + distribution test; a dated line naming every pinned digest that
  moves if draws change for a given (unit, N)).
- 2026-12-11 coin rescale BUILT (amendment r1 signed by C+D): reds R-EXACT/R-SAMPLED/R-REPLAY pass in
  the cloud; join-touching cloud suites pass (one base env red). OWED on Luan's machine: any pinned
  golden over a drawn join (tests/pin, fingerprint pins) re-checked; a moved one is listed by test and
  value in a dated line before anything else changes.
````

## Y7. The two constants, and the live caller's refusals and draw

Source: `pull request 31:src/snn_data_lake/growth/feed_readout.py`, lines 476,552 (commit f55cbc925).

````text
#: C+D 2026-12-11 (connection-picking checks, PR 31 c919c183), item 1: a live join re-points no old
#: entry until a read attributes a gain to re-pointing itself (read (b), the NOCOIN arm). The live
#: caller joins with coin=False, so a joined unit gets its feed's place and row N only, no incoming
#: recurrent entries; every such row carries this text.
REPOINT_RULE = "OFF 2026-12-11 (C+D): no live re-pointing until a read attributes a gain to it"
#: C+D 2026-12-11 (owed gap): mean |J| drift from AMENDMENT 1's sign forcing under COL's 8:1 mix
#: crosses 0.051 between 1,024 and 2,048 units. Growth with joins stops at this size until that has a
#: ruling (change the sign forcing, or accept it on a measured mean-weight-vs-N read).
JOIN_GROWTH_LIMIT = 1024


def join_in_transaction(
    pool, w_feed, units, unit_id, encoder_row, ledger, *, pool_tag, read_held, readers, order=None
):
    """T117a r3 point 3 + a2 (C+D 18:50Z, the mirror of R4's leave): the join is staged on a copy of
    `pool` and every reader's held items are read before and after it (`read_held`, `readers` and
    the retry key as in leave_joined_unit; after-read with no line marked). Any held item lost: one
    "join_hold" row, nothing else written, `pool` untouched, the row returned. Zero lost: the live
    join is `join_fed_unit` itself (the same draw, journaled write-ahead, then applied); its result
    is returned.
    REFUSED before any write: a unit with no birth row; join_fed_unit's own refusals; while readout
    widening (R2) is held, ANY open (unsolved) reader bound to the pool, raised as JoinWaits (one
    join would make every open posed learner refuse G9_POOL_WIDTH_CHANGED). So joins WAIT until no
    posed problem is open; nothing is re-posed. The caller counts JoinWaits and reports the count,
    so starvation (a kept unit that never gets its join while problems stay open) is visible. For
    Luan's first-live-join ask: wait (as built, the reversible default, loses nothing) or join and
    re-pose (open learners lose their progress). The committed join row carries the judged
    readers and item counts (join_fed_unit's `judged`). Plus the read refusals of
    _transaction_read. Also REFUSED: a join past JOIN_GROWTH_LIMIT. The join re-points nothing
    (REPOINT_RULE)."""
    if not ledger.known_unit(unit_id):
        raise ValueError(f"REFUSED: unit {unit_id!r} has no birth row; a join follows admission")
    if pool.n + 1 > JOIN_GROWTH_LIMIT:
        raise ValueError(
            f"REFUSED: a join would grow pool {pool_tag!r} past {JOIN_GROWTH_LIMIT} units before the "
            "sign-forcing drift has a ruling (C+D 2026-12-11)"
        )
    open_readers = sorted((r.problem_id for r in readers if not r.solved), key=str)
    if open_readers:
        raise JoinWaits(
            f"REFUSED: open posed learners are bound to pool {pool_tag!r} ({open_readers}); a join "
            "makes them refuse G9_POOL_WIDTH_CHANGED while readout widening (R2) is held"
        )
    _, fed, j = _feed_column(pool, w_feed, units, unit_id)
    record = pool.draw_join(fed[j].sign, unit_id, encoder_row, coin=False)
    params = pool.apply_join(record, dry=True)

    def stage(trial):
        trial.apply_join(record)
        return ()

    before, judged, lost, digest = _transaction_read(
        "join",
        pool,
        unit_id,
        ledger,
        pool_tag=pool_tag,
        read_held=read_held,
        readers=readers,
        stage=stage,
        params=params,
    )
    if lost:
        return _hold("join", ledger, unit_id, pool_tag, params, judged, digest, lost, pool.n)
    counts = {p: len(v) for p, v in sorted(before.items(), key=lambda kv: str(kv[0]))}
    return join_fed_unit(
        pool,
        w_feed,
        units,
        unit_id,
        encoder_row,
        ledger,
        pool_tag=pool_tag,
        judged={"judged": judged, "held_read": counts},
        coin=False,
        order=order,
    )
````

## Y8. One sleep's joins, in unit id order

Source: `pull request 31:src/snn_data_lake/growth/feed_readout.py`, lines 555,580 (commit f55cbc925).

````text
def join_sleep_batch(pool, w_feed, units, joins, ledger, *, pool_tag, read_held, readers):
    """The joins one sleep makes (C+D 2026-12-11, R6 (iv)): `joins` maps unit_id to its encoder row;
    the units join in unit id order, ascending, each through join_in_transaction against the pool
    the joins before it left, and each committed row records {"rule": "unit_id ascending",
    "position": i, "of": len(joins)}. A held unit is skipped, its hold row written; the rest go on.
    Returns (w_feed, the fed units left, [each join's applied row or hold row, in order])."""
    ids = sorted(joins)
    out = []
    for i, unit_id in enumerate(ids):
        order = {"rule": "unit_id ascending", "position": i, "of": len(ids)}
        got = join_in_transaction(
            pool,
            w_feed,
            units,
            unit_id,
            joins[unit_id],
            ledger,
            pool_tag=pool_tag,
            read_held=read_held,
            readers=readers,
            order=order,
        )
        if isinstance(got, tuple):
            w_feed, units, got = got
        out.append(got)
    return w_feed, units, out
````

## Y9. The matched count, the coin's chance and the draw, with the coin switch

Source: `pull request 31:src/snn_data_lake/reservoir/recurrent_pool.py`, lines 1248,1316 (commit f55cbc925).

````text
    def _matched(self, sign):
        """M: the existing entries whose weight sign is `sign`, over all rows and slots (a zero weight
        never matches), counted from the pool at join time."""
        return int(np.count_nonzero(np.sign(self.w) == sign))

    def _retarget_p(self, matched):
        """The coin (COIN RESCALE amendment, C+D signed 2026-12-11, replacing A4's 2/(N+1)):
        p = N k / ((N + 1) M), so the EXPECTED number of entries re-pointed at unit N is
        N k / (N + 1), the drawing law's, whatever share of the entries matches. It restores the
        expected count, not the per-entry law: only sign-matched entries move, each at p."""
        n, k = self.n, self.pre.shape[1]
        return n * k / ((n + 1) * matched)

    def join(self, sign, join_seed, encoder_row=None):
        """Draw the join that makes unit N = self.n and apply it; returns the applied journal row."""
        return self.apply_join(self.draw_join(sign, join_seed, encoder_row))

    def draw_join(self, sign, join_seed, encoder_row=None, *, coin=True):
        """The join row that makes unit N = self.n, drawn from the declared join stream and never
        applied (apply_join's input; a caller journals it first). Row N first (B1): k pairs
        (randrange(N+1), uniform(-w, w)), an entry whose pre is a signed unit (self included)
        weighted s_pre * |u| (AMENDMENT 1). Then the coin, sign-matched: every existing entry whose weight sign is
        `sign`, rows then slots in order, moves to pre = N with probability _retarget_p(M), keeping
        its weight. A row with no entry of that sign takes no edge from N: counted, never forced.
        No cap: N is any size; the pace is the caller's (GrowthLoop's admission, P4d budget).
        `coin=False` (C+D 2026-12-11, the live caller's rule): the coin is not tossed, so no old
        entry moves and unit N takes no incoming recurrent entry; row N is drawn exactly as with the
        coin (it comes first from the stream)."""
        sign = _dale(sign)
        bound = self.config.get("w")
        if bound is None:
            raise ValueError("REFUSED: a join draws by the pool's weight bound w; none is set")
        n, k = self.n, self.pre.shape[1]
        rng = self._join_stream(join_seed)
        signs = np.append(self.signs, np.int8(sign))
        pre_row, w_row = [], []
        for _ in range(k):
            p, u = rng.randrange(n + 1), rng.uniform(-float(bound), float(bound))
            pre_row.append(p)
            w_row.append(u if signs[p] == 0 else int(signs[p]) * abs(u))
        matched = np.sign(self.w) == sign
        m = self._matched(sign)
        chance = self._retarget_p(m) if m else 0.0  # fixture-only: nothing to re-point
        if chance > 1:
            raise ValueError(
                f"REFUSED: the coin would need p = {chance:.3f} > 1 ({m} matched entries at N = {n})"
            )
        retargeted = [[int(i), int(c)] for i, c in zip(*np.nonzero(matched), strict=True)]
        retargeted = [cell for cell in retargeted if rng.random() < chance] if coin else []
        record = {
            "schema": JOIN_SCHEMA,
            "n": n,
            "matched": m,
            "coin_p": float(chance),
            "law_met": m > 0,
            "sign": sign,
            "seed": int(join_seed),
            "retargeted": retargeted,
            "prior": [int(self.pre[i, c]) for i, c in retargeted],
            "pre_row": pre_row,
            "w_row": w_row,
            "encoder_row": None if encoder_row is None else [float(x) for x in encoder_row],
            "rows_without_sign": int(np.count_nonzero(~matched.any(axis=1))),
        }
        if not m:  # C+D 2026-12-11: named, never pooled with law-meeting joins
            record["coin_reason"] = "no_matched_entries"
        record["unit_crc"] = unit_crc(sign, record["encoder_row"], record.get("model"))
        return record

````

## Y10. Commit subjects and pull request 31's own description

Source: `git log --format=%s` for the six commits of 2026-12-11; the description as the GitHub connector returned it on 2026-12-10.

````text
c919c1839 docs(join-scale): checks of the connection-picking note r2.1: D2 coin drift confirmed, spectrum to 4,096 (outlier from re-pointing, drift from sign forcing), R6 answers
b737d6cba feat(join): C+D 2026-12-11 rulings: live join re-points nothing (REPOINT_RULE), n on hold rows, live joins stop at 1,024, one sleep's joins in unit id order, spectrum to 4,096; coin rescale amendment DRAFT
6b029126c feat(join): coin rescale p = Nk/((N+1)M) (amendment r1, signed by C+D): matched/coin_p journaled beside n, apply_join refuses a wrong matched, R-EXACT with test-counted M + planted miscount, R-SAMPLED 256 seeds, R-REPLAY; A2 feed law keeps 2/(N+1)
66f561f5a feat(join): C+D conditions on the coin folds: M = 0 rows name no_matched_entries + law_met false (replay red), feed coin named _feed_p, contrast hold note: no run above 256 without an amendment
06bee6a4e docs(join-dose): pre-data drafts r0 for the retention dose read (a) and the JOIN-NOCOIN arm + bystander Z (b), for C+D; exact-zero derivation smoke-checked
f55cbc925 docs(join-dose): r1 folds of C+D's conditions on the dose read (margin sha first, HARM at 0.025/4, sizing at 1,024 only, g4 cell, kept red) and the NOCOIN amendment (gated secondary, REACHES-only Z and R5, exact-zero premises)

Pull request 31, title: T117a: join design (decided) + leave infrastructure for joined units (UNCERTIFIED, NOT TO MERGE)
Pull request 31, state: open, draft, head `claude/project-thread-a4e6s9`, base `claude/f32-posed-fork-1205` (head b737d6cba when the connector was read; f55cbc925 by a fetch 15 minutes later)
Pull request 31, description: **UNCERTIFIED, NOT TO MERGE.** Stacked on F32 (`claude/f32-posed-fork-1205`). No battery run (Luan, 2026-12-05); the owed checks are listed in `docs/handoff/JOIN-CALLER-BATTERY-OWED.md`.
Pull request 31, description: The decision: a grown unit joins at the first sleep review that keeps it, a joined unit can leave, the join runs on a copy inside the sleep transaction, and no join goes into the live path before a pre-registered joined-vs-feed-only contrast shows it helps.
````

---

# Part 4: owner answers and open owner questions in the rows' own pre-registrations (on main)

## Y11. The G9 campaign draft: what "engine done" means

Source: `origin/main:specs/022-unified-brain-arc/evidence/g9-campaign-prereg-DRAFT.md`, lines 351,355 (commit 6380fd807).

````text
The owner's standing order counts the engine done as "all rows + G9 on origin/main". This draft reads "G9" there as
**a G9 disposition of record on origin/main**; whether an INCONCLUSIVE or NOT MET disposition counts as "done", or only
MET does, is the owner's to say (section 6 item 8). **ANSWERED by the owner 2026-10-29 (#6513; see the last section): only
a MET disposition counts.** A NOT MET or INCONCLUSIVE G9 means more engine work, not a close. Under no outcome does this campaign
promote anything past T117.
````

## Y12. The G9 campaign draft: the owner's answers of 2026-10-29

Source: `origin/main:specs/022-unified-brain-arc/evidence/g9-campaign-prereg-DRAFT.md`, lines 446,466 (commit 6380fd807).

````text
## Owner answers, 2026-10-29 (relayed by the launcher from the owner's chat, transcript e49a47ce; integrator fold, pre-data)

- **#6513 (section 6 item 8), verbatim:** "a NOT MET or INCONCLUSIVE G9 does not count towards Engine done, you should start a
  research and debate loop right using /webgrab right away if you run into any novel problems." So "engine done" needs a G9
  **MET** disposition of record on origin/main. NOT MET (ENGINE FLOOR included) and INCONCLUSIVE route to more engine work.
  The second clause is a standing order for every novel problem this campaign meets. (Integrator's reading, not owner words:
  a research lane using webgrab plus a multi-lens debate, started before a fix is built.)
- **#6514 (section 6 item 7), verbatim:** "Fund more runs". If the powered cap of section 4.1b exceeds what this host runs in a
  working session, the campaign runs to that cap on this host with a longer wall-clock (approved). It does NOT narrow the
  primary family or accept an expected INCONCLUSIVE in place of the cap. (Launcher's binding reading, relayed to duo A
  2026-10-29, not owner words: any PAID cloud compute still needs the owner's confirmation of the exact spend first.) Section
  4.2's "the owner decides" is thereby decided. Owner-answer board records: #6959 (#6513), #6960 (#6514), provenance #6961.
- CORRECTED (enforcer #7023 MAJOR-1): #6513 DOES change a decision rule. With MET the only exit to engine done, a NOT MET or
  INCONCLUSIVE leads to more engine work and then a further G9 campaign, and k campaigns at .05 each would give up to 1 - .95^k
  false MET for ONE decision. **Integrator ruling (2026-10-29, the same rule as launcher D-82 for A_ii; ACCEPTED by the
  launcher, D-83, @8a4218c7):** G9 campaigns form ONE open-ended alpha-spending series for the decision 'engine done'. Campaign i
  claims at family-wise alpha_i = .05 x 6/(pi^2 i^2) (.0304, .0076, .0034, ...; the series sums to .05). This campaign is i = 1:
  every '.05' of section 4 (the fixed-sequence legs at full alpha, the transport forms at alpha/2) is read at alpha_1 = .0303964
  (transport forms at .0151982 each), and the cap of section 4.1b is re-derived at alpha_1 before freeze. The owner approved more
  runs. A later campaign after an engine change is NOT a new family: the decision it serves is the same. Section 5's NOT MET
  row no longer closes T117. The draft stays pre-freeze.
````

## Y13. The G9 campaign draft: the NOT MET row, and the first item owed before freeze

Source: `origin/main:specs/022-unified-brain-arc/evidence/g9-campaign-prereg-DRAFT.md`, lines 341,343 (commit 6380fd807).

````text
| **NOT MET, powered** | decided only at a stop: a tested leg's boundary is not crossed (or futility taken) at a look whose mde <= delta at BOTH the pre-registered and the observed SD, or a G-R9 (iii)-(vi) count red fires, or (vii)'s powered superiority test of A8-imp over A0 fires. Legs after the failing one are NOT TESTED (section 4.1b) and carry no verdict | T117 stays OPEN (owner #6513, last section: only MET counts toward engine done): the measured failure is recorded, its
NULL-RECORD written, and the engine routes to more work; a later G9 campaign spends the next alpha of the series (last section).
Per part: an owner-drawn part is reverted, not claimed, owner decides; a decision-C part whose deciding test reds is deleted after its 10x re-test and the owner told; transport lapses only if G-R9 (i) fails or both forms' neuters are shown to change nothing by TOST at delta (section 2.1's keep rule; POL:595-600); a decision-C part is deleted only on its own TESTED, powered red, never on a NOT TESTED leg. Every null writes its NULL-RECORD |
````

## Y13b. The G9 campaign draft: section 6, item 1

Source: `origin/main:specs/022-unified-brain-arc/evidence/g9-campaign-prereg-DRAFT.md`, lines 370,370 (commit 6380fd807).

````text
| 1 | G9's engine built: G1(c), G3, G5, G6 landed (PLAN:2057), and T117a ticked (the reservoir join bound into the live grower; it GATES the first pilot, launcher D-92), then A0c, A0a, every arm A1-A11, A8-imp, A8-rand, A0-shuf and the O3 sham hooks built, each with graph-exists dispositions (P2: reuse `gate_from`, `state_digest`, `rsa_drift`) | build, no campaign run |
````

## Y14. The G3 pre-registration: its open questions for the owner

Source: `origin/main:specs/022-unified-brain-arc/evidence/g3-growth-loop.md`, lines 638,660 (commit 6380fd807).

````text
## 3. Open questions for the owner

- O1. "k = 0 on clean data" read as the contradiction count beside an exact Farkas witness (2.4) -- confirm.
- O2. Retry rule (values in G2's Problem record): sleep draws no fresh budget; new teaching draws one; K = 3 budgets
  per problem lifetime.
- O3. The first problem's budget = the frozen code's width (52 units), P1 case (a) (G2 accepted the value).
- O4. One stop rule: the problem-keyed pause merged into `GrowthStop` (vs argued as a different job).
- O5. The float32 1e12-bonus tie in `NGSNN.fit`: fixed in G3's lifecycle arc as its own commit, or left to a grower arc.
- O6. RESOLVED in debate (D-G6): one record class, GoalStore's `_T_GOAL` (G3's codec and kinds; G6's sleep kinds).
- O7. T1's burden direction (G7's rule): the column must SHOW it needs < 20% more neurons and forgets no more, and a
  red deletes the column part of C -- so an underpowered T1 deletes it. The owner should see that before the freeze;
  a T1 S > 8 needs a Part F amendment (only G1 may pre-register S > 8 today).
- O8. The LIVE percept grower's units live only in the compactable `_T_GROWTH_DELTA` chain (survivors only), short of
  P4d's "journaled when grown ... never its lake record" for units with no posed problem. G3 does not change the live
  grower (byte-identical); reported to main for a row to own.

- O9. G2's held-out reads are never-taught presentations of the same finite items, so for capacity units a validation
  solve entails the future solve. G-R3's "prospectively" is read as "learning OFF, on presentations selection never
  saw"; generalization to unseen items is out of scope for G2 and G3. Confirm, or ask G2 for novel-item problems.
  **Lead read 2026-10-03:** narrowed by L1 -- the primary cell C1-d judges on novel
  distractor COMBINATIONS (a real held-out split); novel WORDS are unreachable by construction; O9 now asks the owner
  only to confirm "novel combinations, not novel words" as G-R3's reading of "prospectively", and the same-items
  reading for the secondary cells.
````

## Y15. The G2 pre-registration: its question list

Source: `origin/main:specs/022-unified-brain-arc/evidence/g2-taught-problems.md`, lines 720,728 (commit 6380fd807).

````text
##### 2.18.4 G2 Q-list O1-O5 (this file, 578-595)

| Q | status | where |
|---|---|---|
| O1 held-out = novel combinations, not novel words | NARROWED by the lead read (2.15.1, 326) and carried by G3 as its O9 (`g3-growth-loop.md:654`); NO owner answer found in this tree | open for the owner |
| O2 problems posed via `correct` and `route`, never `chat()` | design stated in 2.5 (142-152) and agreed by G5 in debate row 7-9; NO owner answer found | open for the owner |
| O3 intents GREET / GOAL for (i) | built so (2.2, debate row 5, G3 chose shared intents); NO owner answer found | open for the owner |
| O4 first problem 52 units, beta (dev), K = 3 budgets | G3 restates the same values as its own O2/O3 (`g3-growth-loop.md:641-643`) and accepts them; beta unset (F8). NO owner answer found | open for the owner; beta is F8 |
| O5 presized control proves solvability at size H; G9's growth-OFF twin must be sized to match | carried as a G9 requirement: `PLAN-FINAL-2026-09-02.md:1857` and G-R9 (i) at `:2331`; NOT an owner answer | answered as a plan requirement, nothing owed to the owner except confirmation |
````

## Y16. The G5 pre-registration: who tunes the readout neurons (two passages)

Source: `origin/main:specs/022-unified-brain-arc/evidence/g5-readout-variants.md`, lines 592,600 (commit 6380fd807).

````text
  - What the drawing requires: P4d's connection 5 says the readout neurons are "tuned by the brain through a learning
    rule".
  - What the draft has today: the signal is the teacher's external reward d, as G0's
    `learn_turn(..., feedback=label)` delivers it. A TypedPort declaration around an external signal does not make the
    brain its producer.
  - **The claim is limited until the owner answers.** While the signal is the teacher's d, a Part D win is licensed
    only as "readout neurons on the reservoir, tuned by an external teaching signal, solve the posed problem and return
    to the brain". It is NEVER credited as demonstrating connection 5, the brain's tuning connection. The results record
    states that limit in those words.
````

## Y16b. The G5 pre-registration: question 7 of its owner list

Source: `origin/main:specs/022-unified-brain-arc/evidence/g5-readout-variants.md`, lines 780,785 (commit 6380fd807).

````text
7. **Who tunes the readout neurons (connection 5)?** P4d says "tuned by the brain". Part D's signal today is the
   teacher's external reward d. Should the signal route through named brain neurons (a neuromodulatory or error output,
   with its own ablation) before it tunes? Or is external feedback acceptable for connection 5? Until the owner answers,
   Part D's claim is limited as section 6 states (Codex #12).

The lead read (L4) batches Q1-Q7 for one owner brief.
````

## Y17. The G6 pre-registration: its open owner question

Source: `origin/main:specs/022-unified-brain-arc/evidence/g6-sleep-durable-memory.md`, lines 840,842 (commit 6380fd807).

````text
(2) Owner question Q6 (board #94) is OPEN. Build choice only: the eligible-brain arm defaults to labeled (born) units;
legacy circuits (`brain._ixn`, the percept grower, `AttractorNet.W`) enter only through an explicit parameter. NO reading
of the eligible-brain arm is taken, or reported, until the owner answers #94.
````

---

# Part 5: the join thread on 2026-12-05 and 12-06 (pull request 31; not on main)

## Y18. The contrast's freeze record, its pilots, its hold, whole file

Source: `pull request 31:docs/handoff/FREEZE-JOIN-CONTRAST-1205.md`, lines 1,85 (commit f55cbc925).

````text
# FREEZE: joined vs kept feed-only contrast (T117a), 2026-12-05

- Frozen file: docs/handoff/JOIN-CONTRAST-PREREG-DRAFT-1205.md, sha256 `a7c830b1467159f59e9c9eaae538f26ce9942a5e31302f3f819b0c184d85b427` (r1 + r2 DECIDED text + wording folds +
  pre-pilot band rule + seed claims).
- Confirmed for freeze: reviewer C (read at 7837ec2, 09:20Z) and reviewer D (read at 8ed4105, 09:18Z, freeze allowed once
  the seed-gate widening, the two wording lines and the deciding claim were in), relayed by the coordinator; decided under
  Luan's standing debate rule of 2026-12-05 08:39Z.
- Seed claims: pilot 9960-9967 (SEEDS.md line 54), deciding 772000-772063 (SEEDS.md line 56).
- Built before the freeze (fixture reds only): `feed_readout.join_contrast_reading`, `permuted_row`, `ARMS`,
  `inherited_encoder_row`, the seed-gate widening `JOIN_CONTRAST_DECIDING`, the leave infrastructure.
- Not yet built: the arm driver (population for A, the transaction copy, B teaching). No pilot or deciding seed has run.

## Amendments A1 + A2 FROZEN, 2026-12-05 (before any pilot seed)

- Frozen file state: docs/handoff/JOIN-CONTRAST-PREREG-DRAFT-1205.md at 9e78a87, sha256
  `47ebcc32388bc14fe3d5dacc1735090e26d9f05c81d6135dd1031f2754f664a2` (A1, A2, first and second condition folds).
- Confirmed: reviewers C and D (A1/A2 at 7e37514 with conditions; folds at 395ecdd and 4ebd3c9 acked; G3 amendment (d)
  r2 at c393a312 confirmed on every point), relayed by the coordinator 09:46Z-09:56Z, under Luan's standing debate rule.
- FEED-only pilot commit: the driver research/join_contrast_feed_pilot.py and the law code in
  src/snn_data_lake/growth/feed_readout.py as at 9e78a87 (unchanged at this record's commit). Candidates come from the
  landing branch's ordinal-keyed grown_source (R-KEY-UNIQUE, merged at 44dc3ec). Invocation, per pilot seed 9960-9967:
  `run_feed_seed(seed, feed_column=feed_readout.join_law_feed_column, return_rows=zero_return_rows,
  problem_a=PROBLEMS["ii.twin"], problem_b=PROBLEMS["ii.xor"])`, epochs 400, the driver's default site.
- The deciding block 772000-772063 does NOT run from this commit: its commit must carry both the ordinal keying and
  G3's seed gate (amendment (e), 9b5bc603) with a red that neighbouring seeds share no candidate stream (coordinator
  conditions 1-2, 09:56Z).

## FEED-only pilot, attempt 2: pinned build (2026-12-05, before any result)

- Attempt 1 (9ab2dba) aborted pre-data on every seed (learner deepcopy / RLock); recorded in the prereg's dated
  disclosure section. No result written or opened; seed status unchanged (C and D, 10:04Z).
- Run commit: this record's commit on claude/project-thread-a4e6s9. The population-building code is pinned to PR 23
  head **dda8fe07**: src/snn_data_lake/growth/growth_loop.py, capacity_certificate.py, grown_feed.py and placement.py
  are byte-identical to dda8fe07 there (deepcopy fix, "frozen-only licence" label, named seed block on the landing
  ordinal keying). Under the pilot rules (prereg, C and D 10:00Z) the deciding run executes the same population commit,
  or this pilot's sizing is void and the pilot re-runs on the same seeds.
- Driver: `feed_readout.run_feed_pilot_seed` (moved from research/ for the P4c ratchet at 64f5aa6, logic unchanged),
  per seed 9960-9967: `run_feed_pilot_seed(seed, feed_column=join_law_feed_column, return_rows=zero_return_rows,
  problem_a=PROBLEMS["ii.twin"], problem_b=PROBLEMS["ii.xor"])`, epochs 400, default site (density =
  DENSITY_FIXTURE_PER_MM2). Each seed in a fresh `home.throwaway_home()`; attempt 1's homes are not reused.
- Disclosed (prereg dated section): growth past the first admission is licensed by the frozen-only certificate;
  population sizes are upper bounds; each seed records `admission_batches_a` and report-only `certificate_with_units_a`.

## FEED-only pilot, attempt 3: pinned build (2026-12-05, before any result)

- Attempt 2 (7a507ad, frozen-only licence) finished: A solved on 0/8 seeds, 0 admissions, every seed ended
  LEARNING_RULE_DEFICIT; record docs/handoff/join-contrast-pilot/. Superseded for sizing (A and B).
- RE-LABEL (2026-12-06, A+B on PR 23 9df4b061 / design row 0295aebf): the attempt 2 and 3 readings
  (LEARNING_RULE_DEFICIT with certificate SEPARABLE) and the A3 screen rows, lift witnesses and pick
  are each a "certificate on the chat learner (not the taught learner); see PR 23 design row, gate 10"; details in docs/handoff/join-contrast-pilot/README.md. Outcomes unchanged.
- Run commit: this record's commit. Population build pinned to PR 23 **9e00246c**, the **frozen + grown segment
  licence**: growth_loop.py and capacity_certificate.py byte-identical to 9e00246c (grown_feed.py and placement.py
  unchanged from dda8fe07, identical at 9e00246c). Same driver call and seeds as attempt 2, each in a fresh
  `home.throwaway_home()`; the deciding run executes this same population build.

## FEED-only pilot, attempt 4 (the one attempt, A3 r2): pinned build (2026-12-05, before any result)

- A = c1d, B = ac1d (A3 r2 screen at 705bc9a, record f84b064). Population build = PR 23 **6213f824** (A and B
  confirmed): growth_loop.py byte-identical; capacity_certificate.py, grown_feed.py, placement.py identical there.
  Run commit: this record's commit. Driver `feed_readout.run_feed_pilot_seed(seed, feed_column=join_law_feed_column,
  return_rows=zero_return_rows, problem_a=PROBLEMS["c1d"], problem_b=PROBLEMS["ac1d"])`, epochs 400, seeds
  9960-9967, each in a fresh throwaway home. One attempt only (A3 r2 item 6); 772000-772063 untouched.

## Pre-data line: A/B pick unverified on the taught learner (2026-12-06 ~02:10Z; C+D decided, A+B consistent)

The A = c1d, B = ac1d choice above rests on the A3 r2 screen (705bc9a), whose premise (CAPACITY with a
lift witness on all eight seeds) was read on the 52-input chat learner, not on the learner this contrast
teaches (RE-LABEL above). So NO counted (confirmatory) join-contrast seed runs on this freeze until c1d
and ac1d are RE-SCREENED by the same A3 r2 rule on the taught learner (the posed actor's own Part D
learner on its reservoir fork), which needs gate 10's real binding (PR 23 design row 0295aebf), and with
the reader the readout-encoding row adopts (the T131 carry; D). If the re-screen agrees (c1d CAPACITY
for the taught learner, ac1d eligible as B), the freeze stands with the re-screen cited; if not, the A/B
choice goes back to C+D by its own amendment. The join reading never claims "a capacity problem for the
actor's learner" from the screen; if that premise is needed it comes from the run's own no-join arm
failing (A). Independent support, noted and not a substitute: the C16 port control read c1d CAPACITY
8/8 on the arm path (B); T131 found reader R solves c1d on 0 of 320 (D). Losing position, recorded:
C's option (b), keep the pick and read a null as INCONCLUSIVE.

## Hold note: pool size (2026-12-11, C+D)

The contrast's feed column (A2, `feed_readout.join_law_feed_column`) keeps A4's coin, 2/(N+1), now
named `_feed_p`; the join coin was rescaled on 2026-12-11 (JOIN-COIN-RESCALE-AMENDMENT-1211.md) and no
longer matches it. Under COL's 8:1 mix the sign-matched share drifts with N, which moves
`expected_out_degree` (A2's floor guard) as well. So the contrast cannot run on any pool above 256
units without its own dated amendment, signed by C and D.
````

## Y19. The contrast text: its head, with the mark on r1's deletion clause

Source: `pull request 31:docs/handoff/JOIN-CONTRAST-PREREG-DRAFT-1205.md`, lines 1,8 (commit f55cbc925).

````text
# Joined vs kept feed-only: pre-registration DRAFT r1 (T117a r3 point 6)

DRAFT, 2026-12-05, cloud thread "Build the join-fed unit live caller". Nothing is frozen and nothing has run. No
seed has been claimed. It goes to the reviewer debate (C and D) under Luan's standing rule of 2026-12-05 08:39Z.
It decides one thing: does a fed unit that JOINS THE reservoir (decided design, JOIN-CALLER-DESIGN-1205.md r3/r4)
do better than the same unit KEPT feed-only? If not, the join is not built into the live path (P8) and the seam is
deleted under dormancy_gate EXEMPT["feed_readout"]'s retire clause. *[SUPERSEDED by r2 item 6: a null writes a NULL-RECORD and owes one 10x retest on m before any deletion proposal.]*

````

## Y20. The contrast text: r2, decided by reviewers C and D

Source: `pull request 31:docs/handoff/JOIN-CONTRAST-PREREG-DRAFT-1205.md`, lines 91,131 (commit f55cbc925).

````text
## r2, 2026-12-05: DECIDED by reviewers C and D (two rounds); supersedes r1 above where they differ

Reviewer-level under Luan's standing debate rule (2026-12-05 08:39Z); relayed by the coordinator at 09:16Z. Not frozen:
it goes back to C and D for a confirm before the freeze.

1. **Arms**: FEED, JOIN, JOIN-RAND, and **JOIN-PERM**: the same option (c) rows (`feed_readout.inherited_encoder_row`)
   permuted across the 52 live inputs (same support, same size). Reason (D): seed-law rows spread over 64 inputs while
   inputs 52-63 are always zero, so JOIN-RAND alone gives JOIN about 11% more effective drive.
2. **What is claimed** (D's amendment):
   - JOIN beats FEED, JOIN-RAND and JOIN-PERM, with the guard holding: build the join as designed.
   - JOIN beats FEED and JOIN-RAND but ties JOIN-PERM: the record reads "pool growth with code-aligned rows helps;
     inheritance not shown". The row law goes back to the debate before any live build (P8 attribution).
3. **Guard**: A non-inferior at margin **0.05**, with A's held-out item count stated in the frozen text (one item must
   be finer than the margin, or the margin is restated in items). Zero-spread rule: all paired differences zero reads
   non-inferior. A seed stopped by the same-process re-read counts as a guard failure, and its primary is still read.
4. **Primary**: B held-out accuracy at a teaching budget fixed now by a rule on the pilot block, chosen so FEED sits
   in a sensitive band (neither floor nor ceiling). The band and the rule are written before the pilot; the budget is
   read from it and frozen. Epochs-to-solve on B is secondary. Named minimum effect **0.05**.
5. **Sample size (P1)**: the measured SD from the pilot block, the effect 0.05, the fixed-sample target at power .8
   after the multiplicity correction over the three contrasts (vs FEED, JOIN-RAND, JOIN-PERM), then either named looks
   with an O'Brien-Fleming alpha-spending boundary, non-binding futility and a cap (simulation-checked: a planted null
   keeps the false-positive rate, a planted 0.05 crosses with stated power), or a one-shot count with its stated reason.
6. **P8 branches**: powered null vs INCONCLUSIVE vs measured harm. A null writes a NULL-RECORD with scale axis
   **m = joined units** and owes ONE 10x retest on that axis before any deletion proposal; until then the seam takes
   the `scale-retest` disposition (off any live path, dated). A deletion proposal for a task row (T117a) is reported to
   Luan.
7. **Transaction**: the contrast uses the same commit-only-if-retention-holds transaction as the live join
   (JOIN-CALLER-DESIGN-1205.md r3 point 3): join on a copy, commit only if A's solved predicate and the retention bound
   hold, readout reads the new units at weight 0 by name.
8. **Seeds**: pilot block 9960-9967 (claimed 2026-12-05 09:13Z, SEEDS.md line 54; dev only: growth_campaign.py labels
   all of 9900-9999 RED_SEEDS, so never confirmatory). The deciding block is a different claimed block OUTSIDE
   9900-9999, disjoint from the pilot, claimed before the freeze.
9. **Learner**: problem A runs on the canonical learner through the posed path (`CanonicalGrowthAdapter`, F32's reset
   fork of THE reservoir) with its plasticity stack as registered. Disclosed: on dev seed 9000 the canonical learner
   with its stack did not learn ii.twin in 400 epochs and learned it in 97 without the stack (PR 23 note, #2135 gate),
   so V-A may move to a problem the pilot shows solvable. A result read before G2's stack repair lands may not carry over
   to the repaired learner, and the record says so.

Losing positions, recorded: margin 0.02 (r1); E = 400 as the B budget (r1 V-E); JOIN-PERM as a plain build gate rather
than the attribution branch in item 2; "wait for a larger joined population" (C, for the record).

````

## Y21. The contrast text: the decision of 11:33Z (no joined-versus-fed read on one-turn problems) and the re-label

Source: `pull request 31:docs/handoff/JOIN-CONTRAST-PREREG-DRAFT-1205.md`, lines 455,507 (commit f55cbc925).

````text
## DECIDED 2026-12-05 11:33Z by reviewers C and D (three rounds, both signed): no JOIN vs FEED on one-turn posed problems (pre-data record)

Trigger: a finding from the landing holder on exposed fixture seed 9000. The posed pool runs one kernel tick per
percept, with delay-1 synapses, from a reset fork, and c1d, ac1d, ii.xor and ii.twin are one turn per episode. So a
joined unit's recurrent synapses never deliver inside a posed read: 0 of 8,192 born feature cells changed in 12 of 12
join configurations, while a two-turn sequence shows 1 to 62 changes. A second finding: the "one input per joined unit
at weight 0" readout rule has no form that is both neutral at widening and learnable on the rank-coding learner.

1. **Pre-data line.** On one-turn posed problems (c1d, ac1d, ii.xor, ii.twin), JOIN can only be "one added readout
   feature per joined unit", never pool membership: there is one kernel tick from a reset fork, and delay-1 synapses
   mean no recurrent synapse delivers before the read. JOIN vs FEED is NOT run there. 772000-772063 stay unspent. No
   NULL-RECORD is written, and a one-turn null never counts toward dropping the join.
2. **Attempt 4 is read as FEED-only.** It answers whether posed growth forms a population that solves c1d, and where
   FEED sits on B (ac1d). Nothing in it speaks to the join.
3. **In plain words.** With the join held back, grown units do not enter the live reservoir at all: fed units get no
   wake-tick feed, and the posed path reads a reset fork. The join is the only designed route for a grown unit into
   the live reservoir, and it is unmeasured, not rejected.
4. **Live path.** The join stays unwired on the live path until a contrast exists. The timing rule stands (join at
   the first sleep review that keeps the unit). The first live join is Luan's own yes.
5. **The contrast, two rungs** (text drafted separately by this thread):
   - **5a. Pool level, on continuous streams**, on D3's E1 harness (memory capacity on rank-1, multi and wake streams;
     firing rate). Arms: the joined pool; a pool born at the larger size (control); the unchanged pool (baseline).
     "Feed-only" on a continuous stream IS the unchanged pool, because fed units get no wake-tick feed, so this is
     two treatments plus a baseline. Throwaway pools only. Dev seeds are claimed on the board through the
     coordinator before any run, and the D3 thread reads the plan. It may report a capacity difference and gates on
     harm; it cannot by itself license the live join as a benefit.
   - **5b. Posed, on the existing three-turn i.\* family**, i.S0C1 first (B = S0C0 by the written rule). It needs,
     first and from others:
     - the adapter diagnosing with history (G3 thread, read by A and B);
     - the landing holder confirming in code that pool state is carried across the turns of one episode, that
       context turns step it, and whether the probe-turn read uses that turn's features alone or the whole episode's.
     If a history-aware read would change the certificate's meaning, a new pinned two-turn problem comes under its
     own amendment.
6. **Readout widening law.** A widening law for the rank-coded learner is its own row (G9's widening needs it); it is
   not this contrast.
7. **G3 amendment (d).** It gets a dated line (the coordinator is asking the G3 thread).

Losing positions: running rule L with a width control now; building the join on the live path before a contrast.

**As built on PR 31 (answer to the coordinator's 11:31Z check):** no JOIN arm reader exists. The pool side is built:
`join_fed_unit`, `join_in_transaction`, the option (c) row `inherited_encoder_row`, and `permuted_row` for JOIN-PERM.
The reader side never was: no readout-widening rule was chosen or coded, and nothing grows a learner neuron's synapse
count, weights, eligibility or spike-time lists. That part was to come from the landing thread's readout-width growth.
So finding 1 bounds a design that was never run, and finding 2's build fact (widening must grow the synapse count) is
open for row 6.

## Re-label (2026-12-06 ~02:00Z)

- RE-LABEL (2026-12-06, A+B on PR 23 9df4b061 / design row 0295aebf): the attempt 2 and 3 readings
  (LEARNING_RULE_DEFICIT with certificate SEPARABLE) and the A3 screen rows, lift witnesses and pick
  are each a "certificate on the chat learner (not the taught learner); see PR 23 design row, gate 10"; details in docs/handoff/join-contrast-pilot/README.md. Outcomes unchanged.
- The zero-units equivalence check above (G3, dev seed 9000: ii.xor CAPACITY, ii.twin SEPARABLE, c1d
  CAPACITY) was also read on the bare chat learner and takes the same label.
````

## Y22. The contrast's pilot record: re-label, attempts 2 to 4, the ruling that closed its sizing purpose

Source: `pull request 31:docs/handoff/join-contrast-pilot/README.md`, lines 1,96 (commit f55cbc925).

````text
# Join contrast FEED-only pilot records (dev seeds 9960-9967)

**RE-LABEL (2026-12-06 ~02:00Z; plan reviewers A+B ruling on the G3 finding, PR 23 9df4b061 / design
row 0295aebf; re-label, never delete).** Every certificate reading below is a "certificate on the chat learner (not the taught learner); see PR 23 design row, gate 10". Sites, from this
branch's code: attempts 2 and 3 diagnosed through `feed_readout._pilot_bind` ->
`CanonicalGrowthAdapter.for_brain`, which binds the certificate to `brain._ixn` (the 52-input chat
learner), and their `certificate_with_units_a` reads `adapter.learner`, the same learner; the A3 screen
(`feed_readout.screen_candidate`) calls `capacity_certificate.diagnose` directly on `owner.brain._ixn`,
so its CAPACITY / SEPARABLE / INELIGIBLE rows, its lift-witness fields and the `screen_pick` result
("c1d", B = ac1d) were read on the chat learner too. Posed teaching teaches the actor's own Part D learner
on its reservoir fork, so none of these readings is a diagnosis of the taught learner. The outcomes do not
change: the pilot was already REFUSED, attempt 4 was killed unread, and the pick drove no counted result.
The jsonl rows are kept as written.

## Attempt 2 (7a507ad, population code = PR 23 dda8fe07, frozen-only licence): disclosed pre-fix pilot, superseded for sizing

Per-seed rows: attempt2-7a507ad.jsonl. Superseded for sizing by reviewers A and B (10:22Z): its populations came from the
frozen-only licence. Kept as a record only.

| seed | A ended | units admitted | batches | certificate with units (report only; chat learner, see RE-LABEL) | expected out-degree +1/-1 |
|---|---|---|---|---|---|
| 9960 | LEARNING_RULE_DEFICIT | 0 | 0 | SEPARABLE | 8.02 / 7.91 |
| 9961 | LEARNING_RULE_DEFICIT | 0 | 0 | SEPARABLE | 8.11 / 7.83 |
| 9962 | LEARNING_RULE_DEFICIT | 0 | 0 | SEPARABLE | 8.06 / 7.88 |
| 9963 | LEARNING_RULE_DEFICIT | 0 | 0 | SEPARABLE | 8.18 / 7.76 |
| 9964 | LEARNING_RULE_DEFICIT | 0 | 0 | SEPARABLE | 7.97 / 7.97 |
| 9965 | LEARNING_RULE_DEFICIT | 0 | 0 | SEPARABLE | 8.12 / 7.82 |
| 9966 | LEARNING_RULE_DEFICIT | 0 | 0 | SEPARABLE | 8.09 / 7.84 |
| 9967 | LEARNING_RULE_DEFICIT | 0 | 0 | SEPARABLE | 7.88 / 8.06 |

Reading under the frozen rules (A1): A (ii.twin) was solved on 0 of 8 seeds, fewer than half, so the contrast is
REFUSED as unreadable on the posed path ("no grown population"). It is NOT a null for the join and writes no
NULL-RECORD. No B read and no A guard read exist (the driver returns before them). No admission happened on any seed:
the frozen 52-rank code already reads SEPARABLE on ii.twin, so the loop never licensed growth and ended
LEARNING_RULE_DEFICIT. This matches the earlier PR 23 finding: the canonical learner with its plasticity stack does
not learn ii.twin in 400 epochs. The frozen-only licence disclosure was moot here (zero admissions). Wall time is
about 9.5 min per seed, 4 in parallel.

## Attempt 3 (a0fe9fe, population build = PR 23 9e00246c, frozen + grown segment licence): the sizing pilot

Per-seed rows: attempt3-a0fe9fe.jsonl. Every seed 9960-9967: A (ii.twin) ended **LEARNING_RULE_DEFICIT**, 0 units
admitted, 0 admission batches, certificate with units SEPARABLE, no void units, no feed-structure exclusion. Wall time
is 516-556 s per seed.

Reading under the frozen rules (A1, re-dated plan): A was solved on 0 of 8 seeds, fewer than half, so the contrast
is **REFUSED as unreadable on the posed path ("no grown population")**. It is not a null for the join: no
NULL-RECORD, no B read, no A guard read. No sizing is possible: solve rate 0, so 0 x 64 deciding seeds cannot cover
any P1 target. The deciding seeds 772000-772063 are not spent. Under A1, V-A goes back to the debate: another A, or a
learner setting the pilot shows solvable.

Why, from the labels (not a result): the frozen 52-rank code already separates ii.twin, so neither licence (frozen-only
or frozen + grown) ever admits a unit, while the canonical learner with its plasticity stack does not learn ii.twin
within the schedule (as on dev seed 9000 in PR 23). The contrast needs a problem A that growth actually solves on
the posed path.

## Certificate-only screen (A3 r2, run once at 705bc9a, 2026-12-05 ~11:05Z)

Per-row file: screen-705bc9a.jsonl (32 rows: 4 candidates x 9960-9967; each a fresh throwaway home, no teaching, no
growth, no read). It took 38 s, 4 in parallel.

| candidate | 9960-9967 kinds | lift witness | note |
|---|---|---|---|
| c1d | CAPACITY x 8 | yes x 8 (path "rational") | **picked** |
| i.S0C1 | INELIGIBLE x 8 | - | the adapter's item checks fail (reason in rows) |
| ac1d | SEPARABLE x 8 | - | report only; it is c1d's B |
| aii | SEPARABLE x 8 | - | report only |

Pick (`screen_pick`): **("c1d", port_control_owed=False)**. B by the rule is **ac1d**, screened above: SEPARABLE on all
eight (report only; the band rule on attempt 4 is B's test). i.S0C1 never reached the certificate: with
history=False its probe texts are not a complete distinct item set (the delayed cue rides on earlier turns), so it is
an ineligible row, not a contradiction in the problem. Nothing else ran; attempt 4 waits on G3's adapter commit
(accepts c1d and S0C1) read by reviewers A and B.

## Attempt 4 (21b526d, population build PR 23 6213f824, A = c1d, B = ac1d): STOPPED by the cloud runner, no result

Launched 2026-12-05 11:06Z on 9960-9967, 4 in parallel, each in a fresh throwaway home. At 13:06Z the cloud session's
background-command limit (2 h, the maximum allowed) killed the batch. The first wave (9960-9963) was still running at
full CPU, its lakes growing (about 8.5 MB each). The second wave (9964-9967) never started. No seed wrote a result
file. Nothing was read or opened: no solve state, unit count, B accuracy or guard. Under the one-attempt cap (A3 r2
item 6) this attempt is aborted by infrastructure, not failed. Whether it counts as the one attempt, and where a
re-run may execute (a host without a 2 h limit), is for reviewers C and D.

Cost seen: attempts 2-3 (no growth) took about 9 min per seed. c1d grows, and a seed takes more than 2 h, so at 4 in
parallel the eight seeds need more than 4 h of wall time.

### Ruling on attempt 4 (reviewers C and D, relayed 16:45Z) and the pilot's sizing purpose CLOSED (dated 2026-12-05)

- **Attempt 4 does NOT count as the one attempt.** It was killed by infrastructure, with nothing written or read. Its
  four throwaway homes (/tmp/selfcheck_home_*, about 9.7 MB each, last written 13:06Z) and its four empty log files
  were discarded unread at about 16:50Z, logged here.
- **The pilot's sizing purpose is CLOSED.** The FEED-only pilot's sizing and band outputs had one consumer: the JOIN vs
  FEED contrast on c1d. Under the C+D decision of 11:33Z that contrast is not run on one-turn posed problems. So the
  8-seed pilot is not re-run, and no sizing, band or deciding-block read follows from it. 772000-772063 stay unspent.
- **Finding for G9's budget, by name:** one c1d seed on the posed path (stack on, population build 6213f824, 400
  epochs, B taught after) costs **more than 2 hours** of one core in the cloud. Attempts 2-3, where nothing grew,
  cost about 9 minutes per seed.
````

## Y23. Rung 5a, the pool-level read: plan status, question, pools

Source: `pull request 31:docs/handoff/JOIN-POOL-CONTRAST-PLAN-DRAFT-1205.md`, lines 1,49 (commit f55cbc925).

````text
# Join contrast rung 5a: pool level, on continuous streams. Plan r2 (2026-12-05)

Status: r1 (3dd0e2c) CONFIRMED by reviewers C and D with changes (a)-(g), relayed 16:45Z; r2 folds them. r2 (5c49efb)
CONFIRMED by C and D (16:51Z) with two text fixes, folded below (HARM bound in the D3 form; how C1 is judged powered). Nothing runs
until the fresh dev seeds are claimed on the board through the coordinator; the D3 thread reads the plan. UNCERTIFIED.

Source: the C+D decision of 2026-12-05 11:33Z, item 5a (JOIN-CONTRAST-PREREG-DRAFT-1205.md). That decision bars the
posed one-turn route, because a joined unit's recurrent synapses never deliver inside a posed read. This rung asks
the question where they do deliver: on a continuous stream into THE reservoir's own kind of pool.

## 1. Question and what it can and cannot say

When m units JOIN the brain's reservoir pool by the pool's own join law, is anything harmed, and does the pool's
memory capacity on a continuous stream change? The comparisons are:
- the same units appended with no recurrent synapses (the membership control);
- a pool BORN at the larger size;
- the unchanged pool.

It gates on harm and may report a capacity difference. It cannot by itself license the live join as a benefit (C+D
item 5a). The live join stays unwired, and the first live join is Luan's own yes.

"Feed-only" on a continuous stream IS the unchanged pool, because fed units get no wake-tick feed. So there is no
FEED arm here.

## 2. Pools (all throwaway; the brain's own pool is never an arm)

Every pool comes from the brain's reservoir factory: `make_reservoir(seed)`, PD_POOL_CONFIG (N = 256, k = 8, w = 0.25,
g = 4), with the **constant threshold 1.0**.
- **Expiry (g):** if D3's ext-only twin ships, this read is owed again.
- **BASE:** `make_reservoir(seed)`, unchanged, N = 256.
- **JOIN:** the same pool, then m joins applied in order by `KernelLsmPool.join(sign_i, join_seed_i, row_i)`. Each
  join is drawn on the pool as it stands: the coin 2/(N+1) moves sign-matched entries to the new unit, which takes k
  synapses of its own. Signs follow G3's batch shape (`pilot_unit_sign`: the last of every 9 is inhibitory).
  join_seed_i is keyed by (seed, i). Encoder rows use the seed law, `w_in(recording_seed, 256 + m)[256 + i]`
  (prefix-stable).
- **ISOLATED (a, D):** the same pool with the same m units appended, the same encoder rows and signs, and **no
  recurrent synapses in or out**: no retargeting, the new units' own k entries at weight 0. Each unit is driven only
  by its encoder row and the stream. **JOIN vs ISOLATED is the pool-membership reading.**
- **BORN-LARGE (second control):** a pool drawn at n = 256 + m by the factory law (`_lsm_draw(realization seed,
  256 + m, k, w)`, `w_in(recording_seed, 256 + m)`). Its encoder rows are the same as JOIN's; its recurrent wiring is
  a fresh birth. Disclosed: C3 is "join vs a fresh birth", not "join vs the same pool born bigger" (the factory law
  draws a new realization at a new n).
- **JOIN-C (named, run only if a grown population exists):** JOIN with option (c) rows (`inherited_encoder_row`) from
  real grown units (e.g. the G9 c1d dev check's units, from their birth rows). If no such population exists it is
  not run and nothing is said about it.

**m = 32** (12.5% of N; it stands). It is the P8 scale axis: a powered null owes ONE 10x retest at m = 320 before any
deletion proposal.

````

## Y23b. Rung 5a: contrasts and labels

Source: `pull request 31:docs/handoff/JOIN-POOL-CONTRAST-PLAN-DRAFT-1205.md`, lines 64,89 (commit f55cbc925).

````text
## 4. Contrasts and labels (paired by seed)

- **H (harm gate, primary): JOIN's MC-born vs BASE's MC**, per stream, at margin **0.10** (it stands).
  - **HARM** only on a futility stop, or when the one-sided 97.5% upper bound of the difference (JOIN-born - BASE)
    itself is below 0. This is the D3 form C and D signed (fix 1, 16:51Z); r2's earlier "+ 0.10" form is withdrawn.
    The read is fixed-sample, so no futility stop arises.
  - **NO-HARM** when the one-sided 97.5% lower bound of (JOIN-born - BASE) is above -0.10.
  - Otherwise **"NO-HARM NOT SHOWN (powered)"** when the stream was sized, and INCONCLUSIVE when it was not (b).
  - A rate guard rides with H: JOIN's mean rate within x0.5..x2 of BASE's, and silent units up by no more than 10
    points. A guard breach reads HARM.
- **C1 (membership, report): JOIN vs ISOLATED, on MC.** This is what recurrent membership adds beyond the appended
  units' own drive.
- **C2 (report): JOIN vs BASE, on MC.** The capacity difference from adding m units by join.
- **C3 (report): JOIN vs BORN-LARGE, on MC.** JOIN below BORN-LARGE by more than 0.10 reads "join wiring costs
  capacity vs birth".
- **HARM on any stream:** the join as designed degrades the pool. The live join stays unwired and the join law goes
  back to the debate. No outcome here licenses the live join as a benefit.
- **How C1 is judged powered (fix 2, 16:51Z).** Sizing is on H only. So at the final n, C1's minimum detectable
  effect, (t_0.975 + t_0.8) x sd / sqrt(n), is printed and compared with 0.10. C1 reads DIFFERENT when its two-sided
  95% CI excludes 0. Otherwise it reads a powered NULL only when that detectable effect is at most 0.10, and
  INCONCLUSIVE when it is larger (`feed_readout.pool_c1_reading`).
- **P8:** a powered null on C1 writes a NULL-RECORD with axis m and owes the m = 320 retest. An unpowered read is
  INCONCLUSIVE.
- **For the result text (D):** ISOLATED's born units equal BASE's bit for bit (a red, section 6). So the harm gate is
  JOIN's born units against BASE alone.

````

## Y23c. Rung 5b: decided, nothing built

Source: `pull request 31:docs/handoff/JOIN-POOL-CONTRAST-PLAN-DRAFT-1205.md`, lines 127,150 (commit f55cbc925).

````text
# Rung 5b: DECIDED 2026-12-05 ~16:47Z by reviewers C and D (three rounds, both signed); supersedes the r0 draft

1. **Nothing of 5b is built or pinned now.**
2. **Step 1** is the small c1d population check under G9's name on Luan's machine: seeds 9960 and 9961 (9962-9963
   only if G9 asks), pinned PR 31 21b526d / PR 23 6213f824. The invocation and expected files are in
   docs/handoff/join-contrast-pilot/README.md. The G9/step 4 device thread runs it in the first heavy slot after the
   widening run releases HEAVY-RUN.lock (claimed to about Dec 6 15:00Z), on a scratch home.
3. **If that forms a population**, two fixture-only checks run on a two-turn c1d, a NEW problem id (each item shown for
   two turns, the same text as context and then as probe):
   - (a) **R-RECURRENT-VISIBLE:** born cells are visible at the probe turn.
   - (b) **The repeat does not wreck the read:** report changed cells per item versus plain c1d, and whether
     differently-labelled items become identical at the probe turn. The certificate alone cannot see this (C).
4. **Pinning the two-turn variant** takes a dated amendment that answers the fairness objection. It needs a control
   separating the join from delayed feed, and a win reads only as "recurrence helps at one tick on a held item".
5. **First use** is G9's recurrence legs. The join's membership reading stays rung 5a's JOIN vs ISOLATED. G9 A6/A7, and
   A8's in-pool wiring leg, stay NOT READ until then (the G9 thread wrote this as R1.20, PR 29 9dccd423).

**Recorded for Luan (reviewer D):** after this text, the live join still has no route to a benefit licence.

Background kept from r0 (the landing holder's read-only check, 11:41Z): on the posed path, pool state is carried
across the turns of one episode; context turns step it; and the read uses the probe turn's features alone. So a
joined unit's synapses can reach born units only from the second turn on: at most two ticks on the three-turn i.*
family, one tick on a two-turn item.

````

## Y24. Rung 5a pilot record, whole file

Source: `pull request 31:docs/handoff/join-pool-pilot/README.md`, lines 1,79 (commit f55cbc925).

````text
# Rung 5a pilot (seeds 48310-48313, SEEDS.md line 72; run commit cc25185c; 2026-12-05 ~17:00Z)

60 cells (4 seeds x 3 streams x (4 arms + planted-harm JOIN)), file pilot-cc25185c.jsonl. Wall time 189-233 s per seed,
4 in parallel. No WAKE_SHORT. The pilot decides nothing.

| stream | H: JOIN-born - BASE, mean (sd) | planted harm - BASE, mean | C1: JOIN - ISOLATED, mean (sd) | MC scale (BASE) |
|---|---|---|---|---|
| rank1 | +0.003 (0.100) | -0.030 | +0.031 (0.088) | 0.20-0.38 |
| multi | -0.025 (0.012) | -0.025 | -0.047 (0.030) | 0.37-0.41 |
| wake (4,800) | +0.129 (1.190) | +0.320 | +0.126 (1.097) | 13.5-19.1 |

Rates: JOIN within 3% of BASE on every stream and seed; silent fraction moved by at most 1.1 points.

**Sizing line** (`pool_sizing`, one-sided 0.025 per stream, joint power 0.8, margin 0.10, cap 106): rank1 **13**, multi
**2**, wake **REPORT_ONLY**. Not yet sent for a block. See findings.

## Findings for C and D (before any confirmatory block)

1. **Red (e) FAILS: the planted harm does not fail the gate.** With the pilot labels (sized=False), planted-harm vs BASE
   reads INCONCLUSIVE on rank1 and wake and NO-HARM on multi. Under plan section 6 the plan goes back to C and D. The
   planted form is weak: zeroing the retargeted entries removes only about 2/(N+1) of sign-matched entries per join,
   roughly 6% of entries over 32 joins, and the x4 on the joined units' own rows reaches no born unit's input. A
   harm that touches born units harder is needed: e.g. zero the retargeted entries AND invert or scale the born
   rows' remaining weights, or retarget at a higher coin. That form is for the reviewers.
2. **The D3-form HARM bound makes the margin irrelevant to HARM.** On multi, a loss of 0.025 (sd 0.012) already reads
   HARM at n = 4 (upper bound below 0), although it lies well inside the 0.10 margin. The real JOIN arm reads HARM on
   multi, and the planted harm NO-HARM, on the same seeds. The pilot decides nothing, but this is how the
   confirmatory read would behave: any detectable loss is HARM. C and D signed the D3 form; whether that is intended
   for a 0.10 non-inferiority margin is their call.
3. **Wake's MC is on another scale.** Wake MC sums r^2 over 4 channels x 5 delays (about 13-19), so a margin of 0.10
   is under 1% of it. With sd 1.19 the stream is REPORT_ONLY under the cap. A per-stream margin, as a fraction of
   BASE's MC, would make the three streams comparable. That is a value for the reviewers.
4. **multi's n = 2 is a floor artefact.** Its pilot sd (0.012) is tiny against the margin, so the iteration stops at
   n = 2. A floor (at least the pilot's 4, or a fixed minimum such as 8) needs stating.
5. **BORN_LARGE is a fresh realization** and swings widely against BASE (e.g. multi 0.30-0.49 vs 0.37-0.41). C3 will
   be noisy, as disclosed.

## Withdrawn sizing (D3 author check, 17:02Z)

This pilot drove every arm at gain 1.0 only; E1's margin is defined on MC averaged over gains
0.1-10. The sizing line above is WITHDRAWN and not to be read until C+D rule (see the plan's
"D3 author check" section). No host line was recorded.

## Re-run under amendment A1 (7c150a2a, seeds 48310-48317, 2026-12-05 17:16-17:43Z)

Records: rerun-7c150a2a/ (rows sha256 884443ba58be88c3..., reading.json from read.py at a7c479cd's
reading code; one.py is the per-seed driver). Host line first in every seed file and identical on
all eight (py 3.14.6 free-threaded, numpy 2.5.5, OMP/OPENBLAS/MKL = 1). 5-6.5 min per seed, 4 in
parallel.

- **Digests:** the gain-1.0 cells on 48310-48313 reproduce the cc25185c digests, 48/48.
- **Margins** (10% of BASE's five-gain MC, frozen from this BASE arm): rank1 0.0224 (BASE 0.224),
  multi 0.0348 (BASE 0.348), wake 1.397 (BASE 13.97).
- **Precondition** (ZERO_REC vs BASE, capacity label):
  - rank1 HARM (d -0.161, upper bound -0.125; ZERO_REC 0.063, raw input 0.015).
  - multi HARM (d -0.091, upper bound -0.077; ZERO_REC 0.257, raw input 0.070).
  - **wake NO-HARM**: zeroing recurrence *raises* wake MC (+0.57); ZERO_REC 14.54 and the raw
    input 15.80 both sit above BASE 13.97. So wake is **NOT READ: blind to wiring**, not too
    noisy.
- **Plant (i)**, born columns permuted in time:
  - 100% HARM on all three streams.
  - 50%: HARM on rank1 and multi; NOT SHOWN on wake.
  - 25%: HARM on multi only.
- **Plant (ii)**, entries into units 0-255 zeroed (capacity label; the guard never fired):
  - 100% HARM from MC on rank1 and multi; NO-HARM on wake.
  - Detection floor: rank1 at 50%, multi at 100%.
- **Plant (iii)**, retargeted entries scaled x4/x16/x64 (report-only): MC *rises* on rank1/multi
  (+0.24/+0.57/+0.71 and +0.11/+0.40/+0.66), with no guard breach. Flat on wake.
- **Stream status for H:** rank1 READ, multi READ, wake NOT READ (blind to wiring).
- **Sizing line** (upper 80% SD bound x1.353, power 0.8^(1/2) per stream, floor 8, cap 106):
  - rank1 43, multi 11, so **n = 43** (same seeds for both streams).
  - C1's raise was not needed (its detectable effect fits inside both margins at 43); C1 is not
    INCONCLUSIVE by sizing.
- Pilot readings, for the record only (they decide nothing):
  - H: rank1 NOT SHOWN (d -0.005), multi NO-HARM (d +0.005).
  - C1 JOIN-ISOLATED: rank1 +0.005, multi +0.011.
  - C3 JOIN-BORN_LARGE: rank1 -0.009, multi -0.014.
  - BORN_LARGE swing vs BASE: SD 0.061 / 0.027.
- No guard breach at any seed or gain.
````

## Y25. Rung 5a confirmatory read (32 joins, 43 seeds), whole file

Source: `pull request 31:docs/handoff/join-pool-confirm/README.md`, lines 1,50 (commit f55cbc925).

````text
# Rung 5a confirmatory read (seeds 48400-48442, run 17:35-17:57Z, 2026-12-05)

- Run code: d11e0c59, pre-data line confirmed by C and D. Reader: read.py at d11e0c59, frozen.
- Rows: confirm-d11e0c59.jsonl, one host line first per seed, identical on all 43 seeds. Output:
  reading.json. About 80 s per seed, 4 in parallel.

## Result

| stream | gate | H (JOIN mc_born - BASE, n 43) | label |
|---|---|---|---|
| rank1 (margin 0.0224) | READ (precondition -0.164 HARM; plant (i) 100% HARM) | -0.0059 [-0.0159, +0.0041] | **NO-HARM** |
| multi (margin 0.0348) | READ (precondition -0.093 HARM; plant (i) 100% HARM) | -0.0005 [-0.0091, +0.0081] | **NO-HARM** |

- No guard breach at any seed or gain.
- **rank1 at gain 1.0 alone: d -0.031 [-0.056, -0.006]**, an interval excluding zero, about 10% of
  BASE's capacity at that gain. It is one of ten report-only per-gain cells, so a chance finding of
  this kind has about a one-in-five probability. The five-gain mean hides it. It is made a
  co-primary in the m = 320 read and replicated there at m = 32 on fresh seeds.
- D (C+D confirmed this reading 17:52Z): born capacity at m = 320 moved -0.004 / -0.001, no worse
  than at m = 32.
- As stated up front, this reads only as: **32 joins cost less than 10% of capacity on two
  synthetic streams.** On multi the gate cannot exclude a loss of half the recurrent entries into
  born units; rank1 carries the gate.
- **The m = 320 read is still owed before any live-join ask. No outcome here licenses the live
  join, which stays Luan's own yes.**

## Report-only

- **H per gain:**
  - multi is NO-HARM at every gain.
  - rank1 is NOT SHOWN at gains 0.1, 1 and 3 and NO-HARM at 0.3 and 10. At **gain 1.0 rank1 has
    d -0.031 [-0.056, -0.006]**: a loss whose interval excludes 0 and reaches past the margin.
    The five-gain mean hides it (C+D's dilution point, item 7). It decides nothing; logged for
    the m = 320 read.
- **C1, JOIN - ISOLATED on MC:**
  - rank1 +0.008 [-0.002, +0.018], detectable effect 0.0145: NULL (powered).
  - multi +0.011 [+0.002, +0.021]: DIFFERENT. Joining the units into the wiring adds a little
    capacity over the same units left unwired.
- **C2, JOIN - BASE:** rank1 -0.008 [-0.018, +0.002], multi -0.003 [-0.012, +0.007].
- **C3, JOIN - BORN_LARGE:** rank1 +0.001 [-0.010, +0.012], multi +0.005 [-0.009, +0.019].
- **BORN_LARGE swing vs BASE:** rank1 -0.009, multi -0.008.
- **Plant (ii) floor at n = 43:**
  - rank1: 50% reads HARM; 12.5% and 25% NOT SHOWN.
  - multi: only 100% reads HARM.
- **Plant (iii):** MC rises with scale. rank1 +0.19/+0.54/+0.68, multi +0.10/+0.35/+0.56 at
  x4/x16/x64. This is the weak-coupling lead for the reservoir/criticality owners.
- **m = 320 (spread for the owed sized read):**
  - JOIN mc_born - BASE: rank1 -0.004 (SD 0.037), multi -0.001 (SD 0.039).
  - JOIN - ISOLATED: rank1 +0.031 [+0.022, +0.040] (SD 0.029), multi +0.039 [+0.027, +0.051]
    (SD 0.039).
````

## Y26. Rung 5a sized read (320 joins, 165 seeds), whole file

Source: `pull request 31:docs/handoff/join-pool-m320/README.md`, lines 1,53 (commit f55cbc925).

````text
# Rung 5a m = 320 sized read (seeds 48500-48664, run 18:08-18:55Z, 2026-12-05)

- Run and frozen reader at 097f3377; C and D confirmed the pre-data line r2 plus the cap
  escalation to 165.
- Rows: m320-097f3377.jsonl, 2,805 lines, sha256 d4b617f4046170d3. A host line comes first per
  seed and is identical on all 165. Output: reading.json.
- About 60-80 s per seed, 4 in parallel; slower while R4 tests shared the CPU.

## Result (both co-primaries required for NO-HARM)

| stream | gates (mean / gain 1) | P1 five-gain mean | P2 gain 1.0 | H |
|---|---|---|---|---|
| rank1 | all four HARM, READ | -0.0010 [-0.0067, +0.0046], margin 0.0224 | -0.0127 [-0.0258, +0.0003], margin 0.0310 | **NO-HARM** |
| multi | all four HARM, READ | -0.0009 [-0.0070, +0.0051], margin 0.0348 | +0.0023 [-0.0136, +0.0182], margin 0.0417 | **NO-HARM** |

- The binding per-gain rate guard never fired at any seed or gain.
- Reads as stated up front: **320 joins (a pool mostly rewired through joined units) cost the
  born units less than 10% of capacity on two synthetic streams, on the five-gain mean and at
  gain 1.0.**
- **Replication of the m = 32 gain-1.0 loss** (pre-registered, rank1): -0.0093 [-0.0209,
  +0.0023], NO-HARM at margin 0.0310. Multi (report): +0.0028. Wording settled by C and D: the loss
  seen at m = 32 came back about a third as large and inside the margin. A real loss of up to 0.026
  at gain 1.0, about 8% of that gain's capacity, is not excluded. The earlier -0.031 is excluded.
  Rank1 at gain 1.0 has been negative in all four reads: -0.031 and -0.013 on block 48400-48442,
  -0.009 and -0.013 here. The label does not change.
- **Per-gain guard, closest cell:** a silent-share rise of 0.085 against the 0.10 limit. The
  firing-rate ratio ran 0.78 to 1.46 against the 0.5 to 2.0 limits.
- **No outcome licenses the live join, which stays Luan's own yes.** The record is owed again
  if D3's twin replaces the constant threshold.

## Report-only and secondary

- **C1, JOIN - ISOLATED at m = 320 (secondary):** rank1 +0.031 [+0.026, +0.036], multi +0.034
  [+0.028, +0.039]. DIFFERENT on both: wiring the 320 units in adds capacity over the same units
  left unwired.
- **H per gain on the mean margin:** rank1 at gain 1.0 is NOT SHOWN against 0.0224 (it is
  NO-HARM against its own 0.0310); every other cell is NO-HARM.
- **C2, JOIN - BASE on total MC:** -0.074 / -0.078. Not like for like: 576 features on about
  295 training rows. BORN_LARGE shows the same drop (-0.079 / -0.077), so this is a readout-size
  effect, not a join effect.
- **C3, JOIN - BORN_LARGE:** +0.005 / -0.001.

## Provenance (D's check, owed before final)

- The run used the main worktree /home/claude/Spiking-Neural-Data-Lake, which stayed at
  097f3377 for the whole run (18:08-18:55Z).
- The Phase B merge 92e50515 was made in a separate worktree (/home/claude/r4) and pushed from
  there. The main worktree was fast-forwarded only after the last seed finished.
- The commit label in each row was a command-line argument. As a check, seeds 48500, 48582 and
  48664 were re-run from a clean detached checkout of 097f3377; see the digest comparison below.
- From now on, drivers read the commit from the tree and run from a detached checkout.
- **Result of the check:** on all three seeds, all 16 cells (every raster digest per gain, and MC)
  are identical between the run rows and the clean 097f3377 re-run. Provenance closed.
````

## Y27. Retention dose read: pre-data text r1 (2026-12-11), whole file

Source: `pull request 31:docs/handoff/join-dose/DOSE-READ-PREDATA-DRAFT-1211.md`, lines 1,95 (commit f55cbc925).

````text
# Retention dose read: pre-data text, r1 (2026-12-11, SIGNED by C and D on these folds)

Status: r1 folds C+D's conditions of 2026-12-11 ~00:39Z (r0 was the draft); signed on them. Nothing is
built or run before the pilot seeds are claimed.
Asked for by C+D's ruling of 2026-12-11 (item 4) on the connection-picking checks (PR 31 c919c183),
after the coin rescale landed (6b029126, 66f561f5). Source proposal: PR 65 acef352fa, note r2.1 R5 (a).
Dev-only: throwaway pools, no live brain, no lake.

## 1. Question

At the size where the arithmetic puts the damage, does the join coin (re-pointing old entries) cost an
already-fitted readout its memory, compared with the same joins that re-point nothing? This is the
retention half of "does re-pointing earn its place"; read (b), the NOCOIN contrast arm, is the gain half.

## 2. Design

- **Pool and problem Z.** Per seed s, the born pool `make_reservoir(s)` (TUNED, 256 units, constant host).
  Z = the D3 E1 memory streams `rank1` and `multi` (the 5a rung's streams, `feed_readout.pool_cell`),
  five gains, one fresh pool per gain as in E1. Z's ridge readout is fitted ONCE on the born pool's
  raster over units 0..255 (training half), then frozen. Joined units get weight 0 in it, by name.
- **Joins.** Seed-law joins (`draw_join` with join seed = s x 10^4 + j, encoder row `w_in(s, N + 1)[N]`)
  under COL's 8:1 sign mix, from 256 up to N = 1,024 (the live growth limit; no read crosses it, since
  the mean-weight drift ruling is still owed). Rescaled coin as built (amendment r1).
- **Arms (paired: same seed, same draws).**
  - COIN: each join drawn and applied with the coin as built.
  - NOCOIN: the same joins with `coin=False`. Row N is drawn first from the stream, so both arms draw
    identical rows N and weights; only the re-point list differs (empty).
  - PLANT-FLIP (positive control, dev seeds only): COIN, then each re-pointed entry's weight negated after
    the join (a test-only subclass; the planted harm of the contrast draft's R2).
- **Marks.** Z is re-read at N = 256 (pre-join), 320, 384, 512, 768 and 1,024: learning off, readout
  frozen, on a reset copy of the pool (carriers at rest), held-out half of each stream.
- **Measure.** Per seed, per stream and per mark: MC_Z(arm, N) - MC_Z(born), averaged over the five gains.
  Primary contrast: COIN - NOCOIN at N = 1,024; co-primary at N = 512 (the first doubling). Both are
  reported at every mark. Beside every five-gain average, the cell at TUNED's own gain (g = 4) is
  reported by name.

## 3. Instrument checks (each must hold, or the seed is VOID by name)

- **Exact zero, NOCOIN.** With no old row changed and zero readout weight on joiners, the born units'
  rasters equal the never-joined pool's on the same input, bit for bit, so MC_Z(NOCOIN, N) = MC_Z(born)
  exactly at every mark. Any difference voids the seed and stops the read (the instrument or the note's
  derivation is wrong). Smoke check of the derivation (2026-12-11, dev fixture only, no stream of
  this read): born pool + 128 joins to N = 384, 40 cycled-fixture percepts: born-unit raster identical
  to the never-joined pool with the coin off (0 spike differences), 346 differences with the coin on
  (`nocoin_exact_zero_check_1211.py`).
- **Coin moves something.** COIN's born-unit raster differs from NOCOIN's at N = 512 on every seed
  (else the read is blind at that seed: VOID).
- **Planted re-point (kept red, r0 section 7).** One re-pointed entry planted into a NOCOIN pool breaks
  its exact zero; the check must see it.
- **Plant fires.** On the dev seeds, PLANT-FLIP reads HARM at N = 512 against NOCOIN. If it does not,
  the read is not run.
- **law_met.** Any join row with `law_met: false` voids its seed (TUNED pools are not expected to reach
  M = 0; such joins are never pooled with law-meeting ones).

## 4. Labels (the D3 / 5a form; margin per stream)

Margin = min(0.10, 10% of the born pool's MC_Z), per stream, computed from the pilot's BORN reads
alone and committed, with its own sha, before any pilot COIN or NOCOIN value is opened.
Cells: 2 streams x 2 marks (512, 1,024) = 4. Multiplicity (C+D fold b, chosen): a HARM label uses a
one-sided alpha of 0.025/4 per cell (Bonferroni), so its bound is the 1 - 0.025/4 one-sided bound;
NO-HARM uses the 97.5% bounds and must hold in all four cells (an intersection, no correction needed).
- **HARM**: upper bound (at 0.025/4) < -margin.
- **NO-HARM**: lower bound > -margin.
- **LOSS WITHIN MARGIN**: mean < 0 but neither bound crosses.
- **NOT SHOWN**: otherwise (underpowered: INCONCLUSIVE, never a null, P8 amendment).
Both streams and both co-primary marks are labelled. Re-pointing "costs nothing to dose 1,024" needs
NO-HARM on both streams at both marks. Any HARM is reported to Luan: under decision 2 a retention cost of
re-pointing is Luan's trade.

## 5. Sizing and seeds

- Pilot: 4 fresh dev seeds (to claim via the coordinator), all three arms. It fixes the margins and the
  paired SD and checks the instrument. It is never counted.
- Confirmatory: n from the pilot SD for power 0.8 for NO-HARM at a TRUE DIFFERENCE OF 0 (one-sided
  0.025, margin as above), per stream at N = 1,024, the larger n wins; the cap is set by D with the pilot.
  A block of n fresh seeds is claimed before the run. COIN and NOCOIN only.
- n is sized at 1,024 only. The co-primary at 512 is unsized: it may read NOT SHOWN, which is never a
  null.
- Cost: no teaching, no grown unit. About 768 joins and 6 reads x 5 gains x 2 streams per arm and seed;
  the join itself is milliseconds after the incremental compile, so the reads dominate (to be timed on
  the pilot).

## 6. What it can and cannot say

- Seed-law joiners are not grown units and may fire differently. This read shows what re-pointing does
  at dose; the bystander read of (b) covers grown units at the contrast's small dose.
- It reads MC on E1's synthetic streams, not a posed problem's answers (no posed read REACHES ANSWERS
  yet: answers re-read, PR 31 67c7eac2).
- It says nothing about the mean-weight drift from AMENDMENT 1's sign forcing beyond 1,024 (owed ruling).

## 7. Build points (after C+D sign)

`feed_readout`: a dose driver over `pool_cell`'s streams with a frozen born readout (5a refits; this
does not), the mark loop, the PLANT-FLIP subclass in tests only, and a reader that applies section 4.
Reds: exact-zero NOCOIN (and a planted one-entry re-point that breaks it), plant fires, law_met refusal.
````

## Y28. The arm that re-points nothing, and the bystander read: pre-data amendment r1 (2026-12-11), whole file

Source: `pull request 31:docs/handoff/join-dose/NOCOIN-ARM-PREDATA-DRAFT-1211.md`, lines 1,88 (commit f55cbc925).

````text
# JOIN-NOCOIN arm and bystander read for the join contrast: pre-data amendment, r1 (2026-12-11, SIGNED by C and D on these folds)

Status: r1 folds C+D's conditions of 2026-12-11 ~00:39Z (r0 was the draft). An amendment to the FROZEN contrast (FREEZE-JOIN-CONTRAST-1205.md,
prereg r2 at JOIN-CONTRAST-PREREG-DRAFT-1205.md); it takes effect only when both sign, and only for a
run that has not started. Asked for by C+D's ruling of 2026-12-11 (item 4); source proposal PR 65
acef352fa, note r2.1 R5 (b) and (c). The contrast itself stays ON HOLD: readout encoding row (T131),
the c1d/ac1d re-screen on the taught learner (pre-data line ca7b45fa), and no run above 256 units
without its own amendment (hold note, 2026-12-11).

## 1. Why

A join does three things at once: the unit enters the pool with its row and encoder row, its feed column
is retired, and old entries are re-pointed (the coin). The frozen arms move all three together, so a
gain cannot be credited to the re-pointing (P8 item 3). The live join now runs without the coin
(REPOINT_RULE, 2026-12-11) until a read credits it. This arm is that read's control.

## 2. Added arms (paired with the frozen ones: same seed, same population, same teaching stream)

- **JOIN-NOCOIN**: JOIN's joins in the same unit_id order with `coin=False` (row N and the encoder row as
  in JOIN; no old entry moves; the feed column is retired as in JOIN).
  - JOIN - JOIN-NOCOIN on the primary (reuse on B) = what re-pointing adds: a GATED SECONDARY (section 5).
  - JOIN-NOCOIN - FEED on the primary = what entering the pool adds without it.
- **FEED-KEPT** (instrument only, never a live design: "one identity, one path"): JOIN-NOCOIN's joins
  with the unit's feed column kept. It separates a same-process miss caused by retiring the feed
  (common to JOIN and JOIN-NOCOIN) from one caused by the join itself (note R5 (c)).

## 3. Added read: bystander problem Z

- Z = a saved, solved problem none of whose units is joining, on the same pool, with its readout fitted
  before the joins and zero weight on every later joiner by name. Z is drawn ONLY from problems the
  recurrence-reach census (feed_readout.REACH_CENSUS) labels REACHES ANSWERS, or at least REACHES LINES:
  re-pointing changes recurrent entries, which a one-tick posed read cannot see (C+D fold b, D). A
  one-tick Z reads NOT READ, never NO-HARM.
- Exact-zero premises (C+D fold c), each checked at run time, the check VOID by name if one fails:
  (i) the feed column is actor-carried: it drives the pool only through percept_fed on the owner's
  posed fork, never on the wake tick; (ii) without the coin no born row points at a joiner
  (np.any(pool.pre[:256] >= 256) is False after JOIN-NOCOIN's joins). A later change that feeds on the
  wake tick voids the check by name.
- Z is re-read in every arm right after the joins and BEFORE the same-process re-read of A, so it
  survives the stop rule (a stopped seed still has its Z read).
- JOIN - FEED on Z = the cost of re-pointing at the contrast's dose (reported with the dose read's
  labels and margin form: HARM / NO-HARM / LOSS WITHIN MARGIN / NOT SHOWN).
- JOIN-NOCOIN - FEED on Z is predicted to be exactly zero (no old row changes, joiners unread). Any
  nonzero value voids the seed by name (instrument check).
- Which problem is Z is fixed with the population, from the screen's SEPARABLE candidates, before any arm
  runs; if no such problem is solved on a seed, the seed's Z read is NOT READ (the seed still counts for
  the primary).

## 4. The red this arm owes (must fire before any counted seed)

R1's planted reuse effect (B's labels a function of the joined units' input slots) cannot separate JOIN
from JOIN-NOCOIN, since the readout reads joined units directly in both. Added red **R5**, placed on a
problem the recurrence-reach census labels REACHES (ANSWERS, or at least LINES), since a one-tick read
cannot carry a re-pointed effect: the same plant,
read with B's readout held at ZERO weight on the joined units, so the effect can reach the readout only
through re-pointed entries; JOIN must beat JOIN-NOCOIN on it (constructed scores in
tests/test_join_contrast_reading.py, then the pilot's plant run). Without R5 firing, a zero JOIN -
JOIN-NOCOIN difference is a blind instrument, and the attribution reads NOT READ.

## 5. Decision rule, added branch (the frozen branches are unchanged)

The frozen correction family stays at three (vs FEED, JOIN-RAND, JOIN-PERM), unchanged. JOIN -
JOIN-NOCOIN is a GATED SECONDARY in a fixed sequence: read only if JOIN beats FEED under the frozen rule,
then at its own one-sided alpha 0.05 (nothing spent before it is re-used).
- **Re-pointing CREDITED**: the gate passed, JOIN beats JOIN-NOCOIN at that alpha, R5 has fired, and
  Z's JOIN - FEED reads NO-HARM. Then (and only then) re-pointing may be proposed for the live
  join, as Luan's call with the dose read's result beside it.
- **Re-pointing NULL**: the gate passed, the secondary is powered for 0.05 on JOIN - JOIN-NOCOIN
  (one-sided .05, power .8) and they do not differ: the null is recorded with its scale (m joins onto 256), re-pointing stays off
  the live path, and deleting it waits for one re-test at least ten times larger (P8 amendment).
- **INCONCLUSIVE**: unpowered, the gate did not pass, or R5 did not fire. Licenses nothing. Said now:
  if the population has no problem the census labels REACHES (today it has none at ANSWERS, and the
  contrast's A/B pair c1d/ac1d are one-turn, BLIND), this branch is INCONCLUSIVE BY CONSTRUCTION.
- **Gain with a cost**: credited on reuse with Z or the dose read showing HARM: the trade is decision 2,
  Luan's.
- Any join row with `law_met: false` voids its seed for every coin arm (never pooled).

## 6. Seeds and cost

The added arms run on the frozen block (772000-772063) and the pilot seeds, in the same process order as
JOIN; seed count unchanged unless the powering in section 5 needs more, which is sized on the pilot and
claimed before any counted seed. Cost: about +2 arms over the frozen four (+50% wall time per seed).

## 7. Build points (after C+D sign and after the hold lifts)

`feed_readout`: JOIN-NOCOIN and FEED-KEPT arms through `join_fed_unit(coin=False)` and a feed-kept
variant (instrument only, refused on any live path), the Z read before A's re-read, `join_contrast_reading`
with the gated secondary and the added branch (the frozen family untouched), R5 with constructed scores.
````

## Y29. Recurrence reach: result r1, whole file

Source: `pull request 31:docs/handoff/recurrence-reach/RESULT-1205.md`, lines 1,45 (commit f55cbc925).

````text
# Recurrence reach: result r1 (2026-12-05, pre-data text r2 at 1964d28b, driver 328fb71d)

UNCERTIFIED, draft PR 31. Posed code 9ae29fd4 (clean tree), brain seeds 100-107, 10 teach
epochs, 11 problems, 0 bind errors, the R2 latch never closed, no seed VOID (ENC0 moved lines and
NEG/ZERO had other params and moved lines at T_in 2 on every seed and problem). Rows: out/,
reader read.py, its output READ-OUTPUT.txt.

| Problems | Turns | Label | NEG lines moved (min-max over seeds) | answers changed |
|---|---|---|---|---|
| ii.xor, ii.twin, aii, c1d, ac1d | 1 | **BLIND** | 0 (0 membrane values too) | 0 |
| i.S0C0, i.S1C0, i.S0C1, i.S1C1, U, U_S | 3 | **REACHES LINES, answers NOT READ** | 170-242 of 2048 (ZERO 96-151) | NOT READ (see below) |

Answers (r1, C+D reading 20:14Z): no learner is solved in any of the 88 cells. The encoder control
(ENC0) changes an answer in only 14 of the 48 three-turn cells (17 of 40 one-turn); elsewhere the
unsolved learner gives one constant answer, so answers are NOT READ wherever ENC0 flips none (34
three-turn cells). Report only (C's post-hoc count): in the 14 live three-turn cells, reversed or
zeroed wiring changes an answer in 13. The answers question is owed to a re-read with solved
learners (ANSWERS-REREAD-PREDATA-DRAFT-1205.md), run once after the T4 re-cut read names the reader.

Held read today (merged (a2), C+D): on the five 1-turn problems it is HELD BY STRUCTURE / NOT READ,
pinned by a red that fails when read length or carry changes, so the label is re-read then; on the
six 3-turn problems it is reported, not counted. In both cases a join or leave row's held read
judges nothing about the wiring today and may not be cited as no-harm evidence; a lost held item
still holds the join or leave. The transaction stays as built; today's protection for a join is the
pool-level m=320 read plus the wait while a problem is open. No change to the pool config or F32's
reset on this evidence (the read-length x reset-vs-carried row on posed accuracy is the posed-path
owner's).

Cause, 1-turn problems: carried with no reset (C1) moves 63-100 of 1024 lines (c1d/ac1d 778-1023 of
8192) and T_in 2 (C2) moves 21-93 (c1d/ac1d 390-582), so each change alone restores reach; scaling
the weights x16 (C3) moves 0. By the text's rule the block is the first tick after a reset: with
T_in 1 the read is that tick, and no earlier spike exists for recurrence to deliver. Magnitude is
not the cause.

Join-sized cell (report): on 1-turn problems, single joins and the 8-join copy move 0 lines. On
3-turn problems a single join moves at most 2-9 born lines, the 8-join copy 0-27 of 2048, and
answers changed in 2 of 48 (seed, problem) cells (i.S1C0 seed 100: 3; i.S1C1 seed 103: 2).

Disclosures:
- The learners are not solved: intact correct is near chance (for example ii.xor 0-2 of 4, i.* about
  4 of 8). Answer counts are from 10-epoch unsolved learners, learner seed 0 on every brain seed.
- The six 3-turn problems read the same turn texts on a seed, so their line counts are identical;
  only answers differ.
- REACHES LINES is bound to the reader at 9ae29fd4 and is re-read after any readout-encoding change
  (T131).
````

## Y29b. Recurrence reach, answers re-read: draft head

Source: `pull request 31:docs/handoff/recurrence-reach/ANSWERS-REREAD-PREDATA-DRAFT-1205.md`, lines 1,10 (commit f55cbc925).

````text
# Recurrence reach, answers re-read: pre-data DRAFT r1 (2026-12-05)

UNCERTIFIED, draft PR 31. Owed by the C+D reading of RESULT-1205.md (20:14Z). Nothing built or run.
Runs ONCE on today's posed reader as built (pre-data edit 2026-12-05 ~21:15Z below; this replaced
"after the T4 re-cut read names the reader"). `<READER>` = the PR 48 commit the shared driver runs. Seeds: brain seeds 48745-48752 (SEEDS.md line 98,
board sha256 4faf907f...e5a8e205, one read, no reserve, PENDING-REVIEW).

## Question

On problems where a posed learner is SOLVED and its answers can move at all, does the brain's
````

## Y29c. The recurrence-reach census as code

Source: `pull request 31:src/snn_data_lake/growth/feed_readout.py`, lines 341,384 (commit f55cbc925).

````text
#: The recurrence-reach census (docs/handoff/recurrence-reach/RESULT-1205.md, rows digest
#: 5486d8ec7817), measured on posed code 9ae29fd4 and bound (C+D, 2026-12-05 ~21:45Z) to the posed
#: reader tree 8d7c3636 (READER_SRC of the answers re-read, ANSWERS-REREAD-PREDATA-DRAFT-1205.md):
#: that re-read's one-turn check on the tree carries the labels over; if it reads VOID the one-turn
#: labels go to NOT MEASURED. Re-read after any readout-encoding change (T131) before it is relied on. "answers" = REACHES ANSWERS (none today), "lines" = REACHES
#: LINES with answers NOT READ (no learner solved; answers re-read owed), "blind" = BLIND.
REACH_CENSUS = {
    "reader": "8d7c3636",
    "answers": (),
    "lines": ("i.S0C0", "i.S1C0", "i.S0C1", "i.S1C1", "U", "U_S"),
    "blind": ("ii.xor", "ii.twin", "aii", "c1d", "ac1d"),
    # the conditions the census was measured under (C+D fold, 20:2xZ)
    "conditions": {"T_in": 1, "reset_per_event": True},
}


def posed_read_conditions():
    """The posed read's conditions as built: the pool's read length (PD_POOL_CONFIG T_in) and
    whether PosedActor._effect resets the fork's carriers per event."""
    import inspect

    from snn_data_lake.instruments.g5_readout_cells import PD_POOL_CONFIG
    from snn_data_lake.readout.posed_problem import PosedActor

    effect = inspect.getsource(PosedActor._effect)
    return {
        "T_in": int(PD_POOL_CONFIG["T_in"]),
        "reset_per_event": "pool.reset_carriers()" in effect and "pool.count = 0" in effect,
    }


def read_label(problem_id):
    """The (a2) label of a held read of `problem_id` by REACH_CENSUS; NOT MEASURED for every
    problem when the posed conditions as built differ from the census's (D)."""
    if posed_read_conditions() != REACH_CENSUS["conditions"]:
        return NOT_MEASURED
    if problem_id in REACH_CENSUS["answers"]:
        return JUDGED
    if problem_id in REACH_CENSUS["lines"]:
        return LINES_ANSWERS_NOT_READ
    if problem_id in REACH_CENSUS["blind"]:
        return HELD_BY_STRUCTURE
    return NOT_MEASURED

````

## Y30. How the join design note words Luan's standing rule of 2026-12-05 08:39Z

Source: `pull request 31:docs/handoff/JOIN-CALLER-DESIGN-1205.md`, lines 1,6 (commit f55cbc925).

````text
# Join-fed unit live caller (T117a): design note, options and recommendations

Draft, 2026-12-05, cloud thread "Build the join-fed unit live caller". UNCERTIFIED, NOT TO MERGE. Nothing here is
ruled. It is written for the reviewer A + B debate under Luan's standing delegation of 2026-12-05 08:39Z (research
rounds + debate rounds, then proceed on the outcome). Code cites are to PR 23's head (claude/project-thread-sc86l2,
4a5af21) unless a line says main (f37dd1bf). Nothing in src is edited by this note.
````

## Y30b. How another record words the same rule

Source: `pull request 31:docs/handoff/phase-b/DEBATE-ITEMS-2-1205.md`, lines 1,6 (commit f55cbc925).

````text
# D4 Phase B: two open design items for reviewer debate (2026-12-05, round 1 input)

Branch claude/project-thread-mk8trc at 092d9657, UNCERTIFIED, NOT TO MERGE. The ports already built (ALIF, AdEx,
resonate, SRM, Izhikevich) are in their owner modules with R4 parity tests (tests/test_phase_b_models.py). Neither
item below is settled by the D4 PREREG text or by A22. The standing rule (owner, 2026-12-05 08:39Z) applies: research
and debate rounds, then the build proceeds on the reviewers' joint recommendation. Measurements are cloud numbers.
````

## Y31. The owed log: its head

Source: `pull request 31:docs/handoff/JOIN-CALLER-BATTERY-OWED.md`, lines 1,3 (commit f55cbc925).

````text
# Join-fed unit live caller (T117a): battery-owed log

Branch claude/project-thread-a4e6s9, base main f37dd1bf. UNCERTIFIED, NOT TO MERGE. No battery run (Luan, 2026-12-05).
````

## Y32. The owed log: what is carried for the live caller, scale lines, and the hold on live joins (2026-12-05)

Source: `pull request 31:docs/handoff/JOIN-CALLER-BATTERY-OWED.md`, lines 49,68 (commit f55cbc925).

````text
- 2026-12-05 C+D confirmed PR 31 at f5d4725e. Carried for the live caller:
  (1) The caller joins only through join_in_transaction, never join_fed_unit directly; that goes
  in the caller's red when it is wired (C).
  (2) For the first-live-join ask (D): growth is problem-driven and a problem at its budget stays
  open, so under the "wait" default a brain with any standing unsolved problem never joins and
  the JoinWaits count only grows. Read the default as "joins stay off until readout widening (R2)
  lands", not as a short delay. The T131 result bears on taking R2 off hold.
  (3) Low, for brain.py's owner: make_brain's docstring lists posed_code_crossing but not
  neuron_models.
- 2026-12-05 scale: per-join cost stays O(N) (whole-pool fingerprint + compile); past ~10^6 units needs an incremental fingerprint/compile = record-format row (reservoir record owner). JOIN-SCALE-NOTE-1205.md.
- 2026-12-05 batched replay (C+D 19:22Z): the final battery runs the row-by-row path (replay_structure(..., batch=False), rebuild_joined_pool(..., batch=False)) over every journaled ledger as a NAMED AUDIT: the batch checks only the last (or watermark) row's params, so a corrupt middle row's params pass it (pinned by tests/test_join_batched_rebuild.py::test_a_wrong_middle_row_params_pass_the_batch_and_only_the_row_by_row_audit_sees_it).
- 2026-12-05 scale (C+D): the params fingerprint is a 32-bit CRC and does not cover encoder rows or Dale signs: thin as the only structural proof at millions of units. The record-format row should use a strong per-row hash combined incrementally (also makes a join O(k)). Each transaction scans every ledger event several times: grows with the lake, not the pool.
- 2026-12-05 batched replay still grows pre/w/w_in by a list round trip per row (grow_rows over tolist), O(N k) per row in Python; only compile + fingerprint are deferred. n=256, 32 rows: 0.092 s row by row vs 0.053 s batched.
- 2026-12-05 (D 19:45Z): the row-by-row audit must actually RUN in the final battery (not only exist). Each join still copies whole arrays, so the batch saves a constant factor, not an order, until the incremental hash + compile row lands. The first live restart on the batched path stays Luan's own yes.
- 2026-12-05 MEDIUM (D 19:58Z), fix when the live caller wires join rows into Brain: Brain._restore_reservoir catches every Exception and returns "refused: fresh pool", so a re-raised MemoryError/OSError from the batched replay would become a silent fresh 256-unit pool at boot. That catch must let host faults through, with a red. Not live (Brain passes no join rows).
- 2026-12-05 low (C+D): after a re-raised host fault the pool (and rebuild_joined_pool's caller's pool) is half replayed and uncompiled: unusable; no caller may catch the error and keep using it (docstring line added in _fall_back).
- 2026-12-05 low (D): _at_rest makes a whole-pool copy before the snapshot copy, so a batched restart holds about three pools at peak.
- 2026-12-05 (D): batch_log is in-process only; it reaches state() when the Brain wiring lands, as the leave digest log does.
- 2026-12-05 (C+D 20:14Z): joins stay OFF the live brain until the answers re-read (recurrence-reach/ANSWERS-REREAD-PREDATA-DRAFT-1205.md, after the T4 re-cut names the reader) exists; until then a join/leave row's held read judges nothing about the wiring and is never no-harm evidence. The first live join stays Luan's own yes.
- 2026-12-05 fingerprint v5 (C+D decided, POOL-FINGERPRINT-V5-DESIGN-1205.md r1): Luan's own yes, in the one combined restart ask: the live writer's step v2 -> v5 on the real lake (backup + rollback named), any real-lake record migration, any change to stored weight precision. Owed: joins many units per transaction at 10^9 with the written bisect rule; incremental compile + reverse index; capacity-doubling arrays; ledger index on-disk form (G3) before 10^6 joins.
````

## Y33. Join and leave cost at scale: note for C and D, whole file

Source: `pull request 31:docs/handoff/JOIN-SCALE-NOTE-1205.md`, lines 1,59 (commit f55cbc925).

````text
# Join/leave cost at scale: note for C+D (2026-12-05, r0)

UNCERTIFIED, draft PR 31. Nothing built from this note yet.

## Measured (fixture pools, k = 8, cloud box; docs/handoff/join-scale/timings-1205.jsonl)

| n | m joins | pool deepcopy | one join (dry + apply) | rebuild of m rows | leave plan + dry |
|---|---|---|---|---|---|
| 256 | 32 | 0.017 s | 6.9 ms | 0.14 s | 1.7 ms |
| 2,560 | 32 | 0.030 s | 65 ms | 1.39 s | 29 ms |
| 25,600 | 32 | 0.195 s | 0.81 s | 17.1 s | 0.29 s |
| 2,560 | 256 | 0.029 s | 78 ms | 14.2 s | 18 ms |

One join is O(N): it grows `pre`, `w` and `w_in` through list round trips (`grow_rows(...tolist())`),
recompiles the whole table and fingerprints every parameter twice (the staged `params`, then the
re-anchored `boundary`, which is the same value). The profile puts about 45% in the two fingerprints
and about 20% in the compile. A restart rebuild replays m rows one by one, so it is O(m * N * k): at
25,600 units, 32 joins already take 17 s; at a million units a thousand joins would take hours.
The transaction's pool copy is not the cost (0.2 s at 25,600, linear, once per transaction).

## Proposed, in order

1. **Batched rebuild** (rebuild_joined_pool / replay_structure). Apply every row's structural edit
   to the arrays (row N, retargeted entries, encoder row, leave edits), compile and fingerprint once,
   and compare with the LAST row's journaled `params`. The fingerprint covers all of `pre`, `w` (and
   `self_w`), so an equal final value means the same structure. On a mismatch, fall back to today's
   row-by-row replay, which names the first diverging row. Cost O(m * k + N * k).
   Reds: on the same ledger, the batched and row-by-row paths give byte-identical `pre`, `w`,
   `w_in`, signs, carriers, `boundary` and `_joined`; a planted wrong row is still refused with the
   row named (via the fallback); a ledger with a leave between joins replays to the same pool.
2. **One fingerprint per join** (apply_join). Set `boundary = staged` instead of fingerprinting the
   new state again. Red: the boundary is byte-identical to today's on a join chain. Saves about a
   fifth of a live join.
3. **Not worth doing before R2: copy-free or copy-on-write staging.** The copy is small next to the
   apply, and the before/after read needs a whole second pool to read. Keep `deepcopy`.

## Owed at scale, not proposed now

Per-join cost stays O(N) after (1) and (2), because the fingerprint and the compile see every unit.
Past about 10^6 units this needs an incremental fingerprint (per-row digests combined) and an
incremental compile. That changes the journaled `params` value, so it is a record-format row of its
own (reservoir record v4's owner), not a fix here. Logged in JOIN-CALLER-BATTERY-OWED.md.

## Ask

C+D: confirm (1) and (2) as written, with their reds, or name a change. I build them only after.

## Built (after C+D confirm, 19:22Z merged shape)

(b) boundary = staged in apply_join and apply_leave. (a) batched replay as a deferral inside the
same apply code (`KernelLsmPool._deferring`; replay_structure(batch=True) and
rebuild_joined_pool(batch=True) on a pool at rest), every per-row refusal in order, params checked
at the last applied row (the watermark row when until_rows stops the replay), any refusal or
mismatch restores the start and replays row by row. Reds: tests/test_join_batched_rebuild.py
(byte-identical whole state incl. _left, leave digest log, model ids, self_w with a leave between
joins and an autapse joiner; the 09:10Z chain; watermark between two joins; wrong last row and
cheap refusals fall back; a wrong middle row passes the batch and only the audit refuses it; a pool
not at rest goes row by row; one fingerprint keeps the boundary). Owed lines in
JOIN-CALLER-BATTERY-OWED.md.
````
