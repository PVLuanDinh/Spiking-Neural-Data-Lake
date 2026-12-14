# G3 unit-source row: a selective source for new neurons (DESIGN r1, 2026-12-07, TEXT ONLY, NOT BUILT)

**Status:** draft r0 for reviewers A and B (via the coordinator). Nothing here is built or run. No seed is
claimed by this text. Branch `claude/project-thread-9fzoz5`, cut from PR 23 head d61aea55.

**DATED CORRECTION 2026-12-10 (A+B compose ruling at 45a73a1f3).** This file is the row's DESIGN; it registers
no run of its own. The counted run's pre-registration is `g3-unit-source-recut-INTENTS-1207.md` (r1 plus its
dated sections; run and read in `unit-source-recut-counted/`). Disclosed: the counted seeds 50190-50197 were
CHOSEN (a fresh block proposed in the intents' section 6 and confirmed at Q4), not derived from a power
calculation, and the "6 of 8" bar is "chosen, not derived" (intents Q3). The intents carry no sample-size
statement, so the counted read stands as INCONCLUSIVE, labelled **not sized**.

**Owner of the source code path:** G3 (growth_loop.py `trace_train` / `GrowthLoop.grown_source`). PR 23's
thread owns merges into PR 23; this branch only proposes.

## 1. Goal

Luan (2026-12-06 19:18Z): "So it can pick its collection of neurons, with every loop the neuron count grows, the
brain should be able to pick the neuron sets that would help solve a new problem set, if the problem cannot be
solved with existing neurons then it will grow more neurons to do so." Standing rule P4b: never forget.

This row is the second half of that sentence: **when the existing neurons cannot solve the problem, the grower
proposes a new neuron that (a) fires on exactly the items the certificate says are stuck, (b) stays silent on
every text a solved problem holds, and (c) is drawn no more times than needed.** Selection among existing
neurons (the first half) is the selection row's (G10 S2); this row only guarantees that growth starts after the
existing units have been certified insufficient.

## 2. What the evidence already shows

| finding | where | what it means for the source |
|---|---|---|
| Grower draws fire on everything: 47 of 50 lifting units fire on all 4 items, one latency step apart | PR 28 S0 result (ff18084f, d8cea8a2) | the source makes non-selective units |
| Firing-set lifting 2 of 1,476 TARGETED units (SHAM 0 of 1,647); 9-45 units added where k\* = 1 | PR 28 c7889fe4 | over-growth is the batch of 9 times the admissions before a lift |
| Latency lifting 67/1,476 (4.5%) TARGETED vs 58/1,647 (3.5%) SHAM; every lift is a single one-step timing shift | PR 28 d6a36461 | targeting is no better than chance; lifts are incidental and fragile |
| xor (RSTDP_D) = CAPACITY_IN_BAND, robust under 1-ulp perturbations; exact Farkas support = all 4 items vs their opposite label (word-order swaps, one-tick shifts) | PR 23 270e00df, `gate10-branch-k-exact-read/` | xor needs a unit that tells exactly those 4 apart |
| Shared admit refuses every grower draw at held silence; units fire on solved actors' part texts 2:1 over the cue | PR 23 d9ed86ea (door), d61aea55 (dev smokes, intents 6.5) | silence on held texts must be built into the draw, not hoped for |
| T13 anchored (error-directed) draw: closed UNSIZED at width 64; anchored code removed under P3 | PR 23 b4c86346 (plan sec 18) | moving a candidate toward the error direction alone did not size; this row inherits T13's two dev blocks (9752-9767) as exposed |

The draw today (`grown_source`) starts every candidate from the same row (`w_in = 0.1` on every line) and trains
it on the multiclass residual through a random feedback vector B. Every candidate therefore sees the same target
up to B, and nothing in the rule pushes it to be quiet on any item. That explains "fires on all 4".

## 3. One source (P2)

There stays ONE unit source: `trace_train`, called from `GrowthLoop.grown_source`. This row changes **what that
one source trains toward**, it does not add a second source:

- today: per item, `L = sum_c B_c (y_c - p_c)` (random feedback on the residual), no negatives by default;
- proposed: per item, `L_i = -tau_i` where `tau_i` is the **witness target** (section 4), deterministic, no B;
  `negatives` (the cell (b) path that already exists in `trace_train`) = the held texts of every solved actor plus
  the composite cue (section 5.3).

The random-feedback form stays callable only for the spent runs' replays (their trees are pinned), with a dated
P3 line; no live or new caller may use it once this row is confirmed. Whether to keep it as a SHAM arm is Q4.

## 4. Definitions (all on the code the posed read uses)

- **Certificate.** `capacity_certificate.diagnose_posed` on `actor.posed_keys(...)` with every driving unit
  (gate 10 r1, branch K r2). Grown units act through the pool feed and are inside the key, never separate
  columns. Only a CAPACITY verdict (CAPACITY_IN_CONE, or CAPACITY_IN_BAND with CONE_RESOLUTION_ULPS = 4)
  licenses growth; UNRESOLVED licenses nothing.
- **Support S and multipliers y.** The exact Farkas witness's rows: pairs (item i, rival label c) with
  y_(i,c) > 0. For xor RSTDP_D, S = all 4 items against their opposite label.
- **Witness target tau.** For each item i in S, `tau_i = +1` if the label the witness pushes up for i (its true
  label) is the one the candidate is assigned to (section 5.2), else `-1`; `tau_i = 0` for items outside S.
- **Lift (the judged quantity).** A candidate lifts iff, on a staged copy of the actor with the candidate added
  as a driving unit, the recomputed posed keys make **the same exact witness y fail** (y is no longer a
  certificate of the new system). Checked with the exact rational tool (tests/branch_k_exact_lp.py), never a
  float tolerance. Lift is necessary, not sufficient, for solving: the new system can have another witness.
- **Fires-on-S (beside it, never instead of it).** The candidate's own spike set over S on its input code.
  Reported as a 0/1 vector per item.
- **Firing-set lift vs latency-only lift.** Firing-set lift = the candidate still lifts when every item's
  first-spike step is replaced by "fired / silent" only. Latency-only lift = it lifts on real keys but not on
  the flattened ones (the 4.5% kind).
- **Jitter check.** Recompute the lift with each support item's candidate first-spike step moved by -1, 0, +1
  (3^|S| combinations; 81 for xor). "Robust lift" = lifts in all combinations. Reported beside every lift.
- **Held silence.** The candidate does not cross threshold on any held text of any solved actor, nor on the
  composite cue; judged by the door's own step 2 and step 3 (`_g9_shared_admit_judge`, exact held_out.v1). The
  source's negatives are a training aid; the door remains the only judge.
- **k\*.** The fewest planted units (section 6) whose addition turns the certificate from CAPACITY into a
  separable verdict. Computed pre-data per fixture.
- **Over-growth (harm).** Admitted units on a problem minus its k\*. Counted and reported as harm in every arm,
  never netted against a solve.

## 5. The rule

### 5.1 Selection first

No draw while the certificate on the population as it stands (every existing unit driving) is anything other
than CAPACITY. Choosing a sparse subset of existing units is the selection row's (S2); this row only refuses to
grow when the existing units already lift. A red pins this (R-NO-DRAW-UNLESS-CAPACITY).

### 5.2 Which item a candidate targets

Each candidate is a **one-item detector**. Candidate ordinal j (the problem's own ordinal, as today,
`candidate_stream_key`) targets support item `i_j`, the j-th item of S in a seeded order (crc32 of the stream
key), and is assigned that item's true label. Its target is `tau = +1` on `i_j` and `-1` on every other item of S.

Why one item and not the full xor pattern: on a rank code where each word is one line, a single threshold unit's
drive at any step after the last word is additive over the two word-order bits, so it can fire on an AND of them
(one item) but not on their XOR. This is an argument, not a proof on the real code; section 6 proves or refutes
it on the real code before anything is built. If it holds, xor's firing-set k\* is 2 (two conjunction detectors,
one per GREET item, or one per GOAL item).

