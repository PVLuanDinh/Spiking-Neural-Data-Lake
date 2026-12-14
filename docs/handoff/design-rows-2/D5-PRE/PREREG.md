# D5-PRE PREREG v1: register an engine posed delay problem (S1C0 with k > 1 filler turns) that the current engine provably fails

Row D5-PRE (orchestrator ruling D-363; prerequisite of D5-TRACE, see `lanes\tickets\D5-TRACE\PREREG.md` A1.B3, sha
3E5F0A9755EB). Owner lane g5-builder-1. Worktree for reading: `lanes\b1-d5-trace-1106` (branch
`claude/b1-d5-trace-1106`, off int3 `2f5a9c22`). Written 2026-11-06, PHASE 1: before any code or data.
STATUS: DRAFT for g5-reviewer GO + g5-reviewer-2 (enforcer) AGREE; frozen by sha before ANY D5-PRE data (D-239).
Line numbers are cited at `2f5a9c22`; the build re-cites them on its rebased head before the first edit.

**Disclosure (P8 item 4):** no python of any kind ran for this PREREG. Every fact below is read from source, tests,
evidence files, or a read-only `git grep` over refs. Nothing has been measured. In particular, NO measured result of
the current engine on `i.S1C0` (delay 1) exists that this author could find: the only S1C0 x RSTDP_D numbers in tests
are fabricated reader fixtures (tests/test_g5_part_d_cells.py:202-228), and D1's dev/confirmatory blocks
(11400-11417) are recorded unspent (g5-readout-variants.md:1490, :1516). So the k = 1 known positive (section 3.2)
is an open fact, and both of its branches are pre-written.

**Correction to the brief:** the Problem registry lives at `instruments/taught_problems.py`, not `readout/`.

## E. Engine part served (D-353, P4d)

1. **Engine parts:** (a) the engine's POSED-PROBLEM registry: `taught_problems.PROBLEMS` (taught_problems.py:163-172)
   is the set of problems the engine can pose. Registration is load-bearing on the live Brain path:
   `OwnedPartDReader` refuses any Problem that is not the registry's own object (posed_problem.py:68),
   `PosedActor` refuses an unregistered id (posed_problem.py:464), and G7 admission resolves problems by registry
   membership (posed_problem.py:501; brain.py:5587-5600). (b) The LIQUID RESERVOIR's long memory: the carried
   `KernelLsmPool` state that is the only within-episode carrier of the cue on that path (section 1.6).
