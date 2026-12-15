# G5 / T113 Part D2 (the return path) and Part C (the anatomical reading): designs against THE reservoir (DRAFT, pre-data)

> **Status: DRAFT. Nothing frozen, nothing run, no code.** Written 2026-12-05 by the CI1 lane at the coordinator's
> routing (engine list section 4 item 8), for cloud reviewers C and D. Base: PR 25 head `273d8f51`
> (`claude/project-thread-2qdymg`), so AMD-1 to AMD-4 are cited as they stand there. This file is a standalone draft. It
> does NOT edit the frozen `g5-readout-variants.md`. Appending it there as a dated amendment stays with the G5 build or
> the lead, and only after both reviewers confirm. Every code anchor is re-read at freeze; none of the anchors below is
> on `main` unless said.
>
> Binds: `g5-readout-variants.md` section 5 (Part C), section 6 and D.6 (D2), the 2026-10-15 amendment A1 (D2 seeds
> HELD), AMD-1 (D1's substrate and its C1 expiry); G9 re-cut R1 on PR 29 (THE reservoir, the per-episode RESET fork,
> joins at sleep, no wake-tick feed for grown units: R1.2, R1.12, R1.14); `docs/POLICIES.md` P1 and its amendment, P2,
> P3, P4b, P4d, P6, P8 and its amendment; the e-prop invariant.

## 0. Raising-ambition record (self-apply)