### 5.3 Training (the one source)

`trace_train(w0, theta=1.0, window=12, tau=8.0, items=S_items, eta=0.05, epochs=20, seed=key,
negatives=held_negatives, target=tau)`:

- `w0`: drawn per candidate from its stream key (Gaussian around 0.1, sd 0.05), so candidates with the same
  target item are not identical. Today's fixed 0.1 makes every draw the same up to B.
- per item in S: `dW = +eta * tau_i * e_i` (potentiate the lines that precede a target spike, depress the lines
  that precede a wrong spike; e_i as today: PSP at the unit's first-spike step or the window end);
- negatives after each epoch, unchanged from cell (b): on every held text the unit crosses, `dW = -eta * e`;
- `held_negatives` = every solved actor's held texts plus the composite cue, **restricted to texts that reach at
  least one line the candidate can read** (scale, section 9). Order fixed: solved actors by id, texts in their
  registered order.

The unit's Dale sign follows the existing batch shape (Q3). Output weights are born 0, as today.

### 5.4 Loop

- One candidate per draw (unit arm SINGLE, `column_batch.batch_size("SINGLE", k) == 1`).
- After each candidate: lift check (staged), then the door (silence, staged held reads, held_out.v1 exact). A
  candidate that does not lift is discarded without an admission attempt and counted as a draw.
- After each admission: re-certify. Stop as soon as the certificate is not CAPACITY.
- Draw cap per problem: `4 * |S|` draws; admission cap: `|S|` units (one detector per support item at most).
  Reaching either cap ends the problem with "source exhausted" (DRY_KIND), not with more units.
- Refused draws spend their ids and ordinals (as the shared-admit row already rules).

## 6. Pre-data proofs (step 0, before any rule code)

Each is a report-only read on the fixtures, written to `unit-source-step0/`, with A+B's read before step 1.

- **P0-1 Selective-unit witness (existence).** For each support item i of xor RSTDP_D: an exact LP over the
  unit's input row, `|w| <= w_max` of the canonical stack, asking for a first crossing on i at some step t inside
  the window, and no crossing (margin >= one step of PSP) at any step on the other support items, on every held
  text of the port fixture, and on the cue. Enumerated over t. Outcomes per item: EXISTS (with the LP's margin) or
  CODE-LIMITED (exact infeasibility certificate).
- **P0-2 k\*.** Add the P0-1 planted units as driving units on a staged actor, by subset size 1, 2, ...; k\* = the
  smallest size whose certificate is not CAPACITY. Firing-set k\* and real-key k\* both reported.
- **P0-3 Planted pass of the door.** The P0-2 set goes through the shared-admit door on the forced-growth fixture
  (dev seed 0 only): passes silence and held_out.v1, or the refusal step.

If P0-1 is CODE-LIMITED for every item, the row stops: no local rule can make a selective unit on this code, and
the problem moves to the encoder / readout rows (T131, widening), not to growth. That outcome is reported to
Luan, not decided here.

## 7. Reads after the build (report-only dev read, then the pre-written re-run)

### 7.1 Dev read (exposed seeds only, no claim)

On the same 128 arm-path fixtures as the latency baseline (9920 w0, 9921 w1; already exposed) and on the port
fixture at dev seed 0. Per drawn unit: lift, fires-on-S, firing-set lift, jitter-robust lift, held silence
(door step 2 and 3 outcome). Per run: admitted, k\*, over-growth, solved by the loop's rule.

Pre-written bars (to be fixed by A+B before the build, Q2), compared with the signed baseline:

| measure | baseline (TARGETED) | bar proposed |
|---|---|---|
| firing-set lift per drawn unit | 2 / 1,476 (0.14%) | >= 25% |
| jitter-robust lift per drawn unit | not measured | >= 25% |
| held silence pass per lifting unit | 0 / 20 offers (dev smoke) | >= 50% |
| admitted per problem | 9-45 | <= k\* on every solved run; any excess reported as harm |
| held items lost | (door) | 0, always |

Missing a bar is a finding about the source, returned to A+B under P8; no bar is moved after the data.

### 7.2 The pre-written re-run of the forced-growth driver

Once the dev read meets the bars, the forced-growth driver d9c99be1 (`tests/alpha_retention_forced.py`) is
re-run **unchanged** on the held seeds 50174-50181 (SEEDS.md line 122, held unspent at d61aea55), under intents
6.3/6.4 as written. Q1 is about one seam in it.

## 8. Reds (written and committed before any rule code)

1. R-ONE-SOURCE: a static scan finds exactly one call site of `trace_train` reachable from `grown_source` and the
   driver's draw; no new candidate function exists.
2. R-NO-DRAW-UNLESS-CAPACITY: SEPARABLE, SEPARABLE_IN_CONE and UNRESOLVED certificates draw nothing.
3. R-WITNESS-TARGET: on a planted 4-item witness, tau is +1 on the assigned item, -1 on the rest of S, 0 off S.
4. R-DETERMINISTIC: same stream key and witness give the same row byte for byte; no B is drawn.
5. R-LIFT-EXACT: a planted unit that changes keys only off S does not lift; one that changes key i in S lifts;
   both judged by the exact tool on a staged copy, the live actor's digests unchanged.
6. R-JITTER: a unit whose only difference is one step on one item is reported "latency-only, not robust".
7. R-SILENCE-NEGATIVES: after training, the candidate crosses on none of the given negatives in the fixture
   where P0-1 says EXISTS (or the red names the case as the rule's miss, xfail strict with an expiry).
8. R-CAPS: the loop stops at `|S|` admissions and `4|S|` draws; a refused draw spends its id and ordinal.
9. R-STOP-AT-LIFT: after an admission whose re-certificate is not CAPACITY, no further draw for that problem.
10. R-DOOR-JUDGES: a candidate that passes the source's own negatives but fails the door's step 3 is refused
    (planted held_out move).
11. R-SPENT-REPLAY: the latency baseline's 128 replays stay byte-identical on their pinned tree (the old form
    stays reachable for replays only).

## 9. Scale line (Luan plans millions of neurons)

- Per candidate, training cost = (|S| + |negatives|) x epochs x window. |S| is bounded by the witness's rows
  (an exact vertex witness has at most rank + 1 rows). The negatives are the part that grows: every solved
  problem adds its held texts.
- The restriction in 5.3 (only held texts that reach a line the candidate reads) needs an inverted index
  `line -> held texts`, built once per solve and updated at each solve. Without it the cost is linear in all
  held texts, per candidate, which does not survive thousands of problems. The index is owed before adoption and
  goes on the adoption checklist beside the sparse saved views.
- The door's silence and held_out.v1 checks already read every solved actor per admission; that cost is the
  shared-admit row's, already on its first-use list, and is not changed here.
- Draws per problem are capped at `4|S|`, admissions at `|S|`: growth per problem is bounded by the problem's
  witness, never by a fixed batch of 9.
- Nothing here is measured at 2,048 lines; label every quote "fixture width (256 lines)".

## 10. Not claimed

- Not selection among existing units (S2), not composition, not "combines and remembers".
- Not that the loop then learns through the new unit (the 3/51 learner finding is a separate limit).
- Not the live brain: first live use = Luan's yes, beside the legacy migration.

## 11. Open questions for A and B

- **Q1 (the re-run seam).** The forced-growth driver's `_draw` (via `alpha_retention_port._draw`) calls
  `trace_train` directly with today's arguments and fixed `w0 = 0.1`; it does not call `grown_source`. So
  "unchanged d9c99be1" would still draw the old non-selective units. Options: (a) a dated pre-data amendment
  that changes only `_draw` to call the grower's one source (every other driver line byte-identical),
  recommended; (b) make the witness form `trace_train`'s default (changes every spent tree's meaning, needs
  P8 on old rows), not recommended.
- **Q2 (bars).** The four bars in 7.1 (25% / 25% / 50% / <= k\*). Proposed, not derived; fix before build.
- **Q3 (Dale sign).** The pre-registered batch shape makes the last unit of every batch inhibitory, so a
  SINGLE draw is always inhibitory (sign -1), and the forced driver draws sign -1. Should a detector be
  excitatory, inhibitory, or carry both signs as two arms?
- **Q4 (SHAM).** Keep the random-feedback form as a SHAM arm in the dev read (same caps, same negatives), or
  compare only against the signed baseline numbers?
- **Q5 (input code): ANSWERED by G3 (via the coordinator, 2026-12-07 09:05Z, at PR 23 d61aea55).** Same rank
  code on the current fixture: the posed read's unit input is `ip.ranks(text)` in `PosedActor._turn_features`
  (= `_probe(52).encode(text_features(text, 52))`), which is the weight-free `rank_code` that `grown_source`
  trains on; the silence judges (`fires_on_taught`, `may_fire_on_taught`) read the same input; checked equal on
  all 43 taught texts of a port Brain. Folded as section 12.
- **Q6 (one-item detectors).** Is a one-item target the right unit of growth, given the AND-not-XOR argument in
  5.2, or should the source try the full tau pattern first and fall back to one item?

## 12. Dated fold, 2026-12-07 (Q5 answer, G3 via the coordinator)

- **Input side = one code.** The candidate trains on, the posed read drives it with, and the door's silence
  judges read the same weight-free rank code. Nothing asserts that today (`n_in` 52 is hardcoded on the posed
  path), so a red is added: **R-CODE-AGREE** = for every taught and held text of the fixture, the chat learner's
  `encode(text_features(text, n_in))` equals `ip.ranks(text)` byte for byte, and `n_in` equals the posed path's
  52; any mismatch refuses the draw.
- **Output side = the pool feed, not the rank code.** A grown unit's spikes reach the reader through
  `segment_psp -> feed -> cells.pool_features` (256-line pool feed). So the unit's selectivity is trained and
  reported on rank inputs (fires-on-S, held silence), but whether it LIFTS is decided only through the feed:
  - Lift (section 4) is already computed by recomputing `posed_keys` on a staged actor with the candidate
    driving, so it goes through the real feed; this is now stated as a requirement, and a red pins it:
    **R-LIFT-THROUGH-FEED** = a planted unit that fires on item i in S but whose feed reaches no pool line the
    reader keys on does NOT lift (and is reported "fires-on-S, no lift: feed").
  - Step 0 P0-2 (k\*) and P0-3 use the P0-1 units as driving units on a staged actor, so k\* is counted through
    the feed. A new outcome is reported per item: **SELECTIVE-BUT-FEED-LIMITED** = P0-1 EXISTS but the planted
    unit does not lift through the feed. If that holds for every item, the row stops as in section 6 and the
    finding goes to the pool-feed / readout rows, not to growth.
  - The jitter check (section 4) moves the candidate's first-spike step on its rank input and recomputes the
    keys through the feed.

## 13. r1: A+B union of 2026-12-07 09:06Z on r0 94084a1a (CONFIRM for r1 with changes). Where this section disagrees with sections 1-12, this section governs.

### 13.1 JUDGED LIFT (HIGH, B; replaces the lift definition in section 4)

After the knife-edge finding (270e00df: almost any move breaks that one vertex), "the exact witness y fails" is
too weak. B withdraws B's own Dec 6 rule.
- **Judged lift** = on the staged actor with the candidate driving (keys recomputed through the pool feed, 12),
  the re-certificate is no longer CAPACITY at the robust level:
  1. it is NOT CAPACITY_IN_BAND under CONE_RESOLUTION_ULPS = 4 (capacity_certificate), AND
  2. it IS SEPARABLE_IN_CONE with margin >= T on the real read, where T = max(D1 one deposit, floor), the branch
     K r2 rule.
- Reported beside it, never instead of it: "y fails" (the old test), fires-on-S, firing-set lift, jitter.
- k\* (P0-2) uses the same judged-lift definition. The loop's stop in 5.4 ("not CAPACITY") becomes "judged
  lift holds on the re-certificate".
- R-LIFT-EXACT gains a case: a planted unit breaks y but the staged system stays CAPACITY_IN_BAND, so it is
  reported "y fails, no judged lift".

### 13.2 Forced driver vs the certificate gate (MEDIUM, B)

The source's gate governs (5.1): with no CAPACITY verdict there is no draw and no offer. A checkpoint with no
licensed offer reads **"no draw licensed"**, never starvation. The starvation trigger (80%) counts only
licensed offers. This line goes into the Q1 amendment (13.4).

### 13.3 Jitter scale clause (LOW, B), form written before use

- |S| <= 6: enumerate all 3^|S| combinations (at most 729). This is the only case that may say "jitter-robust".
- |S| > 6: read a fixed set: the 2|S| single-item moves (one item -1 or +1), the two all-items corners (all -1,
  all +1), and 729 combinations drawn from `random.Random(crc32("jitter:" + stream_key))`. The result is
  labelled "jitter, sampled (n)", never "robust". The jitter-robust bar (13.5) counts only enumerated cases.
- Cost per candidate is at most 729 + 2|S| + 2 re-certificates.

### 13.4 Q1: ANSWERED, yes

A dated pre-data amendment to the forced-growth intents changes only the driver's `_draw`
(tests/alpha_retention_port.py `_draw`, as the forced driver imports it) so that it calls the grower's one
source. A diff red, R-DRIVER-DIFF, shows that every other line of `tests/alpha_retention_forced.py` and
`tests/alpha_retention_port.py` is byte-identical to d9c99be1. The amendment also carries the 13.2 gate line.
Intents 6.3/6.4 labels stay. Seeds 50174-50181 stay held until that amendment and the dev read are signed.

### 13.5 Q2: ANSWERED (replaces the table in 7.1 as the judged outcome)

- **Judged outcome (A): end to end on the forced driver.** Does P solve with Q and the parts held (zero held
  items lost)? Read on the re-run of 7.2.
- **Dev bars, beside the judged outcome (B), pre-written:**
  - binds: jitter-robust judged lift per drawn unit >= 25%;
  - reported, does not bind: firing-set lift per drawn unit (baseline 2 / 1,476), held-silence pass;
  - gates: admitted <= k\* on every solved run, and 0 held items lost.
- TARGETED vs SHAM is reported on every measure.

### 13.6 Q3: ANSWERED

Keep the registered sign (draw sign -1 under the batch shape). Step 0 runs P0-1 and P0-2 for both signs,
report-only. That includes whether an inhibitory detector can produce the answer through its Dale-signed
outputs (P0-2 for sign -1 is counted on the outputs it can actually have). A switch to E happens only by dated
amendment, and only if sign -1 is CODE-LIMITED or has a larger k\* than +1. There is no two-arm dev read.

### 13.7 Q4: ANSWERED, SHAM required

SHAM = the random-feedback form (today's B on the residual) with the same caps (|S| admits, 4|S| draws), the
same negatives, the same draw count and the same seeds. Only the target differs. This changes section 3: the old
form stays reachable for replays and as this row's SHAM arm, and for nothing else.

### 13.8 Q5: ANSWERED (section 12), one more red

**R-P0-INPUT** = the input rows of P0-1's LP (per item and per held text: the PSP at each step from each line)
equal, byte for byte, the drive input the unit actually receives on the fixture (`ip.ranks(text)` through
`grown_code.latency`'s own PSP). R-CODE-AGREE and R-LIFT-THROUGH-FEED from section 12 stand.

### 13.9 Q6: ANSWERED

One-item detectors first. The full tau pattern comes back only if P0-1 refutes the additive argument of 5.2
(an XOR-selective single unit EXISTS on the real code).

### 13.10 Reds added in r1 (written before code, with those of section 8 and 12)

12. R-CODE-AGREE (12). 13. R-LIFT-THROUGH-FEED (12). 14. R-LIFT-EXACT extra case (13.1). 15. R-JUDGED-LIFT: a
planted unit making the staged system SEPARABLE_IN_CONE with margin < T is "no judged lift". 16.
R-NO-LICENCE-NO-OFFER: a checkpoint under a non-CAPACITY certificate makes no offer, and the row reads "no draw
licensed", not counted toward the 80% trigger. 17. R-JITTER-SAMPLED: |S| = 7 is labelled sampled, never robust.
18. R-DRIVER-DIFF (13.4). 19. R-P0-INPUT (13.8). 20. R-SHAM-SAME: SHAM and TARGETED see the same caps,
negatives, draw count and seeds; only the target differs.

### 13.11 Build order after r1 is confirmed

1. Reds commit (all 20, strict xfail where code is missing).
2. Step 0 tool and P0-1/P0-2/P0-3 for both signs. Report to A+B, then stop.
3. Only if step 0 does not stop the row: the source change, SHAM, and the loop. Then the dev read, the Q1
   amendment, and A+B's go before the held seeds.

## 14. Build record (r1 CONFIRMED FOR BUILD by A+B, 2026-12-07 09:07Z, at 56776425)

Order: reds, then Step 0, then source, SHAM and loop. Lines from the confirmation:
1. (A) The 25% jitter-robust judged-lift bar is labelled **"chosen, not derived"**. If only that bar is missed
   while the end-to-end outcome (13.5) is met, the miss is reported as such and is not read as the row failing.
2. (B) **Step 0 is a STOP point.** P0-1 per item and per sign, P0-2 k\*, P0-3 door pass, and any CODE-LIMITED or
   SELECTIVE-BUT-FEED-LIMITED outcome go to the coordinator for A+B before any source code is written.
3. (B) Judged lift needs both conditions of 13.1, so an UNRESOLVED re-certificate does not lift. The dev read
   counts UNRESOLVED draws in their own column.
4. (builder) Container restarts here come about every 45-50 min. Step 0 and the dev read write one JSON line per
   finished unit of work and resume from the file. A restart is never a reading.
5. (builder) P0-1 reads input weights only. The Dale sign is the OUTPUT sign, so P0-1's EXISTS/CODE-LIMITED does
   not depend on sign. "P0-1 per sign" is therefore one input LP, reported under both signs. Sign enters at P0-2
   (outputs), as 13.6 says. The input-weight box for the LP is |w_in| <= W_IN, with W_IN fixed before the read in
   the reds commit, and the LP's margin is reported in units of theta.

### 14.1 Reds commit (build order step 1)

- `tests/test_unit_source_row.py`: 31 cases. 6 pass now as guards: R-ONE-SOURCE, R-SPENT-REPLAY (old-form row
  pinned at d61aea55), R-CODE-AGREE (chat encode == `ip.ranks` on every taught text of every registered problem,
  n_in 52), and R-DRIVER-DIFF. The other 25 are strict xfails. They may fail only by a missing name or keyword
  (AttributeError, ImportError or TypeError), and building the code must turn each one into a pass.
- W_IN = 2.0 (= 2 theta) is fixed in the reds (build record line 5) before any Step 0 read.
- Disclosure: R-DRIVER-DIFF pins **d61aea55**, not d9c99be1. Between them the forced driver changed only its
  `--dev` arm argument (`__main__` block and usage line). The run path is unchanged (`git diff d9c99be1
  d61aea55 -- tests/alpha_retention_forced.py`).

## 15. Step 0 reading (2026-12-07, dev, STOP point): see `unit-source-step0/README.md`

In short: P0-1 EXISTS on P and P' (margin 0.847 theta). xor is CODE-LIMITED by identity because ii.twin holds the
same texts. P0-2 found no judged lift and no k\* <= 4: the forced fixture gives grown units zero feed, P is
already SEPARABLE_IN_CONE, P' is UNRESOLVED, and the in-code certificate reads xor UNRESOLVED. A uniform feed
does not carry selectivity. P0-3 was not run. The source build is held for A+B.
