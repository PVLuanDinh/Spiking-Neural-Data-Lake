# Gate 10 design: certify the code the posed read actually uses (DESIGN TEXT r0, 2026-12-06)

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
  G9 is on HOLD. Build owed with this design: a refusal in `GrowthLoop` when the adapter is a
  `CanonicalGrowthAdapter` with `diagnosis=True` and the run is counted. A red covers the refusal, and the
  refusal is lifted only in the commit that installs section 2's keys.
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

## Open questions for A+B

1. Section 2: should STATE on Part D license memory kinds through the pool (which it cannot grow today), or
   read STATE as "no growth licensed, problem stays OPEN" until a pool-growth route exists?
2. Section 5: is the per-arm cone derivation acceptable as a build-time review item, or must it be written
   here before the design is confirmed?
3. Section 8: is "exact up to 2,048 lines, measured at build; local or incremental = named owed row"
   acceptable as the scale statement?
