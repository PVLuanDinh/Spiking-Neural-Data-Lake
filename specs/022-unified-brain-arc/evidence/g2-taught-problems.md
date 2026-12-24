# G2 / T110 -- problems the current weights provably cannot solve, taught through G0's channel (DRAFT pre-registration, wave 1; not frozen)

Plan row: PLAN-FINAL G workstream, G2 / T110 (items (i) and (ii), the 2026-09-25 note "each problem pre-registers its
SOLVED predicate and its growth budget before any run"), Part F's G-R2, and the G3 row's budget session calls (dated
2026-09-25: baseline over SOLVED problems only; the first budget pre-registered with its P1 case; the retry rule
pre-registered). Inherited and NOT re-run here: item (ii)'s generator and G-R2's construction check A1-A5
(`instruments/inseparable_mapping.py`, `evidence/g1c-carried-state.md` 2.8), which run only inside G1(c)'s campaign on
seeds 7000-7007. This file owns: item (i) (the delayed-cue 2x2), the controls G1(c) 2.8 leaves to T110 (the presized
nonlinear layer and the delayed-cue explicit-history control), the taught campaign for (i) and (ii), each problem's
solved predicate and growth budget, and the shared problem contract G3, G5, G6 and G9 read. Branch `claude/g2`, base
`c8dd93fa` (the G1(c) stack). Status: DRAFT; the orchestrator freezes it after review; the freeze is two-step (2.13).

## 1. Territory, taken at `c8dd93fa` (2026-10-03)

