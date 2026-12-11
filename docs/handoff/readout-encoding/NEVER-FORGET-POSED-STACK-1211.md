# Never-forget on real posed problems: the incumbent label learner, with and without the default stack (2026-12-11)

Owner: T131 thread. The coordinator passed this on from G5's finding (PR 25 35d8a7a3,
tests/test_label_neuron_stabilize_no_forget.py). Status: **fixture measurement + design row DRAFT r0 for reviewers A
and B. UNCERTIFIED. Nothing live changed.**

## 1. What was measured

- **Learner:** `taught_problems.canonical_incumbent(seed)`, the class the live brain builds plus the
  PlasticityRuleStack that Brain.__init__ attaches. "No stack" = the same learner with `stack = None`.
- **Teaching path:** the taught-problem `Reader` (learn_turn on the probe text), as G2 teaches.
- **Procedure:** teach P1 until it is solved on its validation split at `STABLE` consecutive epoch ends (at most 40
  epochs). Then teach P2 for 1,200 teaching events. Read P1's validation split at 0, 60, 150, 300, 600 and 1,200
  events.
- **P1:** the only posed problems the incumbent solves on these seeds, `ac1d` and `i.S0C0` (a solve scan over all 11
  problems, 20 epochs, seed 8000).
- **P2:** every other posed problem, with its answers as built (GOAL/GREET, the same labels as P1) or mapped to new
  intents (GREET to INTEROCEPT, GOAL to MEMORY).
- **Seeds:** 8000 and 8900, taught_problems' own dev and exposed self-check seeds. These are fixture seeds, no board
  block, disclosed. Cloud platform.
- **Clean pairs only:** with this reader (last turn only), i.S1C0, i.S0C1, i.S1C1, U and U_S teach i.S0C0's
  validation probe texts with other labels (2 to 4 of 4 texts). That is a correction, not forgetting, so those 5 pairs
  are left out. Every other pair shares no probe text with P1's validation split (overlap.py.txt). This gives 15 clean
  pairs per seed, 30 per condition.
- Scripts and rows: never-forget/ (repro.py.txt, ablate.py.txt, overlap.py.txt, r_*.json, a_*.json).

## 2. Result (30 clean pairs per condition; "kept" = P1 still solved after 1,200 P2 events)

| P2 labels | default stack | no stack |
|---|---|---|
| same as P1 (GOAL/GREET) | **kept 0 of 30** (first loss at 60-600 events; 21 of 30 by 150) | kept 30 of 30 |
| new intents | kept 30 of 30 | **kept 8 of 30** (first loss at 300-1,200) |

**The finding holds on real posed problems, in both directions:**
1. **With the live default stack, teaching any other posed problem loses a solved posed problem.** This happens even
   though the two problems share no probe text and use the same two answers. Accuracy falls to 0.0 (below chance),
   so P1's items are answered with the other label. [Corrected in §6.2: they are answered with never-taught labels.]
2. **With no stack, teaching new labels on the shared lines loses it,** as G5's fixture showed.

**G5's red "the stack must not ADD forgetting" is false on real posed problems.** With the same labels, the stack is
what loses them.

## 3. Which part of the stack (ablation; 5 pairs x 2 seeds, same labels, P1 accuracy after 1,200 events)

| stack variant | P1 accuracy (10 runs) |
|---|---|
| full (live default) | 0.0 on 10 of 10 |
| E/I trim only | 0.0 on 10 of 10 |
| full minus metaplastic gate | 0.0 on 10 of 10 |
| full minus Benna-Fusi consolidation | 0.0 on 10 of 10 |
| base homeostatic sandwich only (ei, meta, consolidation off) | 0.5 on 10 of 10 |
| metaplastic gate only (+ base) | 0.5 on 10 of 10 |
| full minus E/I trim | 1.0 on 7, 0.5 on 3 |
| consolidation only (+ base) | 1.0 on 7, 0.5 on 3 |
| no stack at all | 1.0 on 10 of 10 |