- **Axis:** what the return path is shown to DO, not how many arms it has. D.6 already names the bar (P6: neutering
  the return leaves the brain's own next answer and next attempt unchanged). The move is to make that bar dissociate
  "the return carries the answer back to the population that posed it" from "any extra drive into grown units helps".
- **Ladder.** R1: return on vs return neutered. R2 (PICKED): R1 plus the time-shuffled return AND a wrong-target return
  (same weights, same drive, into a size- and degree-matched population that did not pose the problem), read on the
  brain's own next answer and next attempt, with a fresh-process re-read of the persisted return weights (P4b). R3:
  also learn the return's TARGET set (which population receives). **R3 is ruled out:** section 6 registers the target
  selection rule (strict problem_id primary, lineage secondary; OWNER_DECISIONS item 10), so learning it would replace
  an owner-settled rule, which needs the owner.
- **Outside judge (P8's control that is not the method):** the wrong-target return. It has the same mechanism, weights
  and energy, and only the addressee differs. A return that helps equally into the wrong population is "extra drive",
  not connection 6.

## 1. What changes from section 6 / D.6, because THE reservoir is now ruled

1. **Substrate.** D1 runs on a factory copy of the reservoir (AMD-1; claim C2 "readouts on pools from the brain's
   factory"). D2 cannot: its return targets are GROWN units, and grown units exist in the reservoir only after a join
   (`growth/feed_readout.py::join_fed_unit`, at the first sleep review that keeps the unit; PR 31's timing as G9 R1.12
   records it). So D2 reads a **per-episode RESET fork of `Brain.reservoir`** (F32's rule; G9 R1.2), in a scratch
   brain (`make_brain(seed)`, `persist=True`, throwaway home), with N read from the fork, never from PD_H
   (G9 R-WIDTH-FOLLOWS-N; R1.4's unit-257 refusal applies to the label neurons' learner).
2. **D1's C1 expiry and D2 coincide.** C1 expires every D1 result when growth into the pool (T117a) lands. D2 needs
   that landing. So D2's first block re-reads PD-R0 (the instrument sanity) on its own seeds on the grown pool, and
   never cites D1's number.
3. **No wake-tick feed (G9 R1.14).** The every-tick drive sees a grown unit only after its join. Before the join, and
   for any feed, posed reads use the actor-carried feed on the fork (`percept_fed` on the copy). D2's feed-neuter control
   neuters THAT feed (norm-matched random feed, as G9 A2), not an awake-tick feed, which does not exist.
4. **Where the return lands.** A target is a grown unit resolved by G7's record (`growth/placement.py::labels_by`,
   `label_of`; checked at projection build by `gates/unit_label_gate.py::require_labeled_targets(..., resolve_problem=)`).
   A target is either **joined** (a reservoir unit since its join) or **fed-not-joined** (a grown unit still on the
   actor-carried feed). The return's persisted weights live OUTSIDE the fork (the fork resets each episode). Each
   presentation then adds the return's drive to the targets on that episode's fresh fork: for joined targets as extra
   input at their pool index, and for fed-not-joined targets as an added term on their feed. The kind of every target is
   recorded per episode, and the primary reads both kinds (section 3.3 reports them split).

## 2. Mechanism (new code, built in its own arc; nothing here exists yet)

- **The port.** One declared, typed port (FR-012) from the label neurons
  (`readout/interaction_learning.py::SpikingInteractionLearner`, the posed-problem job's incumbent) to the targets,
  through the read-only per-episode answer accessor G5 asked of G3 (section 6, ask 4). It never projects into the action
  gate (P6).
- **The synapses.** A target-by-label weight matrix R, persisted in the one lake under its own record tag (P4b), and
  restored in a new process by a forward scan. Drive into target t on a presentation = sum over labels l of
  R[t, l] x the label neuron l's spike count on the previous presentation of the same problem (causal: the current
  presentation never reads its own answer).
- **The learning rule (author choice, for the C+D debate).** Proposed: a three-factor local rule, dR[t, l] = eta x
  pre_l x post_t x m. Here m is D.3's modulatory factor from `DopamineNuclei` (the same producer as RSTDP_BRAIN), pre_l
  is the label neuron's eligibility trace and post_t the target's spike count. It is local, carries no transported
  weight, and is e-prop-compatible (no backprop, no weight transport). eta is a module default frozen at the D2
  amendment. A rule that needs a gradient is refused here (e-prop invariant).
- **Segment-tagged ablation (G3 ask 1) and per-synapse unit ids (ask 2):** D2 needs both on the label neurons' input
  (reservoir segment vs grown segment), so the segment-masked arms of section 3.2 are a mask, not a rebuild.

## 3. D2: arms, endpoint, reds

### 3.1 Cells

G2's (i) 2x2 (S0C0 sanity, S0C1 capacity, S1C0 / S1C1 state) and (ii), as D.4. Primary cell for PD-R4: S1C1, where the
problem needs state across turns and a return into the posing population could plausibly change the next attempt.
S0C1 is secondary. **This choice is an author choice (P1 debt, disclosed), for the debate.**

### 3.2 Arms (one rule each against the same seeds, features and episodes; teaching via D.3's producer)

| Arm | What it is |
|---|---|
| RET | the return on: R learned and applied |
| RET_NEUTER | R pinned at zero (port present, no drive) |
| RET_SHUF | R learned, but its drive is time-shuffled across presentations within a seed (the 2.3 circular shift, vacuity floor and same-rows check REUSED from `g5_readout_cells`) |
| RET_WRONG | R learned and applied with the same weights and the same drive energy, into a size-, degree- and kind-matched set of grown units whose problem_id is NOT the posed problem (the outside judge) |
| FEED_NEUTER | RET, with the actor-carried feed on the fork replaced by a norm-matched random feed |
| SEG_RES / SEG_GROWN | RET, with the label neurons' grown segment masked / reservoir segment masked |
| RES_NEUTER | carried from D.2: recurrent weights zeroed in the fork's constructor (stateless expansion of matched size) |
| PD-R0 pair | RSTDP_D and RSTDP_NOTUNE on S0C0, the grown-pool sanity re-read (section 1 item 2) |

### 3.3 Endpoints (engine-functional, the 09-30 memory)

- **"The brain's own next answer"** = the scratch brain's own answer (`Brain.respond`, `human=False`, the route read
  directly) on the next held-out presentation of the same problem, scored by G2's `solved(reads)` on the future split.
  It is not the label neurons' answer, because a return that only changes the label neurons is not a return to the
  brain.
- **"The brain's own next attempt"** = ticks and teaching exchanges to solve on the next posed episode of the same
  problem, capped at G9's B (G9 R1.11), unsolved scored at B.
- Both are read per seed and paired across arms; the primary is the next-answer accuracy on S1C1; next-attempt cost is
  co-primary under the intersection-union rule (both must hold).

### 3.4 Reds (each MET / NOT MET by its letter; constructed and fired brain-free on PD-P2 11464-11471 BEFORE any brain read)

- **PD-R4 (connection 6, P6):** on S1C1, ALL of RET - RET_NEUTER, RET - RET_SHUF and RET - RET_WRONG are MET on both
  co-primaries, at delta (section 3.6). Any NOT MET: connection 6 is not credited, the return implementation is reverted
  (P4d), and the return path itself, which is owner-drawn, stays.
- **PD-R4-FEED:** RET - FEED_NEUTER read beside PD-R4; NOT MET means the return's benefit does not need the grown units
  to be fed, and is reported as such (diagnostic, not a bar on connection 6).
- **PD-R4-SEG:** SEG_GROWN vs RET and SEG_RES vs RET, diagnostic: which segment the label neurons' answer depends on.
- **Planted reds (brain-free, PD-P2):** (a) a planted stream where the next answer is a known function of the return's
  drive: RET_NEUTER must lose (else the neuter does not neuter); (b) the shuffle must break a planted temporal alignment;
  (c) RET_WRONG on a planted case where only the posing population carries the answer must lose; (d) R's lake record
  deleted, then a fresh process: the restore note names it (never a silent zero R reported as restored); (e) R written,
  then a fresh process: the same R digest and the same next-answer on a fixture seed (P4b, read back from disk after
  the writer is gone).
- **Carried from G9:** R-ONE-POOL, R-FORK-ISOLATION, R-FORK-IS-COPY and R-WIDTH-FOLLOWS-N (G9 R1.3, R1.13), each
  covering return episodes, plus the C6 zero-row rule for feed columns after a join.
- A red that cannot fire on its planted case is deleted, not weakened, and the reading halts.

### 3.5 Claim limits (carried, unprompted)

- The producer is run from the harness (D.3's limit). A PD-R4 win is recorded as "a return path, learned under a
  harness-run brain producer, changes the scratch brain's own next answer". Wiring the producer into `Brain` is a charge
  consequence for G9 (P3).
- The fork resets each episode, so D2 cannot show the return shaping the live pool's running state; it shows the
  return changing the next presentation's answer through persisted weights.

### 3.6 Sample size (P1 amendment: measured, sequential)

- D2's held seeds are fixed at 8 confirmatory (11440-11447), which the frozen text sized for a fixed T_BAR 1.895 read.
  The P1 amendment requires a measured size and a sequential campaign. Proposed: the dev block 11430-11437 measures the
  paired SD of each PD-R4 contrast on both co-primaries. Planning: SD's one-sided 80% upper bound (ratio r = 1.5 needs
  pilot >= 6, satisfied by 8). delta = 0.05 on the normalized held-out score, matching G9 R1.11 (author choice for the
  debate). Looks: an OBF design with looks at 8, 16 and the cap. Seeds beyond 8 must be NEW, claimed on the board inside
  G5's block, disjoint from Part E's possible widening ranges (11480-11599 excluding spent rows; 11700-11899), unless
  Part E settles its seed supply first (its open row 6). The integrator claims them. If the cap the simulation sets
  exceeds the seeds G5's block can supply, the cost goes to Luan, as G9 does.
- The reserve 11448-11455 stays whole-seed replacement on an instrument failure only.

## 4. Part C: the anatomical reading, re-derived under THE reservoir

### 4.1 A new structural fact: joined targets cannot carry layer function

`join_fed_unit` draws a joined unit's row from the declared join stream (`pool.draw_join(sign, unit_id,
encoder_row)`); the draw takes the unit's sign but no layer. The reservoir and the feed are layer-blind (section 5,
G7 section 4). So for a JOINED target, a layer label is a random label as far as the pool's wiring goes: section 5's
"its control would be the method itself" holds exactly. Ruled here:
- **Part C reads only fed-not-joined targets whose wiring is layer-dependent** (G4's attachment rule on the brain side,
  `growth/wiring_prior.py`). Joined targets are excluded from Part C's reading and reported as "not read: layer-blind
  pool".
- If a later design makes the join draw layer-dependent, that is a change to the pool and needs its own amendment
  (and expires D1 under C1).

### 4.2 Preconditions (both must be MET, else Part C is NOT READ, which is not a red)

- **P-C0 (G4's sharpening, section 10 row 4):** G-R4's layer x sign clause is MET, meaning G4's layer x sign prior
  beats its degree-, distance- and source-sign-matched twin with layer and target-sign preferences removed.
- **P-C1 (non-empty masks):** on every Part C seed, the strict-problem_id fed-not-joined target set holds at least k
  L5e/L6e units and at least k others, with k fixed from D2's dev block (section 5 measured the mask empty 27-69% of the
  time at the incumbent's 2-7 units). A seed failing P-C1 is reported, never dropped silently. If more than a quarter of
  seeds fail it, Part C is NOT READ.
- **P-C2:** PD-R4 is MET. Part C is a property of the return projection (section 6: "B's and C's readings become
  properties of this projection"); with no working return there is nothing to restrict.

### 4.3 Arms and red (section 5's registered set, made concrete)

| Arm | Return restricted to |
|---|---|
| C_L56 | L5e/L6e fed-not-joined strict targets |
| C_ALL | all fed-not-joined strict targets |
| C_RAND | a size- and degree-matched random-label mask over the same targets |
| C_SHUF | L5e/L6e by labels shuffled within the population (positions and degrees kept) |

Red: C_L56 shows no benefit over C_RAND, or a benefit that survives C_SHUF (C_SHUF - C_RAND MET as well). Same
endpoints, cell and statistic as PD-R4. A null deletes the reading's implementation; the return path stays (P4d).

### 4.4 Seeds and size

Part C has no seeds of its own: section 4's 11400-11479 is exhausted (AMD-4.0). Its dev, confirmatory and reserve
blocks are an integrator claim inside G5's block, under the same Part E constraint as 3.6, sized by the same rule from
D2's dev SD of the C contrasts.

## 5. What D2 and Part C wait on (owed before their freeze)

1. T117a: growth into the pool, with the `join_fed_unit` live caller landed (PR 31; G9 section 6 items 15-16).
2. F32's per-episode fork rule landed, and the posed-door pools retired (engine list item 4).
3. Grown-pool restore (G9 item 22: join replay from the lake), since D2's restart reds need it.
4. G7's record carrying problem_id on grown units, and `require_labeled_targets` at projection build.
5. G3's port asks 1, 2, 4 and 5 (segment tags, per-synapse unit ids, the answer accessor, segment order), and G3's reuse
   record for the lineage-inclusive secondary.
6. The PR 14 encoder-swap rule (joined rows kept, swaps journaled; `encoder-swap-joined-rows-DESIGN-DRAFT.md`), because
   a swap that rewrote a joined row would move a return target under D2.
7. For Part C: G-R4's layer x sign verdict (P-C0).
8. The C+D debate on the author choices: primary cell, the return learning rule and eta, delta, k, the shuffle shift.
9. Both cloud reviewers' acks on this file's sha, then the dated amendment appended by the G5 build or the lead.

## 6. Null disposition (P4d, P8 amendment)

A null reverts the implementation (the return rule's adaptor, Part C's restriction) and claims nothing; readout
neurons, brain tuning and the return path are owner-drawn and never deleted on a null; the owner decides on the
evidence. Each null names its scale (target count, N, seeds) and waits for one 10x re-test before any deletion of a
non-owner-drawn piece; the scale axis is the number of grown targets and N, not seeds.

## 7. Cost (projected, not measured)

D2 is HEAVY: in-brain scratch brains per (arm, cell, seed), each through B per episode. About 9 arms x 5 cells x 8 seeds
per look; the per-cell cost is measured on the dev block and printed before the confirmatory read. Runs only on the
lead's go and under the heavy-run lock.

## r2, 2026-12-05: decided text (reviewers C and D, two rounds; reviewer-level, pre-data)

**Where r2 and sections 0-7 disagree, r2 wins.** The earlier text stays for the review trail.

### r2.1 Mechanism: the BUILT return port is the base arm (supersedes section 2)

A learned return path already exists (reviewer D's finding): `growth/grown_code.py::GrownReturnPort` (about :236).
It holds plastic label-to-grown connections on actual born targets, the Part D reward rule (the existing R-STDP
parameters), a neuter flag and a per-row mask, and it is saved in the posed actor's carrier
(`readout/posed_problem.py` about :576, :596, :754-764). `Brain.respond` reaches it through the context republish and
`chat_grown_drives` (`posed_problem.py` about :988-1002). Ruled:
- **BASE arm = the built port**, measured as it is. No new R matrix and no new lake record as the base: a second
  return mechanism beside the built one is the P2 additive defect. Section 2's R matrix, its lake tag and its
  three-factor rule are withdrawn as the base.
- **Registered challengers, each against that base:** (a) a return onto JOINED units at their pool index, which the
  built port cannot drive (its targets are born grown units); (b) section 2's three-factor rule (dR = eta.pre.post.m
  with D.3's m). Each challenger replaces the base only if it beats it (P2), and is reverted otherwise.
- **Bound and runaway red.** The port forms a positive loop (the return raises the targets' activity, which raises the
  answer's spikes, which strengthens the return). The port's weights get a registered bound or normalization (the
  value is an author choice, fixed at the amendment), and a runaway red: a planted loop with the bound removed must
  diverge, and with it the weights must stay bounded.
- **Fixed-weights arm** = the port's existing learn switch off ("frozen at its starting weights"); no new code path.

### r2.2 Endpoint (supersedes section 3.3)

- **Primary: next-answer accuracy**, read under SNAPSHOT AND ROLLBACK around each read, because `Brain.respond`
  teaches: it trains the intent learner and deposits into grown output weights. Each read snapshots the brain's
  learner and grown-output state, reads, and rolls back, so a read never trains the next one.
- **Cost (next attempt) is co-primary only by a rule written now:** on the dev block, if the neutered arm's next-attempt
  cost is off BOTH ends (it never solves within B on more than three quarters of dev seeds, or it solves in the first
  exchange on more than three quarters), cost cannot discriminate and is reported descriptively; otherwise it is
  co-primary under the intersection-union rule.
- **In-brain precondition on dev seeds:** a strong planted drive into the return's targets must change the brain's own
  answer on at least one presentation per dev seed. If not, the targets cannot reach the answer, and D2 is NOT READ
  (not a red).

### r2.3 Primary cell (supersedes section 3.1)

**Primary = the mean over the two state cells, S1C1 and S1C0**, each also reported on its own. Both reviewers cite F32
logs with S1C1 at chance on many seeds, so S1C1 alone would read noise. Losing positions recorded: S1C1 alone; an
unconditional cost co-primary; a new R as the base.

### r2.4 Arms and Part C (amends sections 3.2 and 4)

- **RET_WRONG on joined targets only.** For fed-not-joined targets it is vacuous (the built port's targets are
  attachment-fixed). It is therefore read with challenger (a), against a size-, degree- and kind-matched set of joined
  units that did not pose the problem.
- **Part C exclusion stands** (joined targets are layer-blind), with the disclosure that the readable set (fed-not-joined,
  layer-wired targets) EMPTIES as the brain matures and units join. Part C is then NOT READ by P-C1, not red.
- delta = 0.05 and the gradient refusal stand.

### r2.5 For Luan (the coordinator reports it by name; not decided here)

`join_fed_unit`'s draw is layer-blind, which sits against P4d's anatomical map, and `docs/POLICIES.md` says growth
into the reservoir awaits an owner-ratified target. That ratification belongs in the ask before any live join.

## r3, 2026-12-05: folds from reviewers C and D's r2 read, plus amendment (d)

**Where r3 and r2 disagree, r3 wins.**

### r3.1 Starting return rows are ZERO (amendment 2026-12-05 (d), `evidence/g3-growth-loop.md` on PR 23)

The law is written once in amendment (d); this section cites it and does not restate a second copy.
- **Who writes the attachment rows:** the posing source (the posed actor that built the port), through
  `GrownReturnPort(units, birth_rows, source_ids, source_signs, attachments, rule)`. Starting return weights are ZERO.
  The port's update is additive and may leave zero, so the fixed-weights arm (learn switch off) reads as "no return".
- **Red (zero start can learn):** within 10 rewarded episodes, at least one return weight exceeds 1% of the fallback
  value below. Precondition: the target crosses threshold at least once in those 10 episodes; if it never does, the
  result is "targets silent" and G5 D2 is NOT READ (not red).
- **Fallback if the red fails:** the start becomes the port's own single-step size, `rule["lr"] * rule["a_plus"]` of
  the rule it is built with, carrying the source's sign, under the port's registered bound. Disclosed in the record.

### r3.2 Dev precondition per cell (amends r2.2 and r2.3)

The in-brain precondition (a planted drive changes the answer) is checked per cell, S1C1 and S1C0, on dev seeds. If
both cells are at chance on dev, D2 is NOT READ. If one cell is, the mean is still the primary and that cell's chance
reading is disclosed. Power is computed on the mean at delta = 0.05.

### r3.3 Rollback covers the port and the lake (amends r2.2)

Each read snapshots and rolls back the intent learner, the grown output weights, the port's weights, and the lake
rows the read wrote. **Red (digest equality):** a digest over (lake rows, learner state, port weights) taken before a
read must equal the one after rollback; a planted read with the port's rollback removed must break it.

### r3.4 Cost wording (corrects r2.2)

"Off BOTH ends" in r2.2 reads "off EITHER end": cost is descriptive if the neutered arm never solves within B on more
than three quarters of dev seeds, OR solves in the first exchange on more than three quarters.

### r3.5 Permuted-weights diagnostic (report only, not gating)

The trained port's weights permuted across targets WITHIN one source (so each source keeps its Dale sign), at matched
total norm. Reported beside the primary; it says whether the learned target pattern, not just the weight mass,
carries the effect. It does not change any verdict.

## r4, 2026-12-05: conditions on r3.3 (reviewers C and D), plus C's lows

**Where r4 and r3 disagree, r4 wins.**

### r4.1 Rollback never removes lake rows (replaces r3.3's "lake rows the read wrote")

The lake is append-only and never forgets; removing data is Luan's own call each time. So:
- **Each read runs on a throwaway copy of the home**, discarded after the read. The kept home is never written by a read.
  No row-removing path is added to lake code, here or anywhere.
- **This endpoint never runs on the live home.** The harness takes its home through `assert_not_live_home`.
- **Digest red:** the digest is taken on the KEPT home's lake (byte length plus sha256), before and after each read,
  and must be equal. Planted break: a read that writes to the kept home instead of its copy must change it.

### r4.2 The digest covers the whole carrier (replaces r3.3's "port weights", reviewer D)

The digest is over the posed actor's WHOLE saved carrier (the port's weights, eligibility traces, last arrival and
crossing per row, pending arrivals, its clock and last event id, `growth/grown_code.py::GrownReturnPort`; and the posed
reader's reward-producer per-stimulus value estimate) plus the intent learner's snapshot and the grown output weights.
Planted reds, each must break equality: (i) the weights' rollback dropped; (ii) one non-weight field's rollback dropped
(the eligibility traces).

### r4.3 Lows (reviewer C)

- With the zero start of r3.1, the learn-switch-off arm and the neutered arm give the SAME reading (no return). They
  differ only under r3.1's fallback start; the record says which start ran.
- r3.2's two checks are named apart: **P-REACH** (a planted drive reaches the answer on a dev seed) and **P-CHANCE**
  (the cell is above chance on dev). Both cells failing P-CHANCE gives NOT READ; any dev seed failing P-REACH gives
  NOT READ.
- r3.5's permutation does nothing for a single-target source. The record reports how many sources have two or more
  targets; if none, the diagnostic is NOT READ.

### r4.4 Next-touch lines (reviewers C and D, non-blocking)

- **Which brain reads:** the RUNNING dev brain, pointed at the read's home copy, so r4.2's in-memory rollback red
  checks the brain that read. A fresh brain booted from the copy is not used: its rollback red would pass trivially.
- **Copy cost (owed before any campaign run, logged on the owed list):** a copy per read costs lake size times reads.
  Fine at dev sizes. Before a campaign either (a) measure and state that cost, or (b) copy once per seed and give each
  read a fresh copy from that seed snapshot, with a red that no read sees rows an earlier read wrote.
- **r4.1's kept-lake digest red runs with the running brain** (reviewer D): the same running dev brain that reads,
  pointed at the copy, is the one whose kept home is digested before and after; a fresh brain is never used for it.
