# P9e unbuilt parts: the trial-on-copy guard, `read_held`, the S1-M adaptor, GF-W and GF-C (design DRAFT r1, pre-data, r0 + review folds in section 8, 2026-12-14)

Status: DRAFT, UNCERTIFIED, not frozen. Nothing here is built or run, and no seed is claimed. This file designs the
four parts that `PREREG-P9E-DRAFT.md` section 6 lists as "not buildable now". The P9e reading driver
(`instruments/p9e_ab.py`) refuses stage 2 until they exist.

**Where the code goes.** All of the parts plug into code that the combined head 15ee3f67 does not hold:
- `label_margin_v1`, `POSED_TEACH_CAP` / `teach_cap_for`, `PosedActor.read_held` and `reader_d1` are in
  `readout/posed_problem.py` on PR 23 (`claude/project-thread-sc86l2`).
- `join_in_transaction`, `_transaction_read` and `_hold` are in `growth/feed_readout.py` on PR 31
  (`claude/project-thread-a4e6s9`).
- `EventCodeLearner` and the T131 ladder runner `instruments/readout_contest.py` are on PR 46
  (`claude/project-thread-6ycc2d`).

So the code is built on the held landing compose tree once that tree is pushed. Everything cited below is read from
those branches. Every number in this file is either quoted with its source or marked **OWED**.

## 1. The trial-on-copy guard (decision 2)

### 1.1 What the plan fixes (quoted, PLAN-FINAL "Saved answers are protected, as an outcome rule")

- "Every change that could move a saved answer is tried on a copy at sleep first. That covers feeding, sleep
  plasticity, prune, join, re-teach and a correction's rule step."
- "If any saved answer outside the change's own declared scope reads wrong afterwards, the change is refused and
  journaled. This is the form `join_in_transaction` and G6's prune bar already use."
- Option (b), repair after sleep, is not licensed. Option (c) is the owed measurement: how often trials refuse and
  what each costs.
- Under decision 2 (N33): "a rule change may not change a saved answer that was not itself corrected"; a re-teach
  "that loses another saved answer on the copy is held and named, not applied."

### 1.2 One mechanism (P2)

`_transaction_read` and `_hold` (PR 31) already make up the guard for join and leave: read every reader's held
items on a copy before and after `stage(copy)`, lose nothing or hold, and journal a `<kind>_hold` row with a retry
key. The design generalizes those two functions. It does not add a second guard beside them.

- `trial_on_copy(kind, carriers, stage, *, scope, read_held, readers, ledger, retry_params)`. `carriers` is the
  tuple of objects the change mutates. The pool alone is not enough: feeding, plasticity, re-teach and the rule step
  mutate learners. Each carrier is deep-copied, and `stage(copies)` applies the change to the copies only.
  - Returns `("APPLY", judged)` or the hold row.
  - The live change is applied by the caller only after `APPLY`, as `join_in_transaction` does today.
- `_transaction_read` becomes the zero-scope case. `join_in_transaction` and `leave_joined_unit` call
  `trial_on_copy` with `scope = {}`. Their behaviour must stay byte-identical; that is red G-R3.
- **Loss** (unchanged from `_transaction_read`): an item read right before and wrong after (`b and not a`). Wrong
  to right is not a loss. A change of item count, or a reader missing from either read, is REFUSED before any write.
- **Declared scope**: a map `{problem_id: set(item indices)}`, fixed by the caller before the trial and recorded in
  the row. A loss is any lost item outside the scope.
  - Join, leave, prune, sleep plasticity and feeding: scope `{}`. They may not lose any saved answer.
  - Re-teach of item i of problem p: scope `{p: {i}}`.
  - A correction's rule step: scope = the corrected items, named in the rule step's own pre-data line (the plan's
    "scope defined in the same pre-data line").
- **Journal**: one `<kind>_hold` row (verdict `HOLD`, plus `lost`, `scope`, `judged`, `state_digest`, `n`).
  `HOLD+VOID` stays as today for a loss on a BLIND label. The retry key stays: a held change whose state digest is
  unchanged since its last hold is refused without a read.