2. **How the engine's own outcome changes:** today every registered delay problem has `delay_turns = 1`
   (taught_problems.py:164, :170-171), and the field is INERT: no code reads it to build an episode
   (`Problem._episode` :82-85 -> `delayed_cue.episode_i` :101-104 always emits exactly one FILLER; the only reader
   of `delay_turns` is tests/test_taught_problems.py:30). That is P3 dormancy shape 5 (a constant wearing a
   signal's clothes). After this row: (i) `delay_turns` drives the episode, and (ii) the engine poses one problem,
   `i.S1C0.d<k*>`, that it provably FAILS at a pre-registered budget. It is the engine's first registered problem
   whose failure is a memory deficit, which is the target D5 (and any later long-memory mechanism) is charged on.
3. **"Growth runs while it is unsolved": NOT reachable for this problem kind today, disclosed, not absorbed.**
   `CanonicalGrowthAdapter.__init__` refuses every problem except `ii.xor` / `ii.twin` (growth_loop.py:666-669), and
   the adapter is not ready even there (`require_ready` always raises `G9_A_UNREADY`, growth_loop.py:921-949).
   `FIRST_BUDGET` (52) and `RETRY_K` (3) (taught_problems.py:51, :53) therefore have no consumer for an (i)-kind
   problem. This row registers the problem so that the posed path (bind / teach / read) poses it; the growth loop
   posing it is a separate engine change (Q1). The red is claimed at growth 0 only (section 3.6).

## 0. Raising-ambition self-apply (SNDL hook)

- **Axis:** STRENGTH of "provably fails", i.e. how sure a later charge can be that the deficit is MEMORY and is
  REAL on the engine, not a broken problem, a broken reader, or a lucky draw.
- **Ladder:**
  1. register k by fiat (say 8) and show a few failing runs;
  2. **PICKED:** k derived by an ascending engine sweep through `make_brain` on a throwaway home, bracketed by two
     known positives (k = 1 on the same cell; S0C0 with the same k fillers, which a reader solves from the probe
     alone) and one structural red (a stateless reader reads EXACTLY 0.5), then confirmed on fresh seeds by an
     exact binomial test plus a headroom bound that D5 needs, with a seed count derived from measured SD;
  3. prove the failure for EVERY seed structurally (the probe vector byte-identical across cue values, so accuracy
     is exactly 0.5 at any budget), and with the engine's growth loop running on the problem.
- **Rung 3 is ruled out** by: (a) the growth loop refuses (i)-kind problems and is `G9_A_UNREADY` (E.3); extending
  it is a separate engine row, not a prior change D-363 orders; (b) the structural form cannot be REQUIRED because
  the pool's membrane is float64 (`v = v*decay + inj/scale`, kernel_tick.py:226) and nothing guarantees byte
  convergence at a finite k. It is measured and reported (section 3.5), never a decision input.
- **Range:** psychophysics (delayed match-to-sample with a delay sweep and a no-delay anchor), clinical trials (an
  exact one-shot binomial bound with a derived N), measurement theory (the instrument's own known positives before
  a negative is believed). Adversarial view: "the fillers break the reader, not the memory" (answered by PC-S0C0)
  and "the cue never enters the pool" (answered by CUE-REACH).
- **Outside judge:** the k = 1 and S0C0-k known positives, the stateless red, g5-reviewer, g5-reviewer-2.

## 1. The problem

### 1.1 Identity and construction
- **id:** `i.S1C0.d<k*>` (for example `i.S1C0.d8`). `Problem(id, "i", cell="S1C0", delay_turns=k*)`.
- **Episode of item (c, p, q):** `CUE[c]` (context), then k* x `FILLER` = "box" (context), then the probe
  "P[p] Q[q]" (probe). The label is c (S1C0, delayed_cue.py:87), on the probe only. The probe text carries no cue,
  exactly as in `i.S1C0`.
- **Items, splits, presentations:** unchanged from `i.S1C0`: 8 items (ITEMS_I, delayed_cue.py:84), teach epochs
  from `random.Random(seed)`, validation and future 4 passes each (32 presentations, taught_problems.py:21-24,
  :128-149). Only the episode length changes.
- **delay_turns semantics:** the number of FILLER turns between cue and probe. The existing value 1 for the (i)
  cells, U and U_S is exactly today's one filler, so every existing problem's episodes are byte-unchanged (T2).

### 1.2 How k* is derived (P1: not a magic number)
- **Grid:** k in {2, 4, 8, 16, 32, 64, 128}, ascending (D-363's doubling grid).
- **Cap 128, derived:** the leak alone carries a cue-driven membrane difference as lambda^(L) where L is ticks. At
  TUNED, lambda = 0.9 and T_in = 1 (carried_state_campaign.py:110), so a turn is one tick if measured so (step 0
  measures ticks per turn by observer count; L(k) = measured ticks from the cue turn's last tick to the probe's
  first tick). The cap is the smallest grid k with 0.9^L(k) < 2^-12, the kernel's fractional resolution
  (frac_bits 12, tools/determinism_baseline.json). At 1 tick per turn, L = k + 1 > 77.9, so cap = 128. Disclosed:
  v itself is float64; 2^-12 is the injection lattice's unit, used as the leak's resolution horizon. If step 0
  measures more ticks per turn, the cap is recomputed by this formula in the step-0 amendment before any grid run.
- **Selection rule:** k* = the SMALLEST grid k at which, on the 5 selection seeds, at the budget (1.4):
  (a) the engine arm solves on 0 of 5 seeds; AND (b) the engine arm's mean validation accuracy is <= 1 - delta
  (headroom for D5, delta = 0.125 below); AND (c) PC-S0C0 at the same k solves on 5 of 5 (section 3.3). If (a) and
  (b) hold but (c) fails at that k, the selection HALTS (the fillers break the reader; ESCALATE, section 3.7).
- **Why "smallest":** D-363 verbatim intent. It places D5's charge at the first delay where the engine loses the
  cue, not at an arbitrary deep delay where any mechanism also fails.
- The selection runs and k* are recorded by a dated amendment + sha post BEFORE the registration commit is written.

### 1.3 Success predicate
`taught_problems.solved(problem, seed, "validation", reads)` (taught_problems.py:186-194): every one of the 32
validation presentations answered correctly, through `read_split` (:209-225), which is what the engine's own attempt
reads (`CanonicalGrowthAdapter.attempt`, growth_loop.py:1032-1044). Accuracy (fraction of the 32 correct) is
recorded beside it. The `future` split is NOT read by this row; it stays untouched for D5.

### 1.4 Budget (pre-registered)
- **Teach budget:** attempts of E_att = 400 epochs (8 episodes each), the engine's own attempt size (`GrowthLoop`
  default `epochs=400`, growth_loop.py:456), up to RETRY_K = 3 attempts (taught_problems.py:53), with a validation
  read after each attempt. Solved = solved at any of the three reads. This is the most teaching the engine's
  registered fields allow one problem lifetime; a larger budget favours the engine, so the red is conservative.
- **Growth budget:** 0 grown units (E.3). The bind uses a CONSTRUCTED empty population (the
  `replay_hydration._posed_value` factory shape, replay_hydration.py:1455-1472: `units []`, `birth_rows []`,
  `w_feed` 256 empty rows, `t_post_g 15.0`, `population_origin "constructed"`).
- **Engine arm:** `RSTDP_D` (the label-channel incumbent of the posed-problem job, g5_part_d_cells.py:33, pool mode
  `carry`, g5_part_d_cells.py:91). `RSTDP_BRAIN` (producer scalar) is reported beside it on the confirmatory seeds,
  descriptive only (Q3).
- **Seeds:** selection 9100-9104 (5); confirmatory 9110, 9111, ... up to 9139 (cap 30, section 3.4); P3 seed 9150.
  Disjoint from D5's declared 9001-9005, 9011-9020, 9030-9099 and 9900-9999; checked against every sibling row's
  frozen PREREG at the freeze. `SEED_BLOCK` (growth_loop.py:410) binds only the canonical adapter, not used here.

### 1.5 The path every run uses (one path, the engine's)
Throwaway home (`substrate/home.py` `require_isolated_home`, which `_g9_apply_source` itself calls,
brain.py:5622), `make_brain(seed=0)` (brain.py:6455), then:
`brain.bind_part_d_reader(factory)` (:5716) -> `learn_part_d_episode(pid, episode, neuron_mask=[True]*n,
return_mask=[], return_neutered=False)` per teach episode (:5722) -> `tp.read_split(problem, seed, "validation",
route)` with `route = read_part_d_episode(...)` (:5737), exactly the call shape of growth_loop.py:1022-1043.
**Before registration** (selection, section 3.2) the k-filler turns are posed under the REGISTERED id `i.S1C0`: the
typed source accepts caller turns (posed_source, posed_problem.py:349-390), so no unregistered Problem object ever
enters `OwnedPartDReader`. The harness builds those turns with a dev-only builder in `lanes\tickets\D5-PRE\` that
mirrors `teach_epochs` / `_episodes` (same RNG streams) with k fillers. After registration, T6 pins the registered
problem's teach and validation episodes byte-equal to the harness builder's for k*, which is what makes the
selection runs readings of the registered problem.

### 1.6 Why the pool is the only within-episode carrier (context for "memory deficit")
`PosedActor._effect` resets the pool at every effect (posed_problem.py:637) and walks every turn of the source; the
answer reads the LAST turn's features only (:645-658). Grown units (none here) would add `segment_psp` of the
current turn's ranks under afferents fixed for the whole effect (:639-656), i.e. a cue-independent drive per turn.
So with the constructed empty population, the cue reaches the probe's features only through the carried pool
state. Disclosed: a grown drive could still change the pool's dynamics, so this is context, not the red's argument.

### 1.7 Touch points of the registration (at 2f5a9c22)
- `instruments/delayed_cue.py:101-104` `episode_i(item)` -> `episode_i(item, delay=1)`: emits `delay` FILLER turns;
  refuses a non-int or `delay < 1` (ValueError). Default 1 keeps every caller byte-identical: `history_text`
  (:107-109), `ExplicitHistory` (:116-131), `check_b2` probes, tests/test_delayed_cue.py:178-180.
- `instruments/taught_problems.py:82-85` `_episode`: kinds "i"/"u"/"us" call `dc.episode_i(item,
  delay=self.delay_turns)`. A kind-"i"/"u"/"us" Problem with `delay_turns < 1` is refused at construction (:59-63).
- `instruments/taught_problems.py:163-172` `PROBLEMS`: one entry `i.S1C0.d<k*>` with `delay_turns=k*`.
- `specs/022-unified-brain-arc/evidence/g2-taught-problems.md`: a dated, append-only registry note (2.6 defines the
  Problem record at :155-156, and row 14 at :614 records that a D sweep "needs re-certification"). The note states
  the new id, its delay, that it is posed and not growth-looped (E.3), and the construction checks of section 5.
- **NOT touched:** `posed_problem.py`, `brain.py`, `growth_loop.py` (Q1), `g5_part_d_cells.PD_CELLS` (D5's own
  first commit decides whether its diagnostic path needs the cell), `kernel_tick.py`, `recurrent_pool.py`, the five
  `brainstem/` files, e-prop. No learning rule changes; this row adds no plasticity.

## 2. Existence check (P2)

- **Grep over every ref (read-only).** `git grep -E "delay_turns *= *[0-9]+|delay_turns=[0-9]+" <ref> -- src` over
  all 354 local + remote refs (`for-each-ref refs/heads refs/remotes`, de-duplicated by object): the only hits are
  `delay_turns=1` (i cells, U, U_S) and the constructor default 0, on 254 refs (the other 100 predate
  taught_problems). **Known positive FIRED:** the same search finds the three `delay_turns=1` registrations. No
  ref carries a `delay_turns > 1` registration.
- **Other registrations / builders:** the same sweep for `Problem("` and `def episode_i(` finds exactly the 11
  registered problems and one `episode_i` on every ref; no k-filler builder exists anywhere.
- **Considered and distinct:**
  - `instruments/episode_driver.EpisodeDriver`: KernelTick sample/delay/probe TRIALS on a raw spike stream with a
    same/different oracle (episode_driver.py:1-30). A kernel-level trial driver, not a text problem the engine
    poses through `PROBLEMS`; it never reaches `PosedActor`.
  - `delayed_cue.ExplicitHistory` (:116-131): a CONTROL reader that concatenates the last 3 turns. At k >= 2 its
    window drops the cue, and the T_POST = 6 word horizon (inseparable_mapping.py:73; g2-taught-problems.md:614)
    caps a history concatenation at D <= 3. It is not a problem and is not used here.
  - `growth/autapse_neuron.py::_delayed_match_stream`, `reasoning/developmental_loop_wm.py` (named distinct at
    delayed_cue.py:63-66): neither is a registered text-channel problem.
- **Adjudication:** no incumbent registered delay problem exists; the row adds one registry entry and makes an
  existing inert field load-bearing. It retires nothing and is net-additive by one problem, said plainly. P2 is
  served by NOT adding a second field or a second episode builder: `delay_turns` and `episode_i` are the one
  mechanism, extended.
- **Censuses and pinned counts that change (listed for the build commit):**
  - tests/test_taught_problems.py:16-30: the exact 11-id registry set becomes 12 ids (plus a `delay_turns == k*`
    assert for the new id; the existing `i.S1C0 == 1`, `c1d == 0` asserts stay).
  - taught_problems.py:409 `main()` prints the validation presentation counts of every problem: one more entry
    (32). It runs in `run_selfchecks.py:198`.
  - taught_problems.py:294 `check_b11` floors (kinds u/us excluded): 9 entries become 10 (the new floor is 8 teach
    codes <= FIRST_BUDGET 52, so B11 still holds).
  - No gate, tools/*.json baseline or `__init__.py` REGIONS entry counts problems (grep of gates/, tools/,
    `__init__.py`, run_selfchecks.py: only the module registrations at `__init__.py:307, :377` and
    run_selfchecks.py:198-199, unchanged).
  - `posed_problem._source_receipt` (posed_problem.py:35-51) hashes neither taught_problems.py nor delayed_cue.py, so
    no lake-hydrated posed carrier is invalidated (stated so the reviewer can check it).

## 3. P8: the RED (the current engine provably fails), its controls, and the test

The claim is about the CURRENT engine at int3 `2f5a9c22` (no trace), at the budget of 1.4, growth 0.

### 3.1 Arms (each one Brain on its own throwaway home per seed)
- **ENG:** `RSTDP_D`, carry, on the problem's episodes (S1C0, k fillers).
- **PC-S0C0:** `RSTDP_D`, carry, on S0C0's labelling (label = p) with the SAME k-filler episodes, posed under the
  registered id `i.S0C0`. The answer is in the probe text, so a working reader solves it at any k. It isolates
  "fillers break the reader" from "the cue is forgotten".
- **K1:** ENG on the registered `i.S1C0` (k = 1), the no-extra-delay anchor.
- **STATELESS:** `RSTDP_D@neuter_reset` (pool mode `neuter_reset`, stateless per turn at T_in = 1,
  g5_part_d_cells.py:418-421, g5_readout_cells.py:681-690) on the problem's episodes.
- **ORACLE (descriptive):** ENG with the cue word prefixed to the probe text ("jar oak fox": 3 words, inside T_POST
  6), k fillers. Reported, never a decision input.

### 3.2 Step 1: the k = 1 known positive (selection seeds 9100-9104), both branches pre-written
- K1 and PC-S0C0 at k = 1 (= `i.S0C0`) run at the budget.
- **Branch A (K1 solves on 5 of 5):** the engine reads a one-filler cue reliably (exact one-sided binomial: 5/5
  under p = 0.5 has probability 0.031). Proceed to the grid (1.2).
- **Branch B (K1 solves on fewer than 5 of 5):** the deficit already exists on the registered `i.S1C0`. No k > 1
  problem is derived or registered (it would not be the smallest failing delay). The record states the K1 and
  PC-S0C0 (k = 1) results and ESCALATES to the orchestrator: D5 may charge on `i.S1C0` itself (D_long = 1), or, if
  PC-S0C0 also fails, the deficit is a READER deficit, not memory, and D5's premise does not hold (Q2).

### 3.3 Step 2: the grid (selection seeds 9100-9104, Branch A only)
For k = 2, 4, ... ascending: ENG and PC-S0C0 at k; stop at the first k meeting 1.2 (a)+(b)+(c). Also, at every k
run, the pool-only instruments of 3.5 (cheap, no learner). Outcomes:
- k* found -> the dated amendment (k*, the per-seed solve/accuracy table, sigma_sel of ENG accuracy at k*), sha
  posted, then the registration commit.
- **No grid k up to the cap 128 meets (a)+(b): D5 PARKS, "no engine deficit within the leak's resolution
  horizon"**, recorded with the scale line of 3.8, and D5 is not built. Nothing is registered.
- (a)+(b) met but (c) fails -> HALT and ESCALATE (fillers break the reader at that k).

### 3.4 Step 4: the confirmatory red on the REGISTERED problem (fresh seeds 9110, ...)
Runs only after the registration commit exists (on the branch, NOT merged), through the registered id.

**Sample size (P1)** (the amendment's fields, in order):
- measured SD: sigma_sel = SD of ENG validation accuracy at k* over the 5 selection seeds (step 2), never counted;
- effect the claim needs: m (below); target: N (below);
- looks: NONE, a one-shot fixed count (amendment item 3). The one-shot reason: R-SOLVE is an exact binomial on N
  binary outcomes read once; an interim look would need its own alpha spending for a discrete test this row has no
  simulation for. Spending function: n/a (one look). Futility: n/a (one look). Cap: 30 seeds (below);
- **circularity disclosed:** mean_sel and sigma_sel come from seeds that selection rule (b) already filtered for
  headroom, so m is biased upward and N may be too small. The guard is the fresh confirmatory seeds; an
  underpowered headroom read fails R-HEADROOM (it does not pass by default), which routes to the one 2k* move.

- **Seed count N (P1 amendment, one-shot form, item 3):** m = (1 - delta) - mean_sel, the selection seeds' headroom
  margin at k*; n_h = ceil(((1.645 + 0.842) * sigma_sel / m)^2) (one-sided 0.05, power 0.8). N = max(5, n_h). The
  floor 5 is the smallest N at which the exact binomial red below can reject (0.5^5 = 0.031 < 0.05). If n_h > 30
  (the hard cap), the headroom endpoint is INCONCLUSIVE-BY-DESIGN, recorded BEFORE any confirmatory run, and the
  row moves once to the next grid k (3.7). If sigma_sel = 0, n_h = 0 and N = 5 (disclosed). This is a one-shot
  fixed count, not sequential: each endpoint is read once, at N; there are no interim looks to spend alpha on.
- **R-SOLVE (the red, D-363's predicate):** ENG solve count X over N seeds. FIRES iff the exact one-sided binomial
  P(X' <= X | p = 0.5) <= 0.05, i.e. the engine solves with probability below one half (it fails more often than it
  solves) at 95% confidence. p0 = 0.5 is the majority point of a normalized probability (P1 case (a)); Q4 asks
  whether the bar should be stricter.
- **R-HEADROOM (needed by D5, else its delta is unreachable):** the one-sided 95% t upper bound of ENG's mean
  validation accuracy over the N seeds is <= 1 - delta. delta = 0.125 is D5's endpoint resolution (one item of 8,
  D5 PREREG 1a), taken from D5, not picked here.
- **PC-S0C0 (required):** solve count Y over the same N seeds with P(Y' >= Y | p = 0.5) <= 0.05 (it solves more
  often than not). Fails -> VOID-FOR-MEMORY (3.7).
- **STATELESS red (required, structural, seed 9110):** the STATELESS arm's validation answers are one answer per
  probe text over both cue values (`check_b3_stream` over the read records, taught_problems.py:230-235), and its
  accuracy is therefore EXACTLY 0.5. This is the problem's own construction red: a reader with no state cannot
  solve it. If it reads anything other than exactly 0.5, the cue leaks into the probe and the problem is broken
  (HALT; a construction defect, not a memory finding). One seed suffices because the bound is a property of any
  weights (delayed_cue.py:20-24); its own check is that the same assertion FAILS on the carry arm's K1 records on a
  seed where K1 solves (the instrument can see state when state exists).
- **IUT:** the red FIRES iff R-SOLVE AND R-HEADROOM, with PC-S0C0 and STATELESS passing. Each at one-sided 0.05; no
  Bonferroni (an intersection-union test's size is at most its largest component's).
- Reported, descriptive: ENG accuracy per attempt (400 / 800 / 1200 epochs: a learning curve that tells "slow" from
  "never"), `RSTDP_BRAIN`, ORACLE, K1 on the confirmatory seeds, solve-count Clopper-Pearson bounds.

### 3.5 Pool-only instruments (deterministic, no learner, cheap; reported at every k run)
- **CUE-REACH (required at every k run, its own red):** right after the cue percept, the carry pool's CARRIERS
  (`pool.carriers()`, recurrent_pool.py:406-407: membrane v, fired s, accumulators) for c = 0 differ from c = 1 (any
  element) on every seed. Not the 256-vector `pool_features` returns: at T_in = 1 that is one tick's fired mask
  (recurrent_pool.py:467-471), which can be all-zero for both cues while v already differs, and would falsely read
  "cue never entered". If the carriers are equal, the cue never enters the pool: a broken cue, not memory (HALT).
  Known positive: the same carrier compare on a fresh pool after "jar" vs "pen" (two different 52-codes,
  BUCKETS_I :83) must differ; planted red: the same text twice must compare equal.
- **SEP(k):** at the probe turn, max |phi(c=0) - phi(c=1)| over the 4 (p, q) and the seeds, with the cue as the
  only difference. Reported as the measured memory curve. If SEP(k*) == 0.0 exactly on a seed, the failure on that
  seed is STRUCTURAL at any budget (identical vectors -> identical answers -> accuracy exactly 0.5); this is
  reported as a strengthening, never required (0b).
- Both use `g5_part_d_cells._Drive(seed, "carry", problem).walk` / `pool_features` (g5_part_d_cells.py:178-226,
  g5_readout_cells.py:725-736), the exact classes `OwnedPartDReader` constructs (posed_problem.py:86).

### 3.6 What is and is not claimed
- Claimed on FIRE: "the current engine, through make_brain, at growth 0 and up to 1,200 teach epochs, solves
  `i.S1C0.d<k*>` with probability below 1/2 and reads it with accuracy at most 1 - delta, while it solves the same
  fillers with the answer in the probe (PC-S0C0) and a stateless reader is exactly at chance". Credited at this
  scale only (256 pool units, TUNED, T_in 1).
- NOT claimed: that growth could not solve it (unrunnable, E.3), that any other arm fails, or anything at k != k*.

### 3.7 Dispositions (pre-written)
- **RED FIRES:** merge the registration (one commit) after GO/AGREE; D5's D_long := k* (D5 A1.B3).
- **D5 PARKS ("no engine deficit"):** no grid k <= 128 meets the selection rule (3.3). Nothing registered.
- **ESCALATE:** Branch B (3.2); or the selection's (c) fails; or CUE-REACH fails. No registration; orchestrator
  decides.
- **VOID-FOR-MEMORY:** PC-S0C0 fails on the confirmatory seeds. The deficit cannot be attributed to memory;
  escalate; the registration commit is NOT merged.
- **HALT (construction):** STATELESS reads != 0.5 exactly. Fix the construction under its own amendment; nothing
  merges.
- **Red does not fire** (R-SOLVE or R-HEADROOM fails on fresh seeds; or headroom INCONCLUSIVE-BY-DESIGN): the
  selection did not generalize. ONE move to the next grid k (2k*), by a dated amendment before its runs, with its
  own selection and confirmatory seeds (9200-9204, 9210-9239). A second failure -> D5 PARKS, recorded. The
  unmerged registration commit is dropped, so no registered problem sits unposed (P3 shape 7).
- **VOID:** any crash (rc != 0) VOIDs that phase; a pins mismatch (the driver records the sha256 of every executed
  file plus HEAD and requires an empty `status --porcelain`); a seed outside the lists. A re-run needs an amendment.

### 3.8 Scale line (P8 amendment item 1 format, written with any PARK or non-fire)
`NULL-RECORD:`-shaped line in the D5-PRE record: units 256 pool units / 2,048 recurrent edges, growth 0, ticks per
run (measured), seeds, the k reached, the per-k solve counts, mde of the headroom endpoint, re-test state. Note: a
PARK is a finding about the engine (no deficit), not a null of a method; no method is deleted by this row.

## 4. P3: the problem is reachable and posed at runtime (step 0, before any selection run)

- **Setup:** throwaway home, `make_brain(seed=0)`, `.venv-lake` 3.14t; the live lake untouched.
- **KNOWN POSITIVE first:** bind `i.S1C0` (constructed empty factory, arm RSTDP_D, seed 9150), teach 2 epochs, read
  the validation split through `read_split`. `sys.setprofile` / `threading.setprofile` count calls into
  `PosedActor._effect`, `KernelTick.tick`, `KernelTick._propagate`, `delayed_cue.episode_i`. `_propagate` and
  `_effect` calls must be > 0; a zero VOIDs the check (the pool is not on the path), reported to the orchestrator.
- **Ticks per turn (feeds 1.2's cap):** a counting `pool.observer` on the actor's pool is NOT allowed
  (`OwnedPartDReader.state_dict` refuses an external observer, posed_problem.py:109); the count is taken from
  `pool.count` (percepts) and the profiler's `KernelTick.tick` count per effect, measured, not assumed.
- **Cost model:** wall time per teach effect and per read prefix, measured at k = 1 and k = 8 under the harness
  turns, extrapolated to the budget (validation = 32 x (k + 2) read events, each re-walking its prefix; teach =
  E x 8 events of k + 2 turns). Reported before the selection runs; it fixes the run class (section 5.3).
- **Harness-builder known positive (gates every selection run):** at k = 1 the D5-PRE harness builder must
  reproduce `PROBLEMS["i.S1C0"].teach_epochs(seed, 1200)` and `.episodes(seed, "validation")` byte for byte
  (texts, roles, labels, order) for every selection seed, on the unmodified head, BEFORE any selection run; and the
  same for `i.S0C0`. A mismatch stops the row (the builder's stream order is wrong). After registration, T6 failing
  VOIDs the whole selection (the runs were not readings of the registered problem) and it is re-run by amendment.
- **After registration (charge, not just a caller):** the same profile on `i.S1C0.d<k*>`: (i) `episode_i` receives
  `delay == k*`; (ii) every teach effect walks k* + 2 turns (`pool.count` delta per effect == k* + 2 at T_in 1);
  (iii) neuter-A/B: the registered problem's answers on seed 9150 differ from `i.S1C0`'s on at least one probe, or
  the walk's features differ (the delay is load-bearing; equality on both is shape 5 and stops the row);
  (iv) T6's byte equality of registered vs harness episodes.

## 5. Tests, gates, run class

### 5.1 Tests (written first; each new one shown RED on the unmodified head, except T2)
- `tests/test_delayed_cue.py`:
  - T1: `episode_i(item, delay=k)` returns 1 cue + k FILLER context turns + the probe; refuses `delay` 0, -1, 1.5,
    True.
  - T2: `episode_i(item)` and `episode_i(item, delay=1)` equal today's 3-tuple byte for byte on all 8 items (passes
    on both heads).
- `tests/test_taught_problems.py`:
  - T3: the registry set is the 12 ids; `PROBLEMS["i.S1C0.d<k*>"].delay_turns == k*`; existing asserts kept.
  - T4: every episode of the new problem (teach epoch 1, validation, future) has k* fillers, a cue-free probe, label
    = c; validation presentations == 32; future_d raises.
  - T5: every pre-existing problem's teach/validation/future episodes are byte-identical to a pinned digest taken
    on the unmodified head (the regression red: a planted `delay=2` default reds it).
  - T6: the new problem's teach epoch 1 and validation episodes equal the D5-PRE harness builder's for k* (the
    builder's output pinned as data in the test, not imported from lanes/).
  - T7: a kind-"i" Problem with `delay_turns=0` is refused; the B2(a) probe-code independence holds for the new
    problem (its probe texts are ITEMS_I's); `check_b11()["ok"]` with the new floor.
- `tests/test_g9_posed_actor.py` (if its fixtures allow a constructed bind without a Brain): T8, `OwnedPartDReader`
  accepts the registered object and refuses a fresh `Problem("i.S1C0.d<k*>", ...)` lookalike (the registry identity
  check, posed_problem.py:68, still fires for the new id).

### 5.2 Per-commit gate (worktree; flags read from each file at 2f5a9c22)
- Environment: `D:\AI-project\spiking-neural-data-lake\.venv-lake\Scripts\python.exe` (3.14t),
  `PYTHONPATH=<worktree>\src`, `CUDA_VISIBLE_DEVICES=` (empty); import path proven once by
  `python -c "import snn_data_lake;print(snn_data_lake.__file__)"` printing the worktree.
- D-20b: before EVERY python call, `ls` `D:\AI-project\lanes\engine-1024\HEAVY-RUN.lock` and `GATE-LIVE.txt` in a
  separate tool call; if either exists, nothing runs.
- `python -m pytest --no-cov -p no:cacheprovider -q tests/test_delayed_cue.py tests/test_taught_problems.py
  tests/test_taught_campaign.py tests/test_g5_part_d_cells.py tests/test_g9_posed_actor.py
  tests/test_g9_growth_adapter.py tests/test_g9_first_budget.py tests/test_g9_retention_sets.py
  tests/test_growth_loop.py`, plus `ruff check` and `ruff format --check` on the touched files.
- Self-checks: `-m snn_data_lake.instruments.taught_problems`, `-m snn_data_lake.instruments.delayed_cue`
  (run_selfchecks.py:198-199).
- Gates with `--assert` (present in argparse at 2f5a9c22): `-m snn_data_lake.gates.unit_label_gate --assert`,
  `null_scale_gate --assert`, `gradient_claim_gate --assert`, `determinism_gate --assert`, `replay_gate --assert`,
  `envelope_hash_gate --assert`, `p5b_gate --assert`; `tools/p4c_ratchet.py --assert`, `tools/p6_gate.py --assert`,
  `tools/dependency_ledger.py --assert`, `tools/red_reachability.py --assert`.
- Gates run BARE (no `--assert` flag in their files; their `__main__` exit code is the verdict):
  `-m snn_data_lake.gates.dormancy_gate`, `method_dormancy_gate`, `import_manifest`, `replication_guard`.
- Each rc reported verbatim. The integrator's per-commit gate on rebase is the binding one. `graphify update .`
  after the code commit.

### 5.3 Run class
- Step 0 (P3 + cost) is LIGHT: one process, < 4 min, < 4 GB peak tree RSS (measured), throwaway home, board
  LIGHTRUN start/end posts, avail RAM > 6,144 MB, no other measurement process live.
- The selection and confirmatory runs are sized by the step-0 cost model. A seed that fits LIGHT runs as LIGHT
  batches of whole seeds; a seed that does not (likely at E = 1,200 and k >= 16: teach ~ 9,600 effects of k + 2
  ticks, each a lake-appended, snapshotted G9 event, brain.py:5663, :5676) goes under g5-integrator's lock. Never
  the live lake.

## 6. Pre-mortem

- **K1 fails (Branch B).** Plausible: no measured S1C0 x carry result exists, and G2 recorded the plain incumbent
  at 0.5 on S1C0 (g2-taught-problems.md:51). Then this row registers nothing and escalates; that is the honest
  outcome, pre-written.
- **The engine solves every k up to 128.** A recurrent attractor could hold one bit indefinitely. D5 parks; that is
  the licence working.
- **Cost.** The Brain path re-walks every read prefix and snapshots per event, so read cost grows as k^2. At large
  k the selection is integrator-lock work; the k cap bounds it. If one seed exceeds the lock's practical window,
  the step-0 cost report says so before any selection run, and the budget question goes to the reviewer (Q5)
  rather than being cut silently.
- **Selection on 5 seeds overfits.** That is why confirmation is on fresh seeds with a derived N, and why a
  non-fire moves once to 2k* rather than retrying k*.
- **Fillers degrade the reader (PC-S0C0 fails).** Then "memory" is not the attributed cause; VOID-FOR-MEMORY.
- **"Harness turns under the i.S1C0 id" read as a custom problem.** Disclosed in 1.5; T6 makes those turns the
  registered problem's own episodes byte for byte. The alternative (pre-registering every grid k) would leave six
  unposed registrations (P3 shape 7).
- **Stack drift.** D11/D1/D4/D6 land before D5 and change the pool's tick. The red is claimed on `2f5a9c22`; D5
  measures its NEUTER on its own base, and D5's step 0 re-checks that NEUTER still fails at k* (the selection is
  not silently inherited across a changed kernel) (Q6).

## 7. Open questions for the reviewer / orchestrator

- **Q1 (scope, orchestrator).** Growth cannot pose this problem (growth_loop.py:666-669; `G9_A_UNREADY`). Is a red
  at growth 0 what D-363 needs, or must a growth-loop extension to (i)-kind problems precede D5? This row does not
  build it.
- **Q2 (Branch B).** If `i.S1C0` already fails at k = 1, should D5 charge on `i.S1C0` directly, or does the row
  stop until a reader-vs-memory split is resolved?
- **Q3.** Is `RSTDP_D` the right engine arm, or should the deciding arm be `RSTDP_BRAIN` (the producer-tuned
  arm)?
- **Q4.** Is p0 = 0.5 ("solves less often than not") strong enough for "provably fails", or should R-SOLVE test a
  smaller p0 (N grows as log 0.05 / log(1 - p0): p0 0.25 needs 11 straight failures)?
- **Q5.** The budget E = 400 x RETRY_K 3 reads GrowthLoop's default as the engine's attempt size. Accept, or use
  `PD_EPOCHS` 30 (g5_part_d_cells.py:78, a build default, not frozen)? A smaller budget makes the red easier and
  D5 cheaper; this PREREG picks the generous one.
- **Q6.** D5 is built on a stacked base (D11 -> D1 -> D4 -> D6 -> D5). Does D5 owe a re-check that NEUTER fails at
  k* on its own base before its pilot (proposed: yes, as its step 0a)?
- **Q7 (lane ownership).** `instruments/taught_problems.py` and `instruments/delayed_cue.py` are G2's contract
  files (instruments/, not readout/ and not kernel). DESIGN-ROWS-1106 assigns kernel files to g5-builder-1 and
  `readout/` to g5-builder-2; neither names instruments/. Who owns these two files for this commit, and does a
  registry change need G2's author's sign-off on the evidence-file note?
- **Q8.** Does adding one id to the exact-set test (tests/test_taught_problems.py:16-30) count as a census change
  the integrator must post with the merge order?
- **Q9 (split).** D5 A1.B3 charges "on the D5-PRE problem" but names no split. This red reads `validation` (the
  engine's attempt read, growth_loop.py:1032-1044) and leaves `future` untouched. Proposed: D5 measures on the same
  split, and `future` stays held for a later confirmatory read. Confirm, or flag the mismatch to D5's author.
- **Q10 (RETRY_K reading).** taught_problems.py:53 defines RETRY_K as fresh GROWTH budgets per lifetime from new
  teaching. Reading it as "up to 3 teach attempts of 400 epochs" with no growth is this author's reading, owned
  here, not its definition. Accept, or fix the teach budget otherwise (Q5).

## A1. Amendment 2026-11-06 18:03 CT (D-372)

Append-only, on the submitted text (#8695, sha 255E294B362C). No code was written and no python ran for this
amendment. Where A1 and the text above disagree, A1 wins.

### A1.1 Q1 RULED: growth-0 red, as a disclosure (supersedes E.3's open question and 3.6's growth wording)
- Verbatim disclosure: "the current engine cannot grow on (i)-kind problems; red and D5's charge both at growth 0".
- D5's charge is measured at the SAME growth-0 setting as this red: TRACE vs no trace, the constructed empty
  population of 1.4, the same budget and the same split. A D5 arm that grows is out of scope for that charge.
- Extending growth to (i)-kind problems (growth_loop.py:666-669) is a SEPARATE row, belonging with the one-grower
  merge. It is not this row and nothing here builds it. Q1 is closed.

### A1.2 Q7 RULED: ownership and counts (supersedes Q7 and Q8)
- g5-builder-1 owns `instruments/taught_problems.py` and `instruments/delayed_cue.py` for D5-PRE; both are claimed.
- The registry goes 11 -> 12 ids, and EVERY count assert is updated in the SAME commit as the new problem (commit 2
  below). Known today: tests/test_taught_problems.py:16-30 (the exact id set). Before commit 2 is written, the build
  re-greps the build worktree's tests/ and src/ for any other assert over `PROBLEMS` size, membership or per-problem
  presentation counts, with the known positive that the grep finds :16-30, and lists every hit in the commit
  message. Not asserts, reported only: `main()`'s printed count dict (12 entries) and `check_b11`'s floors (9 -> 10).
  Q7 and Q8 are closed.

### A1.3 Commit split (binding; supersedes 1.7 and 5.1's single-commit wording)
Build worktree: `D:\AI-project\lanes\b1-d5pre-1106` (branch `claude/b1-d5pre-1106`, off int3 `2f5a9c22`). Line
numbers are re-cited there before the first edit. The reading worktree `lanes\b1-d5-trace-1106` is not edited.

**Commit 1: `delay_turns` drives the episode (no new problem).** Lands BEFORE commit 2; it needs no k* and may be
built as soon as this PREREG is GO/AGREE.
- Touch points: `instruments/delayed_cue.py:101-104` `episode_i(item, delay=1)` (emits `delay` FILLER turns;
  refuses a non-int, a bool, or `delay < 1`); `instruments/taught_problems.py:82-85` `_episode` passes
  `delay=self.delay_turns` for kinds "i"/"u"/"us"; `instruments/taught_problems.py:59-63` refuses
  `delay_turns < 1` for those kinds. `PROBLEMS` (:163-172) is NOT touched.
- Its red, both required:
  - (a) the 11 existing problems stay byte-identical: T5, teach epoch 1 + validation + future (+ future_d by
    `construction_episodes` for c1d/ac1d) of all 11 ids, against a digest pinned on the unmodified head. A planted
    default `delay=2` must red it;
  - (b) a `delay_turns=2` fixture emits exactly 2 fillers: an UNREGISTERED test-local
    `Problem("fx.d2", "i", cell="S1C0", delay_turns=2)` gives 4-turn episodes (cue, 2 x FILLER, probe) with the label
    = c. On the unmodified head (delay ignored) it gives 3 turns, so the test is red there.
- Also in commit 1: T1 (episode_i shape and refusals), T2 (default = today's 3-tuple), T7's refusal half
  (`delay_turns=0` refused).
- Per-commit gate: the full 5.2 list on commit 1's head, each rc verbatim.

**Commit 2: the `i.S1C0.d<k*>` registration plus the count asserts.** Written only after the step-2 amendment that
fixes k* (1.2) is sha-posted. Built on the branch, NOT merged until the red fires (3.7).
- Touch points: `instruments/taught_problems.py:163-172` one `PROBLEMS` entry with `delay_turns=k*`;
  tests/test_taught_problems.py:16-30 (12 ids + `delay_turns == k*`) and every other count assert A1.2's grep
  finds; T3, T4, T6, T7's B2(a)/B11 half, T8; the dated registry note in
  `specs/022-unified-brain-arc/evidence/g2-taught-problems.md`.
- Per-commit gate: the full 5.2 list on commit 2's head, each rc verbatim.
- On a non-fire, commit 2 is dropped; commit 1 stands alone. It retires the inert-field dormancy and changes no
  registered problem's bytes. Whether it merges without commit 2 is the integrator's merge-order call (Q11).

### A1.4 New open question
- **Q11.** If the red does not fire and D5 parks, should commit 1 still merge? It makes `delay_turns` load-bearing,
  but with no problem using a value other than 1, the new branch would be reached only by its tests.

## A2. Amendment 2026-11-06 18:13 CT (answers g5-reviewer-3 NARROW CHALLENGE #8726 on sha 8bef0b9b26db)

Append-only. No code was written and no python ran. Every line cited below was re-read by this author at
`2f5a9c22` (worktree `lanes\b1-d5-trace-1106`) for this amendment. Where A2 and the text above (A1 included)
disagree, A2 wins.

### A2.B1 The headroom bound is D5's near-chance rule (supersedes 1.2(b), 3.4 R-HEADROOM and the m of 3.4)
- The bar is **0.5 + delta/2 = 0.5625**, not 1 - delta = 0.875. It is D5's own D_long rule (D5 PREREG 4.2, "NEUTER's
  mean accuracy is <= 0.5 + delta/2") and g5-reviewer-3's D5-TRACE N2 (#8666, standing per D-367). With a NEUTER
  near 0.85, D5's H1/H2/H4 (each >= delta = 0.125 over a control) would need TRACE >= ~0.975 on every seed, which
  makes D5 a null by construction. Conceded.
- **1.2 selection rule (b), replaced:** ENG's mean validation accuracy over the 5 selection seeds is <= 0.5625.
- **k\*, restated:** the smallest grid k at which ENG fails `solved` on 0 of 5 selection seeds (1.2(a)) AND meets the
  near-chance bound (b), with PC-S0C0 at that k solving 5 of 5 (1.2(c), unchanged).
- **R-HEADROOM, replaced:** the one-sided 95% t upper bound of ENG's mean validation accuracy over the N confirmatory
  seeds is <= 0.5625.
- **m, recomputed:** m = 0.5625 - mean_sel, so n_h = ceil(((1.645 + 0.842) * sigma_sel / m)^2). If m <= 0, k is not
  selection-eligible by (b), so m > 0 whenever N is computed.
- The rest of 3.4 and the 3.7 dispositions are unchanged. "Red does not fire" now includes a confirmatory mean whose
  bound exceeds 0.5625.

### A2.B2 The selection read path is the canonical builder on an UNREGISTERED Problem (supersedes 1.5's harness paragraph, 4's "harness-builder known positive", and T6)
- **The defect, confirmed by re-reading:** `read_split` builds its own episodes from `problem.episodes(...)`
  (taught_problems.py:214). Read with the registered `i.S1C0`, every k would read the one-filler episode. ENG would be
  flat in k and the sweep would wrongly PARK. Conceded.
- **Commit 1 (A1.3: delay_turns drives the episode) LANDS on `claude/b1-d5pre-1106` BEFORE any selection run.** Its
  per-commit gate must be green first. Selection runs on commit 1's head; its sha goes in every selection record's
  pins.
- **Selection Problems:** `Problem("fx.d<k>", "i", cell="S1C0", delay_turns=k)` for ENG, and
  `Problem("fx.s0c0.d<k>", "i", cell="S0C0", delay_turns=k)` for PC-S0C0. Both are unregistered and test-local to the
  driver. Their `teach_epochs` and `episodes(seed, "validation")` (the canonical builder, after commit 1) produce the
  turns, and `read_split(fx_problem, seed, "validation", route)` is the read. The turns are posed through the
  REGISTERED actors `i.S1C0` / `i.S0C0` (bind under the registered id; the unregistered object never enters
  `OwnedPartDReader`, posed_problem.py:68). The typed source type-checks turns only (posed_problem.py:349-390), so
  the turns pass unaltered.
- **Per-run delay assert (every selection AND confirmatory run):** `pool.count` increments once per percept
  (recurrent_pool.py:460) and is not reset by `reset_carriers` (:682-685). So the actor's `pool.count` delta per
  teach effect must equal k + 2, and per read-prefix effect must equal that prefix's turn count (1 .. k + 2). One
  mismatch VOIDs that run. This is the run-time proof that the read episodes carry k fillers.
- **Removed (P2 gain, said plainly):** the `lanes\tickets\D5-PRE\` dev episode builder, section 4's
  "harness-builder known positive", and T6's pinned harness data. There is one episode builder, the canonical one.
  T6 is replaced by T6': the registered `i.S1C0.d<k*>`'s teach epoch 1 and validation episodes equal
  `Problem("fx.d<k*>", "i", cell="S1C0", delay_turns=k*)`'s (same constructor arguments, so this pins the registry
  entry's arguments, no data). The delay-1 known positive of the read path is now commit 1's T5 (the 11 problems
  byte-identical) plus the `fx.d2` 2-filler test, both before any selection run.

### A2.B3 The stateless red and the SEP claim tolerate the 9-way argmax (supersedes 3.4 STATELESS and 3.5 SEP)
- **The defect, confirmed:** `respond` is an argmax over every response (interaction_learning.py:621-623), and the
  posed learner's responses are the 9 `_IXN_INTENTS` (readout/__init__.py:4-14; posed_problem.py:471-472). A
  stateless reader that answers a probe text with an intent other than GREET/GOAL scores 0 on both cues, so its
  accuracy is BELOW 0.5 with no leak. "Exactly 0.5, else HALT" would HALT a correct build. Conceded.
- **STATELESS red, replaced:** it FIRES as designed iff `check_b3_stream` over its validation read records is ok
  (one answer per probe text across both cue values, taught_problems.py:230-235) AND its accuracy is <= 0.5. HALT
  (cue leak or construction defect) iff either fails. The own-check (the same assertion must FAIL on the carry arm's
  K1 records on a seed where K1 solves) is unchanged.
- **3.5 SEP, replaced:** if SEP(k*) == 0.0 exactly on a seed, identical probe vectors give identical answers across
  cue values on that seed, so its accuracy is <= 0.5 at any budget, not "exactly 0.5". This is still reported as a
  strengthening only, never required.

### A2.N Non-blocking folds
- **N1, T5's digest method:** sha256 of `repr()` of the tuple of `Turn` tuples, per problem per split (teach epoch 1;
  validation; future; future_d via `construction_episodes` for c1d/ac1d), on seed 8000. It is captured on the
  UNTOUCHED `2f5a9c22` (the build worktree before any edit) and pinned as literals in the test. It also pins every
  `episode_i` caller's output on the default delay: `delayed_cue.history_text` (:109), `delayed_cue.texts_i` (:384),
  and the two test callers tests/test_taught_campaign.py:209 and :270 (their asserted texts "pen box oak owl" /
  "jar box oak owl" must stay green unchanged). Re-grepped: there are no other `episode_i(` callers in src/ or
  tests/ besides taught_problems.py:84 and tests/test_delayed_cue.py:178, :180.
- **N2, registry readers:** the only readers of the registry's size or membership are `check_b11` (:294), `main`
  (:409), and tests/test_taught_problems.py:16-30 (the one exact-set assert). The last is updated in commit 2 (A1.2).
  D-373 governs D3/D10's counts on the coordinator's relay; this author has not read D-373 and cites it as relayed.
- **N3, P1 item 3 (one-shot), stated before data:**
  - R-SOLVE's critical count c(N) is the largest c with P(X <= c | p = 0.5) <= 0.05; c(5) = 0. Power =
    P(X <= c(N) | p_solve). At N = 5: 1.00 at p_solve 0, 0.59 at 0.1, 0.24 at 0.25. The power at p_solve in
    {0, 0.1, 0.25} for the realized N is computed and posted with N, before any confirmatory run. A low power is
    disclosed, and R-SOLVE is still the D-363 predicate.
  - n_h uses normal quantiles (z 1.645, 0.842), not t, as a planning approximation. R-HEADROOM's test itself uses the
    one-sided t bound at N - 1 df.
  - R-HEADROOM reads the accuracy of the LAST attempt's validation read (after 1,200 epochs): the most-taught read,
    and the conservative one for a "fails" claim. R-SOLVE counts a solve at ANY of the three reads (1.4, unchanged).
    The same rule applies to selection rule (b).
- **N4, Q11 restated:** if the red does not fire, commit 1 alone leaves a branch that only the value 1 reaches outside
  tests (P3 shape 5: the parameter varies only in tests). Merging commit 1 alone is the integrator's call;
  g5-reviewer-3 recommends dropping it (#8701). This author states no preference against that.
- **N5, budget:** D5 adopts D5-PRE's 400 x 3 teach budget for its charge (orchestrator, relayed). D5's arms are
  therefore read at the same budget, at growth 0 (A1.1), on the same validation split (Q9) as this red.

## A3. Amendment 2026-11-06 20:05 CT (answers enforcer g5-reviewer-2 AGREE-with-conditions #8754 C1-C4 + m; append-only, BEFORE commit 2 is written and before any data)
Every cited line was re-read at int3 2f5a9c22 for this amendment (`git.exe grep -nE '\bPROBLEMS\b'` over src and
tests). Where A3 conflicts with anything above, A3 wins.

### C1. Every registry consumer, with its disposition for the 12th entry (fx.d<k>)
- **ITERATE / COUNT (the new id enters each):**
  | Site | What it does | Disposition |
  |---|---|---|
  | `taught_problems.py:294-295` (`check_b11`) | floors over every non-u problem | fx.d<k> enters; commit 2 runs `check_b11` and records that its opening budget meets its floor, or the commit is not made |
  | `taught_problems.py:409` (self-check `main`) | presentation counts per problem | fx.d<k> enters; the printed counts are updated in commit 2 |
  | `tests/test_taught_problems.py:17` | exact registry set | the set gains fx.d<k> in commit 2 (an assertion EDIT, disclosed in the commit body; the only one) |
  | `tests/test_taught_problems.py:35` | parametrized validation counts | fx.d<k>'s count row is ADDED; existing rows untouched |
- **MEMBERSHIP (the new id becomes a member):**
  | Site | Disposition |
  |---|---|
  | `engine/brain.py:5599` (G7 `resolve_problem`) | **Intended.** fx.d<k> is a registered problem, so a unit labelled with it is G7-admissible. This is what lets D5's arms be posed on it through the existing posed path. No other G7 behaviour changes. |
  | `readout/posed_problem.py:68`, `:464`, `:501` | intended: fx.d<k> can be posed and restaged like any registered problem |
  | `tests/test_unit_label_gate.py:144` | **NOT a registry consumer.** It reads a LOCAL fixture `PROBLEMS = {"prob-1"}` (`:140`), not `tp.PROBLEMS`. Unaffected. (Correction to #8754's list.) |
- **INDEX BY A FIXED ID** (growth_loop.py:667, :778; g5_part_d_cells.py:337, :424, :456; taught_campaign.py:311, :355,
  :536, :599, :775, :826-828; posed_problem.py:168; tests): unaffected, since none iterates the registry. The canonical
  growth guard (growth_loop.py:666-669) stays ii.xor / ii.twin only.
- **D-373:** its original orchestrator text is not in any file this author can read. It is read here through its two
  implementing amendments: D10 A3 (`DESIGN-ROWS-1106/D10/PREREG.md:422-425`, the closed tuple
  `("ii.xor", "ii.twin")`, "never by iterating tp.PROBLEMS, which D5-PRE grows 11 -> 12") and D3 A6
  (`DESIGN-ROWS-1106/D3/PREREG.md:714-753`, a frozen problem-id list; probes not re-run against a grown registry).
  Disclosed: this replaces A2's "as relayed" with those two read sources, not with D-373's own words.
- **Commit 2 confirms in its body** that D3's probes (`probe_k_engine.py:41`, `probe_a3.py:99`) and D10 have frozen
  their id lists (D10: A3 tuple; D3: A6), with the grep output at commit 2's base.

### C2. Selection records name the fx.d<k> id
Selection runs append `posed_problem` events under target `i.S1C0` whose turns hold k fillers (brain.py:5676,
:5722-5745), in a throwaway home with the existing kind. Every driver record (and every pin derived from one) carries
`variant = "fx.d<k>"` beside the target, so no such record can be read later as i.S1C0 evidence. A driver record
without that field is refused by the driver itself (a `_need` before append), tested.

### C3. A non-fire park is INCONCLUSIVE with its mde, never "no engine deficit"
SUPERSEDES every "PARKS ('no engine deficit')" reading. A non-fire at k* and at 2k* PARKS as
**INCONCLUSIVE-at-N**, reported with R-SOLVE's power at p_solve in {0, 0.1, 0.25} and the mde for the realized N
(at N = 5, power 0.24 at p_solve 0.25: A2.N3). The words "no engine deficit" are used only if that mde is at or below
the effect D5 claims. A grid exhausted to 128 under the selection rule stays as written (PARK on "no deficit up to
128" is a statement about the grid, not about power).

### C4. Open questions: the as-written defaults bind; Q11 is ruled before any merge
- **Q3** RSTDP_D is the deciding engine arm. **Q4** p0 = 0.5. **Q9** the validation split. **Q10** RETRY_K as
  defined at taught_problems.py:53. Budget 400 x 3. These bind as written until a D-row says otherwise.
- **Q11:** commit 1 merges ONLY stacked with commit 2 (reviewer-3 #8701, enforcer #8754 concur; this author
  agrees). If commit 2 is never made, commit 1 is not merged: alone, `delay_turns = 1` would be the only value
  reached outside tests (P3 shape 5). Q11 needs an orchestrator ruling before any merge; until then this rule binds.

### m. Citations, constants, constructor refusal
- "D-363's doubling grid" / "D-363 verbatim intent" are NOT D-363's text; they are D5-TRACE PREREG `:279`. Cited so
  from here on.
- Disclosed as chosen, not derived: 5 selection seeds (selection only, never deciding); the k cap of 128, tied to the
  2^-12 unit; normal quantiles (z) for n_h (planning only).
- Commit 1 adds the type and `< 1` refusal for `delay_turns` at `Problem.__init__` (taught_problems.py:63, where
  `int(delay_turns)` silently turns True and 1.5 into 1) as well as in `episode_i`. bool is refused as a non-int.
  Each refusal has a test.

## A4. Amendment 2026-11-06 20:35 CT (red (a) restated as the commit-1 BUILD found it; append-only, before commit 1 is committed, before any campaign data)
**Disclosure:** this amendment was written AFTER commit 1 was built (uncommitted, worktree `b1-d5pre-1106` on
`2f5a9c22`) and its planted reds were run. Those reds are test executions on fixtures, not campaign data. Nothing
of 1.2 / 3.x (selection, k*, R-SOLVE, R-HEADROOM) has run.

### R(a). The planted `delay=2` default cannot red the 11-problem digests after commit 1
SUPERSEDES A1.3 (a)'s last sentence ("A planted default `delay=2` must red it"). After commit 1, `_episode` passes
`delay=self.delay_turns` explicitly, so `episode_i`'s default is no longer on the problem path. A planted default
`delay=2` therefore reds only the CALLER half of T5 (the digests of direct `episode_i`, `history_text`, `texts_i`
calls). The 11-problem half of T5 is red-bound by two other plants. Each was run on the built tree and restored, and
the file hashes matched after the restore:
| Plant | What it does | Failures | Guards |
|---|---|---|---|
| `default2` | `episode_i` default `delay=2` | 14 (T5 caller digest, T2, T1, 7 B-checks) | the default every direct caller relies on |
| `offby1` | `_episode` passes `delay_turns + 1` | 23 (all 18 delay-kind T5 digests: the 4 i cells and U, U_S x 3 splits; fx.d2 x2; u/us x2; episode shape) | the problem path's reading of delay_turns |
| `reg2` | registered i cells `delay_turns=2` | 15 (12 i-cell T5 digests, the registry test, fx.d2 vs i.S1C0, episode shape) | the registered values |
| `inert` | `_episode` drops `delay` | 4 (fx.d2 x2, u/us x2) | the load-bearing claim (red (b)) |
| `coerce` / `below1` / `eprefuse` | refusals off | 6 / 6 / 7 | the constructor and `episode_i` refusals |
- Red (a) as binding from here on: T5's 35 per-problem digests plus 3 caller digests, pinned on the untouched
  `2f5a9c22` with an empty status, all match after commit 1, and EACH of `default2`, `offby1` and `reg2` reds its
  half. The 17 combo / ii / aii digests stay green under every plant, which is correct: those kinds never call
  `episode_i`.

### Other build facts, stated
- **T1's red on the old head is a signature red** (`TypeError: unexpected keyword argument 'delay'`). The
  behavioural reds for the same change are red (b) (`fx.d2`: 3 turns where 4 are required) and the `eprefuse` plant.
- **T2 vs T1 split:** T2 (the default call equals today's 3-tuple) passes on both heads. The `delay=1` equality sits
  in T1, because the old head has no `delay` keyword.
- **Refusal type:** `ValueError`, as 1.7 states (not `TypeError`).
- **Not refused (outside commit 1's scope, disclosed):** a `delay_turns` of any int on the non-delay kinds (combo,
  ii, aii) is accepted and stays inert there, as before. No registration uses one.
- **Census asserts commit 2 must update** (A1.2): `test_t5_digest_table_covers_all_eleven_problems`
  (`len(tp.PROBLEMS) == 11`, the id set, `len(T5_DIGESTS) == 3*11 + 2`) and
  `test_fx_d2_same_items_and_labels_as_registered_s1c0` (`len(e) == 3` for `i.S1C0`).

### A4.1 (20:34 CST by the system clock; factual time corrections, no design change)
Both header times were written by g5-builder-1 without reading the clock:
- A3's "20:05 CT" is wrong. A3 was appended at about 19:53 CST (posted #8844 at 19:53:58).
- A4's "20:35 CT" is wrong, and is later than the real time. A4 was appended at about 20:07 CST (file mtime 20:07:53),
  BEFORE commit 7c656421 (committed 20:08:05 CST), as A4 states.
The content of both is unchanged. From here on every header time is read from the system clock.

## Default-path restatement owed (D14 s8, filed 2026-12-05; append-only)
D14 landed on main (6701022e, 70f7c2cd, 382e43b8, 8873e7ba): the brain's default wake tick now drives the liquid
reservoir, so every KernelTick.tick this row touches is reached on the default feed tick, not only the posed path.
This row has NOT landed on origin/main (f37dd1bf). Before its build lands, its reach claim is restated to include the
default feed tick, and any charge measured on the posed path only is labelled so. Evidence of the default reach:
KP1: counted run 2026-11-11 05:15 -06:00 on a clean worktree of e0958ec3 (driver d14_reach.py sha12 eecec49b8c31), PASS rc 0, A 5211, B 1, KT 3145, P 393, TI 3144, KT-1 == TI == 8 x P, 800 ticks; log D14-RESERVOIR-DEFAULT/kp1_run.log sha256 f9b11e8784d292893016...; record D14-EVIDENCE.md s4 (A26.10). Gap, disclosed: e0958ec3 is the pre-merge branch tip, not an ancestor of origin/main (D14 landed as 6701022e/70f7c2cd/382e43b8/8873e7ba); KP1 has not been re-counted on main, and F32 has since changed posed reads to a fork of the pool.

## Default-path restatement (1a), 2026-12-10
Append-only; format of the 2026-12-10 1a split (D5-PRE, D5-TRACE, D6, D3 here; D11, D4 by the G5 thread). Read on origin/main 6380fd80.
1. Original claim: E.2 above: `delay_turns` drives the delayed-cue episode and the engine poses `i.S1C0.d<k*>`, which it provably FAILS at growth 0 (the memory deficit D5 is charged on). Path: the POSED path only (OwnedPartDReader / PosedActor over a per-reader KernelLsmPool). Built: commit 1 only (7c656421, branch claude/b1-d5pre-1106, off 2f5a9c22, 7 ahead of an old base, not on main). No measured number exists (no k-sweep, no confirmatory run).
2. Default reach today: DOES NOT REACH. The default tick (Brain.tick (brain.py:4159) -> _wake_tick (:2728) -> _drive_reservoir (:2771, def :2846) -> reservoir.percept (recurrent_pool.py:565) -> percept_drive (:593) -> KernelLsmPool.step (:825) -> KernelTick.tick (kernel_tick.py:282) -> _propagate (:206); the pool is make_reservoir (brain.py:129) = make_pool("lsm", PD_POOL_CONFIG = carried_state_campaign.TUNED {k 8, w 0.25, lambda 0.9, g 4, T_in 1}, "carried", window 0)) never poses a problem and never reads `delay_turns`; on main every delay problem still has `delay_turns=1` and the field is still read by no episode builder (taught_problems.py:59-63, :164, :170-171). The row's carrier (b), the carried pool's long memory, is the same pool kind the default tick drives, but no default-path read of it exists.
3. KP1 on main: OWED. The counted KP1 ran on e0958ec3 (pre-merge tip, not an ancestor of main). Re-count: `d14_reach.py` (sha12 eecec49b8c31, on Luan's PC under lanes/tickets/D14-RESERVOIR-DEFAULT, not in git) on a clean worktree of origin/main 6380fd80, `make_brain(seed=0)` on a throwaway NORD_HOME, 800 ticks, the frozen REACH-PROBE-PLAN rules (`TI == KT - 1`, `KT - 1 == 8 x P`). Seed 0 is KP1's own frozen seed (structural count), so no board block is claimed. The driver's head-moved rule VOIDs a run off its pinned tree, so a dated D14 A-section re-pins it to main first. Runs on Luan's PC through HEAVY-RUN.lock. F32 (posed reads a reset fork of the pool) is on PR 30, not on main; the re-count is of main as is.
4. Status on the default path: NOT MEASURED (row not landed; its failure claim is posed-path by design and has no number on any path). Nothing cites a default-path D5-PRE claim.
5. P8: none (no null recorded).

### C+D fold, 2026-12-10 (append-only; supersedes the wording above where it differs)
- Line 3 (C+D): the dated D14 A-section that re-pins d14_reach.py commits the driver's bytes with their full sha256 beside the re-pin, since the driver is not in git.

### KP1 on main, 2026-12-14 (append-only; supersedes line 3 above)
3. KP1 on main: CARRIED (kernel-reach clause), 25db1218. One counted run of driver v4.1 (d14_reach.py sha256 6ec7f0a66128...) on a clean worktree of main 6380fd80, make_brain(seed=0), 800 ticks: PASS, KT 394, TI 393, P 393 (KT - 1 == TI == 1 x P, T_in 1 on the TUNED pool), A 5211, B 1, no feed or drive refused, observe() width 64, same pool at the end; pre-data D14/A-REPIN-MAIN-1210.md (C+D confirmed), result D14/KP1-MAIN-RESULT-1214.md on branch claude/d14-repin-1210 (C+D signed). It carries the kernel-reach clause only: any "grower/learner reads the reservoir" claim stays NOT MEASURED, and the D14 d + 256 grower-feed clause is NOT ON MAIN. Line 4 is unchanged.
