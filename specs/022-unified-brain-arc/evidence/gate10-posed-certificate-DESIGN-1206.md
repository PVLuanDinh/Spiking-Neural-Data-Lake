# Gate 10 design: certify the code the posed read actually uses (DESIGN TEXT r1, 2026-12-06; r0 confirmed for build by A+B with conditions, folded below)

Status: design text only. Nothing is built and nothing is run. Owner: G3 runners thread (PR 23). Asked for by
reviewers A+B (DECIDED, both S, relay 2026-12-06 02:05Z), with points from C (02:07Z) and A (02:07Z).
Finding: gate10-certificate-chat-learner-FINDING-1206.md. Owed row: multi-problem-port-build-1205.md,
"gate 10", and its addendum. Code facts below were read at PR 23 ce680352; file:line references are to that
tree.

## 0. Standing refusal and standing rule (until this design is built and confirmed)

- **Refusal (C).** A CAPACITY kind licenses admission (G3 plan 2.4). On the posed path that kind is computed
  on the chat learner, while the actor's Part D learner is the one being taught. So until the fix lands, no
  admission through `CanonicalGrowthAdapter` with diagnosis on may feed any of these:
  - a counted arm;
  - a G9 seed;
  - a live pose.

  The GROWN_LICENCE and FROZEN_ONLY_LICENCE labels on posed-door rows rest on the wrong learner and carry the
  gate 10 label. Today nothing counted runs this way: T6b and the G10 generations run with diagnosis off, and
  G9 is on HOLD. Build owed with this design: the refusal FAILS CLOSED (r1, A). It refuses ANY
  `CanonicalGrowthAdapter` run with diagnosis on, unless the run is explicitly marked uncounted (fixture or
  dev). It is never a refusal only of runs flagged counted. A red covers it, and it is lifted only for
  diagnoses that go through section 2's keys.