1. **The incumbent and G0's channel.** `SpikingInteractionLearner` (one R-STDP neuron per intent, n_in 52, t_post 6). Its
   read, `route_text` -> `respond`, is a pure function of (weights, current text): no plasticity, no RNG, no carried
   state. G0's correction path is `LiveBrain.correct(text, intent)` == `learn_turn(text, None, feedback=intent)`, reached
   from the canonical `Brain.correct`; the learned route is `LiveBrain.route(text)` == `respond(text_features(text, 52))`.
   `Brain.__init__` attaches a `PlasticityRuleStack(n_neurons=9, seed=brain seed)` as the learner's `stack` (the
   `_plasticity` attach), so the CANONICAL incumbent is the bare class plus that stack; `naca` and `readout_zoo` are None.
   `inseparable_mapping` teaches the bare class (LiveBrain's form, no stack).
2. **The code.** `text_features` hashes each word (crc32 % 52) and adds `1 + 0.1 (pos + 1) + 0.01 len(word)`, so the LATER
   word ranks first; `rank_code` breaks ties by index, so empty buckets take the next ranks in index order; with t_post 6
   only ranks 0-5 have a nonzero PSP. The learner therefore reads at most the six latest words (a 6-word horizon), and
   unequal word lengths can reorder ranks only past a 10-character difference.
3. **(ii) exists** (G1(c) P2, `869ff4a1`): texts, XOR and twin labels (GREET / GOAL), A1-A5, TEACH_EPOCHS 400, the A5
   witness, the stream. Its docstring states that the presized nonlinear and delayed-cue controls are T110's.
4. **Incumbents searched (P2), each a different subject class, none adopted, each disclosed `distinct-from`:**
   `growth/autapse_neuron.py::_delayed_match_stream` (one autaptic LIF, a spike stream, last-bit recall);
   `instruments/episode_driver.py` (KernelTick trials, sample/delay/probe, same/different oracle);
   `reasoning/developmental_loop_wm.py` (explicit working memory in the developmental loop). None is a text-channel
   problem for the taught learner. No presized nonlinear layer in front of the chat learner exists (`presized` greps to
   `gates/capability_bar.py`'s twin bookkeeping and `inseparable_mapping`'s pointer only; the search was proven on
   `inseparable_mapping`). The learner's opt-in `readout_zoo` passes each intent's LINEAR read through a point-neuron pool:
   a per-intent transform after the linear score, not a hidden layer; distinct.
5. **Route cues.** `engine/live_brain.py::_ROUTE_CUES` keys GOAL, MEMORY, ATTENTION, SAFETY, CONSCIOUS, INTEROCEPT and
   EXPLORE; only GREET and ARM are not keys. A `Brain.respond(..., human=True)` presentation turns a learned cue-intent
   route into G0(b)'s clarify turn. ARM is never used (arm-adjacent).
6. **Firewall.** Every text of the generator below, and (ii)'s four texts, interpret as kind `reject` under
   `sensorimotor/nl_interface.NLInterface` (none `arm` or `lake`); the detector fires on known positives ("go home",
   "open the gripper" -> `arm`). Measured 2026-10-03.
7. **Seeds.** No recording seed in 8000-8999 appears in specs/, src/ or tests/ (the 8xxx hits are decimals, budgets and
   settle counts); the same grep found 23 seed lines each for the positive controls 7000 and 4242.
8. **Design measurements (2026-10-03, out of tree, EXPOSED scratch seeds 8900 and 8901 only; they decide nothing).** Run
   under `throwaway_home()` (the live home's newest file is 2026-09-27, unchanged). Intents MEMORY / EXPLORE were used
   here; the registered pair is GREET / GOAL (2.2, changed in the debate).
   - `make_brain(seed=8900, persist=False)`: 1.78 s; learner n_in 52, t_post 6, seed 8900, stack PlasticityRuleStack.
   - Channel identity: after S0C0's teaching through `brain.correct` / `brain.brain.route`, the factory learner (bare
     class + `PlasticityRuleStack(n_neurons=9, seed)`) taught the same sequence had byte-equal weights; the bare class
     WITHOUT the stack did not (a natural red).
   - Incumbent readings (factory, 8900): S0C0 solved at the first epoch end; S1C0 plain max 0.5 over 150 epochs;
     S1C0 with explicit history solved after 1 epoch; S0C1 plain max 0.75 over 300 epochs (last 0.5); S1C1 with history
     max 0.75 over 300 epochs.
   - **Presized control, a load-bearing design finding.** An UNCENTERED frozen random expansion (z = W phi, rank-coded,
     read by the incumbent's class) FAILED (ii)'s XOR at H 16, 32, 64 and 128 (2-3 of 4) and (ii)'s twin at H 32 and 64
     (seed 8900). The MEDIAN-CENTERED form (2.4) solved every capacity cell at H 32 and 64 on both seeds (stable within 0-3
     epochs), was marginal at H 16 (S1C1 + history unstable on 8900; (ii) XOR needed 160 epochs on 8901), and stayed at or
     below 0.5 on S1C0 plain. The centering is recorded here, before any dev or check seed, so it cannot be read as
     post-hoc tuning; the proof on the dev seeds is owed before the freeze (2.13).
   - Cost: about 7 ms per epoch (8 episodes plus a 32-presentation validation) for the factory incumbent; a presized
     run at H 64 about 2-3 s per 100 epochs.

## 2. Pre-registration (DRAFT)

### 2.1 The question and what a result licenses

**Question.** Do G2's problems have the property the engine needs: the CURRENT weights (the canonical taught learner,
growth OFF) provably cannot solve them, for a NAMED deficit (state, capacity, or both), while a control that adds exactly
the missing thing does, all taught through G0's channel?

**A PASS** for a problem licenses only: "P is a valid G2 problem with diagnosis D", usable by G3, G5, G6 and G9 with its
predicate and budget. It never licenses a claim about growth, the reservoir, a readout, or the engine.
**A RED** says the construction is wrong (2.10). Nothing owner-drawn is touched.

### 2.2 Item (i): the delayed-cue 2x2

- **Vocabulary** (crc32 % 52 buckets): cue `jar` 14 / `pen` 19; filler `box` 38; probe first word `oak` 21 / `elm` 23,
  probe second word `fox` 50 / `owl` 49. Seven distinct buckets, all >= 8 (so every text's empty-bucket filler ranks are
  buckets 0-5), none of (ii)'s 28, 31, 41, 51; all three letters (ranks follow position).
- **Episode** (three turns, one per item (c, p, q) in {0,1}^3): context `CUE[c]`; context `box` (the delay, D = 1 filler
  turn); probe `"P[p] Q[q]"`. Labels exist only on the probe. 8 items.
- **The four cells = four labellings of the SAME 8 episodes** (bit 0 -> GREET, bit 1 -> GOAL; the pair (ii) uses, so G3's
  A-then-B curricula share label neurons by default):

  | cell | label bit | needs state | needs capacity |
  |---|---|---|---|
  | S0C0 | p | no | no (positive cell) |
  | S1C0 | c | yes | no |
  | S0C1 | p XOR q | no | yes |
  | S1C1 | c XOR p | yes | yes |

- **Explicit-history form** (the plan's control; 2.4): the probe read and taught as `"CUE[c] box P[p] Q[q]"`, four words,
  inside the 6-word horizon; the cue sits at rank 3.
- **Constructed unsolvable cell U** (for G3's DATA branch and G-R3 / G-R9 (iii)'s "the loop reports solved on a
  constructed unsolvable problem"; G3 consumes it): the same episodes, each presentation's label a bit of
  `crc32(f"{seed}:{split}:{index}")`, independent of every turn and of history. *(SUPERSEDED by 2.15.6, Codex #3: U is
  a deterministic opposite-label-pair fixture for stateless readers; U_S serves stateful ones; the former 2^-32 sentence
  is withdrawn.)*
- **Curriculum A problems for G3 (debate, G3's choice):** for B = (ii), `A_ii` = (ii)'s word-order construction on the
  disjoint quadruple `ram` 15, `cup` 16, `emu` 20, `cod` 26 (distinct buckets, none in 0-1, disjoint from (i) and (ii)),
  labelled separably (u), intents GREET / GOAL; for B = (i) S0C1, A = (ii)'s twin as is. `A_ii` carries (ii)'s A1 as a
  generator check (B1) and A4's learned clause as a campaign arm (the incumbent solves `A_ii` on every seed, B5's form).

### 2.3 Why the current weights cannot solve the S1 and C1 cells (two strengths, never read as one)

- **State cells (S1C0, S1C1 plain): exact in floating point.** The probe text is identical across the two cue values, and
  the read is a pure function of (weights, text), so in any read the learner gives the same answer to a probe whatever the
  cue was. With learning OFF every probe text appears with both labels equally often, so accuracy is at most 0.5 in every
  read, with no rounding caveat. The runtime instrument is the identity check B3; its red is a stateful stand-in.
- **Capacity cells (S0C1 on the probe code, S1C1 on the history code): exact in integer-rank arithmetic only.** Each
  relevant bit sets its own word's (synapse, rank), the rest of the code is identical, so every neuron's drive is additive
  in the bits; the argmax cannot answer all four XOR combinations of the two bits (A2's argument, for each value of the
  third bit), so accuracy is at most 0.75. The learner sums in floating point, so at a constructed near-tie a rounding
  can flip a winner (G1(c) P2's panel: dev seed 7100, (ii) read 4 of 4 through the real read at an exact-arithmetic 2 of
  4). Here the bound is therefore a MEASUREMENT (B4), as A3 is for (ii).

### 2.4 The controls (each the method's complement, never the method)

- **Positive cell S0C0** taught to the incumbent: proves the channel teaches (the analogue of (ii)'s twin).
- **Explicit history** (`ExplicitHistory(reader, window=3)`): the same turn stream, but the reader's probe input is the
  episode's three turns concatenated. It adds exactly the cue and no capacity. It must solve S1C0 (the plan: "proven on
  the generator before the freeze", 2.13) and must NOT solve S1C1 (capacity still missing; specificity).
- **Presized nonlinear layer** (`presized_expansion(problem, H, seed, texts=None)`, one implementation; G5 reuses it as
  its matched-size control; `texts` defaults to the problem's distinct stimulus texts, byte-identical, and lets G5 add a
  non-adapted arm with medians over a stream-level text set): a FROZEN front-end in front of the incumbent's own class. z = W phi, phi the learner's own
  52-dim PSP-of-rank code, W H x 52 drawn N(0, 1) from `random.Random(seed * 7919 + H)`; x_j = max(0, z_j - m_j), m_j the
  median of unit j's drive over the PROBLEM's distinct stimulus texts (4 probe texts; 8 history texts; (ii)'s 4 texts),
  computed once, label-free; x is read by `SpikingInteractionLearner(n_in=H, t_post=6)` with the canonical stack, taught
  by `interact(x, label)`. **Disclosed:** it consumes (expanded stimulus, label), not `learn_turn(text)`, so it is a
  different front-end on the same teaching sequence, not the same channel; it proves that A nonlinear layer of size H
  solves the cell, not that a SMALL one does (at H 64 top-6 codes give distinct items near-distinct synapses). It must
  solve S0C1, S1C1 with history, (ii) XOR and (ii)'s twin, and must NOT solve S1C0 plain (no state; exact bound).
  H = **64 [PROJECTION]**, rule in 2.13. **P2 (G3, debate):** the tree already has a frozen random-feature expansion,
  `growth/ng_snn.py`'s feature mode (each LIF driven by the constant current A = W f over T steps). Before the freeze, on
  the dev seeds, NGSNN's feature mode at H units (its own draw, its LIF-rate nonlinearity, the code as f) is run as the
  front-end on every capacity cell; if it meets B7 on all four dev seeds it is ADOPTED (`presized_expansion` becomes a
  thin adapter over it, no second expansion); otherwise the centered expansion stays as a CONTROL instrument with a
  recorded disposition (instrument tier, never wired, exists to win or lose; the `gf.py` MLP.train precedent) and the
  measured reason. G3's PRESIZED FROZEN arm does NOT use it (it must share the growth arms' architecture); this control is
  reported beside G3's as G-R2's.

### 2.5 The channel, the incumbent and its identity check

The campaign teaches the CANONICAL incumbent through G0's calls: probe and context turns through the read
(`route`), teaching through the correction (`correct` == `learn_turn(text, None, feedback=label)`). It runs on the
factory (bare class + `PlasticityRuleStack(n_neurons=9, seed)`), because B8 proves it equal to
`make_brain(seed, persist=False).brain._ixn` under `brain.correct` / `brain.brain.route`. Context turns are READ, never
taught: through `chat()` / `respond()` every turn is self-labelled from the firewall and deposited, a fast-weight channel
(shared low empty buckets; the stack's global scaling) that the exact state bound excludes. G9 presents through its own
protocol; a `human=True` respond presentation of GOAL routes meets G0(b)'s clarify turn (1.5), so G9 and G5 read with
`human=False` or through `route` (G5 agreed, debate log).

### 2.6 The problem contract (`instruments/taught_problems.py`; G3, G5, G6, G9 import it)

- `Problem` = {id; intents; items; `delay_turns` (D = 1 for (i), 0 for (ii); G5's harness reports memory span as
  `delay_turns` x its own ticks per turn; the turn-to-tick mapping and reset-vs-carry at episode boundaries belong to the
  substrate's harness, never to the problem); `episodes(seed, split)` for split in `teach` / `validation` / `future`,
  each episode a tuple of turns (text, role `context` | `probe`, label or None), the episode being THE boundary unit; `teaching_sequence(problem, seed, epochs)` (the
  recorded per-episode (index, probe text, label) list an attempt teaches; G5's time-shifted control shifts it);
  `solved(reads)`; the budget fields (2.7)}. (ii) is wrapped as a Problem over `inseparable_mapping` (one-turn episodes).
- **Splits.** `teach`: E epochs, each the items once in `random.Random(seed).sample` order (one stream, as (ii)'s
  `_schedule`). `validation` and `future`: 4 passes over the items, orders from `random.Random(seed + 7_777_777)` and
  `random.Random(seed + 8_888_888)`. Held-out means NEVER-TAUGHT PRESENTATIONS of the same finite items (4 texts for (ii),
  8 episodes for (i)), not novel items; generalization to unseen items is out of G2's scope. **Disclosed (G6, debate):**
  for a STATELESS reader with learning OFF (the incumbent, any capacity-only grown readout), a read is a pure function of
  (weights, current text), so validation and future are the same reads in another order and cannot disagree, on (ii)
  and on (i). Future discriminates only for a stateful reader (grown memory units, the reservoir) or when something
  changes between the two reads; "judge on future data" is a repeat read otherwise. Reads are `route` calls and are not
  journaled; if R2 journals reads, validation and future presentations carry R2's held-out tag.
- **Learning OFF** (validation, future): no `correct` / `learn_turn` / `interact`, no `tick` (the sleep tick replays the
  ring, rewires and relaxes). Learning OFF freezes PLASTICITY, never STATE: context turns arrive through the read, so a
  stateful engine must step its state on reads (G3 adopted this for grown memory units, debate log). B12 checks that a
  validation leaves the learner's full state byte-identical.
- **The solved predicate (P1 case (a): accuracy 1.0, a fixed point on a normalized score).** `solved` holds iff every
  probe of the read is answered correctly through the real read: (ii) 16 presentations (the plan's "all four mappings
  answered correctly on every held-out presentation of its validation episodes"), (i) 32. A read with no presentations is
  refused. "Solves" in a control clause = `solved` at each of the last STABLE = 10 epoch-end validation reads of the E-epoch
  attempt (A4's stability); "never solves" = `solved` false at every epoch-end read.

### 2.7 The growth budget (the values live here; G3 owns the mechanism and cites them)

- **Unit:** grown units admitted to the active network for this problem, counted from the lake by G7's provenance label
  (the problem that grew a unit); candidate evaluations reported beside it (G3).
- **budget(P) = beta x baseline**, baseline = the median growth spend of SOLVED problems with POSITIVE spend, persisted
  and rebuilt from lake records (G3's ledger). A zero-spend solve never enters the baseline (a separable problem solved
  without growth would otherwise set the median to 0 and every later budget to 0; found in the debate, G3 conceded).
  beta = **2 [PROJECTION]**, a fixed point on the normalized ratio spend / baseline (P1 case (a)); its value is set on G3's
  dev seeds before G3's freeze and entered here by a dated amendment.
- **First problem** (no positive-spend solve exists): 52 units, the frozen code's width; the ratio spend / n_in = 1 is a
  fixed point on a normalized output (P1 case (a)); G3's value, adopted. **Lookup-bound check (strengthening):**
  budget >= N_codes(P), the number of distinct taught codes with history (4 for (ii) and A_ii, 8 for every (i) cell); G3
  asserts it at problem open. *(Amended by 2.15.6, Codex #4: a cost-budget pacing floor only, with no sufficiency claim.)*
- **Retry.** After SLEEP: no fresh budget (attempts only, growth frozen). After NEW TEACHING (a new teaching episode of the
  same problem, typed in `_T_EPISODE`): one fresh budget at the current baseline, at most K = **3 [PROJECTION, owner
  question O4]** per problem lifetime, after which the problem stays OPEN with growth exhausted. No schedule grows a
  problem without bound; budgets pace growth per problem, never cap the brain (owner 2026-09-30, "unbounded growth").
- **Reachability of the steady-state rule (G3, debate).** In a one-problem campaign every problem is the first
  positive-spend problem, so beta x baseline never runs; G3 registers a SEQUENCE reading ((ii), then (i) S0C1 with
  budget = beta x (ii)'s spend from a fresh-process ledger) and a ledger unit check, so the rule has a reachable red.
- **Attempt length** E = **400 epochs [PROJECTION]**, one value for every G2 problem and arm: max(TEACH_EPOCHS = 400,
  2 x the largest dev epochs-to-stable of any positive control, rounded up to a multiple of 50).

### 2.8 Checks, each with a constructed, reachable red (a red that does not fire halts its arc)

| id | check | constructed red (must fire) |
|---|---|---|
| B1 | vocabulary and code: seven distinct buckets, all >= 8, none of (ii)'s; every word of every presented text at a rank < t_post with ranks strictly by position (read off the learner's own `encode`); every text <= 6 words; every text firewall kind not `arm`/`lake` | a word in bucket < 8 (`eel` 4); a bucket collision (`ash`/`plum` 10); a 14-letter first word that reorders ranks; a 7-word history text (the cue at rank 6, PSP 0); `go home` in the vocabulary |
| B2 | structure on the learner's code: (a) the probe code is identical across cue values; (b) additivity phi00 + phi11 = phi01 + phi10 for S0C1 (probe code) and S1C1 (history code), exact on integer ranks, within 1e-12 in float, for each value of the third bit; (c) a witness weight setting reads S0C0 and S1C0-with-history 8 of 8 through the real read and the XOR cells at most 6 of 8 | (a) a probe that carries the cue word; (b) a variant whose q word's position depends on p; (c) the XOR labelling placed in the separable slot |
| B3 | state identity: in every validation read of the incumbent on S1C0 / S1C1 plain, each probe text gets the same answer under both cue values | the explicit-history reader standing in for the incumbent (dev 8900: it solves S1C0) |
| B4 | the incumbent never solves S1C0, S0C1 or S1C1 (plain) within E epochs, on every seed; S0C1's max accuracy reported (a float exceedance of 0.75 is reported as the A3-type measurement, not a halt) | the presized control standing in for the incumbent on S0C1 (the reader must see the solve) |
| B5 | the incumbent solves S0C0 on every seed | lr 0 (fails to solve; the stack's `stabilize` may still move weights, so the red is "not solved", never "unchanged"); shuffled teaching labels (each epoch a re-arrangement never equal to the truth, as (ii)'s `_shuffled`) |
| B6 | explicit history solves S1C0 and S0C0 and does NOT solve S1C1-with-history, on every seed | window 1 (the probe alone); the cue replaced by a constant word in the history text; for the "does NOT solve" clause, the presized front-end with history standing in for explicit history (it solves S1C1, the reader must see it) |
| B7 | the presized control solves S0C1, S1C1-with-history, (ii) XOR and (ii)'s twin, and does NOT solve S1C0 plain, on every seed | the identity front-end (no hidden layer: the incumbent) on S0C1; shuffled teaching labels; for the "does NOT solve" clause, the explicit-history reader standing in for the presized control on S1C0 (it solves it) |
| B8 | channel identity: per campaign seed, one `make_brain(seed, persist=False)` twin under `throwaway_home()` over the full S0C0 attempt; weights and every read equal the factory's at every epoch end | the bare class without the stack (dev 8900: differs) |
| B9 | the predicate reader: a planted all-right read is solved, one planted wrong answer is not, an empty read raises | a reader that ignores one presentation must miss the planted wrong answer |
| B10 | U's labels: balanced within 6 binomial sd per read, and at least one item carries both labels across the 4 validation passes on every registered seed | U's labels replaced by S0C0's (a function of the item) |
| B11 | budget: budget >= N_codes for every G2 problem; a zero-spend solve does not enter the baseline | a ledger with one zero-spend solve under the unfixed rule gives budget 0 (must red) |
| B12 | learning OFF: a validation leaves weights, `_authority`, the replay ring and the stack's state byte-identical | a validation that calls `correct` once |

(ii) adds, on this block's seeds and through the canonical learner (a strengthening; A1-A5 stay G1(c)'s): the
incumbent never solves (ii) XOR, solves the twin; the presized control solves both (B7).

### 2.9 The taught campaign and the G-R2 reading

- **Seeds** S = 8 (Part F), each seed s fixing for EVERY arm and cell the learner seed, the stack seed, the teach,
  validation and future orders and the presized draw (the paired-seed rule). The clauses are deterministic per-seed
  predicates that must hold on EVERY seed (A3 / A4's rule): one failure is a counterexample, so no t statistic and no
  majority rule is read.
- **Order (each stage halts on its own red not firing):** B9, B1-B2, B10-B12 (no learner) -> B8 on every seed -> B3's red
  -> the arms: incumbent on S0C0, S1C0, S0C1, S1C1; explicit history on S0C0, S1C0, S1C1; presized on S0C1, S1C1 with
  history, S1C0 plain; the incumbent on `A_ii` (it must solve it, B5's form; a failure reads clause 2's row for `A_ii`
  only); then (ii) (incumbent XOR and twin; presized XOR and twin) if 2.12's dependency is met.
- **Reading (a pure function; first row that applies decides; one constructed red per row):**

  | inputs | G-R2 reads |
  |---|---|
  | B8 fails on any seed, or any check's red does not fire | HALT (shared instrument; no reading) |
  | B1, B2 or B10-B12 fails | RED: construction wrong (the generator) |
  | B3 fails, or the presized control solves S1C0 plain (both impossible under the exact state bound) | HALT: a reader carries hidden state; the instrument is broken, not the construction |
  | the incumbent solves S1C0, S0C1 or S1C1 on any seed (B4), or explicit history solves S1C1 with history (B6's specificity clause) | RED: construction wrong (clause 1's analogue; a capacity-cell solve is a float near-tie in the code, reported with B2(c)'s witness margin, never a control failure) |
  | the incumbent fails S0C0 on any seed (B5) | RED: the channel does not teach (clause 2's analogue); halt, to the owner (it would contradict G0's PASS) |
  | explicit history fails S1C0 (B6) | RED: the delayed-cue explicit-history control fails (clause 4) |
  | the presized control fails any capacity cell (B7) | RED: the presized nonlinear positive control fails (clause 3) |
  | otherwise | PASS: S0C0 positive; S1C0 STATE; S0C1 CAPACITY; S1C1 STATE + CAPACITY |

  (ii) reads the same table on its rows (incumbent solves XOR -> clause 1; twin not learned -> clause 2; presized fails ->
  clause 3), or NOT RUN under 2.12. **Two instruments on clause 1 for (ii):** G1(c)'s A3 certifies it on the bare learner
  (7000-7007); this canonical re-read is REPORTED BESIDE that verdict. A disagreement (a float solve here on any seed) is
  the near-tie carried opening (g1c 2.8), goes to the owner, and never reads RED against G1(c)'s record. Clauses 2 and 3
  (twin, presized) are G2's alone and read normally.
- **Output for G3:** the frozen problems, the per-seed table (every epoch-end accuracy per arm and cell, max accuracy,
  first solved read) and one machine-readable verdict per problem, written outside the repo; the results record is
  section 5.

### 2.10 Null dispositions (each a causal claim; its instrument shows its positive control first)

- "The construction is wrong" is the claim a RED makes. Its instruments owe their reds before any incumbent read: the
  identity check (B3's stateful stand-in), the predicate reader (B9's planted reads), the never-solves reader (B4's
  presized stand-in). A RED with a blind instrument reads HALT, never RED.
- A RED deletes or repairs the CONSTRUCTION (the generator, a control), under P8 (deleted, not weakened); the problem is
  not offered to G3, G5, G6 or G9 until a re-registered construction passes. No owner-drawn part (P4d: the two networks,
  the reservoir, the return path) is touched by any G2 result. A RED on S0C0 impugns G0's channel and goes to the owner.
- A PASS adds nothing to the engine: it certifies problems.

### 2.11 Seeds (block 8000-8999)

8000-8003 development (exposed: E, H, the explicit-history proof, A_ii's reading); 8004-8099 further development if a
dev reading must be repeated (each use disclosed); 8100-8199 held, unassigned; 8200-8207 the confirmatory taught
campaign (read once); 8300-8307 its reserve (one repair after inspection; a second repair halts G2 and goes to the
owner); 8500-8599 planted reds; 8900-8999 scratch (8900, 8901 already exposed, 1.8).
Never run here: 300-361, 6000, 6001, 6100-6107, 7000-7007 (G1(c)'s); 7100-7103 are not read.

### 2.12 Dependencies and what waits

- **(ii)'s taught campaign WAITS for G1(c)'s construct-stage verdict** (A1-A5 on 7000-7007). If it reds or was not run,
  (ii) is NOT RUN here and goes to the owner (g1c 2.8's last bullet). Nothing here imports `G2II_CHECK_SEEDS` into code
  that runs.
- **(i) waits on nothing upstream.**
- **Downstream:** G3's confirmatory campaign waits for a PASS on a capacity cell ((i) S0C1 or (ii)); G5's Part D reads the
  predicate per cell (S1 cells as STATE, S0C1 as CAPACITY); G6 and G9 read the predicate; G4's T2 positive control reads
  `witness_units(problem)` (debate log).

### 2.13 Freeze, cost and arc split

- **Two-step freeze (g1c 2.8's precedent).** This text, then a dated PRE-DATA amendment from dev seeds 8000-8003 only,
  before any of 8200-8307 is read: E; H = 2 x the smallest power of two in {16, 32, 64} at which the presized control
  solves every capacity cell on all four dev seeds within E / 2 epochs (128 tried if none; a failure at 128 redesigns the
  control before the freeze); the P2 adopt-or-control reading of NGSNN's feature mode (2.4); the explicit-history proof
  (S1C0 solved, S1C1 not, all four dev seeds); A_ii's A1/A4 readings; beta from G3.
- **Cost at real scale [PROJECTION, scaled from 8900 / 8901].** (i): 8 seeds x 10 arm-cells x 400 epochs; incumbent and
  history runs about 3 s each, presized runs about 8-10 s each, so about 7 min in one process. (ii): 8 x 4 runs, about
  3.5 min. B8 twins: 8 brains x 1.8 s plus the attempt, about 1 min. Reds and checks: about 2 min. Total about 15 min in
  one process, about 5 min at 4 workers. No pytest suite, no recording, no live seed was run for this estimate.
- **Arc split (one arc per part, stacked on `claude/g2`; each arc: census, Codex gpt-6.1-sol panel via the orchestrator,
  fold stated as re-panelled or battery-verified).**
  - P0: this file; the plan's dated note on the G2 row (orchestrator-only: PLAN-FINAL).
  - P1: `instruments/delayed_cue.py` (generator, cells, U, A_ii, `ExplicitHistory`, `witness_units` and `decoy_units`
    for G4's T2 control, B1-B3, B10 with reds) + `tests/test_delayed_cue.py`. `witness_units(problem)` returns the
    problem's two hand threshold units over the frozen code (for (ii) it delegates to `inseparable_mapping`'s A5 witness,
    never a copy); its check: 4 of 4 (8 of 8) through the two units, the XOR labelling at most 0.75 under any linear
    readout of the code. `decoy_units(problem, n, seed)`: n random threshold units over the same code, the caller's seed.
  - P2: `instruments/taught_problems.py` (Problem contract, splits, learning-OFF check, predicate, budget fields, (ii)'s
    wrapper; B9, B11, B12) + `tests/test_taught_problems.py`.
  - P3: `instruments/taught_campaign.py` (the factory and B8 twin, `presized_expansion` and B7, the arms, the G-R2 reading
    with a red per row, the campaign driver, preflight refusals: dirty tree, OUT inside the repo, a live seed) +
    `tests/test_taught_campaign.py`.
  - Each new module's registrations land in the commit that adds it: `src/snn_data_lake/__init__.py` (REGIONS),
    `run_selfchecks.py`, `gates/dormancy_gate.py` (EXEMPT row, governed benchmark), and `tests/test_g8_move_gate.py`'s
    `_MOVED` pin (292 + 3). These four are hot shared files (claimed only at build time).
  - P4: dev measurement and the dated amendment (freeze); P5: the campaign, the results record, the closing review, ONE
    battery by the orchestrator, closing record last.

### 2.14 Scope

Built: 2.13's modules. Not built: any change to the learner, the channel, G0's provenance, the brain, the growth loop or a
readout; G3's certificate, loop, ledger and grown-segment port; G9's presentation protocol. Not claimed: that small
growth suffices for a capacity cell (the presized control's H is a positive control, not a bound), any engine or
reservoir benefit, generalization to unseen items.

### 2.15 Lead read, rulings and Codex fold (2026-10-03)

Lead read: board `p0_reports\G2.md` L1-L7; orchestrator rulings 7, 9, 9a, 10, 12 (C1-d option B) and 14 (A_ii as A for
C1-d); the Codex critique, folded (2.16). Each item below amends the numbered section it
names; where it contradicts the earlier text, this section governs until the fold merges it in.

**2.15.1 C1-d, the held-out capacity cell (L1, L7; answers O1 and G3's D1).** S0C1 stays as the same-items cell bounding
the incumbent. C1-d becomes the capacity cell G3 decides on, because S0C1's held-out is a repeat read for a stateless reader
(2.6). C1-d adds novel COMBINATIONS of taught words.
- **Items.** One-turn episodes (`delay_turns` 0). Each episode is one probe text `"P[p] Q[q] R1[a] R2[b]"`:
  - p, q in {0,1}; a, b in {0,1,2,3} (ruling 12, option B: 4 words per distractor slot);
  - four words at fixed positions, so the ranks follow position (ranks 0-3 by the later-first rule). The empty-bucket
    fillers take ranks 4-5 from buckets 0-1, the same in every text.
  - Label = p XOR q (bit 0 -> GREET, bit 1 -> GOAL). The distractors R1, R2 never affect the label.
  - 4 (p,q) cells x 16 distractor combos (a,b) = 64 items.
- **Vocabulary (B1-C1d).** 12 words: 2 P, 2 Q, 4 R1 and 4 R2. All 12 crc32 % 52 buckets are distinct, >= 8 and disjoint
  from (i) {14, 19, 21, 23, 38, 49, 50}, (ii) {28, 31, 41, 51} and A_ii {15, 16, 20, 26}. The free set has 29 buckets:
  {8-13, 17, 18, 22, 24, 25, 27, 29, 30, 32-37, 39, 40, 42-48}. All words have three letters.
  - **Disclosed:** the 12 words and their buckets are NOT listed yet. Computing crc32 is a run, and the host is quiesced
    for G1(c)'s campaign. They are chosen by the rule above at P1 and entered by the dated pre-data amendment (2.13),
    before any 8000-8307 seed is read. B1 reads the list off the learner's own `encode`.
  - B1's reds extend to C1-d: a bucket collision between two C1-d words; a C1-d word in a bucket of (i), (ii) or A_ii; a
    word in a bucket < 8.
- **Curriculum pairing (ruling 14).** For B = C1-d, task A is `A_ii` (2.2) on its own words, intents GREET / GOAL shared.
  `A_ii`'s buckets {15, 16, 20, 26} lie outside the free set, so they are disjoint from C1-d's 12 by construction. B1
  asserts the empty intersection; its red is a C1-d word planted in bucket 15.
- **Splits (replace 2.6's split rule for C1-d only; ruling 12).** The 16 distractor combos are partitioned per seed s into
  four disjoint splits: teach 8, validation 2, future 3 and future_d 3. The counts may only go up.
  - Each combo carries all four (p,q) cells, so every split is stratified over (p,q), and every judging split keeps at least
    2 combos per (p,q) cell: teach 32 items, validation 8, future 12, future_d 12.
  - RNG: `random.Random(f"g2.c1d-split:{s}")` draws the partition. A draw is REJECTED (redrawn from the same stream) if
    any of the 8 distractor words is absent from teach, so no read ever drives an untaught synapse.
  - Teach epochs order the 32 teach items as in 2.6. Each read is 4 passes:
    - validation: 32 presentations;
    - future and future_d: 48 presentations each.
    Validation and future are ordered by 2.6's offset streams (+7 777 777, +8 888 888); future_d by
    `random.Random(seed + 9_999_999)`.
  - Consumers state their split (ruling 12): G3 selects on validation and judges on future; G6(b) judges on future; G6(d)
    re-solves on future_d, its own untouched set.
  - The splits are disjoint item sets, so a validation solve no longer entails a future or future_d solve (the 2.6
    disclosure does not apply to C1-d).
  - Novel WORDS (substitution) are unreachable by construction: a non-colliding bucket's synapse never receives teaching
    signal, so a held-out split over novel words would measure the initial weights. Not offered.
- **Certificate (B2(b)-C1d).** For EVERY distractor combo (a,b), the four core codes satisfy phi00 + phi11 = phi01 + phi10.
  This is exact on integer ranks (fixed word count, fixed positions, buckets >= 8 and distinct) and within 1e-12 in float.
  - The union of teach, validation and future is therefore inseparable: one combo's Farkas witness, with multiplier 0 on
    every other item, is a witness for the union. No linear reader of the 52-code is right on every item the predicate
    reads, so the cell is a capacity cell on its whole item set.
  - Reds: a variant whose Q position depends on p (B2(b)'s red); a collision planted between an R word and a P word
    (additivity must break for the combos that contain it).
- **Split check (B13).** The combos are pairwise disjoint across the four splits, the split sizes are at least 8 / 2 / 3 / 3,
  each split holds all four (p,q) cells, and every distractor word appears in teach. Reds:
  - a partition with one combo in both future and future_d;
  - a partition missing R1[3] from teach;
  - a future_d of 2 combos.
- **Held-out red and positive (B14).**
  - The red is a whole-code lookup MEMORIZER: a dict from each teach item's code to its label, with a default answer on an
    unseen code. It must solve teach and must NOT solve future or future_d (their codes never occur in teach).
  - The positive is the hand OR-minus-AND witness, `witness_units(C1-d)`: two threshold units over the P[1] and Q[1]
    synapses only (OR: drive >= one bit; AND: both bits), with label = OR - AND, read through a linear output. It must
    read every presentation of validation, future and future_d correctly. It proves that the split admits a rule that
    generalizes.
  - If the memorizer solves future or future_d, or the witness fails any split, the split construction is wrong (RED:
    generator).
- **Arms (L4; appended to 2.9's order after the (i) arms, before (ii)).**
  - The incumbent on C1-d must never solve it on validation or future (B4's form; a float exceedance of 0.75 is reported
    as the A3-type measurement).
  - The presized control on C1-d must solve validation AND future (B7's form). Medians are computed over the TEACH
    split's texts only, so no validation or future text enters the front-end (label-free, but transductive otherwise).
  - **future_d is read by NO learner arm of G2's** (Codex #1). The incumbent, the presized control and the explicit-history
    reader never read it, and neither does epoch-end logging. Only B13's split check and B14's memorizer and hand witness
    touch it; these are construction checks with no taught weights.
    - The campaign driver ENFORCES this: `episodes(seed, "future_d")` called from any learner arm raises, and the driver's
      preflight refuses an arm list that names future_d.
    - B15 (constructed red): a learner arm configured to read future_d must be refused before any read.
  - B13 and B14 run with no learner, before B8.
  - **The positive must be LEARNED (Codex #2).** The hand witness proves the split admits a generalizing rule
    (representability), not that a learner given the missing capacity acquires it. C1-d's PASS therefore requires the
    presized control, taught through the registered reader, to solve validation AND future on every seed.
    - The random expansion mixes distractor drive into every hidden unit, so this solve is not guaranteed the way the
      same-items solve is. The pre-data amendment may REDESIGN the control on dev seeds 8000-8003, before any
      confirmatory seed is read.
    - If no learned control solves future, the hand witness never substitutes. C1-d reads "REPRESENTABLE, NOT SHOWN
      LEARNABLE" (below), and G3's confirmatory run on C1-d waits for a separate learned positive.
- **Reading (2.9).**
  - The incumbent solving C1-d reads RED (construction wrong, B2(b)-C1d margin reported).
  - The memorizer solving future or future_d, or the witness failing any split, reads RED (generator).
  - The presized control failing C1-d's validation or future while B14's witness passes reads **REPRESENTABLE, NOT SHOWN
    LEARNABLE**. C1-d is NOT offered to G3's confirmatory campaign (G3's C16, learned-positive-before-confirmation,
    extends to C1-d) until a learned positive passes under a dated, re-registered control.
  - The presized control failing while the witness also fails reads RED (generator), as above.
  - A PASS (learned positive on validation and future, incumbent never solves, B13-B15 pass) adds "C1-d CAPACITY,
    held-out by novel combinations".
- **Contract.** C1-d is a `Problem` in `delayed_cue.py` / `taught_problems.py` (one problem module, P2, ruling 8):
  `episodes(seed, split)` returns its split items for split in `teach` / `validation` / `future` / `future_d`; `solved`
  reads the split's full presentation count (32 or 48); its budget fields follow 2.7.
  - B11 for C1-d is a COST-BUDGET check (2.15.6, Codex #4): budget >= 32 (the teach-code count), with the union count of
    64 reported beside it. No sufficiency is claimed from either count.

**2.15.2 Self-defects D1-D6 (L2), folded as written.**
- D1 (2.13): no row bumps `tests/test_g8_move_gate.py`'s `_MOVED` pin or any selfcheck or atlas count (ruling 7). Each P1-P3
  commit message states its module delta (+1 each, +3 in all); the integrator re-pins once per integration. The
  registrations themselves (REGIONS, `run_selfchecks.py`, the dormancy EXEMPT row) still land with each module.
- D2 (2.13 P1, `witness_units`): "XOR at most 0.75 under ANY linear readout" is not an enumerable check. It is restated as
  IMPLIED by B2(b)'s additivity identity, which is exact on integer ranks. The float side is a measurement: a
  feasibility LP on the float codes (infeasible, or the minimal violation is reported), with the witness margin
  reported. It is not a separate checkable claim.
- D3 (2.7, 2.12): see 2.15.3.
- D4 (1.8, 2.13): H = 64 was measured with MEMORY / EXPLORE, not the registered GREET / GOAL. The pre-data amendment
  re-derives H on GREET / GOAL on dev seeds 8000-8003 by 2.13's rule. The 1.8 measurement is design evidence only.
- D5 (2.2): the empty-bucket fillers of an n-word text are buckets 0..(5 - n): 0-4 for a 1-word context turn, 0-3 for a
  2-word probe, 0-1 for a 4-word history or C1-d text. B1 asserts this exact form off the learner's `encode`.
- D6 (P8 "what an invented method owes", item 3): per-item attribution is N/A for a construction certificate. G2 claims
  no gain. Its attribution analogue is B2(c)'s and B14's witness margins: which bits a solve rides on. Stated, not
  skipped.

**2.15.3 Dependencies (L5; amends 2.12).**
- The retry trigger (2.7, "new teaching") depends on R2's typed `_T_EPISODE` record, and the budget unit ("grown units
  ... counted by G7's provenance label") depends on G7's label gate.
- This wave's fallback, if either has not landed by G3's confirmatory campaign:
  - the retry trigger is a teaching-session counter on the Problem record, incremented by the caller at each new
    teaching session;
  - the budget unit is G3's ledger count of units admitted for the problem id.
  - Both are disclosed in G3's results as the fallback, and are replaced by R2's record and G7's label in the commit that
    lands them.
- C1-d waits on nothing upstream.

**2.15.4 Degenerate contrasts (rulings 9 and 9a; Codex #5).** G2's clauses are deterministic per-seed predicates that
must hold on every seed (2.9). G2 reads no paired contrast, so neither ruling binds anything today. If a later amendment
adds a paired contrast, a degenerate (zero-variance) sample is read as follows, and "degenerate" is printed beside the
verdict:
- a SUPERIORITY contrast (arm beats control) reads NOT MET (ruling 9). This is disclosed as stricter than
  `paired_contrast.contrast`'s zero-variance rule (G1(c) 2.3 precedent);
- a NON-INFERIORITY bar (d' = arm - control + margin) is decided by its common value (ruling 9a): > 0 reads MET,
  <= 0 reads NOT MET.

**2.15.5 Cost (L6; amends 2.13) [PROJECTION, scaled from 1.8's 7 ms per epoch at about 56 learner operations].**
- One C1-d epoch (option B, ruling 12) is 32 teach presentations plus a 32-presentation validation read, about 64
  operations, so about 8 ms. 400 epochs come to about 3.5 s for the incumbent and about 12-15 s for the presized control at
  H 64 (1.8's 2-3 s per 100 epochs, scaled by about 1.25). The memorizer, the witness and B13 cost under a second.
- 8 seeds x (incumbent + presized + the future reads) is about 2.5-3 min.
- Campaign total: about 18 min in one process, about 6 min at 4 workers. Nothing was run for this estimate.

**2.15.6 Codex fold: U and B11 (Codex #3, #4).**
- **U is a deterministic contradiction fixture for STATELESS readers (replaces 2.2's U bullet and B10; the 2^-32 claim
  is withdrawn).**
  - The label of item i at validation pass k (k = 0..3) is `h(seed, i) XOR (k mod 2)`, where h is a fixed crc32 bit of
    `f"{seed}:{i}"`. So every item carries GREET in two passes and GOAL in two, explicit opposite-label pairs.
  - The future split repeats the rule with the future offset stream's order. Teach labels follow the same rule over the
    teach passes.
  - Any reader whose answer is a function of (weights, current text) with learning OFF gives each item one answer across
    the four passes, so it is wrong on exactly two of them: never solved, exactly.
  - B10 now checks that every validation and future item appears with both labels. Its red: U's labels replaced by
    S0C0's (one label per item).
  - **Scope:** U certifies impossibility for stateless readers only. A reader carrying presentation state could track the
    pass parity. U is therefore NOT a fixture for G3's stateful branch (grown memory units) or the reservoir.
- **U_S, the stateful-branch fixture (separate).**
  - The validation and future labels of each READ are drawn fresh from
    `random.Random(f"g2.US:{seed}:{split}:{read_index}")`: one fair bit per presentation, read_index counting that
    split's reads within the run.
  - The reader never receives these labels. Teaching uses the separate teach stream, and learning is OFF on every read.
    So its answers are fixed by inputs that are independent of that read's label draw.
  - Over the draw of that stream, P(all 32 presentations correct) = 2^-32 per read, whatever the reader's state. This
    probability is stated over the specified label-stream experiment only; it is not a property of the reader.
  - B10-S checks that each read's labels come from its own stream index (no reuse across reads). Its red: two reads
    sharing one index.
  - G3 uses U for stateless branches and U_S for stateful ones; a "solved" on either reads as G3's dishonest-report red
    under its own C8.
- **B11 is a COST-BUDGET check, not a sufficiency check (amends 2.7's lookup-bound sentence).**
  - B11 asserts budget >= N_teach_codes (4 for (ii) and A_ii, 8 for each (i) cell, 32 for C1-d), with the union code
    count reported beside it.
  - It is a pacing floor only. It does NOT establish that the admitted candidate architecture can implement a
    memorizing or any other solution within that budget. A paused problem is never described as paused "above a
    sufficient budget".
  - 2.7's sentence "so a paused problem was never starved below the size at which a memorizing solution exists" is
    withdrawn.

### 2.16 Review record

- **Lead read:** 2026-10-03, board `p0_reports\G2.md` (L1-L7); orchestrator rulings 7, 8, 9, 9a, 10, 12 and 14
  (board `DEPENDENCIES.md`).
- **Advisor read:** the CLI lead session, Fable, 2026-10-03 (L7, the 12-bucket listing for C1-d).
- **Codex critique:** model gpt-6.1-sol. Reply file `scratchpad\codex_p0\b1.reply.txt` (lead session 161935bb...),
  sha256 `52b335d74ef7dea045a21b3e68ae15d4fb286c5bdd7f3ebec66f2e2e843c8f4c`. Section "G2", findings 1-5, all folded:
  1. BLOCKER: future_d was read by the incumbent. FIXED (2.15.1): no learner arm reads future_d, the driver refuses it,
     B15 is the red.
  2. MAJOR: the hand witness could stand in for a learned positive. FIXED (2.15.1): PASS requires the learned presized
     solve on validation and future; otherwise "REPRESENTABLE, NOT SHOWN LEARNABLE", and G3's C16 extends to C1-d.
  3. MAJOR: U's unsolvability and 2^-32. FIXED (2.15.6): U is an exact stateless contradiction fixture; U_S is the
     stateful fixture, whose probability is stated over its label-stream experiment only.
  4. MAJOR: B11 claimed sufficiency. FIXED (2.15.6): it is a cost-budget check with no sufficiency claim, and 2.7's
     sentence is withdrawn.
  5. MINOR: the 9a omission. FIXED (2.15.4).
- **Still owed before the freeze is complete** (the two-step freeze, 2.13): the pre-data amendment from dev seeds
  8000-8003, after the G1(c) campaign is DONE. It carries the 12 C1-d words and buckets, E, H on GREET / GOAL, the
  presized-on-C1-d dev reading (or a redesigned learned control), the NGSNN adopt-or-control reading, the
  explicit-history proof, A_ii's readings, and beta from G3.

### 2.17 Dated PRE-DATA amendment, 2026-10-06 (dev seeds 8000-8003 only; 2.13's second freeze step)

Read at head `9fc94e24` by `taught_campaign.dev_measurement` (no Brain built; `brain_lake.bin` mtime 2026-09-27 01:19:19
before and after) plus the same `_dev_row` instrument run without `all()` short-circuiting for R4, R5, R6. No seed of
8200-8307 and no live seed was read. This amendment carries NO beta and claims nothing about budget values (G3's
dev-run gap, accepted: a one-problem run never reaches beta x baseline; beta is G3's own dated amendment). Nothing in the
registration above is changed; this section adds readings and fixes the constants the registration named.

| reading | rule (2.13) | dev result | disposition |
|---|---|---|---|
| R1 H | 2 x smallest H in {16, 32, 64, 128} solving every same-items capacity cell on all four seeds within E/2 | H 16 fails (presized_history S1C1 on 8000), H 32 solves all four seeds on S0C1, S1C1 (history), ii.xor, ii.twin | **H = 64** (code constant unchanged) |
| R2 E | max(400, 2 x largest epochs-to-stable, rounded up to 50) | largest epochs-to-stable of any positive = 5 | **E = 400** (code constant unchanged) |
| R3 explicit history | S1C0 and S0C0 solved, S1C1 never, all four seeds | S1C0 stable at epoch 0-1, S0C0 stable at 2-5, S1C1 max accuracy 0.75 never stable, on 8000-8003 | **PROVEN** |
| R4 NGSNN feature mode (H 64) | adopt iff B7 on every seed | S0C1 stable on 8000 and 8002, not on 8001 and 8003 (max 0.75); S1C0 never (max 0.5) on all four | **NOT ADOPTED**: the centred `presized_expansion` stays a declared CONTROL instrument (2.4), measured reason: NGSNN's expansion meets B7 on 2 of 4 seeds |
| R6 presized control on C1-d | learned solve on validation AND future | at H 16, 32, 64, 128 on all four seeds: never stable-solved, future never solved (future accuracy 0.0-0.75; max validation accuracy 0.62-1.0 transient) | **C1-d reads REPRESENTABLE, NOT SHOWN LEARNABLE** (2.15.1, ruling 28). No redesign here (O11 is the owner's) |
| R5 A_c1d (incumbent, H 64, E 400) | solves validation and future on every seed | stable at epoch 0 and future solved on 8000-8003 | **PASS** |
| R5 A_ii (incumbent, E 400) | solves on every seed | not stable-solved on any seed: max accuracy 1.0 (transient) on 8000-8002, 0.5 on 8003 | **FAILS the registered requirement.** Not substituted, not tuned: reported to the lead (a_rows_ok = false) |

Realised split sizes at seed 8000 (distinct texts; learning presentations per read are 4 per text as registered): C1-d and
A_c1d each: teach 32 distinct codes (`n_teach_codes`), validation 8 texts (32 presentations), future 12 texts (48
presentations). `future_d` is not readable by any learner arm (2.15.1) and was not read here.

Raw rows: scratchpad `g2_dev.jsonl` (92 rows, the registered run, derived line `H 64, E 400, history_proof true,
ngsnn_adopt false, c1d_learned_at [], a_rows_ok false, largest 5`) and `g2_dev_full.jsonl` (32 rows, the complete R4/R5/R6
reads). Module self-checks at the same head: `taught_problems` OK (B9, B11, B12, 5 of 5 reds), `delayed_cue` OK (18 of 18
reds), `taught_campaign` OK (scratch seed 8900).

#### 2.17.1 Addendum, 2026-10-06 (G3's refutation pass on 99d6193d, the lead's A_ii ruling; dev seeds 8000-8003 only)

- **"Stable at epoch 0" is `to_stable = epochs_run - tp.STABLE`** (`taught_campaign.py:491`): ten consecutive solved
  epoch-ends counted from the FIRST epoch end. It does not mean "solved untaught".
- **A_c1d lr = 0 control (G3 #2).** The incumbent with lr 0 on A_c1d, E 400, future judged: never solved and not stable on
  all four seeds (max validation accuracy 0.25, 0.0, 0.125, 0.125; future accuracy 0.0 on every seed). A_c1d is a teaching
  task: an untaught learner fails it, the incumbent that learns it passes it.
- **ii.twin through the canonical incumbent (G3's S0C1 pairing question): NOT stable-solved.** E 400: solved at one epoch
  end on 8000 and 8001 (max accuracy 1.0, transient), never on 8002 and 8003 (max 0.5); the same at 4000 epochs on all four
  seeds. B = i.S0C1's curriculum A (ii.twin, 2.2) therefore does not read on the canonical incumbent either.
- **R2's E caveat.** `dev_measurement` computes `largest` with `to_stable or 0`, so the positives that never stabilised
  (the incumbent on `aii` and `ii.twin`) contribute 0, not a failure. E = 400 rests on the positives that did solve
  (largest epochs-to-stable 5); it says nothing about A_ii or ii.twin.
- **A_ii and (ii) are PARKED per 2.9 row 5** (lead ruling 2026-10-06; owner question Q-AII on the board). Attribution
  (dev seeds, no code changed): the canonical incumbent answers one label for all four A_ii texts every epoch (accuracy
  0.5); the bare learner through the same harness and criterion stabilises A_ii at 118 / 133 / 140 / 141 epochs and ii.twin
  at 122 / 105 / 179 / 141. Of the live stack's six switches, the E/I balance, the Benna-Fusi consolidation and the
  homeostatic scaling each block alone (only-one-on), no single or pair switched off restores it, and the three together
  off restore it (174 / 156 / 179 / 141). The metaplastic gate and intrinsic plasticity do not block; short-term gain only
  slows it. Evidence for the owner; nothing here chooses among Q-AII's options. The (i) cells, C1-d and A_c1d do not depend on it.

- **Correction, 2026-10-06 (Codex panel MINOR, lead relay), to the A_ii bullet above.** "Accuracy 0.5 every epoch" is
  wrong: the canonical incumbent on A_ii is never stable-10, but the per-epoch validation accuracy varies. Reproduced at E 400
  through `taught_campaign.attempt`: seed 8000 reads 0.5 at 389 epoch ends, 0.0 at 9, 0.75 at 1 and 1.0 at epoch end 165
  (mean 0.491); 8001: 0.5 x 391, 0.0 x 7, 0.25 x 1, 1.0 at 127 (mean 0.492); 8002: 0.5 x 394, 0.0 x 4, 0.75 at epoch
  end 0, 1.0 at 110 (mean 0.497); 8003: 0.5 x 393, 0.0 x 7, never solved (mean 0.491). The solved read is a single isolated
  epoch end on 8000-8002 (so the 2.17 table's "max accuracy 1.0 (transient)" stands). The attribution (the stack, not the
  construction) is unchanged, but I read the answer pattern only on seed 8000 (epochs 0-7, 100, 101, 398, 399: one label
  for all four texts, GREET or GOAL; ATTENTION for all four at epoch 101, a 0.0 read), so "one label per epoch" is shown
  for those epochs, not for every epoch or seed.

## 3. Open questions for the owner

- **O1** *(narrowed by 2.15.1, lead read 2026-10-03.)* Held-out means novel COMBINATIONS of taught words (C1-d), not novel
  words. Novel words are unreachable by construction (an untaught synapse). The same-items cells keep never-taught
  presentations, where a stateless reader's future read is a repeat read. Accept, or should G2 seek a different encoder
  for novel-word generalization (out of scope here)?
  *(Original text:)* Held-out for finite problems means never-taught presentations of the same items, not novel items (2.6). For a
  stateless reader, "judge on future data" (the G3 row) is then a repeat read; only stateful readers and retention on
  other problems are judged independently. Accept, or should G2 add a problem family with unseen items (generalization)?
- **O2** G2's problems are posed through `correct` and `route` (G0(a)'s correction and the learned read), never through
  `chat()`, whose firewall self-label on every context turn adds a fast-weight channel the exact state bound excludes
  (2.5). Accept?
- **O3** Intents GREET / GOAL for (i) as for (ii) (shared label neurons, G3's harder retention test); GOAL is a route cue,
  so a `human=True` respond presentation meets G0(b)'s clarify turn. Accept, or prefer GREET plus a non-cue intent? (ARM is
  the only other non-cue intent and is excluded.)
- **O4** Budget: first problem 52 units (n_in), beta (dev), K = 3 fresh budgets per problem lifetime from new teaching,
  none from sleep (2.7). Accept K?
- **O5** The presized control proves solvability by a nonlinear layer of size H (projection 64), not by a small one; G9's
  presized growth-OFF twin (G-R9 (i)) must be sized to the engine's final size, or a capacity cell cannot separate
  growth from presizing. Noted for G9.

## 4. Debate log

| # | from | challenge | answer | resolution |
|---|---|---|---|---|
| 1 | G2 -> G3 | G3 2.6's baseline (median spend of SOLVED problems) collapses to 0 when the separable A solves with zero growth, so B's budget is 0 | -- | G3 CONCEDED: baseline over solved problems with POSITIVE spend (2.7) |
| 2 | G2 -> G3 | two registrations of the budget numbers (G2 row and G3 2.6) is P2-additive | -- | G3 CONCEDED: values live in G2's Problem record; G3 owns the mechanism; the lookup-bound check adopted as a ledger assertion |
| 3 | G2 -> G3 | S1C1 reads STATE only under G3's three-way k rule, but needs capacity too | -- | G3 CONCEDED: the certificate runs on the history-augmented code in the same pass (STATE and CAPACITY) |
| 4 | G3 -> G2 | the Problem interface (items, episode boundaries, validation, future, solved, budget) | accepted as 2.6; learning OFF freezes plasticity never state, context turns arrive through reads | G3 added it to its 2.3 (memory units step on reads, reset at episode boundaries) |
| 5 | G3 -> G2 | who constructs curriculum A | G2 does (a problem instrument); S0C0 cannot be A for S0C1 (same texts relabelled) | G3 chose A_ii for B = (ii), (ii)'s twin for B = S0C1, intents SHARED (GREET / GOAL), disjoint reported beside; G2 moved (i) to GREET / GOAL accordingly |
| 6 | G3 -> G2 | which cell is the capacity cell; a DATA control | S0C1 and (ii); S1C0 state; S1C1 both; U as DATA / unsolvable | G3: U in G2's module, consumed by its C4 and C8(a) |
| 7 | G5 -> G2 | (i) is unsolvable by any readout on today's stateless substrate | partly refuted: only the S1 cells; S0C1 is solvable by a nonlinear readout of the current turn; G2's problems go to the chat learner, never NGSNN / OnlineReadout | G5 ACCEPTED: Part D reads S1 cells as STATE, S0C1 as CAPACITY; Part A does not touch G2's problems |
| 8 | G5 -> G2 | interface for Part D (split, predicate, recorded teaching sequence) | 2.6's `episodes`, `solved`, `teaching_sequence` | G5 ACCEPTED |
| 9 | G5 -> G2 | double credit if both use the single R-STDP layer | no shared run: G-R2 certifies problems on 8200-8207; Part D runs its own controls on its seeds, never citing G2's run | AGREED |
| 10 | G5 -> G2 | reuse the presized expansion as Part D's matched-size control (P2) | accepted as `presized_expansion(problem, H, seed)`; disclosed: per-problem threshold set, positive control only at certified H, no help on S1 cells | CLOSED: G5 takes the stimulus vector and carries all three disclosures into its Part D |
| 11 | G4 -> G2 | build a two-stage conjunction problem for T2's positive control | partly refuted: no new taught A needed (a taught A cannot fix which features its grown units carry); B = an existing capacity cell, the planted earlier units = `witness_units(problem)`; the "learner solves B with them" half is G3's grown-segment port's positive control | G4 ACCEPTED; G4 tells G3 about the port half |
| 12 | G2 -> G4 | planting exactly the witness makes T2's effect "wire to the two units that solve it"; decoys? | -- | G4: YES, `decoy_units(problem, n, seed)` (random threshold units over the same code), seeds from G4's block 10418-10429; the large planted effect is the intended size of a positive control, a dilution series reported beside it |
| 13 | G6 -> G2 | for (ii), future presents the same 4 texts as validation; if the read is order-insensitive, "judge the frozen winner on future" cannot fire independently | conceded and widened: exact for ANY stateless reader on (ii) and (i); future discriminates only for stateful readers; reads are not journaled (R2's tag if ever) | disclosed in 2.6 and O1; G6 reads (i) under a stateful reader and cross-problem retention as its untouched tests |
| 14 | G5 -> G2 | do not put ticks per turn in the Problem; add `delay_turns`; keep the episode as the boundary unit | conceded: `delay_turns` added (2.6); the mapping and reset-vs-carry are the harness's arms; a D sweep needs re-certification (the 6-word horizon caps explicit history at D <= 3) | CLOSED |
| 15 | G5 -> G2 | B6's "history must not solve S1C1" rests on a float MEASUREMENT; routing a solve there to clause 4 misattributes a construction near-tie as a control failure | conceded: a capacity-cell solve (incumbent or history) reads "construction wrong" with B2(c)'s witness margin; clause 4 keeps only "history fails S1C0"; a solve of an exact-bound state cell reads HALT (hidden state) | CLOSED (2.9's table) |
| 16 | G5 -> G2 | optional `texts=` on the expansion for a non-adapted arm | accepted, default byte-identical | CLOSED |
| 17 | G3 -> G2 | E = 400 per attempt? | G3 ACCEPTED (an attempt ends early at the stable-10 solve; growth granularity is the batch); G3 fixed its presized arms to the loop's cumulative exposure | CLOSED |
| 18 | G3 -> G2 | P2: `presized_expansion` may be a second frozen random-feature expansion beside NGSNN's feature mode; G3's PRESIZED FROZEN arm will not use it (architecture confound) | conceded the P2 question: NGSNN feature mode is run on the dev seeds as the front-end; adopted if it meets B7, else the centered expansion stays as a declared CONTROL instrument with the measured reason (2.4) | CLOSED on the rule; the reading is a pre-freeze dev measurement |
| 19 | G3 -> G2 | B6's float inconsistency (as row 15); state that a validation solve ENTAILS the future solve for stateless readers | both already conceded (rows 13, 15; 2.6, 2.9) | CLOSED; G3 raises "no unseen items" as its O9 (= this file's O1) |

**Scope accepted in the debate, for the orchestrator to ratify** (consumer-driven additions in G2's directory, each
accepted on P2's one-module grounds; requests from siblings, not owner instructions): the unsolvable cell U (G3); the
curriculum A problems `A_ii` and (ii)'s twin as A (G3); `witness_units` and `decoy_units` (G4's T2); `presized_expansion`
as a shared control with `texts=` (G5); `delay_turns` (G5); the NGSNN feature-mode adopt-or-control reading (G3).

## 5. Results

(Empty until the campaign's results record.)

### 5.1 Confirmatory taught campaign, item (i), seeds 8200-8207, read ONCE (2026-10-07; head `a1f4cebf`)

Command: `NORD_HOME=D:\sndl-homes\g2-conf-home PYTHONPATH=<tree>\src python -m snn_data_lake.instruments.taught_campaign --run D:\sndl-homes\g2-conf-out`
(E 400, H 64, no `g1c_construct`, so (ii) NOT RUN under 2.12). Raw record: `D:\sndl-homes\g2-conf-out\g2_campaign.json` (outside the repo).
Live lake `brain_lake.bin` before and after: size 3318607701, mtime 1790489959, unchanged. Clean tree at launch; no re-run.

- **Reading:** `C1-d REPRESENTABLE, NOT SHOWN LEARNABLE; (i) PASS on its other cells`. (ii): `NOT RUN: G1(c)'s construct-stage PASS was not supplied`.
- **Flags:** b8_ok, reds_fired, construction_ok, b3_ok true; presized_solves_s1c0, incumbent_solves_s1_or_c1, history_solves_s1c1, incumbent_solves_c1d,
  incumbent_fails_s0c0, history_fails_s1c0, presized_fails_capacity all false; `c1d_presized_fails` true; `a_fails` true.
- **B8** (twin identity) true on every seed 8200-8207; P2 checks b9, b11, b12 true; P1, P2 and campaign reds all fired.
- **Per-arm (`met` = the registered expectation held; max accuracy per seed):** inc.S0C0 8/8 met (1.0); inc.S1C0 8/8 (0.5); inc.S0C1 8/8 (0.75);
  inc.S1C1 8/8 (0.5); hist.S0C0 8/8 (1.0); hist.S1C0 8/8 (1.0); hist.S1C1 8/8 (0.75); pre.S0C1 8/8 (1.0); pre.S1C1h 8/8 (1.0); pre.S1C0 8/8 (0.5);
  inc.c1d 8/8 (0.75); inc.ac1d 8/8 (1.0); **pre.c1d 0/8** (0.625-1.0); **inc.aii 0/8** (max 0.5 or 1.0, never stable-solved).
- **Disposition:** S0C0 positive; S1C0 STATE; S0C1 CAPACITY; S1C1 STATE + CAPACITY: valid G2 problems (2.1). C1-d: REPRESENTABLE, NOT SHOWN
  LEARNABLE (O11 is the owner's). `A_c1d` solved by the incumbent on every seed. `A_ii` is not solved by the canonical incumbent (`a_fails`):
  Q-AII (parked); the verdict string's branch order masks it, reported here separately as registered. Nothing about (ii), growth, the reservoir or the engine is licensed.

**DATED NOTE 2026-10-13 (integrator claude-cont-1013; no data read, no bar changed).** Two gates above are resolved by records
elsewhere: (1) the "(ii) NOT RUN, G1(c)'s construct-stage PASS not supplied" reading (2.12, the 2.17 read) is stale --
`g1c-carried-state.md` 3.4 records "G2(ii)'s construction check PASS ... A1-A5 all held on learner seeds 7000-7007 ... G2's (ii)
taught campaign may therefore run"; (2) Q-AII is ANSWERED by the owner (board #2134/#2135, 2026-10-13, "Fix the stack first"):
A_ii and (ii) stay parked until a separately pre-registered repair of the E/I balance x Benna-Fusi consolidation x homeostatic
scaling interaction makes the CANONICAL brain learn A_ii (measured, reachable red, no safety relaxation); (ii) then runs on the
repaired brain under this file's frozen 2.9 reading. Plan: memory project-snn-engine-row-plan-1013 / board #2133.
#### 2.18 Freeze-coverage check, 2026-10-29: pre-data for (ii), A_ii and beta only; freezes nothing for (i)

Scope (2.18 fold 1): this addendum is appended after 5 Results, and 5.1 read item (i) on seeds 8200-8207 on 2026-10-07 (`203e97b6`). "Pre-data" holds only for (ii), A_ii and beta. For item (i) it is post-data and freezes nothing: nothing below changes how 5.1 was read. X1 (2.18.2) is a breached ordering condition on 5.1, not a text gap.

Static read at `c4c10b28` (branch `claude/g2-coverage-1029`). No run, no pytest, no data read; no bar changed, no design added. Task: row plan 2026-10-13 owes "G2: verify 2.17 covers every 2.13 freeze item". Line numbers below are this file at `c4c10b28` (this addendum is appended, so nothing above moved). "2.13 freeze list" = the first bullet, lines 285-289.

##### 2.18.1 Coverage table (2.13's freeze list, then items 2.15 deferred to the same amendment)

| # | freeze item (quoted) | where covered | status |
|---|---|---|---|
| F1 | "This text" (2.13:285) | 2.1-2.12, the registration itself; 2.16 review record (497) | COVERED |
| F2 | "a dated PRE-DATA amendment from dev seeds 8000-8003 only, before any of 8200-8307 is read" (285-286) | 2.17 header and first paragraph (518-526) states dev seeds only, no 8200-8307, no live seed | COVERED (as an assertion; the order is shown by the commits: 5.1's head `a1f4cebf` (2026-10-07 04:25) IS the amendment commit, "G2 enters the dated pre-data amendment (2.17 + 2.17.1) -- preflight no longer refuses 8200-8207"; the 2.17 text commit is `b137606a` (2026-10-06). `e98b289e` (09:45) is a rebased duplicate, not an ancestor of `a1f4cebf`) |
| F3 | "E" (286) | 2.17 table R2 (529); caveat at 2.17.1 (555) | COVERED. E = 400 rests only on positives that solved (largest epochs-to-stable 5); A_ii and ii.twin contribute 0, not a failure (555) |
| F4 | "H = 2 x the smallest power of two in {16, 32, 64} at which the presized control solves every capacity cell on all four dev seeds within E / 2 epochs (128 tried if none; a failure at 128 redesigns the control before the freeze)" (286-288) | 2.17 table R1 (528): 16 fails, 32 solves, so H = 64 | PARTLY. 2.15 D4 (428) asks the re-derivation "on GREET / GOAL"; 2.17 never names the intents (it says "the registered run"), and this addendum did not show which intents the dev run used. 2.13 says "every capacity cell" and 2.17 R1 says "every same-items capacity cell": C1-d is a capacity cell (2.15.1:326, 367) that fails at 128 (R6), which 2.13 says redesigns the control; the carve-out is 2.15.1:398-404 ("may REDESIGN"; else REPRESENTABLE, NOT SHOWN LEARNABLE) |
| F5 | "the P2 adopt-or-control reading of NGSNN's feature mode (2.4)" (288) | 2.17 table R4 (531): NOT ADOPTED, B7 met on 2 of 4 seeds, `presized_expansion` stays a declared CONTROL | COVERED |
| F6 | "the explicit-history proof (S1C0 solved, S1C1 not, all four dev seeds)" (288-289) | 2.17 table R3 (530): PROVEN on 8000-8003 | COVERED |
| F7 | "A_ii's A1/A4 readings" (289) | A4's learned clause: 2.17 table R5 A_ii (534: FAILS the registered requirement), 2.17.1 (558-571: attribution, correction). A1 (the generator check, 101-102): no reading; only the module self-check line "delayed_cue OK (18 of 18 reds)" (541-542) | PARTLY |
| F8 | "beta from G3" (289) | 2.17 (522-524) says it carries NO beta and defers it to "G3's own dated amendment". `taught_problems.py:52` is still `BETA = None`; `growth/growth_loop.py:220` and `taught_problems.py:265-266` refuse an unset beta once a positive-spend baseline exists | NOT COVERED |
| X1 | "the 12 C1-d words and buckets" (2.15.1:339; the "still owed" list 513-516) | 2.17 does not list them. They exist only in code (`delayed_cue.py:154` `BUCKETS_C1D`, `:168` `BUCKETS_AC1D`) | NOT COVERED, and BREACHED: 2.15.1:339-341 required them "before any 8000-8307 seed is read"; 5.1 read C1-d on 8200-8207 (pre.c1d 0/8). See 2.18.2 |
| X2 | "the presized-on-C1-d dev reading (or a redesigned learned control)" (515-516; 400-402) | 2.17 table R6 (532): REPRESENTABLE, NOT SHOWN LEARNABLE; "No redesign here (O11 is the owner's)" | PARTLY (the reading is there; the redesign branch is open, owner O11) |

Not freeze items, listed so nobody re-counts them: 2.13's cost projection (290-293, a PROJECTION, no freeze role) and arc split (294-311; the registrations are in 2.18.3).

##### 2.18.2 What each gap still needs

| # | needs | kind | needs a run? |
|---|---|---|---|
| F7 | (a) a text line giving A_ii's A1 reading on dev seeds 8000-8003 (B1 / A1 output of the generator check); (b) a freeze of A_ii's A4 reading. The A4 reading FAILS the registered requirement (534), so it cannot freeze as PASS. Owner answered Q-AII 2026-10-13 ("Fix the stack first", board #2134/#2135, dated note at 647-653): A_ii and (ii) stay parked until a separately pre-registered stack repair makes the CANONICAL brain learn A_ii. The A4 row freezes only after that repair | text + owner answer (given) + a later pre-registration | (a) a four-seed (8000-8003) generator read: the existing self-check runs B1 on dev seed 8000 only (`run_selfchecks.py:197`), so citing it is not enough; (b) yes, after the repair arc |
| F8 | G3's dated amendment setting beta from G3's dev seeds, then entered here; the SEQUENCE reading ((ii) then (i) S0C1, g3 D-G2-10) cannot run before (ii) is unparked | sample-size-style input from G3 (a measured constant) | yes (G3's dev run) |
| X1 | a dated line listing the 12 C1-d words and their buckets (the 12 A_c1d words alike) read off the learner's `encode`, as a RECORD of what the code holds, not a freeze: for item (i) the ordering condition was breached (below). B1 already asserts them in code | text | no (read the two dicts; a B1 re-read is optional) |
| P1 | whether G2 is on the P1 amendment's grandfathered list, or (ii), A_ii and beta owe a "Sample size (P1)" section. POLICIES.md P1 amendment (172-207): "the pre-registrations frozen before this amendment landed are a CLOSED list, grandfathered by name when the gate is built (ancestry is not the trigger ...)". The base text froze at `6bc97430` (2026-10-06), before the amendment (2026-10-23), and 2.18 finds the freeze incomplete. No list naming G2 was found in this read | OWED: integrator ruling, grandfathered by name, or a Sample size (P1) section for the unfrozen parts ((ii) after the stack repair, A_ii, beta). 8200-8207 is a habit count; 5.1's per-seed records and the dev rows are an available variance source | no |
| X2 | owner answer on O11 (accept "representable, not shown learnable" as the C1-d disposition, or order a redesigned learned control) | owner answer | a redesign would need a dev run; acceptance needs none |
| F4 | one clause naming the intents (GREET / GOAL) of the H dev run | text | no |

##### 2.18.2a X1 is a breached ordering condition (2.18 fold 1)

2.15.1:339-341 required the 12 C1-d words and buckets to be "entered by the dated pre-data amendment (2.13), before any 8000-8307 seed is read". 2.17 did not list them; 5.1 then read C1-d on 8200-8207 (5.1, 630-644). A dated word list now is a post-data entry for item (i). Evidence for the ruling (no ruling made here):

| fact | value |
|---|---|
| first commit holding `BUCKETS_C1D` / `BUCKETS_AC1D` | `5963aca1` 2026-10-04 18:04 (`git log --all -S`; `02d8999a`, `5250f750` are rebased duplicates, 2026-10-06) |
| 5.1 head, the read | `a1f4cebf` 2026-10-07 04:25; results record `203e97b6` 2026-10-07 09:45 |
| code constants vs the read | in the tree 58.4 h before `a1f4cebf` (the amendment commit and 5.1 head; 2026-10-04 18:04 to 2026-10-07 04:25) and 45.5 h before `b137606a` (the 2.17 text, 2026-10-06 15:35; `git log -1 --format=%ci` per sha); chosen by rule in code, asserted by B1 against the learner's own `encode`; never in this file's text |
| dict VALUES at `5963aca1`-era `5250f750`, `a1f4cebf`, `c4c10b28` | identical (stdlib `ast.literal_eval`, sorted items, sha256 `1c45796e35359820` at all three); `cd351b72` only ruff-reflowed the literal |
| source text of the dict block, `a1f4cebf` vs `c4c10b28` | byte-identical (sha256 `1355ea67cc042301`) |

The identity mitigates (the constants 5.1 ran on are the constants now in the tree) and does not cure (the ordering condition is breached). Integrator ruling OWED: does 5.1's C1-d reading stand as a disclosed deviation (P8 item 4 disclosure on 5.1, its reading annotated "read under an incomplete text freeze")?

RULED 2026-10-29 (integrator, accepted by launcher D-67): 5.1's C1-d reading STANDS as a disclosed deviation; P1: (i) to the closed list by name when the gate is built, (ii)/A_ii/beta each owe a Sample size (P1) section; M3: TEST-PINNED ALIAS with the collapse trigger (claude/g2-m3-1029@a5ea3f84 widens the pin).

Net: the freeze is NOT complete. Confirmatory item (i) (5.1) read under F1-F6 while the C1-d words were owed in text and not entered (X1, a breach of 2.15.1:339-341; integrator ruling owed); (ii), A_ii and the budget (beta) remain unfrozen, and their P1 status is owed.

##### 2.18.3 Cited code and registrations, then vs now (`9fc94e24` / `99d6193d` vs `c4c10b28`)

| # | cited | then | now | finding |
|---|---|---|---|---|
| M1 | `taught_campaign.py:491` `to_stable = epochs_run - tp.STABLE` (2.17.1, 547); the actual text is the dict entry `"to_stable": r["epochs_run"] - tp.STABLE if r["stable"] else None` (`9fc94e24:491`, `c4c10b28:619`) | `:491` at both `9fc94e24` and `99d6193d` | `:619`, same expression | MOVED +128 lines, behaviour same (`git diff -w` shows ruff-format rewraps, the `AMENDMENT` string, a `GRADIENT_CLAIM` table and a `lake_snapshot` refactor). Shifted, by different offsets: `attempt` 192 to 211 (+19), `_dev_row` 484 to 598 (+114), `to_stable` +128, `dev_measurement` 500 to 630 (+130), `largest = max(...)` 525 to 660 (+135); `H = 64` / `EPOCHS = 400` still `:47-48` |
| M2 | `decoy_units(problem, n, seed)` (2.13:301; debate row 12, 612) | signature already `decoy_units(texts, n, seed)` at `99d6193d` (`delayed_cue.py:297`) | `delayed_cue.py:328`, `(texts, n, seed)` | Signature differs from the registration text; no dated amendment records it. G4's T2 caller must pass texts |
| M3 | `witness_units`, for (ii) "delegates to `inseparable_mapping`'s A5 witness, never a copy" (2.13:297-300) | re-expression, not delegation (`delayed_cue.py:269` then) | `delayed_cue.py:300-312`: comment says cp1 #21 REFUTED the delegate-never-copy rule (it would edit G1(c)'s recorded instrument); the re-expression is pinned to `check_a5` by `tests/test_delayed_cue.py:65-71` | Registration text unamended; the refutation lives only in code and commit `6b70f4af`, not in this file. P2 disposition (2.18 fold 1): the re-expression is a second copy of A5's witness, pinned equal by `tests/test_delayed_cue.py:65-71`. Retained because G1(c)'s recorded instrument is not editable; the test pin is the equivalence proof. OWED: the integrator confirms this as the P2 route (retain duplicate with a pin) |
| M4 | `tests/test_g8_move_gate.py` `_MOVED` pin "(292 + 3)" (2.13:309) | 295 | `:216` `len(S._MOVED) == 329` | Number moved by later arcs; not a G2 defect. The text pin is stale |
| M5 | `REGIONS` registration of the three modules (2.13:307) | present | `__init__.py:302, 360, 362` | OK |
| M6 | `run_selfchecks.py` registration (2.13:308) | present | `run_selfchecks.py:195-197` | OK |
| M7 | `gates/dormancy_gate.py` "EXEMPT row, governed benchmark" (2.13:308) | row cited | NOT FOUND for `taught_campaign`, `taught_problems` or `delayed_cue` in `src/snn_data_lake/gates` (only a comment naming `taught_campaign.py` at `dormancy_gate.py:1181`) | Cited place gone or moot. The EXEMPT rows were added in `500bebf4` (2026-10-06) and removed in `04febad0` (2026-10-14). The modules have non-test importers (`engine/brain.py:5369`, `growth/growth_loop.py:223`, `readout/posed_problem.py:64`), but P3 holds that reachability was never charge, so the importers do not settle it. P3 disposition OWED (integrator/owner): exempt as a governed benchmark, or charged with evidence; not inferred here. The dormancy gate was not run |
| M8 | `ExplicitHistory`, `ngsnn_expansion`, `presized_expansion`, `growth/ng_snn.py` | present | `delayed_cue.py:116`, `taught_campaign.py:121`, `:105`, `growth/ng_snn.py` | OK |
| M9 | Row plan RQ3 cites `PLAN-FINAL:1826` for "equal-capacity" | (10-13) | now `PLAN-FINAL-2026-09-02.md:1857` (1826 is L2 prose) | Row-plan line cite moved |

##### 2.18.4 G2 Q-list O1-O5 (this file, 578-595)

| Q | status | where |
|---|---|---|
| O1 held-out = novel combinations, not novel words | NARROWED by the lead read (2.15.1, 326) and carried by G3 as its O9 (`g3-growth-loop.md:654`); NO owner answer found in this tree | open for the owner |
| O2 problems posed via `correct` and `route`, never `chat()` | design stated in 2.5 (142-152) and agreed by G5 in debate row 7-9; NO owner answer found | open for the owner |
| O3 intents GREET / GOAL for (i) | built so (2.2, debate row 5, G3 chose shared intents); NO owner answer found | open for the owner |
| O4 first problem 52 units, beta (dev), K = 3 budgets | G3 restates the same values as its own O2/O3 (`g3-growth-loop.md:641-643`) and accepts them; beta unset (F8). NO owner answer found | open for the owner; beta is F8 |
| O5 presized control proves solvability at size H; G9's growth-OFF twin must be sized to match | carried as a G9 requirement: `PLAN-FINAL-2026-09-02.md:1857` and G-R9 (i) at `:2331`; NOT an owner answer | answered as a plan requirement, nothing owed to the owner except confirmation |

The 2026-10-13 row plan marks all G2 O1-O5 "Not yet triaged"; no later triage was found in `tasks.md`, `PLAN-FINAL` or this file. Related: O11 (C1-d) is separate, row plan line 85, and is X2 above.

##### 2.18 fold 1 (2026-10-29; 3-lens panel + policy-enforcer review; static, no run, no bar changed)

Changes to 2.18 only (nothing above 2.18 edited): (1) heading and scope paragraph: "pre-data" holds for (ii), A_ii and beta only; 2.18 freezes nothing for (i). (2) X1 recorded as a BREACHED ordering condition (2.15.1:339-341), new 2.18.2a with the commit and byte-identity evidence; ruling OWED to the integrator, not made here. (3) New 2.18.2 row P1: grandfather status or a Sample size (P1) section, OWED. (4) F2: cite `a1f4cebf` as the amendment commit. (5) F4: COVERED to PARTLY, carve-out 2.15.1:398-404. (6) F7: dated note is 647-653; four-seed read required. (7) M1: exact quote and per-item offsets. (8) M3: P2 disposition stated, confirmation OWED. (9) M7: EXEMPT add/remove commits cited; P3 disposition OWED. (10) O1: G3's O9 is `g3-growth-loop.md:654`. (11) Net line updated. Per-finding rows: the fold row's FOLD.md.

##### 2.18 fold 2 (2026-10-29; policy-enforcer #6461, static, no run, no bar changed)

Changes to 2.18 only: (1) M1: 2.18.2a interval corrected from "about 34 h" to 58.4 h to `a1f4cebf` and 45.5 h to `b137606a`, each named. (2) D-67 ruling recorded under the OWED line in 2.18.2a. (3) m2: 2.18.2a moved after the X2/F4 rows so the six owed gaps render as one table.

##### 2.18.5 Owed text for F7(a) and P1, 2026-12-04 (thread "Prepare engine steps 6 to 8"; text only, no bar changed, no design added for (i))

Branch `claude/g2-aii-fold5-1204` from origin/main `7b1d7053`. Changes to 2.18 only (appended; nothing above moved).

**F7(a), A_ii's A1 reading (closes 2.18.2 row F7 part (a)).** Run 2026-12-04 on `eabc3648` (the composed landing head; the generator module is byte-identical on `7b1d7053`): B1 (`delayed_cue.check_b1` on the aii family) PASSES on dev seeds 8000, 8001, 8002 and 8003; buckets ram 15 / cup 16 / emu 20 / cod 26; all 9 conditions true on every seed (distinct buckets, buckets >= 8, disjoint from the other families, expected buckets, texts within the horizon, texts use the vocabulary, and the rank conditions). Output: `lanes\tickets\ENGINE-STEPS-6-8-1203\o8-generator-read.txt` (outside the repo). **Disclosure:** `check_b1` takes no seed (signature `(words, texts, forbidden=(), expected=None)`); the items (UV) and labels (GREET, GREET, GOAL, GOAL) are fixed, so the four reads are ONE read repeated, and only the teach order differs by seed. The four-seed requirement of 2.18.2 is met literally; it adds no independent evidence over one seed. F7 part (b), the A4 freeze, is unchanged: it waits for the repair arc (`aii-stack-repair-prereg-DRAFT.md`).

**P1 row of 2.18.2, answered by record (not ruled here).** `p1-sample-size-grandfather.md` section 3 row 10 grandfathers this file by name (integrator ruling D-73, policy-enforcer #6592, 2026-10-29; recorded after 2.18 fold 1's read, which is why that read found no list). Its line 6-7 limits that: the exemption covers "the text it held at the tree below; a pre-registration section added to it later is not grandfathered". (ii), A_ii and beta are unfrozen and will be registered by later text, so each still owes a Sample size (P1) section; the gate does not read this file (it is grandfathered), so this stays review-enforced. The section follows.

###### Sample size (P1) -- G2(ii), A_ii and beta: the derivation rule (numbers after the repair arc; O-11)

Not a one-shot count: every design below is sequential. No number is fixed here because none can be honestly: (ii) and A_ii run only on the REPAIRED brain, and no seed of the repaired brain exists yet. 5.1's per-seed records are the UNREPAIRED incumbent (inc.aii 0/8) and are not a variance source for the repaired brain.

| Field | Rule |
|---|---|
| Unit and outcome | one learner seed; the per-seed outcome 2.9 registers for (ii), and A4's learned clause for A_ii. Binary per seed, so the measured SD is the binomial sqrt(p(1-p)) |
| Measured SD | from the repaired brain's measured per-seed rate on the repair arc's stage B confirm seeds (8100-8129) for the confirmed candidate; read once, after stage B, before (ii)'s freeze. beta: from G3's dev run (2.18.2 row F8), not from here |
| Effect | the bar 2.9 already registers for (ii); A4's registered clause for A_ii. No new bar. The mde at power 0.80 is reported beside it |
| Target | power 0.80 at the effect, one-sided, at the next alpha term of the open-ended alpha-spending series over the A_ii-repair family (DRAFT O-13, launcher D-82), never at a fresh 0.05 |
| Looks | three, at about 1/3, 2/3 and 3/3 of the cap, as the repair arc's section 4 |
| Spending | Lan-DeMets O'Brien-Fleming, exact binomial boundaries, as the repair arc's section 4 |
| Futility | non-binding: stop iff the exact one-sided 95% upper bound on p is below the effect at a look; efficacy boundaries computed ignoring it |
| Cap | the smallest n whose power at the effect reaches 0.80 with futility obeyed, computed by `instruments/aii_o6_design.py` (parameterised with the measured rate, or a successor with its own reds) and capped at 30 seeds; seeds from unclaimed numbers in this file's block 8000-8999, claimed by the integrator before the freeze |

**A_ii (proposed reading, for the review round to accept or reject).** A_ii's A4 freeze reads the repair arc's stage B result on the confirmed candidate, whose design is the DRAFT's section 4 (alpha_1 0.0304, n 27, cap 30, looks 10/20/30, futility 1 at L1 and 5 at L2, power at the cap 0.832). A_ii then gets no seeds of its own. If a reviewer rules that A4 must be re-read on fresh seeds, that re-read takes the next alpha term and the rule above.

Owed after this addendum (unchanged rows of 2.18.2): F7(b), F8, X1, X2, F4; plus the DRAFT's O-1, O-3, O-4, O-5/O-10, O-7, O-9, O-12.

##### 2.18.5 fold 1 (2026-12-04; correctness review + policy-enforcer review, both CHALLENGE; text only, no run, no bar changed)

Corrections to 2.18.5 (its text above stays as written; this fold supersedes the lines named):
1. **F7(a) provenance, corrected.** "the generator module is byte-identical on `7b1d7053`" is FALSE: `delayed_cue.py` differs (+119/-34) and `eabc3648` and `7b1d7053` are on divergent lineages. Checked statement (AST compare, 2026-12-04): `check_b1`, `_others`, `WORDS_AII` and `BUCKETS_AII` are identical on both heads; `TEXTS_AII` lives in `readout/taught_problems.py` on `eabc3648` and in `delayed_cue.py` on `7b1d7053`, with an identical value. So the B1 inputs and the checker are the same; the read itself ran on `eabc3648` only, and its output is outside the repo. A re-run on the branch the freeze cites is owed before freeze (seconds, single process).
2. **Cap row, withdrawn as written.** (ii)'s 2.9 bar and A4's learned clause are every-seed predicates with no t statistic (227); the DRAFT's section 4 shows an all-pass bar has power 0.38 at n 35 and needs about 108 seeds to show a rate of 0.9725. "Smallest n with power 0.80, capped at 30" therefore has no solution and would break P1 amendment item 2. Rule now: the design names its H0 rate and its effect before data; if the derived cap (fixed-sample target x inflation) exceeds 30, the reading does NOT run under a habitual cap: it goes to the owner as a funding question (the derived n) or is pre-declared INCONCLUSIVE-BY-DESIGN. Which bar form (every-seed vs a rate) (ii) uses is a design choice for its own freeze, owed, not made here.
3. **A_ii "no seeds of its own", withdrawn.** Stage B MET licenses only "rate > 0.2209"; it can MET with failing seeds, and one failing seed is a counterexample to A4's every-seed clause (102, 227). A_ii therefore takes its own seeds at the next alpha term, under rule 2.
4. **Variance source, tightened.** The measured SD may not come from the block it then decides (circular), nor from a sequentially stopped block taken at face value (stop-biased). It comes from a separate pilot on the repaired brain, or from stage B only if stage B ran to the cap, and the source is named in the freeze.
5. **Owed list, corrected.** Add O-2 (held-paths check), O-11's numbers (the rule only is written), and O-6's reds-before-campaign status; strike O-12 (ruled, D-78). New blocking items are filed in the DRAFT as O-16 to O-21.

#### 2.19 Dated PRE-DATA amendment, 2026-12-15 (DRAFT r0, for lens A and lens B): the `compose` kind, `cq.and` and `cq.null`

Append-only; nothing above is edited. Asked through the coordinator for G5 D2's return read (PD-R4). The design is G10's
`g10-composite-answer-label-DESIGN-1215.md` r2 (docs PR 92 `ddb04a37`, lenses A and B, two rounds). This amendment
registers only what the contract (2.6) must carry. It changes no existing problem, label, split or budget, and so
respects ruling 12's "counts only go up" (a constraint here, not the authority; r1, lens A).

**2.19.1 The kind.** `Problem(pid, "compose", parts=("ii.xor", "ii.twin"), labelling=...)`. A compose problem is
posed ONLY as a composite over its parts (G10's alpha-route door). Its own text never carries its label.
- **Items.** An item is a pair (x, t) with x an item of the first part and t of the second, both in
  `inseparable_problem.UV` (16 pairs).
- **Episode.** One probe turn: the constant cue `CQ_CUE`, with the label on the probe only. `delay_turns` = 0.
- **The cue.** Two words in buckets that no G2 family uses: the first fit over the free buckets {10, 12, 36, 39, 46}
  (none of the families' buckets, and the generator's words are word-disjoint). The words are fixed in code at the
  build commit and recorded here by a dated line before any seed. Red: B1 (distinct buckets >= 8, firewall `reject`)
  passes on the cue.
- **Part items.** `part_items(item)` -> ((part_1, x), (part_2, t)). `items_in_order(seed, split)` returns the items in
  the exact order `teach_epochs` / `episodes` present them, from the same streams. This is the only way a driver
  pairs a Q episode with its part episodes, because every Q episode has the same text. Red: for every split and
  epoch, `items_in_order` and the episodes are aligned one to one.

**2.19.2 The two problems.**
- `cq.and`: label GOAL iff `label_xor(x) == GOAL` and `label_twin(t) == GOAL`. These are labels (truth), never
  learner answers.
- `cq.null`: the same items, cue and splits. On the teach pairs the label is drawn by shuffling a fixed balanced list
  inside each answer cell (GG [GOAL, GOAL, GREET, GREET], GR [GOAL, GREET], RG [GOAL, GREET]) with
  `random.Random(f"g2.cq.null-label:{seed}")`, so that cell and label share zero information. Red: mutual
  information 0, and 4 of 8 GOAL.

**2.19.3 Splits (pinned by cell).** The cells are named by the parts' labels: GG, GR, RG, RR.
- `teach` = all 4 GG pairs + 2 GR + 2 RG + 0 RR. The GR and RG pairs are drawn from
  `random.Random(f"g2.cq-split:{seed}")`, rejecting draws that leave a part item untaught. Exactly 16 draws are
  admissible.
- Teach epochs follow 2.6: E epochs, the 8 pairs once each in `random.Random(seed).sample` order.
- `validation` and `future`: 4 passes over the same 8 pairs, with the offsets of 2.6. Held-out means never-taught
  presentations, as for (ii). There is no novel-pair split and no `future_d`; a read is a memory read of 8 pairs.
- Red: on teach, flipping either part's label changes `cq.and`'s label on at least one pair.

**2.19.4 Solved and budget.**
- `solved` holds iff all 32 presentations are right, as 2.6 states it.
- `n_teach_codes` = 8 (the teach pairs; the lookup-bound floor of 2.7, a pacing floor only). `n_union_codes` = 8.
- G3: a compose problem is never in `CANONICAL_PROBLEMS`. Its units are born by the instrument through the admission
  door. It opens only through `open_composite` as Q, on its own ledger; `cq.and` and `cq.null` never share one (G3
  runners thread, 2026-12-15 04:36Z).

**2.19.5 What this licenses.** A compose problem is a vehicle for the cross-actor return read. A solve of `cq.and`
claims at most that Q learned a function of the delivered answers on the three cells taught. It claims no
generalisation, and nothing about c1d or rung C composition.

**2.19.6 Reds owed at the build commit.** The B1 cue check; `items_in_order` alignment; the split cells and
coverage; the flip red; the null's zero mutual information; `n_teach_codes` 8; that no existing problem's items,
labels or splits change (byte check of every other id's episodes for seeds 8000-8003); and every registry-wide red
re-run with the new ids (`check_b11`, the taught-text and construction reds).

##### 2.19.7 r1: lens A and lens B round 1 (both CONFIRM WITH CHANGES), folded (2026-12-15)

Where r1 and 2.19.1-2.19.6 differ, r1 governs.

1. **The cue is fixed now (A1 HIGH; X1 is not repeated).** `CQ_CUE = "rum ten"`. "rum" is in bucket 10 and "ten" in
   bucket 39. Neither word is used by any registered problem or by `problem_generator_pure.WORDS`.
   - Lens B ran `delayed_cue.check_b1` with the other families' buckets forbidden and the pair passed, firewall
     `reject`. That run had `mujoco` stubbed, so the firewall check is owed again on the real environment at the
     build.
   - Disclosed (B1): the generator vocabulary covers every bucket from 8 to 51. Its words in these buckets are "ash"
     (10) and "bet" (39), so the cue is word-disjoint from the generator but shares its buckets.
   - Preflight red: any compose run, dev and fixture included, refuses unless `CQ_CUE` equals this line.
2. **Budget and beta (A2 HIGH).**
   - A compose problem's spend never enters 2.7's baseline.
   - A compose ledger is never an (h) or beta seed (G3, 04:36Z; F8 stays open, untouched).
   - E (2.7) and the retry rule K do not apply: a compose problem has no G3 attempt, and its teach length is the
     caller's pinned value (G5's `Q_TEACHES`).
3. **Who enforces "composite only" (A3 HIGH, B d/6).** Nothing enforces it today: `pose_taught` refuses only by the
   accident of `CANONICAL_PROBLEMS`. Each guard below has a reachable red, built with the registration:
   - **Posed path** (beside `posed_problem.py:2266` at `4aaac10f`; posed-path / G10 owner): a compose id binds only
     with a `composite` factory whose parts equal `problem.parts`. A solo bind raises.
   - **G3** (`growth_loop.py`, PR 23 `1c769d9b`):
     - `open_composite` accepts a compose id only as Q, with parts equal to its `parts`, and refuses a compose id as
       a part.
     - `open_problem` refuses a compose id outside a composite.
   - The G3 guards are G3's to build. They are asked of the G3 runners thread, not edited here.
4. **P1 and the parked parts (A4).** The parts are (ii), parked since 2026-10-13, and (ii) owes a P1 section (D-67).
   A compose read depends on the parts only through the release precondition: every part item is read exact before
   Q's first teach and at Q's read, else NOT READ (design r1 item 2). So this amendment makes no claim about (ii).
   - The P1 Sample size section and the seed block belong to the consumer's dated amendment (G5 D2, block
     9528-9543).
   - 2.19 itself names no seed.
5. **Contract fields (A5, B3-B5).** All of the following apply to compose only; 2.6's split rule is replaced for
   compose, as 2.15.1 did for C1-d.
   - **Items.** `items(seed, split)` = the 8 teach pairs for every split. The 16 pairs are the universe, never
     presented whole.
   - **Splits.** Validation and future are 4 passes over the same 8 pairs. The effective n is 8, and accuracies are
     reported over 8. 2.6's stateless-reader disclosure applies.
   - **The draw.** Fixed in full so that it is byte-reproducible:
     - The GR and RG lists are built in `UV`-product order, x then t.
     - Each draw is `rng.sample(GR, 2)` then `rng.sample(RG, 2)`, with `rng = random.Random(f"g2.cq-split:{seed}")`.
     - A draw that leaves a part item untaught is rejected and redrawn, at most 10,000 times (as `combo_partition`).
     - 16 of the 36 teach sets are admissible.
   - **Alignment.** `items_in_order(seed, split, epochs=None)` takes the epoch count for teach, because one
     `Random(seed)` stream runs across all epochs.
   - **Code.** `Problem.__init__` gains `parts`. `_items`, `_episode` and `label` get explicit compose branches, and
     a red refuses the fallthrough to `im.UV`/`im.TEXTS`.
   - **Public episode builder.** A public `part_episode(part_id, item)` gives drivers the label-free episode of a
     part item.
   - **`check_b3_stream` and the taught campaign** bar compose ids: Q's text is constant.
   - **Disclosed:** 8 codes over-counts Q's distinct inputs (three cells). This is harmless because 2.7's floor is
     pacing-only.
6. **A reachable red on the null (A6, P8).** `cq.null` is balanced inside every cell, so a Q that sees no text
   (`w_in = 0`) and reads only the cell caps at 4/8. A `cq.null` accuracy above 4/8, or a solve, is registered as a
   LEAK red (text or state reaching Q), never as a result.
7. **Byte checks (A7, B c).**
   - **What must stay unchanged:** the generator-only episodes of every pre-amendment id are byte-compared with the
     pre-amendment commit, for seeds 8000-8003 and 5.1's 8200-8207. So are the outputs of every `PROBLEMS` iterator
     (`check_b11` floors, `taught_problems.py:416`, `sealed_exam.py:388`).
   - **Tests that change with the two new ids, each moved deliberately in the build commit:**
     - `tests/test_problem_generator.py:47` (`len(PROBLEMS) == 11` becomes 13);
     - `:28` `REGISTERED_CONTENT`, whose hash is restricted to the old eleven ids;
     - `tests/test_taught_problems_home.py:179` (`PROBLEM_IDS`).
   - **`tests/test_g10_engine_binder.py:18,23`** (`IDS = sorted(PROBLEMS)`) is pinned to the old eleven ids, since
     `IDS[5]` would otherwise shift to `cq.and` and silently change what TRAIN(1) teaches.
   - The cue gets no bucket table, so `registered_buckets` and `REGISTERED_BUCKETS` stay unchanged.
8. **What this licenses (A8).** Everything in 2.19.5 still holds, plus:
   - a solve is read only under the release precondition;
   - Q's units are born-constructed, not grown, and the task is memorising 8 pairs;
   - AND and XNOR agree on the three cells read;
   - "answer-specific" needs `cq.null` to show neither signature (design r2 item 4);
   - nothing is claimed about D.6's own-actor return, and "next answer" is NOT APPLICABLE.
9. **Ruling (A10).** A new kind and new ids are an integrator decision. Under the owner's 2026-12-11 rule they
   proceed on both lenses' recommendation, reported after. That recommendation is recorded here once round 2
   confirms.
10. **Consumer note (B).** `g5_part_d2.py:758-812` pairs parts with Q by index modulo length, which is wrong for
    compose: each part's future has 16 episodes, Q's has 32. G5's driver switches to `items_in_order` and
    `part_episode`. That is G5's change.

##### 2.19.8 r2: lens A and lens B round 2 (both CONFIRM WITH FOLDS), folded; 2.19 CONFIRMED (2026-12-15)

1. **Build order (A).** A preflight red: any compose run (dev and fixture included) refuses until all of the
   composite-only guards exist and their reds pass:
   - the posed-path bind guard;
   - a posed-side refusal of a compose id as a composite part (`posed_problem.py:2376` today accepts any registered
     id; B);
   - G3's `open_composite` and `open_problem` guards.
2. **Null red scope (A).** The 4/8 cap is exact only for a stateless reader with learning off (2.6), where a read is a
   pure function of the cell. The LEAK red applies to those reads. A stateful or learning Q's `cq.null` accuracy is
   reported, never a red, unless a later amendment pre-registers a threshold.
3. **Release red (A).** 2.19.6 adds: a planted part answering one item wrong makes the seed NOT READ.
4. **Cue reds (B).** 2.19.6 adds a build red that the cue's words appear in no registered problem's text and not in
   `problem_generator_pure.WORDS`. Disclosed: "ten" appears in a non-G2 text (`g5_readout_cells.py:595`,
   `PD_CLASS_TEXTS`). `free == [10, 12, 36, 39, 46]` (`test_problem_generator.py:53`, `problem_generator.py:205`) stays
   true of the registered tables, since the cue has no bucket table. The two buckets are now the cue's, and that
   test's docstring says so at the build.
5. **Byte-exact orders (B).**
   - `items(seed, split)` returns the 8 pairs in this order: the 4 GG pairs in `UV`-product order (x, then t), then
     the 2 GR pairs as `rng.sample` returned them, then the 2 RG pairs as returned.
   - `cq.null` uses ONE `random.Random(f"g2.cq.null-label:{seed}")` across the cells, in the order GG, GR, RG. Within
     each cell, the cell's pairs are taken in `items` order and a fixed list is shuffled with `rng.shuffle`: GG
     [GOAL, GOAL, GREET, GREET], GR [GOAL, GREET], RG [GOAL, GREET]. Label i goes to pair i.
6. **Byte-check scope (B).**
   - Every pre-amendment id's teach, validation and future episodes (seeds 8000-8003 and 8200-8207), plus the
     `check_b11` floors (`taught_problems.py:424`).
   - The `sealed_exam.py:388` citation is withdrawn: it reads the fixed id i.S0C1.
   - Also named, as tests that newly iterate the compose ids and must still pass: `test_posed_reader_rule.py:629`,
     `test_multi_problem_port_2b.py:271`, `test_unit_source_row.py:313`, `taught_problems.py:556`.
7. **Engine pairing (B).** `brain.py:7261` (`_g9_composite_probe`) and `:7295` (`held_output_record`) pair parts with Q
   by index modulo length: the same defect as r1 item 10, on the shared-admit, R-PART-CHANGE and held-digest paths.
   Until a compose-aware pairing lands there, those paths refuse a compose Q (a red at the build). The pairing itself
   is the posed-path owner's.
8. **Note (A).** r1 item 9's ruling-12 wording edited r0's text in place (line 745). Recorded here; nothing else above
   2.19.7 was edited.

**CONFIRMED.** Lens A and lens B confirmed 2.19 over two rounds (2026-12-15), with every fold above made. Under the
owner's rule of 2026-12-11 it proceeds on their recommendation and is reported after. It is pre-data; no seed is named.
Owed at the build: every red in 2.19.6, 2.19.7 and 2.19.8, and the firewall check on the real environment.

##### 2.19.9 Dated line (2026-12-15): the interim pairing refusal is superseded

2.19.8 item 7's interim refusal (`COMPOSE_PAIRING_REFUSED` in `Brain._g9_composite_probe` and
`Brain.held_output_record`) is superseded by the compose-aware pairing at PR 98 `717fa8f53` (branch
`claude/compose-pairing-1215`, base PR 97 `1de934838`; note `docs/handoff/readout-encoding/COMPOSE-PAIRING-1215.md`).
For a compose Q, each part is read through `items_in_order(seed, "teach", 1)[i]`, then `part_items`, then
`part_episode`. A length or order mismatch refuses (`COMPOSE_PAIRING`). Every other composite keeps the
index-modulo pairing byte for byte. The pairing relies on 2.19's alignment red
(`test_items_in_order_is_aligned_one_to_one_with_the_episodes`).

#### 2.20 Dated PRE-DATA amendment, 2026-12-15: G5's control block, `cq.projx`, `cq.projt`, `cq.nand`

Asked by G5 (via the coordinator, 14:33Z): three compose problems beside `cq.and`, with the same parts, pairs, split
and streams, and only the label function changed. Code: branch `claude/project-thread-47j6si-cqctl` into G5's
`claude/g5-d2-es1-1215` (see the PR for the sha). Lens A and lens B both CONFIRM WITH FOLDS (round 1). The code
folds are made, and the rest are disclosed below.

1. **Labels** (cells as in 2.19.3, from the parts' labels):
   - `cq.projx` = ii.xor's label: GOAL on GG and GR, GREET on RG and RR.
   - `cq.projt` = ii.twin's label: GOAL on GG and RG, GREET on GR and RR.
   - `cq.nand`: GREET on GG, GOAL otherwise.
2. **Shared everything else.** Items, the split (`g2.cq-split:{seed}`), the teach, validation and future orders, the
   cue and the episodes are byte-equal to `cq.and`'s except for the stamped label. None of them reads the problem id.
   A red pins this, including teach-epoch labels against `p.label` over `items_in_order`.
3. **Guards.** Every guard keys on `kind == "compose"`, so the three ids are refused solo by G3 `open_problem` and by
   posed `bind`, exactly like `cq.and`. `compose_preflight` now probes every compose id other than `cq.and`. That
   includes `cq.null`, which was not asked for, so the recorded `rec["preflight"]` list grows for later runs. No
   CAPACITY, scoreable or signed-instrument loop iterates `PROBLEMS`.
4. **Base rates (lens B HIGH, disclosed).** Every split is drawn from the 8 teach pairs: 4 GG, 2 GR, 2 RG, and RR
   never appears.

   | Problem | GOAL : GREET (teach) | GOAL : GREET (held-out) |
   |---|---|---|
   | `cq.projx` | 6 : 2 | 24 : 8 |
   | `cq.projt` | 6 : 2 | 24 : 8 |
   | `cq.nand` | 4 : 4 | 16 : 16 |
   | `cq.and` | 4 : 4 | 16 : 16 |

   - A constant-GOAL reader, or a reader that answers `cq.and`, scores 6 of 8 on `cq.projx` and on `cq.projt`.
   - Any criterion for these two that is not an exact match must use 0.75 as its chance line, not 0.5.
5. **What `cq.nand` tests.** `cq.nand` is the exact complement of `cq.and` on all 8 pairs. It tests the readout's
   GOAL/GREET symmetry, its role bias, and not composition. Its name is a label rule, and is unrelated to the
   weight-direction role `CQ_ROLES["NOT_AND"]`.
6. **Registered and posable only.** G5's driver (`g5_part_d2.py`) still refuses these three. The places are
   `CQ_PROBLEMS`, `compose_dev`, `cq_and`, `cq_tshuf_screen`, `cq_seed_met`, `CQ_ROLES`/`planted_role` and the counted
   pair. If an id is only appended to `CQ_PROBLEMS`, the `else` branch would treat it as `cq.null` and fire LEAK on any
   working control. Running them needs G5's own dated driver change, which defines each control's truth function,
   TSHUF screen and expected role sign. 2.20 names no seed.

#### 2.21 Dated PRE-DATA amendment, 2026-12-15 (DRAFT r0, for lens A and lens B): varied-filler delayed cue and the C1-d lead-in

Append-only; nothing above is edited. Asked through the coordinator for G5 D1's follow-up rows (PR 25
`g5-d1-followups-DESIGN-1215.md` sec 5.3-5.4, ask 2). Purpose (G5's measurement, sec 5.1): with a constant filler,
threshold-reset phase holds the cue in a no-recurrence pool. With fillers that vary per episode and do not depend
on the cue, that phase code fades by 8-64 fillers, while a recurrent pool keeps it.

**2.21.1 The filler vocabulary.** `FILLERS_V = ("box", "ash", "axe", "fun")`, with buckets 38, 10, 12 and 36.
- "box" is (i)'s own filler. The three new words take buckets that no G2 family uses (the free buckets in 8..51
  are 10, 12, 36, 39 and 46).
- Every word is firewall kind `reject`.
- They join (i)'s family for B1, so every other family's buckets stay disjoint from them.

**2.21.2 The problems.** Six ids: `i.S1C0.f{F}` and `i.S1C1.f{F}`, F in {4, 16, 64}, of a new kind `if`.
- Items are ITEMS_I and labels are `label_i(cell, item)`, as in (i).
- An episode is F + 2 turns: `CUE[c]` (context), then F filler turns (context, one word each), then the probe
  `P[p] Q[q]`. The label rides on the probe only.
- The S0 cells are not registered: G5 did not ask for them.

**2.21.3 How fillers are drawn.**
- Within one stream (each teach epoch, each split's read), let j count earlier episodes of the same item
  (c, p, q).
- The j-th episode of item (c, p, q) gets
  `random.Random(f"g2.if:{F}:{seed}:{stream}:{p}{q}:{j}")`, which draws F words uniformly with replacement from
  FILLERS_V.
- The key has no c. So the j-th episode of (0, p, q) and the j-th of (1, p, q) get the same filler sequence.
  Every filler sequence then appears equally often with each cue in every stream. Cue-independence is EXACT, not
  in distribution.
- `stream` is `teach:{k}` for epoch k, and `validation` or `future` for the reads.
- The fillers vary across episodes, epochs and seeds.

**2.21.4 HISTORY_WINDOW ruling (for the `if` kind).**
- The explicit-history control's input is the cue turn and the probe turn joined: `CUE[c] P[p] Q[q]`, three
  words. The fillers are left out.
- Why: a window of F + 2 turns would exceed T_POST (6 words) for every F >= 4, so it breaks B1's horizon. Any
  shorter trailing window holds no cue.
- This keeps 2.4's purpose, "adds exactly the cue and no capacity". It is the same text as (i)'s window-3
  history with the filler dropped.
- `HISTORY_WINDOW = 3` for (i) is unchanged.
- B6's constant-cue red uses the same form, with `CUE[0]` in place of the cue.

**2.21.5 The C1-d lead-in form (G5's B1).** One id, `c1d.lead`, of kind `combo`, family c1d, with
`lead_in = "egg"` (bucket 46, firewall `reject`, in no family).
- An episode is two turns: `egg` (context, label-free), then the C1-d probe text.
- Splits, items, labels and future_d are exactly c1d's: the same partition and the same refusals.
- The lead-in is fixed. It carries no label and no item information, so any carry-mode difference on it comes
  only from the pool's state across turns.

**2.21.6 Construction checks per F (B1-B3).**
- **B1.** Every word of FILLERS_V and the lead-in passes `check_b1` (distinct buckets >= 8, disjoint from every
  other family, ranks by position, firewall `reject`). Every turn text is within T_POST.
- **B2.** The probe code is cue-free (unchanged). On the cue+probe history text, the S1C1 history code is
  additive, and the witness reads S1C0 8 of 8 and S1C1 at most 6 of 8.
- **B3.** The filler sequences are exactly cue-balanced in every stream (2.21.3's pairing, asserted). The fillers
  never include a cue, P or Q word. Episode length is F + 2.
- **c1d.lead.** Its probe texts and labels equal c1d's, episode by episode.

**2.21.7 What this licenses.** Registered and posable problems only.
- The new ids enter no existing reading.
- D1's signed records are untouched: no D1 bound source is edited, and the existing ids are byte-identical.
- G5 builds the cells, arms and certificates under its own dated change. 2.21 names no seed.

##### 2.21.8 r1: lens A and lens B round 1 (both CONFIRM WITH FOLDS), folded (2026-12-15)

Where r1 and 2.21.1-2.21.7 differ, r1 governs.
1. **Verified by probe (B).**
   - The free buckets are exactly {10, 12, 36, 39, 46}. box, ash, axe, fun and egg map to 38, 10, 12, 36 and 46,
     each `reject`.
   - The cue+probe history passes `check_b2`: ranks and code additive (deviation 0), codes distinct, S1C0 8/8,
     S1C1 4/8.
   - S1C1's float LP is infeasible and S1C0's is feasible. Bucket 39 stays in reserve.
2. **Disclosures (A).**
   - Keying the fillers on (p, q) leaks only what the probe already shows, so S1 cells get no label information
     from them.
   - Each teach epoch has 4 distinct filler sequences: j = 0, one per (p, q), shared by both cues.
   - The reads run 4 passes, j = 0..3. Every validation read of a seed repeats the same fillers.
   - G5's 5.1 measurement drew fillers independently. G5 must re-screen its mechanism claim on this registered
     generator and the 4-word vocabulary before any dev block.
3. **Families.** ash, axe and fun join (i)'s bucket set, and egg joins c1d's, in `_family_buckets`. Every other
   family's forbidden set then picks them up, and no later family can take 10, 12, 36 or 46.
4. **Fields.** `delay_turns = F` for the `if` ids and 0 for `c1d.lead` (G5 writes `memory_span` from it).
5. **Dispatch.** The `if` kind is registered in `_items` (ITEMS_I), `label` (`label_i`), `_episode`,
   `stimulus_texts` and history.
   - `_episode` takes the filler sequence explicitly. `teach_epochs` and `_episodes` compute it from (seed,
     stream, j).
   - The history control is a SELECTOR: the first turn plus the last turn, never a `[-window:]` slice.
     - On a one-turn prefix it is the turn alone.
     - On the probe it is `CUE[c] P[p] Q[q]`.
   - B6's red for `if` is `CUE[0] P[p] Q[q]`.
6. **Byte pins (B).** delayed_cue, taught_problems and taught_campaign are not D1 bound sources, so a red pins
   these byte-identical for every existing id, before and after the build:
   - `teaching_sequence`;
   - `episodes` (all splits);
   - `history_text`;
   - `stimulus_texts`.
7. **G5's cells.** `g5_part_d_cells.py` is a D1 bound source. The new PD cells, arms and certificates (including
   a `cert_for` branch for c1d.lead) go in a module that is not bound (as in G5 5.5), or every D1 record expires.
   That is G5's work.
8. **P1.** 2.21 names no seed and licenses no reading, so the Sample-size section is G5's to write. 2.18.2's open
   P1 ruling stays open.

2.21 r1 is CONFIRMED for build (lenses A and B, 2026-12-15). Under the owner's rule of 2026-12-11 it proceeds on
their recommendation. It is PRE-DATA.

## 6. Dated PRE-DATA registration, 2026-12-05: the reuse problem `r.oak` and its twin `r.twin`

Nothing above this heading is changed. Nothing here has been run on a learner. This section registers two problems
in words only. They are NOT in `PROBLEMS` yet: entering them moves the 39-word count, the free-bucket list and the
golden digest, so the code registration needs its own dated line with the new pins, before any gate run. Neither id
may be a generated id (`gen.*`).

Shape decided by reviewers A and B (two rounds, both signed; relayed by the coordinator 2026-12-05 17:40Z, corrected
17:41Z). Losing positions: xor with a single shared-word twin and no fallback (A, round 1); no new xor at all and
borrow-only (B, round 1).

**6.1 What it is for.** A learner that holds `i.S0C0` (label = p, deciding words `oak` 21 / `elm` 23) is given a new
problem in which those same two words decide the label together with a second slot. The question a reuse plan may
ask of it: does holding `i.S0C0` change how the new problem is solved, and what does solving it cost the held
problem. This section registers the problem, its gate and its controls. It reads no result.

**6.2 `r.oak` (one shape; C1-d's own rule, 2.15.1).** One-turn episodes, text `"P[p] Q[q] R1[a] R2[b]"`, label =
p XOR q (bit 0 -> GREET, bit 1 -> GOAL), 4 (p,q) cells x 16 distractor combos = 64 items, splits and read sizes
exactly as 2.15.1 (teach 8 combos, validation 2, future 3, future_d 3; split stream `g2.r-oak-split:{s}`).
- P = (`oak`, `elm`): the shared slot, both of `i.S0C0`'s deciding words.
- Q = (`ash` 10, `axe` 12): two new words in free buckets.
- R1 = (`cab`, `car`, `cog`, `cud`), R2 = (`dip`, `dot`, `dub`, `fir`): C1-d's distractor words, borrowed.
- Each held word appears with both labels (`oak` is GREET with `ash`, GOAL with `axe`), so point 2 of the decided
  shape holds and no limit is stated for it.
- Solved predicate, STABLE and budget fields: 2.6 and 2.7 as they stand for C1-d (32 validation presentations).

**6.3 `r.twin` (the control problem).** The same texts with P replaced by (`egg` 46, `oat` 36), two new words no
problem holds; Q, R1, R2, label rule, splits and predicate identical (split stream `g2.r-twin-split:{s}`).

**6.4 Word budget, disclosed (mine to settle).** The free set after C1-d and A_c1d is {10, 12, 36, 39, 46}. Three
or five new words cannot fill two four-word distractor slots, so the distractors are borrowed from C1-d instead of
shrunk: this keeps C1-d's split rule, its covers-teach rejection and its read sizes unchanged, so the gate and the
controls are the ones already defined. Cost of the choice: `r.oak` and `r.twin` are VOID-unread on any learner that
has been taught a `c1d` text (its distractor synapses would no longer be at their initial weights); `ac1d` shares no
word with them. The four new words were picked by first fit over a fixed sorted list of 103 three-letter nouns
(crc32 % 52, no learner): `ash` 10, `axe` 12, `egg` 46, `oat` 36. No word in the list lands in bucket 39, which
stays free. Owed at code registration: B1 reads all four off the learner's own `encode`, and the firewall check
that none reads as a command (2.15.1's `reject` kind). B1's reds extend as for C1-d (a collision, a word in a
bucket below 8, a new word in a held bucket).

**6.5 Why the holding learner cannot already solve it (argument; the count is owed).** Label = p XOR q is not a
function of p alone, so the weights that solve `i.S0C0` answer two of the four (p,q) cells wrongly whatever the
untaught Q synapses hold, and a 52-line linear reader has no line for the pair (2.3's argument, unchanged).
Registration check, counts only, on exposed seeds 8000-8003 and never on a seed the reuse plan reads: the holding
learner WITHOUT growth never solves `r.oak` (2.6's "never solves"). Its red: the same check on `ac1d`'s rule
(label = p) with P = (`oak`, `elm`), which the holding learner must solve; if it does not, the check is blind.
Second registration check, structural: no `r.oak` text equals a held text with a different label (`i.S0C0` probes
are two words, `r.oak` texts four); the red is a planted two-word `r.oak` text.

**6.6 The gate (decides whether a reuse cell is read at all).** Before any reuse cell runs, `r.oak` must pass
G3's C16 (the port's positive control with witness, masked and incapable units) and a fresh-learner positive
control that solves it on at least 6 of 8 seeds. `r.twin` passes the same two, separately.
- The gate is run in the configuration the reuse cells will run in (the repaired stack). C1-d's earlier C16 pass
  was with the stack off and is not inherited (reviewer A).
- The gate is read before any held cell exists and is the only thing that decides. If it fails, the reuse cell is
  unread; any other shape needs its own new dated text. A weak reuse result never reopens the shape.
- Gate seeds: a fresh 8-seed block, claimed on the SEEDS board by the dated line that enters the code registration.
  Not 8200-8207, not 8300-8307, not any seed a reuse plan reads.

**6.7 Controls of a reuse read (each has its reachable red above or in the plan that reads).**
- `r.twin` is never taught to the same learner as `r.oak`.
- `r.oak` and `r.twin` each get their own fresh-learner control.
- The read is the difference of the two "held minus fresh" differences, reported as counts per seed unless a
  sample size is measured first (P1 amendment).
- Reuse route tested: links (draft PR 45). Primary harm endpoint: held-text loss on `i.S0C0` (held probes answered
  wrongly after the new problem is taught, read with learning OFF).
- A null writes its `NULL-RECORD:` line (units, ticks, seeds, mde, re-test state) in the plan that reads.

**6.8 Owed, and who owns it.** Code registration with dated pins (this author); the 6.5 counts (this author, after
the stack repair lands); the gate runs (this author with G3's C16 instrument); the reuse plan, its seeds and its
sample size (the G3 thread). Separate owed row, same author, logged 2026-12-05: a measured test of the incumbent
52-line learner with and without a declared bias line (source: readout encoding note, draft PR 46 section 9.3),
ending in a dated amendment here; expiry 2026-12-31 or the first Brain use of the multi-problem port.

Raising-ambition record: axis depth; rung picked = registration with a gate that can leave the cell unread and a
difference-of-differences control; the rung above (run the 6.5 counts now) is ruled out by "nothing run before the
stack repair lands"; outside judge = C16 plus the fresh-learner control, neither of which is the reuse method.

**6.9 Dated correction to 6.5's red (2026-12-05, same day, before anything is run).** 6.5 said the holding learner
"must solve" a label = p version of the four-word texts. That is unverified: the learner reads a rank code, and a
four-word text gives `oak` / `elm` different ranks than the two-word held probes, so the held weights may not
carry over. A red that may fail for that reason cannot show the check is sensitive. The red is replaced: the
"never solves" check is run on a learner that is known able to solve `r.oak`, the fresh learner reading G2's
witness units through the port (C16's witness arm, in the repaired-stack configuration). It must be reported as
solving. If the check reports "never solves" for it, the check is blind and 6.5's count is not read. Whether the
holding learner solves the label = p version is reported beside it as a count, descriptively; it decides nothing.

**6.10 Dated folds from the A+B re-ack (2026-12-05, PRE-DATA, nothing run).**
- **Both problems must pass the gate (A).** 6.6 is read as: `r.oak` AND `r.twin` each pass C16 and the fresh-learner
  6 of 8. If `r.twin` fails, the difference of differences in 6.7 cannot be formed and the reuse cell is unread,
  exactly as if `r.oak` had failed. There is no one-problem reading.
- **6.4's cost, stated as a limit on sequences (A).** No learner can ever hold both `c1d` and `r.oak` (or `c1d` and
  `r.twin`) with either one readable: they share the eight distractor words. Any curriculum or port sequence that
  carries more than two problems must keep them on different learners or drop one. A plan that needs both on one
  learner needs new distractor words and a new dated registration.
- **The tie-line mask is recomputed, not assumed (A).** `ash` and `axe` sit on lines 10 and 12, just above the 0-9
  tie-line mask that cell (a) uses. That they clear it is luck of the first-fit pick, not a rule. Before any run the
  reuse plan recomputes the mask in the configuration it runs in and shows all four deciding words (`oak` 21,
  `elm` 23, `ash` 10, `axe` 12; for the twin `egg` 46, `oat` 36, `ash`, `axe`) open. A deciding word under the mask
  leaves the cell unread.
- **6.7's reuse route is corrected (B).** "Reuse route tested: links (draft PR 45)" is wrong for this pair and is
  withdrawn. `i.S0C0` is solved by the frozen code with no grown units, so the held problem owns nothing a link
  could read. The reuse this pair tests is a new unit reading the held words' own input lines (`oak`, `elm`). Links
  stay registered for a held problem that has grown units; that needs its own pair and its own dated text.

## 7. Dated G2 author's line, 2026-12-06: the generated CAPACITY family (`cap4r`, `cap4`), contract gate 4

G2's author, 2026-12-06 ~02:00Z. Read against points A-K: the contract `g10-capacity-family-contract-DRAFT-2026-12-06.md` r3 (PR 28 `5a07f136`) with amendment 1 (`22fe773d`), and the construction on PR 44 at `7a0734be` (reds and golden digests first at `f7dcf3f4`). Measured, not read off the account: on a detached checkout of `f7dcf3f4`, `tests/test_capacity_problems.py` is 13 failed, 8 passed; at `7a0734be`, `tests/test_capacity_problems.py` + `tests/test_capacity_family.py` are 36 passed.

- **G (class declared and proven): ACCEPTED.** CAPACITY, by the certificate's exact rational Farkas check on the frozen, weight-free rank lift, plus a witness of at most k grown units silent on every other served id of the world. B2's single-setting witness is replaced for this family by that proof and witness, each with a planted red seen to fire. Proof keys do not depend on the incumbent seed (red).
- **A (one mechanism): MET.** One grammar in `readout/problem_generator.parse/resolve` serves `gen.cap4r|cap4.v1.w<n>.i<10p>` (TRAIN only) as a `taught_problems.Problem` of kind `gen`; the draw, XOR items and grammar live in `readout/`; `instruments/capacity_family` keeps only proof and witness and draws through readout (red: no copy). The registered set's digest red is untouched.
- **B (identity): MET.** Canonical-string parser reds (incl. upper case, leading zero, non-zero slot, unserved index); golden table digest (served index list, quads, refused counts) and set digest per family with a rebuild red; a fresh-process rebuild red. The served table `readout/capacity_table.json` is generated with provenance; `resolve` refuses a stale table (a changed source blob) and any world or index not in it.
- **C (splits): MET**, with the disclosure carried in the record: teach, validation and future at the existing offsets, four passes; future REPEATS the same four items and is not generalisation; `future_d` refused.
- **D, E: unchanged. F: MET** (B1 on every served cap id with planted reds for a shared bucket and a non-`reject` firewall kind; B12 learning-off read byte-identical on cap ids). **H, K: unchanged/met. J: MET** (source blobs recorded as their own field beside `set_digest`, which covers every episode of every split at seeds 0, 1).
- **I: not proposed here**; the dev block comes from the board.

**What this line does and does not open.** It satisfies contract gate 4 ONLY. It does not set `CAP_IN_SET` and does not make any id scoreable. It opens the testbed fixture half (criteria r1) once A+B confirm r1 (the run itself waits on A+B confirming its driver sha); it opens no engine read. Still binding: gates 1-2 (every engine read), gate 3 (the judged rung), gates 5-8 as they apply to each read (seeds, the per-id proof and witness, that read's PORT rows, the order in contract amendment 1), gate 9, and gate 10, which holds PC-B on the real binding and the port screen NOT READABLE until the certificate reads the taught learner (G3: `CanonicalGrowthAdapter.for_brain` certifies the chat learner, not the actor's Part D learner; PR 23 `0295aebf`). Any change to the family's output is a new version and needs a new line. *(Reworded 2026-12-06 ~01:56Z, A+B ruling: the first text said "does not license a learner read: gates 1-3 and 5-8 still bind", which over-scoped the contract; no G2 point holds a testbed learner on cap ids.)*

## 8. Dated G2 author's line, 2026-12-15: `cap4d` may be scored (`CAP_SCOREABLE`), r3 (A and B round 2 CONFIRM WITH FOLDS, folded; filled values confirmed by A and B with wording folds, folded, 2026-12-15)

Drafted 2026-12-15 by the G10 capacity-family thread at the coordinator's ask (G3 amendment (l) condition 3 makes this line a precondition of growth on `cap4d`). Adopted as G2's line by lenses A and B's joint confirmation under the owner's 2026-12-11 rule (decisions proceed on the reviewers' recommendation and are reported after); the G2 row's owner may object on this branch. It binds only once A and B confirm it and it is merged here. *(r1 folds lens round 1: A F1-F7, B's REJECT: a flag edit inside a table source stales the whole table.)*

- **The code (PR 86 `SHA_SWITCH`).** The switch is no longer `problem_generator.CAP_IN_SET` (one flag for three families, inside a table source file). It is `taught_problems.CAP_SCOREABLE`, a frozenset of FAMILIES, in G2's own file, which is not one of the table's `CAP_SOURCES`; `problem_generator.scoreable` reads it. That commit leaves the set EMPTY (nothing changes behaviour) and regenerates the table once, on that exact tree, provenance only: every family's golden content digest and set digest are unchanged (shown by the golden-digest tests passing), and only the `source_blob` entries of `readout/problem_generator.py` and `instruments/capacity_family.py` (a comment) move, plus the table's own blob in `capacity_family.record()`'s `source_blob` (it hashes the table file beside the sources; not a line of the JSON). `TABLE_DIGEST` is the blob of the table regenerated at `SHA_SWITCH`; it is the same at `SHA_FLIP`, and the table loads fresh (no stale refusal) at both. This line then moves `CAP_SCOREABLE` to `frozenset({"cap4d"})` in a later commit `SHA_FLIP`, which touches no table source; `SHA_FLIP` is not merged into PR 86 before this line is confirmed and merged here. Reds: (monkeypatched) a `cap4d` id passes `scoreable`, `cap4r` and `cap4` still refuse, `new4` still refuses, the switch's file is not a table source; (at `SHA_FLIP`, no monkeypatch) the committed `CAP_SCOREABLE == frozenset({"cap4d"})` and a `cap4d` id passes `scoreable`, so a family added without a line fails. Disclosed: the layout reads `taught_problems.canonical_incumbent` (the proof's incumbent), and that file is not a table source, so an edit there would not mark the table stale; only the slow equality red catches it. The held head H (PR 89) carries its own copy of the generator; it takes this change when PR 86 lands on it (landing batch), not before.
- **The shas.** `SHA_SWITCH` = PR 86 `b478e063e` (branch claude/project-thread-47j6si-cap; a tests-only line-wrap follow-up `6238fa940` changes no table source). `SHA_FLIP` = `e863d27cb` on its own branch claude/project-thread-47j6si-capflip, on top of `6238fa940`; HELD, not merged into PR 86 before this line is merged here. `TABLE_DIGEST` = git blob `ae913e7340262986a7ed1bfc784b3d2850637ab8` of `readout/capacity_table.json`, the same at `SHA_SWITCH` and `SHA_FLIP`. `GOLDEN_SET_CAP4D` = `0de74e08ce1374ec5e4f6acc9589c71c47f6a1af5719cb47248a277ad2660844` (table content digest `aeddf41b5966a06f7ced55eb1e29949c4d694db8bd124501c47e4fdf42131c84`).
- **Measured** (cloud, 3.14t). At `SHA_SWITCH`'s tree (before the tests-only `6238fa940`): `tests/test_capacity_problems.py`, `tests/test_capacity_family.py` and `tests/test_capacity_dense.py`: 45 passed in 1:25:44, the slow equality red included (it rebuilds the whole table and compares it with the committed file). The regenerated table differs from the one before only in two `source_blob` lines (`instruments/capacity_family.py`, `readout/problem_generator.py`), checked with `git diff`. At `SHA_FLIP`: the same three files, 45 passed, 1 deselected (the slow equality red), the new non-monkeypatched red included. The deselection holds because `SHA_FLIP`'s only source change is the `CAP_SCOREABLE` constant, which table generation never reads (only `scoreable` does, called from `sealed_exam`), and the table blob is unchanged. Logs: `/mnt/project-files/g10/g2-cap4d-line/capacity-tests-SHA_SWITCH-b478e063e.log` and `capacity-tests-SHA_FLIP-e863d27cb.log` (same folder). Disclosed: at `SHA_FLIP` the docstring of `instruments/capacity_family.py` (line 28) still says `scoreable` refuses every id; that file is a table source, so it is not edited here and is corrected at the next table regeneration.
- **`cap4d` against A-K (a new version; section 7 covered `cap4r`, `cap4`).** It binds every `cap4d` world in the committed table at its provenance digest (`TABLE_DIGEST`): worlds 0 and 1 (TRAIN only), 200-223 (pilot N31), 300-307 (shift check), 400-423 (claim N32). G: ACCEPTED on the same per-id proof and witness against every other served id of its world (amendment 6; the table's generation refuses any id that fails, and end-refused counts are recorded per world), with 6.5b's disclosure (a labelled word may recur; the witness is conjunctive on the word pair; no pair is met twice). B: golden table, role-map and set digests (`tests/test_capacity_dense.py`, `tests/test_capacity_problems.py`). C: the same splits (future REPEATS the taught items). F on `cap4d` ids: `test_b1_holds_on_every_served_capacity_id_and_a_shared_bucket_is_caught` (now over `CAP_ALL`); B12 learning-off read: `test_b12_a_learning_off_read_on_a_capacity_id_leaves_the_learner_byte_identical` (now over `CAP_ALL`); J: `capacity_family.record("cap4d")`'s set digest pinned as a golden (`GOLDEN_SET_CAP4D`). D, E, H, K: unchanged. I: not proposed; blocks come from the board. A regenerated table (N36.2's new run-2 worlds) is a new version and needs a new line.
- **What this line opens.** Scoring of served `cap4d` ids by the sealed scorer, in code. No score is read before contract 3a.2's fixture halves pass, or before a signed G10 amendment that replaces them for that read (G10 names which for N36.2's run 2). `cap4r` and `cap4` stay unscoreable.
- **What it does not open.** Every gate of the contract's section 6 as it applies to each read; G10 N36 and N37 (the `cap4d` shift check, pilot N31 and claim N32 stay BLOCKED ON T6b; the engine binder refuses every `cap4d` id while `T6B_SHOWN` is False, PR 100); the pilot's refusals (`E5_SHOWN` on real seeds, `E8_BUILT`, `LIVENESS_BUILT`, `PRICE_BUILT`); G3 (l)'s other conditions (served id of the committed table, C16g PASSED by a dated line). The set is not "registered" in G3's sense: `PROBLEMS`, its digest and `CANONICAL_PROBLEMS` are unchanged, so (n)'s "a registered id refuses" does not reach `cap4d`. Any change to a family's output is a new version and needs a new line.

## 9. Dated G2 author's line, 2026-12-23: (ii)'s result, and the text owed by 2.18.2 (text only; no run, no bar changed)

Written for T110's tick (reviewers A and B, 2026-12-23). Nothing above is edited.

- **(ii) result.** Read once on the POSED path, not T108's channel (the plan's 2026-12-22 line): MET, ii.twin and ii.xor each
  10 of 10 on 261108-261117, the presized control 10 of 10 on both, no growth step. Signed by A and B. Record:
  `docs/handoff/readout-encoding/G2II-ORDER-CODE-RESULT-1223.md` (PR 161). The live chat learner has not learned word order or
  its twin (A_ii parked).
- **Beta (row F8): handed by name to T111.** The rule is G3's amendment (h) (`g3-growth-loop.md`, 2026-12-05). The first problem's
  budget is 52 units; `taught_problems.BETA` is None and the code refuses a later budget until T111 sets it.
- **C1-d (row X2)** stays REPRESENTABLE, NOT SHOWN LEARNABLE (5.1). It is not in T110's text; it sits with G3.
- **The word lists (row X1): a record of what the code holds, not a freeze** (the ordering breach stands as ruled in 2.18.2a). Word and
  bucket, from `instruments/delayed_cue.py`; the same at `b137606a` (2.17's text), `a1f4cebf` (5.1's head) and today, where
  `check_b1_all` passes on every family against the learner's own encoder:

| family | the 12 words and their buckets |
|---|---|
| C1-d (`BUCKETS_C1D`) | awl 27, bat 11, bee 29, bun 48, cab 45, car 33, cog 8, cud 37, dip 24, dot 35, dub 25, fir 42 |
| A_c1d (`BUCKETS_AC1D`) | fog 43, gel 30, gin 18, gum 9, hip 32, ink 44, jaw 13, keg 22, lop 34, mob 17, mod 40, orb 47 |

- **The H run's intents (row F4): GREET and GOAL.** Read from the code, not from the run's own file, which is not in the repo: at
  `9fc94e24` (the head 2.17 says it ran on), `b137606a` and `a1f4cebf`, each of the four problems of 2.17's R1 (i.S0C1, i.S1C1, ii.xor, ii.twin) carries exactly these two.
- **`decoy_units` (row M2).** The signature is `decoy_units(texts, n, seed)`, not `decoy_units(problem, n, seed)` as 2.13 and debate
  row 12 say. A caller passes the texts.
- **5.1's raw record** is now in the repo, byte for byte as copied from the PC: `g2-campaign-8200-8207/g2_campaign.json`, 954,682
  bytes, sha256 `b3c89db12dd92226fd4b8574388ee9cbf1dff3fcc6843b0972b01998fa436a36`. Recounted from the file by this line's author:
  `met` and the maximum accuracies of all 14 arms equal 5.1's on all eight seeds, and so do the flags and the verdict.
  The hash dates from 2026-12-23; the file names no commit, so its link to 5.1 is that every number matches.