- **Cost line (option (c))**: every trial journals `read_items` (before plus after) and `read_s` (wall seconds) on
  both APPLY and HOLD. That makes refusals and their cost a count on the journal, not a new instrument.

### 1.3 Wiring: "wired, not dormant" (first-live-use precondition)

- Every live call site of the six change kinds must reach `trial_on_copy`. The sites are named at build from a grep
  of the held tree. **OWED**: the site list, which is written into a module constant `GUARDED_SITES` with one row
  per kind.
- Red G-R1 is a static scan. Every call of a mutating entry point on a live path, from a fixed symbol list per
  kind, sits inside a `trial_on_copy` stage or carries a dated exemption line. A planted unguarded call reds.
- Red G-R2 (P9-R5's planted-loss control): a planted change that flips one saved answer outside its scope must be
  refused and journaled. Its twin, a change that flips only an in-scope item, must apply.

### 1.4 What is not designed here

- **A scope-limited read.** The plan names this as its own design row. A full held read per change is
  O(saved items).
- **Batched trials.** One sleep's changes are tried one after another, each against the copy the earlier ones left,
  as `join_sleep_batch` does.
- **Any repair path.** That needs a later dated line, for a single mechanism only.

## 2. `read_held`: what a "saved answer" is

The plan asks for "the held read that defines 'saved answer' (`read_held`, with recall and held-out named
honestly)".

- **Saved answer** = one item of a SOLVED posed problem's held set. The read is `PosedActor.read_held` (PR 23): cold,
  learning off, on a reset fork of the reservoir. The items are those `held_items` already reads: one bool per
  taught episode of the problem's first teach epoch. This is **recall** of taught items, and the guard protects
  only recall.
- **Held-out** probes (items never taught) are read beside it and journaled. They are never part of the protected
  set and are named `held_out`, never "retention". A held-out drop does not refuse a change. This is a judgment
  call (J-G1): protecting held-out answers would turn generalization noise into refusals.
- **SOLVED-INSTALLED** answers (P13d) are saved answers and are protected. Each is labelled with its provenance in
  the journal row, and none is counted as growth or learning (P9-R7).
- **Composite actors** read with their parts' cold answers, as `read_held(parts=)` already requires.
- **Unsolved actors** have no saved answers. Open readers still block a join (`JoinWaits`), unchanged.

## 3. S1-M adaptor: `label_margin_v1` on the T131 ladder cell

**Goal:** run the posed reader's answer rule on part B's cell with the same inputs as E.S1 (P2 honesty guard).

- **Learner.** `SpikingInteractionLearner(labels, n_in, seed=seed)`, the class the posed reader binds, with
  `stack=None` and `naca=None`, so that `reader_d1` is defined.
  - The band ratchet (`READER_BAND_FORM`, `ratchet_v1`) is applied only if the posed bind applies it to every
    `label_margin_v1` reader. **OWED**: read the bind on the held tree and copy it exactly.
- **Teach step** (`teach_one_m`). This is a copy of `PosedActor._reader_label_1a`'s `label_margin_v1` branch with
  no posed actor around it:
  - `answer = respond(x)`.
  - If `answer == y`, read the drives on `encode(x)`; the answer counts as right only when
    `drive[y] - max(other) >= m_r`.
  - If it does not count as right, call `learner.interact(x, y)`. Otherwise nothing is deposited.
  - `m_r = reader_d1(learner)` is recomputed at each rung's `n_in`, as section 1.1 of the prereg says.
  - To keep one implementation (P2), the build factors the posed branch's margin test into one helper that both
    the posed actor and the adaptor call.
- **Teach cap (P9-R11).** `teach_cap_for` counts 400 epochs times the item count, and the ladder teaches 60 epochs
  per task. So the cap cannot cut A60 or B60 as long as the adaptor counts epochs the same way. Red: a planted cap of
  59 epochs cuts B60 and must VOID S1-M's read.
- **Pin.** The adaptor's sha, `teach_one_m`'s sha and the helper's sha are recorded as S1-M's pin. They are frozen
  by a dated line before part B's candidate line (P9-R10). The pin goes in `p9e_ab`'s `arms["S1-M"]["frozen_at"]`.