- **Standing rule (A).** Wherever a posed-path design names ii.xor, ii.twin or c1d as a "capacity / needs
  growth" problem for the actor, that premise must come from the posed learner's own no-growth arm. It never
  comes from the chat-learner readings (canonical-adapter-problems, certificate-afferents, PR 31's screen).
  This covers the join contrast and the T117a join-caller notes.
- **Arm path (B).** Readings applied to an arm-path learner stand with the label only (G3 arms, C16). The
  canonical incumbent the adapter diagnosed is the same 52-input learner class that ArmLearner teaches.

- **History-aware adapter note (D).** The note in canonical-adapter-problems-1205.md (owed to C+D,
  BATTERY-OWED-PR23-SORTED.md line 50) proposed passing joined-history texts through the adapter's diagnose,
  so that i.* could be screened and posed. As built, that screen reads the chat learner. Its option (b),
  moving the certificate onto the code the actor reads, IS this design: the pool key of section 2 carries
  the history. Its option (a), the joined-text proxy plus a pool-feature control, cannot license a screen
  on its own (route (2), refused below). That note is superseded by this design, and no i.* screen runs
  before this design is built.
- **T131 carry (D).** The c1d eligibility screen is re-run under the adopted reader, and that run is a
  future screen. Build condition: it reads the learner the posed path teaches (the actor's Part D learner,
  through section 2's keys), never the adapter's chat-learner diagnose.

## 1. Route

**Route (1), the default: certify the code the posed read actually uses.**

**Route (2), briefly: is the 52-line chat learner's code a sound proxy for the actor's Part D learner?** No
real condition exists. The two learners read different inputs:

- The chat learner reads `rank_code(text_features(text, 52))`, the text's own code.
- The Part D learner reads `rank_code(reader.lines(pool_features(fork, text, feed)))` (posed_problem.py
  1308-1323), with `n_in = PD_H = 256` and `t_post = n_in`. That input is the mean spike activity of the
  reservoir fork, driven by the text code through the fixed encoder W_in, by the episode's earlier turns,
  and by the grown units' feed.

Inseparability on one code says nothing about the other:

- A nonlinear expansion can make an inseparable text code separable. That is the purpose of a reservoir, and
  the recurrence-reach census shows the fork's lines do move.
- In the other direction, a pool can merge items that the text code keeps apart.

A proxy would need a map from text-code separability to pool-code separability that holds for every pool
state and every feed. No such map is known, and the census shows the codes differ. **Route (2) is REFUSED.**
The two would agree only where the fork is the identity on the text code, which is not the reservoir the
owner chose (ruling 2026-12-05: the every-tick reservoir is "the" reservoir).

## 2. Keys for Part D: what is read at read time

At read time the Part D readout reads the following (posed_problem.py 1295-1325):

1. The fork's carriers are reset and `count = 0`.
2. For each turn of the episode, in order:
   - the grown units' latencies on the turn's text ranks, through the return port's afferents;
   - `phi = segment_psp(units, ...)`;
   - `feed = self.feed @ phi`, zero-padded to the pool width;
   - `features = reader.lines(pool_features(fork, text, feed))`.
3. `learner.respond(features)` takes the LAST turn's features. It encodes them by `rank_code`: a descending
   stable sort, so ties go to the lower index (rank_order_coding.py 23-29).

**The key of one item is `rank_code(features at the probe turn)`.** It is a fixed function of:

- (a) the episode's whole turn list, not only the probe text;
- (b) the reservoir's structure at fork time (`params_fingerprint`), because each event forks the CURRENT
  live reservoir (`reservoir_of()`, posed_problem.py 221-224);
- (c) every unit that drives the read, with its input weights, threshold, window and `t_post_g`;
- (d) the actor's feed rows;
- (e) the return port's afferent state, which is a function of the episode clock and the unit outputs.

Within one structure fingerprint, with frozen units and frozen feed rows, the same item gives the same key at
every read. This is the reset-fork guarantee F32 and the "every event is a prefix from its episode's first
turn" check.

**Leaks and how the kinds are told apart:**

- **Reservoir structure moves** (D3 adaptive threshold, joined pool lines, a structure resume). The keys
  move with it. The certificate records the `params_fingerprint` it was computed under, and a growth
  decision reads it only under the same fingerprint. A changed fingerprint makes the certificate STALE: it
  is recomputed, never reused.
- **Episode history (multi-turn problems).** The pool carries the earlier turns, so the key already contains
  the history the pool keeps. That replaces the chat learner's `history_texts` pass. Take two taught items
  with equal keys and different labels (k > 0):
  - Identical turn lists: **DATA** (contradictory, unchanged).
  - Different turn lists that the pool collapsed to one key: **STATE** (the read lost a difference that was
    in the input; memory kinds, not capacity rows).

  STATE+CAPACITY is read as today. The STATE items are dropped, and if the remaining items still carry a lift
  witness, CAPACITY is added.
- **Return port afferents** depend on the episode clock and on unit outputs, and unit outputs move as their
  return rows learn. The key is therefore taken with the afferents as they stand at the certificate's
  `taught` read: the same queue the read uses, one copy, as in certificate-afferents-1205.md. It is
  recomputed after any deposit to a return row.
- **No certificate is possible** while either of these holds, and the certificate reads REFUSED (never
  CAPACITY):
  - the actor is mid-episode;
  - the actor has a resume or refusal outstanding (`reread_owed`, a refused carrier).

## 3. Linear drive and exactness

The Part D learner is a `SpikingInteractionLearner` (g5_part_d_cells.py 261-264). Its drive per label neuron
is `v = sum_i w_i * PSP(t_post - rank_i)`, which is linear in the one-hot lift over (line, rank) pairs.
`capacity_certificate.lift_keys` builds that same lift for the chat learner. Its size is n_in x n_in columns
per label neuron (256 x 256 = 65,536 at PD_H), and an item has n_in nonzero entries.

The grown units do NOT add columns. On Part D they act through the pool feed (step 2 above), so their effect
is already inside the key. That is the difference from the chat learner's `("g", j, latency)` columns.

**Exactness is kept, with no tolerance:**

- The key is integer ranks, so the Farkas witness is checked in exact `Fraction` arithmetic over integer
  keys, as today (`check_farkas`).
- The reals enter only through the ORDER of `features`. On `KernelLsmPool`, `features` = total spikes over
  `t_in` ticks divided by `t_in` (recurrent_pool.py 496-501). Spikes are 0/1, so every feature is an integer
  count over the same `t_in`: two units' values are equal exactly when their counts are equal, and the order
  is exact. Ties, including the many all-zero silent lines, go to the lower index, deterministically.

Build red: every feature on a fixture read is `k / t_in` for an integer k, and the key equals `rank_code` of
those integer counts. If a host or pool kind ever returns non-count features, two rules apply:

- **Margin rule.** The certificate reads REFUSED whenever any two adjacent sorted feature values differ by
  less than 1e-9 x max|feature| without being equal. A near-tie is never resolved by guess.
- **Refusal, not pass.** A borderline LP support (a multiplier near `_TOL`) that fails the exact check gives
  no witness, which reads UNRESOLVED (no growth). The exact check stays the only acceptance.

**Scale of the check.** The witness system has `n_items x (n_labels - 1)` rows and one column per distinct
key used (at most `n_items x n_in`). Exact rational elimination runs on the support only, as today.

## 4. The whole driving population

The keys are taken with **every unit that drives the posed read**: the whole population (2d-i: every unit
drives every read; the problem id never selects). That includes:

- other problems' frozen units;
- retired units, which are excluded exactly as the read excludes them (inactive = no spike).

The certified unit set is asserted EQUAL to the read's driving set (the gate 10 xfail's second assert).

**Held silence and selectivity under that read:**

1. A frozen foreign unit enters the key through its feed contribution. Its weights are fixed by the freeze
   row, so it is a fixed part of the key, not a variable.
2. A unit of the problem being taught that is still open is also part of the key. When the certificate
   licenses an admission, the admitted unit must satisfy today's admission rule, the firing form "silent on
   every held text" (G10 amendment 1's backed rule, gc.silent_source). Then every solved problem's held keys
   are unchanged by the admission, because a silent unit adds zero feed. That is the build red: held keys
   byte-identical before and after an admission on the two-problem fixture.
3. A non-silent candidate is refused before it can change any held key, as today.

## 5. What SEPARABLE means

SEPARABLE = a weight setting that the Part D learner can REACH under its own rule, and that reads every taught
item right through the REAL `respond` of a detached copy, over the keys of section 2. "Some weights exist" is
not enough.

The cone is the one branch 3 builds now: `w_k = w0_k + E^T c_k`, with E the eligibility rows from
`_eligibility_rows` (post spike at `t_post`) and c bounded in sign by the teaching path. On Part D the sign
bound is derived from the arm's reward source:

- RSTDP_BRAIN: `producer.factor` can be of either sign, so c is unbounded in sign for every neuron the
  neuron mask allows;
- RSTDP_BYPASS: PD_OUTCOME, plus or minus;
- label-teaching arms: as on the chat learner.

The masked-out neurons are fixed. The derivation, per arm, is part of the build's review: a cone I state
without that derivation would be a guess.

Kernel note: with `t_post = 256` and `tau = 8`, `PSP(t_post - r)` is non-negligible only for the
latest-ranked lines (the least active, mostly the index-ordered silent ones). The lift witness does not
depend on the kernel; the reachable cone does. So SEPARABLE on Part D will often be harder to show than on
the chat learner. Where neither a witness nor a reachable separator is found, the reading is UNRESOLVED, as
today.

## 6. Stack

The Part D learner is built with `stack=None` (g5_part_d_cells.py 264, posed_problem.py 230). Its learning is
reward-modulated R-STDP with no plasticity stack, so:

- Part D's certificate is stack-OFF exact, and this design does **not** wait on G2's stack repair.
- The stack-ON carried certificate stays its own owed row (the chat learner and the testbed; BATTERY line
  115-116).
- If a stack is ever attached to a posed reader's learner, the certificate reads UNRESOLVED with the
  existing "stack ON" reason. A red covers it.

What waits on G2's repair is unchanged: the retention block, C16's re-run, and amendment (h)'s beta read,
all of which are arm path.

## 7. Controls and reds the build will need

1. **Plain asserts.** The certified learner IS `actor.reader.learner`, and the certified units ARE the read's
   driving set. The gate 10 strict xfails in tests/test_certificate_reads_the_posed_code.py flip to passing:
   their markers are removed, never loosened.
2. **Planted inseparable layout.** A Part D fixture whose keys are planted (equal-label XOR layout over four
   lines) is certified CAPACITY with an exact witness.
3. **Planted separable layout.** The same lines labelled separably are not certified. They read SEPARABLE
   through `respond` on a detached copy, or UNRESOLVED, but never CAPACITY.
4. **Key identity.** The key equals `rank_code` of the probe-turn features of the posed read, item by item
   (this is owed row L, the literal key equality, now writable because both reads share one code space).
5. **Exactness.** Count-valued features (section 3). The near-tie margin rule fires on a planted non-count
   feature vector.
6. **STATE versus DATA.** A planted multi-turn pair with different histories collapsed by the pool reads
   STATE. Identical turn lists with different labels read DATA.
7. **Fingerprint.** A certificate under a changed reservoir fingerprint is refused as STALE.
8. **Held keys and refusals.** Held keys are unchanged by a silent admission. Mid-episode and
   refused-carrier reads are REFUSED.
9. **Section 0's refusal.** A counted run through the adapter with diagnosis on is refused until this
   build. The refusal is lifted in the same commit.
10. **Stack.** A stack on the posed reader's learner reads UNRESOLVED.

## 8. Scale

The LP is per problem. Rows = `n_items x (n_labels - 1)`, independent of pool size. Columns = the distinct
(line, rank) keys used, at most `n_items x n_lines`.

| Lines | Columns, upper bound (32 items) | Note |
|-------|--------------------------------|------|
| 256 (today) | 8,192 | Same order as the chat learner's 52-line LPs, which take milliseconds |
| 2,048 (widening row) | 65,536 | Sparse; HiGHS handles it, and the exact check runs on the support only |
| Toward millions | n_items x n_lines | The per-item key is n_lines wide, so building the key alone is O(n_lines) per item, and the dense lift stops being practical well before millions |

At scale, the bound that holds is that the certificate is LOCAL to the lines the read uses. Two properties
make that possible:

- A line silent on every taught item of the problem has the same rank on every item only if its index-order
  tie position is the same. Under the stable sort it is not: a silent line's rank depends on how many lines
  are active. So silent lines cannot simply be dropped.
- The lift witness can be restricted to the lines active on at least one item, plus one "silent block"
  aggregate per item.

That restriction is a SOUNDNESS CHANGE and needs its own proof before it is used. The design therefore
states: exact and per problem up to 2,048 lines (to be measured at build, run time recorded per LP); beyond
that, a local or incremental certificate (restricted lines, keys recomputed only for lines whose counts
changed) is a NAMED owed row, not part of this build. An incremental form also fits the fingerprint rule: the
certificate is recomputed when the fingerprint changes, and only the changed lines' columns are rebuilt.

## 9. What stays Luan's

- Any change to how the live door diagnoses. That includes re-pinned fingerprints and the first live restart
  on a build that carries this certificate.
- The first live use of the new certificate in a growth decision.
- The first live posed growth.
- Turning `multi_problem_port` on for any home.

Building and testing on copies and throwaway homes is for the reviewers to settle. The section 0 refusal
needs no live step.

## r1: the reviewers' conditions (A+B, relay 2026-12-06 02:11Z), binding where they differ from r0 text

1. **Refusal fails closed.** See section 0. Red: an unmarked run with diagnosis on is refused, and so is a run
   marked counted. A run marked uncounted runs, and its rows say so.
2. **Staleness covers every input of the key, not only the fingerprint.** The certificate records digests of:
   - (a) the fork's full post-reset continuation state: `fork.fingerprint()` taken right after
     `reset_carriers()` and `count = 0`. It covers params, live edges and every KernelState array (v, thr,
     refrac, last_spike, sign), plus the sorted `_left` set;
   - (b) the driving unit set with every unit's weights, threshold, window, active flag and outputs;
   - (c) the actor's feed rows;
   - (d) the afferent state at the read.

   Any change to any of these reads STALE. Red: change one feed row and the certificate reads STALE.
3. **Fingerprint churn on a live home.** Read from code at ce680352:
   - `params_fingerprint` = crc of `params()` (pre, w, and self_w when an autapse is named) and the live edge
     table. It moves only on a structure event: a pool join (`apply_join`), a unit leaving or retiring (its
     weights zeroed), a lesion (front_end form only; a posed fork refuses a lesioned pool), or a restore that
     finds a changed structure. None of these happens per tick; each is a journaled event.
   - The post-reset continuation fingerprint (2a) also depends on whether `reset_carriers` -> `_start()`
     returns every KernelState array to its base value. If the adaptive threshold or refractory state
     survives the reset, that state moves with every live tick, and the certificate would be STALE at almost
     every read on a live home.

   The build MEASURES this (red): two forks taken around N live ticks with no structure event must give
   equal post-reset fingerprints. If they differ, the design returns to A+B before any use, with that stated.
   The D3 adaptive threshold (PR 34) is not in PR 23's tree. Its merge is a named re-check of this point.
4. **Held silence.** A unit admitted on the certificate's licence must be silent at EVERY TURN of every held
   episode, with afferents as they stand at the read. Section 4's exclusions, stated explicitly:
   - retired units read inactive (no spike, no feed);
   - pool lines joined after the actor's feed was drawn take a zero feed row (`growable.grow_rows`, as in
     posed_problem.py 1318-1320).

   The held-keys-byte-identical red uses a MULTI-TURN held fixture (a three-turn problem).