Reading (author's, for A and B):
- The **E/I trim** (`_EIBalance`) drives the loss to 0.0 whatever else is on.
- The **base homeostatic sandwich** alone loses P1 to 0.5 (one answer for everything).
- **Benna-Fusi consolidation** holds against the base sandwich on ac1d, but not on i.S0C0.
- Under the rank code every input line carries a spike on every presentation. A row rewrite after a deposit therefore
  touches every line of that label neuron, including the lines that carried P1. G10's ruled rule "a row rewrite
  touches only the lines the deposit touched" cannot bite under this code, because every line is touched.

## 4. Design row DRAFT r0: never-forget for the posed-problem label learner

**Goal:** a solved posed problem stays solved while other problems are taught, with the same labels or new ones.
Decision 2 (settled) applies to every candidate: a change that loses a saved answer on a copy is refused, so each
candidate is also measured with that per-change check on, counting refusals and whether P2 still gets learned.

**Candidates (none built):**
- **C1 (stack repair, same labels):** remove the E/I trim and the base scaling from the label-neuron rows on the
  posed path, and keep consolidation. Measured above as "consolidation only": 7 of 10 kept, not enough alone.
- **C2 (row rewrites bounded by the deposit):** scale each line's post-deposit rewrite by that line's share of the
  deposit, so lines that carried other problems move in proportion. Under the rank code this is the closest form of
  G10's rule. Needs its own fixture look.
- **C3 (new labels):** do not rely on the stack for new labels on shared lines. This is the T131 three-task result for
  the posed reader too: new labels need their own lines. It ties to growth row g1 (T131) and the G3 grown-unit path.
  This row only records that the no-stack learner loses 22 of 30 here.
- **Backstop:** the per-change copy check (Decision 2). Alone it turns each loss into a refusal. The row counts
  refusals so that "never forgets" is not bought by "never learns P2".

**Co-primaries for any candidate:** (i) zero solved P1 lost over every clean pair and both label conditions; (ii)
every P2 that the no-stack learner solves is still solved. Report-only: refusals under the per-change check.

**Reds (built, tests/test_posed_problem_stack_no_forget.py, seed 8000, ac1d then c1d, about 2 s):**
- no stack, same labels: kept (pass).
- default stack, same labels: kept (**strict xfail**, the finding).
- no stack, new labels: kept (**strict xfail**, the finding).
- default stack, new labels: kept (pass).

A fix turns the two xfails to passes without breaking the two passes.

**Seeds for the judged read:** a board block, to be claimed by the coordinator; never 8000 or 8900.

**Not decided here:** any change to the live stack. Changing a live default is Luan's own yes.

## 5. Limits

Two fixture seeds and two solvable P1 problems. The incumbent solves few posed problems (2 of 11 here), so "saved
answers" on the posed path are few today. The read is cloud platform only. Same-label loss is shown only for P2
problems that share no probe text with P1.

## 6. Dated additions, 2026-12-11 ~10:30Z (A and B's asks before the pre-data note; relayed by the coordinator)

A and B agree with the reading **as a dev finding**: 2 seeds, one of them exposed (8900). Before the pre-data note, A
asked for a self-teach sham and an instrument check. Both are below. Scripts and rows: never-forget/inst_sham.py.txt,
s_8000.json, s_8900.json, restrict.py.txt, restrict_*.json. Same fixture seeds, cloud.

### 6.1 Self-teach sham (default stack, and no stack)

After the stable solve of P1, the sham keeps teaching P1 for 1,200 events instead of teaching a P2. There are two
shams: P1's own teach stream continued (SHAM_P1), and P1's items in a fresh order stream (SHAM_REORDER, stream seed+1).
The sham is the same procedure as the pairs in every other respect.

| P1 | seed | default stack, SHAM_P1 | default stack, SHAM_REORDER | no stack, both shams |
|---|---|---|---|---|
| ac1d | 8000, 8900 | 1.0, 1.0 | 1.0, 1.0 | 1.0 |
| i.S0C0 | 8000, 8900 | 1.0, 1.0 | 1.0, 1.0 | 1.0 |

**P1 is kept in 8 of 8 sham runs under the default stack.** 1,200 events of learning on the same lines and labels do
not lose P1 when the events are P1's own. So the loss is **interference from P2's teaching, not drift** of the stack
over time. A's alternative (drift) is ruled out on these seeds.

### 6.2 Instrument check, and why the score is exactly 0.0

- **Event 0, same process:** P1 reads as solved (accuracy 1.0, `solved` True) at event 0 in every pair run of §2 (the
  first point of each curve in r_*.json), and in every run of 6.1. The read before P2 and the read after P2 use the
  same `read_split` call on the same learner object.
- **What the 0.0 runs answer:** the learner has 9 response neurons (the brain's intents), and only GOAL and GREET are
  ever taught here. In every same-label default-stack run that scored 0.0, **every P1 probe was answered with a label
  that was never taught** (SAFETY, INTEROCEPT, MEMORY, EXPLORE, ARM, CONSCIOUS). None was a GOAL/GREET flip. An
  answer outside {GOAL, GREET} is wrong for every probe, so accuracy is exactly 0.0. The 0.5 runs in §2 and §3 answer
  one taught label for everything.
- **Restricted read** (argmax over the GOAL and GREET neurons only), same-label default stack, 4 pairs x 2 seeds:

  | | P1 accuracy, restricted | mean GOAL/GREET drive on P1 probes | max untaught drive |
  |---|---|---|---|
  | before P2 | 1.0 on 8 of 8 | 2.0-2.7 | about 1.2 |
  | after 1,200 P2 events | 0.5 on 7 of 8, 0.625 on 1 | 0.48-0.68 | 0.85-1.05 |

  So two things happen at once. The GOAL/GREET neurons lose P1's separation (a restricted read falls to chance), and
  their drive falls below the never-taught neurons, which then win every probe. **Correction to §2 item 1:** "P1's
  items are answered with the other label" is wrong. They are answered with never-taught labels. The finding itself
  stands.
- **Mechanism (author's reading, from the code):** the E/I trim and the base scaling are multiplicative on the whole
  weight row of the neuron that was just deposited to (plasticity_rule_stack.py `_EIBalance.apply`,
  homeostatic_plasticity_stack.py `_HomeostaticScaling`). Every P2 deposit on GOAL or GREET shrinks the whole row, so
  P1's component decays geometrically, while P2's fresh deposits keep being added. Untaught rows are never deposited
  to, so they never shrink. P1's own teaching (the sham) re-deposits P1's component, which is why the sham keeps it.

### 6.3 Shared-probe pairs, reported separately

The 5 pairs per seed whose P2 teaches P1's validation probe texts with other labels (P1 = i.S0C0; P2 = i.S1C0,
i.S0C1, i.S1C1, U, U_S; overlap.py.txt) are **corrections, expected to move**. They are not counted as forgetting or as
keeping. Here they read 0.25-0.5 under both the default stack and no stack. In the judged read they are reported
in their own table.

**Exclusion rule, written before any judged data:** on each seed, for each (P1, P2), compute from the generators the
set of P1 validation-split probe texts (the last-turn text the Reader routes) that also appear in P2's teach split with
a different label. If that set is non-empty, the pair is a **correction pair**: reported separately, never counted in
a bar. Otherwise it is a **clean pair** and counts. The rule is computed before any teaching (overlap.py.txt, per
seed), and the pair lists are written into the run's first row.

### 6.4 Dated line: G10's touched-lines rule under the rank code

**2026-12-11. Under the incumbent's rank code, every input line spikes on every presentation, so every deposit
touches every line of the deposited neuron's row. G10's ruled rule ("a row rewrite touches only the lines the deposit
touched") therefore protects nothing on this learner.** A protection that is meant to bite here must be defined by
something other than "touched" (see C2's share in the pre-data r0).

### 6.5 Live note

This is the stack that `Brain.__init__` attaches to the live interaction learner (brain.py:491-510;
`canonical_incumbent` builds the same learner and stack, and taught_campaign's B8 twin proves them equal). It is the
same hazard as the Dec 5 finding (G5, PR 25). As the coordinator relays it, the scan at that time found that **nothing
live held posed problems**, so no live answer is known to have been lost. Nothing live was changed. Changing the live
stack is Luan's own yes, and on the current rule it proceeds on the reviewers' recommendation and is reported.

### 6.6 What follows

The pre-data r0 for the judged read is NEVER-FORGET-POSED-PREDATA-R0-1211.md (arms, bars, C2's share, seed sizing),
for A and B to freeze.