- **Reds**:
  - (a) on one item set, the adaptor's step and the posed actor's step make byte-identical weight changes;
  - (b) a right answer by less than `m_r` gets a deposit, and a right answer by `m_r` or more gets none;
  - (c) the planted cap above.
- **Where it lives**: a new arm `"S1-M"` in `readout_contest.make`/`teach` on PR 46's runner, or a thin module that
  imports the runner. This is a judgment call (J-G2). The runner belongs to C and D's part B, so the adaptor adds an
  arm and touches no part B cell or bar (P9-R10's third leg).

## 4. GF-W: widening the posed reader

- `EventCodeLearner.widen(k)` exists only on E.S1 (PR 46). GF-W under the adopted reader needs the same operation
  on `SpikingInteractionLearner`: append k input lines with weight 0 on every neuron.
- It must also extend every per-line state the learner holds: eligibility traces and `rank_code`'s permutation
  domain. **OWED**: list these from the class on the held tree.
- **Reds**, copied from the T131 growth row section 4 for the new class:
  - drives on every stored percept are bit-identical before and after `widen(k)`, with the percept padded by k
    silent lines;
  - a carrier saved at width n, then widened, and the old carrier loaded: every drive on padded percepts is
    unchanged;
  - an un-widened reader is byte-identical after another reader widens;
  - after widening, `reader_d1` is recomputed and `m_r` follows it, with the one-way door intact.
- **Trigger.** GF-W widens in the same sleep transaction as the join that feeds it (growth row g1, "live rule: the
  join commit"). It goes through `trial_on_copy` with scope `{}` (section 1).
- **Blocked on.** Joins are held at `JOIN_GROWTH_LIMIT = 1024`. Readout widening (R2) is held, so `JoinWaits`
  refuses any join while a reader is open, and the NOCOIN contrast is unread. GF-W can be built and tested on
  fixtures now. Its stage 2 arm needs the join path live in dev (prereg section 5).

## 5. GF-C: not designed here

Rung C composition is "blocked on routing" in the plan, and G10 routing is not built on any branch. Its owner is
the G10 thread. This file designs nothing for it. Under the prereg's s2.5 last row, GF-C is NOT RUN, and any
adoption carries "provisional: P2 debt open for GF-C". The exposure-matching rule for picked units (prereg 2.2) stays
**OWED** to the same owner.

## 6. Reds in one list

| red | fires when |
|---|---|
| G-R1 | a live call of a guarded change kind sits outside `trial_on_copy` with no dated exemption |
| G-R2 | a planted out-of-scope loss is not refused and journaled; an in-scope-only flip is refused |
| G-R3 | `join_in_transaction` / `leave_joined_unit` rows or effects differ from today's on the join fixtures |
| G-R4 | a held-out probe changes a guard verdict, or appears in the protected set |
| G-R5 | a trial mutates a live carrier (the live state digest moves on a HOLD) |
| M-R1..3 | section 3 reds (a)-(c) |
| W-R1..4 | section 4 reds |

## 7. Judgment calls (open to reviewers)

- **J-G1.** The guard protects recall only; held-out is read and journaled, never protected.
- **J-G2.** S1-M is an added arm in part B's runner, with no change to part B's cells or bars.
- **J-G3.** The guard generalizes `_transaction_read` and `_hold` into one function. Join and leave become its
  zero-scope callers, rather than a second guard.
- **J-G4.** The cost line (option (c)) is two journal fields, not an instrument.

## 8. Review folds (r1, 2026-12-14; lenses A and B, CONFIRM WITH FOLDS). Where section 8 and sections 1-7 differ, section 8 stands.

- **A1 (scope).** The prereg's section 6 lists six rows. This file does not design two of them: the E.S1 carrier
  (`state_dict` refuses; prereg s6 row 2, owner the T131 thread) and the G11 per-form adaptors (row 6, owner G11).
- **A2 (rule step).** For a correction's rule step, `trial_on_copy` judges only the loss leg. The rule step's caller
  judges "fixes the corrected items" and "fixes held-out probes" (PLAN-FINAL lines 1982-1984) on the same copy, and
  journals them in the same row. G-R4 applies to the loss verdict only.
- **A3 (coverage).** `GUARDED_SITES` also lists `consolidate` (the P13d sleep install; the plan gates it on "a guard
  read on unplanted answers on a copy") and GF-W `widen`, each with scope `{}`.
- **B1 (verdict).** The verdict stays `HOLD+VOID` on every label, as today (feed_readout.py `_hold`). BLIND adds
  `label_void`. Section 1.2's "verdict HOLD" is withdrawn.
- **B2 (cost row).** The cost fields (`read_items`, `read_s`) and `scope` go in a separate `trial_cost` row, written
  after the verdict row. G-R3 compares join, leave and hold rows with `trial_cost` rows excluded. `read_s` is wall
  clock and is never in a digest.
- **B3 (judged set).** Zero-scope join and leave keep today's judged set: every reader bound to the pool, open ones
  included. "Saved answer = an item of a SOLVED problem" (section 2) applies to the new kinds only. This is
  judgment call J-G5.
- **B4 (signature).**
  - `trial_on_copy` takes `change_key`, which join and leave pass as `unit_id`, and a `params` digest. The retry
    key is `(kind, pool_tag, change_key, state_digest)`.
  - Learner carriers are read through the existing `held_items(..., actors=<trial registry>)` seam
    (growth_loop.py). Join and leave keep the pool-only `read_held(pool, left_units)` call.
- **B5 (composites). OWED:** `held_items` must supply each composite actor's parts' cold answers. Today it never
  passes `parts=`, so a composite reader makes the guard read raise. Until this is fixed, the guard REFUSES on a
  composite reader; it never skips one.
- **B6 (band).** The posed band is optional on a `label_margin_v1` bind. Only `pa1_band_v1` requires it. A dated
  line names S1-M's band ON or OFF before part B's candidate line, and a red checks that choice against the
  incumbent posed bind's factory. Section 3's band OWED item is replaced by this.
- **B7 (teach cap).**
  - The cap counts teach events cumulatively per actor. The ladder teaches A and then B on one learner, so the
    comparison is 120 epochs against 400, not 60 against 400.
  - `teach_cap_for` refuses unregistered problems, and the adaptor bypasses the brain door. So the cap is set by a
    dated line: 400 x (items per task) teach events per seed, counted over A and B together and enforced by the
    adaptor's own counter. On today's ladder (200 items per task) that is 80,000.
  - Reds: a cap of 59 x items cuts A60, and a cap of 119 x items cuts B60. Each must VOID S1-M. These replace
    section 3's single 59-epoch red.
- **B8 (teach step).** `teach_one_m` matches `_reader_label_1a`'s `label_margin_v1` branch:
  - It deposits unless `answer == y` and the lead is at least `m_r`.
  - It runs under an all-True neuron mask.
  - It replaces both the `teach` loop and the direct `teach_one` call in `ladder_cell`.
  - It keeps the default constructor constants (D1 = 0.2112487 on today's posed reader).
  - The runner's existing `R` arm is the same class with plain `interact`; S1-M differs from it only in this step.
- **B9 (widen).**
  - The runner's `widen_r` sets `t_post = n_in`. `t_post` enters every drive, so `widen_r` moves old drives and
    would fail W-R1.
  - GF-W's `widen(k)` therefore holds `t_post` fixed and extends every per-line state: per neuron `w`, `e`,
    `t_pre` and `n`; the learner's `n_in`; the replay ring stimuli (padded with 0.0); `_last` eligibility; the lazy
    `_syn_delta`; and an attached stack, if any.
  - With `t_post` fixed, D1 does not change. W-R4 becomes "`m_r` is unchanged after widen, and the bind's
    `m_r == reader_d1` check still passes".
  - Added red, from T131 s4: a replay of a pre-widen item replays its padded percept, never one drawn through the
    widened pool.
  - `rank_code` keeps old ranks under a stable sort only for percept values >= 0. **OWED**: a red on a negative
    feature.