5. **STATE** licenses no growth. The problem stays OPEN and kind STATE is reported, until a pool-growth route
   exists.
6. **Cone.** The per-arm derivation waits for build review. Until it is reviewed, the SEPARABLE branch on
   Part D reads UNRESOLVED and no LEARNING_RULE_DEFICIT may be written on Part D (red). Terminal labels on
   Part D feed no claim until then.
7. **Stack-ON** carried certificate: its own owed row, for chat and arm learners only.
8. **Scale statement:**
   - exact and per problem;
   - measured at 256 and 2,048 lines, with LP time and key-build time recorded per LP at build;
   - key building is O(n_lines) per item, and the dense lift is impractical well before millions of lines;
   - beyond the measured width, posed growth decisions are REFUSED, never approximated;
   - the local/incremental certificate is a named owed row: its own soundness proof first, plus a dated P3
     line.
9. **The kernel (B's main condition; A files it as a finding for the readout owner).** Arithmetic confirmed
   from the code: `_psp(dt) = exp(-dt / tau)` for dt > 0 (interaction_learning.py 468-471). With
   `t_post = n_in = 256` and `tau = 8`, the most active line (rank 0) contributes `exp(-256/8) = exp(-32)`,
   about 1.3e-14 of the latest-ranked line's weight. So Part D's drive lives almost entirely on the
   late-ranked lines: the least active, mostly silent, in index order.

   Consequence: a lift witness (inseparable under EVERY kernel) may rarely exist on distinct 256-line pool
   keys, and the cone may rarely separate. Readings may then fall to UNRESOLVED (no growth): the fix can be
   sound and still never license growth on Part D.

   The build MEASURES the kinds on Part D fixtures (ii.xor, c1d; fixture seeds only, reported, no claim). If
   lift CAPACITY never fires there, the design returns to A+B with a kernel-specific branch ("not separable
   under this kernel", with a rigorous exactness rule), tied to the readout-encoding row (PR 46).

The three r0 open questions are settled by points 5, 6 and 8.

## Dated line 2026-12-06 (A+B 02:16Z): the reader-switch sequencing condition

The key is taken from the reader learner's OWN path: `PosedActor.posed_keys` calls `learner.encode` on the
features computed by `_turn_features`. The effect uses the same `_turn_features` helper (the read was moved into
it, unchanged). Nothing re-implements `rank_code`.

ENCODING FIELD, DECIDED by A+B (02:26Z, both P), BUILT:
- The certificate itself supplies "rank.v0", only for `SpikingInteractionLearner` named exactly. Any other
  reader learner class is REFUSED (fail closed).
- The digest records "rank.v0" with the class's qualified name, `n_in`, `t_post` and `tau`.
- No reader file is edited.
- An encoding change inside the same class is caught by the mandatory key-identity red.
- OWED: when the reader-adoption build adds an ENCODING constant to the learners, the certificate reads it
  and the supplied default goes away.

The lift and exactness rules (sections 3 and 5) are reader-specific, and are re-reviewed under any adopted
reader. OWED, a named dependency: a reader adoption (PR 46, T131) means rebuilding this certificate's key
rules under the adopted reader, as with the carrier-probe twin. The encoding author confirms the kernel
reading: a firing line weighs about 6e-13, silent lines exp(-(1+j)/8).

## Build record 2026-12-06 (fixtures and throwaway homes only)

**Built:**
- Section 0's fail-closed refusal, in `GrowthLoop.__init__` after the readiness gate, and in
  `Grower.pose_taught` BEFORE the owner binding. It accepts `uncounted=True` only; the pose row then carries
  `uncounted`.
- `PosedActor._turn_features`, the read's one implementation, and `PosedActor.posed_keys`, which reads a COPY of
  the fork, reset per episode as an event resets it, with afferents as they stand. It refuses while a
  structure resume is outstanding, and refuses if the post-reset state differs between episodes.
- `capacity_certificate.diagnose_posed`:
  - DATA when equal keys come from equal turn lists;
  - STATE otherwise, reported, with UNRESOLVED returned and no growth;
  - an exact lift witness gives CAPACITY;
  - anything else is UNRESOLVED with the cone reason, never SEPARABLE.
- `capacity_certificate.posed_stale`.
- A bound `CanonicalGrowthAdapter.diagnose` now certifies the posed code, with POSED_LICENCE, the
  population's unit ids in the log, and the digests. An unbound adapter keeps the chat branch, labelled as the
  certificate on the chat learner.

**Reds:**
- tests/test_gate10_posed_certificate.py (8);
- tests/test_certificate_reads_the_posed_code.py: the two gate 10 xfails now PASS with their markers removed,
  plus the refusal red;
- tests that pinned the chat certificate on a bound adapter were moved to an unbound adapter on the same Brain
  learner (test_certificate_live_probe.py) or to the posed licence (test_one_grower_t6b.py,
  test_canonical_adapter_ready.py).

**Churn, measured (fixture, seed 0, 50 live ticks; the live reservoir advanced 24 percepts):**
- (a) Fork: a fork of the live reservoir has the same post-reset fingerprint after the ticks; the actor's own
  fork digest and all keys are unchanged. **No churn.** The reset returns the KernelState to base.
- (d) Afferents: the digest CHANGES after every taught episode (port pending 0 -> 3 on 27 rows; the keys
  happened not to move). The episode loop sends no reset op between episodes, so the return queue carries
  across episodes.
- DATED LINE (B's branch, no new round): the certificate is computed per decision on that decision's own
  state. STALE only forbids reuse, and the adapter recomputes at every `diagnose`.
- FINDING for the reader owner (A's reading): a posed item's key can depend on the return queue left by
  earlier episodes. The reset-fork guarantee F32 holds for the pool, not for the return port's afferents.

**Kinds, measured** (fixture seeds 9900 (exposed) and 0; reported, no claim):

| Problem | Route | Items | Distinct keys | Kind |
|---------|-------|-------|---------------|------|
| ii.xor | zero units | 4 | 4 | UNRESOLVED |
| ii.twin | zero units | 4 | 4 | UNRESOLVED |
| c1d | zero units | 32 | 32 | UNRESOLVED |
| ii.xor | posed actor, 3 units | 4 | 4 | UNRESOLVED |
| c1d | posed actor, 3 units | 32 | 32 | UNRESOLVED |

Lift CAPACITY NEVER fires. As B predicted, on distinct 256-line pool keys the one-hot (line, rank) lift admits
no witness. So under r1 point 9 the design RETURNS to A+B for a kernel-specific branch ("not separable under
this kernel", with a rigorous exactness rule), tied to the readout-encoding row (PR 46). Until then the
posed path licenses no growth through the certificate.

**Times:**
- Measured, 256 lines: key build 0.008 s (4 items) to 0.045 s (32 items); LP 0.015 s to 0.18 s.
- Synthetic distinct keys, 32 items: LP 0.12 s at 256 lines and 1.4 s at 2,048 lines.
- Key build at 2,048 lines is OWED: no 2,048-line pool fixture on this path.

## Folds 2026-12-06 (A+B confirmed the build at e1f68dd4, relay 02:29Z)

- **Return neutering (A, FIXED):** `posed_keys` has no default for `return_neutered`. The adapter passes the
  actor's own `return_neutered`, the value `_effect` stored from the event. Red:
  test_the_adapter_reads_keys_under_the_actors_own_return_neutering.
- **Held silence on the admission path (A), OWED and BLOCKING:** the property of point 4 is pinned by a red,
  but it is not yet enforced at admission. Before the certificate licenses ANY admission on the posed path,
  the admission must check silence at every turn of every held episode, with afferents as they stand.
- **k > 0 (B):** any k > 0 returns UNRESOLVED (or DATA). The design's STATE+CAPACITY step (drop the STATE items
  and try the lift again) is NOT built. That is the conservative side: no growth.
- **Afferent churn (both):** "compute per decision" is ACCEPTED by this dated line. The finding (F32 holds for
  the pool, not for return afferents) is owned by the steps 6-8 / posed path owner, and by this thread for
  the multi-problem port. Owed on this thread's half, until a rule exists:
  - solve snapshots, held reads and drift reads on the posed path record the afferent state (digest) they
    were read under;
  - any claim that "an event is a function of structure + this event" reads "pool only".
- **FINDING, DECIDED W (both):** under today's reader (rank.v0) the posed path licenses NO growth through the
  certificate (every kind UNRESOLVED on ii.xor, ii.twin and c1d). There is no kernel branch on rank.v0. The
  kernel-specific branch is built for the adopted reader after the T131 ladder read (about 09:00-10:00Z
  Dec 6). Fallback (A): if the ladder fails or reads NOT READ, so that rank.v0 stays, branch K (on rank.v0)
  becomes the next design item.
  - Blocks: every certificate-licensed posed growth decision (PC-B, the port screen, the judged
    multi-problem rung, the join contrast's counted seeds).
  - Does not block: the arm path, the testbed, the capacity family's testbed half.

## Afferent recording, built 2026-12-06 (A+B YES to the owed line above)

- `posed_problem.afferent_digest(afferents)` is the one digest (sha256 of the sorted JSON of
  `{unit_id: [(arrival, weight)]}`); `posed_keys` uses it for its `afferents` digest.
- **Held reads** (`PosedActor.read_held`: the retire guard's trial reads, `held_items`, the port's
  binding reads) clear the return context before they read (`HELD_AFFERENTS`). Each read stamps the
  digest of the context it read under on the actor, `last_held_afferents`: always the EMPTY context
  (one empty arrival list per driving unit), whatever the queue a taught episode left. The read
  rolls its reset back. Red: test_a_held_read_stamps_the_reset_afferent_digest_whatever_the_pending_queue.
- **Solve snapshots:** the posed path has none today. The adapter has no `held_read` / `held_digest`,
  so `Grower.snapshot_off_loop_solve` cannot run on it. A posed solve snapshot, when built, reads
  through `read_held` and so is under HELD_AFFERENTS by construction.
- **Not done, stated:** the journal schema is unchanged (the digest is on the actor, not in a row;
  an optional row field is the reviewers' call). Drift reads are not traced on the posed path, so
  none record a digest. The teaching and validation reads carry afferents across episodes; their
  digest is the `afferents` entry of `posed_keys`, recomputed per decision.
- **Judged reads under H (A+B ruling, relay 2026-12-06 02:35Z), OWED, dated line:** return arrivals carry
  across taught episodes by design, but every judged read starts from an empty-arrival port (pending,
  pre, post all empty) on a rollback copy discarded whole, as `read_held` already does. The steps 6-8
  thread builds H on PR 48 (red d2d80eef pins today's carry; design row 78509e14; a versioned
  journaled `read` op). Knock-on here: the certificate certifies the code the judged read uses, so
  `posed_keys` will take afferents as a judged read sees them (EMPTY), the same as `read_held`, and the
  afferent digest then stops churning for judgments. Until H is confirmed and merged into PR 23 (the
  coordinator passes the sha), "compute per decision" stays. The afferent recording above stays useful
  for taught-episode rows; judged reads will read empty arrivals under H.
- **Afferent recording CONFIRMED by A+B (relay 02:36Z).** Checks from code: (1) `last_held_afferents`
  is not in `state_dict` (an explicit field list; the Brain's carriers are built from it) nor in
  `snapshot`/`rollback`, so a restored actor equals its twin (red added to the stamp test: the carrier
  JSON is byte-identical across a held read). (2) `GrownReturnPort.reset_context()` clears
  eligibility, `pre`, `post` AND `pending` (grown_code.py, reset_context), so H's condition 1 (all
  three empty at a judged read's start) already holds on the reset path.
- **OPEN owed question, nothing built (row field):** A: add an optional afferent-digest field the first
  time a journaled row's reading depends on a held read (retire-trial rows, or the posed solve snapshot
  when built), in that piece's own commit, with a replay red that rows without the field still load.
  B: not needed while every judged/held read runs on the empty context (H's op-version tag records the
  convention); add one only if a judged read is ever allowed on a non-empty context.

## Held silence on the admission path, built 2026-12-06 (A's owed and blocking item)

- **Where:** the posed `admit` op's live validation in `Brain._g9_apply_source` (brain.py), the one
  site every posed admission passes through (the adapter's `admit`, the port, any later route).
  Before the common writer appends, every admitted unit is checked against EVERY solved actor
  (its own problem included) by `PosedActor.fires_on_taught`: every turn of every taught episode,
  under the afferents a held read uses (the reset context, empty arrivals; the freeze-set red pins
  this against the crossings recorded inside real held reads; under H every judged read is the
  same). A fire refuses with `GATE10_HELD_SILENCE`, counted as
  `admit_refused_not_silent_session_only` in `posed_port_report`. A replay applies what was decided
  (no re-check), as the bind join does.
- **Why silence is enough on Part D:** a unit with no crossing gives PSP 0.0 (`segment_psp`), so
  its feed column adds nothing to the pool's input at that turn; the held read's features, and so
  its keys, are unchanged.
- **Reach today:** an admission onto a shared population is still refused by its own step, and the
  loop grows only unsolved problems, so the check bites on an admission onto a solved owner and is
  in place for the day admission on a shared population is lifted.
- **Reds:** tests/test_gate10_held_silence.py (loud plant refused only while a solved actor holds
  the texts, nothing installed, nothing appended, counted; a silent unit passes).
- **Fixture change, disclosed:** tests/test_r1_solved_line_set.py
  `test_a_join_and_an_admit_leave_every_posed_readers_state_and_line_set_unchanged` admitted a unit
  that fires on the SOLVED owner's texts; that admission is now refused, so it admits a silent unit.
  Its claim (reader state and line set unchanged across an admit) is the same. The file is the
  steps 6-8 thread's (PR 48).

### Held-silence folds (A+B confirmed 62d731b8 for today's reach, relay 02:44Z)

- **Solved only (both):** refuse on SOLVED actors only. For each other UNSOLVED actor the admitted
  units reach, the cold fires are counted per actor (`admit_fires_on_unsolved_session_only`,
  {actor: admissions}, session only, in `posed_port_report`). Interference on a learning actor can be
  transfer, so it is reported, not refused.
- **Condition 1, warm fires: form (a) BUILT** (A's recommendation). `posed_problem.afferent_bound`:
  the most carried return arrivals can add to a unit's drive at any step. One packet goes out per
  event, at start + t_post, and an event lasts more than 1.0, so a row's successive arrivals are at
  least 1.0 apart. Its carried arrivals therefore sum to at most weight / (1 - exp(-1/tau)), counting
  only positive-weight rows onto the unit.
  - `PosedActor.may_fire_on_taught(units, bound)` refuses when frozen-code drive + bound reaches
    threshold at any step of the window on any taught text. This is a superset of the cold check, so
    one test covers judged (cold) and carried reads.
  - LIMIT: the bound reads row weights as they stand at the admission. Rows onto the unit that learn
    later (a learning-on episode of the owner) are not bounded.
  - B's form, standing: a solved actor read warm is neither protected by this check beyond that
    limit nor measured. A fixture report of warm fires (units silent cold that fire with carried
    arrivals on held texts) is OWED before anyone reads solved actors warm.
- **Condition 2, judged texts: RECORDED, not extended.** Gate 10's claim covers TAUGHT items only (the
  first teach epoch, which holds every distinct taught text). Every judged read of a solved posed
  actor today (held_items, the retire guard's trial reads, the freeze set) reads that epoch. Any judged
  read on another split (held-out, exam, generated construction episodes) must extend the check to
  its episodes before it judges.
- **Reach (A's scale note):** the walk visits only actors whose population the admitted units reach
  (the owner, and every actor sharing its population). Ranks are computed once per distinct text.
- **Reds** (tests/test_gate10_held_silence.py):
  - cold-silent but warm-loud refused, and passes with no positive row;
  - actors on another population are not walked;
  - on a shared population, another actor's texts refuse if solved and report if not (the walk is
    read directly, because admit on a shared population is still refused by its own step);
  - a replayed loud admit applies with no re-check and nothing counted.

### Held-silence folds round 2 (A+B confirmed bab94619, relay 02:50Z)

- **Licence scope (both):** the check protects COLD reads at any later row weight, because cold
  silence depends only on the unit's frozen input weights and threshold. A licence claims cold
  protection only and must say so. OWED (A), with the warm-fire fixture report: before any warm read
  of a solved actor is judged, either re-check at each row-weight change onto those units or cap those
  rows.
- **Premise red (B):** test_one_rows_arrivals_are_at_least_one_step_apart_on_real_timing teaches one
  ii.xor episode eight times on the real clock with no reset, then reads the gap between successive
  arrivals on every row from the port's queue. Each must be >= 1.0. As built the gap is one whole
  event (about 257 steps, t_post 256), which is large slack. The kernel premise (PSP exp(-dt/tau),
  peak 1, arrivals >= 1.0 apart) is stated beside `afferent_bound`.
- **Interleaved clocks, OWED (A):** the spacing comes from ONE actor's clock. On a shared population
  two actors' events could land on one row closer together. When shared admit is lifted, the premise
  is restated for interleaved clocks, with a red.
- **Over-refusal counted (A):** `held_silence` also returns `bound_only`, the refused unit ids that are
  silent cold. The Brain counts such admissions as `admit_refused_bound_only_session_only`. Red: the
  edge unit's refusal counts 1, and a cold-loud refusal counts 0.
- **Rows read = rows delivered (A point 4), from code:**
  - `expanded` copies the admit's `attachments` into the staged factory (posed_problem.py:1672).
  - The port is built from `factory["attachments"]` (posed_problem.py:1161-1166).
  - Its learned rows and initial weights are those rows (grown_code.py:439). A wiring hook can only
    drop rows (grown_code.py:426), so the bound is never below the port's.
  - `context` delivers arrivals only for `self.rows` (grown_code.py:485).
  - New unit ids are fresh, so no older row targets them.
  - Red: test_the_bound_reads_the_rows_the_installed_port_delivers (equal bounds after install).
- **Counter fix (A, relay 02:53Z; round 2 confirmed at 26d38347):** `admit_refused_bound_only_session_only`
  now counts an admission only when the bound ALONE refuses it (`bound_only == refused`: no unit is
  cold-loud on any solved actor). Red: one cold-loud + one bound-only unit in one admission is refused
  and the count stays 0.

## Posed solve snapshot, built 2026-12-06 (A+B order, relay 02:53Z)

- **What:** `CanonicalGrowthAdapter.held_read` / `held_digest`. With both present, `Grower.pose_taught`
  wires `on_solve = Grower._solve_snapshot` exactly as on the arm path. The standing rulings apply
  unchanged: per-item rule, snapshot = baseline, first write at the solve, OR over snapshots.
- **Read path that writes the first snapshot:** `GrowthLoop._attempt` runs the solving attempt.
  Then, BEFORE `record_attempt`, it calls `on_solve` → `Grower._solve_snapshot` →
  `CanonicalGrowthAdapter.held_read` → `growth_loop.held_items(owner, problem, seed)` →
  `PosedActor.read_held` on a reset fork of THE reservoir. That read is cold: the return context is
  reset first (HELD_AFFERENTS), as every judged read under H. It gives one bool per taught episode of
  the first teach epoch, learning off, everything rolled back. The posed "solved" op (R1) is told
  AFTER, so the snapshot's digest is the pre-solved-stamp learner.
- **held_digest** (`PosedActor.held_digest`): sha256 over the reader's state mark (learner weights,
  solved stamp, return-port weights), the units, the feed, and a reset fork's fingerprint of THE
  reservoir. A held read leaves it unchanged (read_held rolls back). `_solve_snapshot` checks it before
  and after the read.
- **No live ledger write:** the snapshot rides on a pose, and a pose is refused on the live home
  (`Grower._refuse_live_home` in `pose_arm`, the one constructor). The first live write goes with
  Luan's yes on live posed growth.
- **Off-loop route:** not wired for the posed path. `snapshot_off_loop_solve` needs the arm's
  `attempts[-1]["digest"]`, and the adapter keeps no attempts list. It is refused as built (no
  `attempts`), which fails closed.
- **Reds** (tests/test_posed_solve_snapshot.py):
  - the digest ignores a held read and moves with real teaching;
  - a posed loop solve (the solve DECISION planted, everything else real) writes one snapshot row:
    loop route, the reader named, items equal to a held read right after; and the pose row carries
    solve_snapshot True.
- **Consequence:** a posed problem solved on the loop by this build now has a snapshot, so a later
  held pose that finds none raises the existing fault. Today a posed held pose is still refused (the
  adapter has no trial/crosses), so the snapshot's first consumer is the posed retention block, when
  it is built.
- **CONFIRMED by A+B (relay 02:59Z): d99425a9 and 4f87d456.** No change to the digest.
- **Stamp, OWED line (both, after a round; losing = B's earlier "take the stamp out"):** the solved stamp
  STAYS in `held_digest`. The snapshot digest is the PRE-stamp state, so no consumer may test it for
  equality against a post-stamp digest. Reason (A, from code): `ReaderState.lines` reads a pool wider
  than n_in only when `solved` is set, over the line set the stamp records, so once the pool grows the
  stamp changes what a held read does; dropping it would fail open. If a consumer ever needs a
  comparison across the stamp, the fix is a second digest recorded on the solved row right after
  stamping, never dropping the stamp. The red stays: snapshot items equal a held read taken right
  after the solved op (test_a_posed_loop_solve_writes_the_snapshot_through_the_held_read).
- **Warm validation until H (A, B):** until PR 48's H build merges into PR 23, the solve decision can
  rest on carried (warm) answers while the snapshot is cold, so a solve can carry a snapshot with some
  items false. Every snapshot row (both routes) now records `items_false` (grower.py
  `_solve_snapshot`). PREREQUISITE (B): no posed retention block runs before the H merge.
- **H merge conditions prepared (relay 03:11Z; nothing moved yet):**
  - B's condition (1): two reds in tests/test_gate10_posed_certificate.py.
    - test_as_built_a_taught_episodes_queue_does_not_move_the_key_off_the_cold_code is plain and passes.
      Disclosed: on the fixture's own feed the queued arrivals are a whole event old.
    - test_under_h_the_key_equals_the_cold_reads_input_code_even_with_a_fresh_arrival is a STRICT XFAIL
      until the H fold merges. It is PLANTED: a feed of 1.0 and a strong arrival at the actor's clock, so
      the key read with the queue differs from the cold code (checked with --runxfail: the codes differ).
  - Condition (2): posed_keys moves to empty arrivals in the merge commit, and the xfail mark comes off
    in the same commit.
  - Condition (3): the unpruned return pending list is a named prerequisite gate of the posed retention
    block (N2 criteria). It must be bounded before any long or counted posed teaching run, or any live
    posed use. Steps 6-8 writes the owed line.

## H merged (PR 48 a5d75483 into PR 23, A+B clearance 03:39Z)

- `posed_keys` reads an empty-arrival port (`port.context(..., neutered=True)`: same validation and
  the same dict a cold read gets). The keyword `return_neutered` is gone: on empty arrivals it changes
  nothing. Callers updated (growth_loop diagnose, test doubles).
- Strict xfail removed from the key-identity red (9d4c25bf); it passes.
- Pins H flips, rewritten and disclosed in their docstrings (not loosened): A's 02:29Z neutering fold
  becomes "the key does not depend on neutering" (control: the neutering really changed); churn red
  part (d) becomes "a taught episode that fills the queue leaves every digest and key unchanged"
  (control: the queue filled). The earlier finding "afferent digest changes per taught episode ->
  per-decision recompute" is SUPERSEDED for the key; certificates are still recomputed per decision.
- Merge resolution: posed_problem.py keeps PR 23's `_turn_features` with PR 48's `_effect`/`_pose`
  split. One semantic conflict was fixed in the merge: H's cold read sliced `port.pre[:]`, but PR 23
  step 2d-i made pre/post `SparseRows`; now `pre.clear()` / `post.clear()` (every row None, same length).
- Census widened (A+B union; steps 6-8 owner agreed it lands here): `_door_flags` in
  tests/test_g9_posed_actor.py. FOUND on the tree, pinned by exact equality and routed, not accepted:
  instruments/joint_mask_search.py sends reads WITHOUT read_v straight to `actor._effect` (4 calls),
  so they run with pre-H carried semantics; instruments/replay_hydration.py passes a "bind" variable to
  `_g9_apply_source` (1 call; the live door checks it at run time).
- Owed line (A): if a dynamic read builder ever appears, `_effect` gets `journaled=True` passed only by
  the single boot-replay call site. B objects (replay shares `_effect` and must accept v1); no runtime
  check in `_effect` now.
