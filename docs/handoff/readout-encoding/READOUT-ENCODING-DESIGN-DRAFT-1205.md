# How pool-fed learners read the reservoir: design note for the readout encoding row (DRAFT r1, 2026-12-05)

Status: DRAFT for debate by reviewers C and D. Docs only. UNCERTIFIED, not to merge. Nothing here is built, no seed
is spent, no run was made for this note, and no pinned default path changes. Branch claude/project-thread-6ycc2d, off
the landing branch claude/project-thread-1sesx2 at fae307ec (PR 18). The row has no id yet (section 10, Q9).

**r1: section 12 holds the reviewers' joint decision of 17:49Z and says which earlier lines it replaces. The contest
text to be frozen is `CONTEST-TEXT-DRAFT-1205.md` beside this file; it governs the contest where the two differ.**

How to read the tags: **[measured]** is a number from a recorded run, with its file; **[code]** is read from the code
on this branch (or the named branch) with no run; **[reported]** is a census fact another thread sent through the
coordinator that I did not re-derive; **[estimate]** is my arithmetic, not a result.

Scope: learners fed by the reservoir pool ("pool-fed"). The 52-line text learner and the live chat learner are taken in
for ONE shared design question only (section 5, ruled by reviewers A and B at 17:39Z); nothing of theirs changes here.

## 0. Summary and recommendation

The pool reader re-encodes a 0/1 fired mask as a rank order. With 0/1 values the order is almost all ties, the ties
fall back to line index, and the kernel then sits on the last two dozen silent lines by index, at any width.

Recommendation: stop re-encoding. The pool's own spikes are the spike train (**event code**, name `event.v1`): a line
that fired in the percept emits one input spike at its own tick, a silent line emits nothing, and the label neuron
reads those spikes with the same kernel and learns with the same three-factor rule. Every active line is read, the
read window is the active set (it grows with width), equal inputs get equal times so no tie exists to break, a new
line with weight 0 changes no old drive, and the cost per read follows the number of spikes, not the width. It is the
smallest candidate: it removes a step and adds none. It is opt-in per learner, recorded in every carrier, and a learner
never changes encoding after birth.

It changes every answer of a pool-fed reader at 256, so every pinned result of such a reader stays a result "under
`rank.v1`" and gains a limit line (section 8). Whether `event.v1` solves what `rank.v1` solves today is not known; the
dev contest in section 6 is written to find out, with bars fixed before any run.

## 1. As-built facts

### 1.1 The mechanism [code]

- One function orders every reader: `sensorimotor/rank_order_coding.py:23` `rank_code(x)` sorts indices by value,
  descending, with Python's stable sort. Equal values keep index order: among ties the LOWEST index gets the earliest
  rank and the HIGHEST index the latest.
- `readout/interaction_learning.py` `SpikingInteractionLearner.encode` (about :462) is `rank_code(stimulus)`;
  `_psp(dt)` (:470) is `exp(-dt / tau)` for dt > 0 and exactly 0.0 otherwise; `_drive` (:475) is
  `sum_i w[i] * _psp(t_post - rank_i)`; `t_post` defaults to `n_in` (:404), tau to 8.0.
- The pool reader is built by `instruments/g5_part_d_cells.py:261` `_learner(labels, n_in, seed)` =
  `SpikingInteractionLearner(list(labels), n_in, seed=seed)`: defaults, so t_post = n_in = 256, tau 8, lr 0.06. The
  posed reader uses it at `readout/posed_problem.py:103` (`cells._learner(self.labels, cells.PD_H, self.seed)`,
  PD_H = 256) and reads `cells.pool_features(pool, text, feed=feed)` at about :669.
- `instruments/g5_readout_cells.py:725` `pool_features` returns `pool.percept(x)`, the mean activity over T_in ticks
  (`reservoir/recurrent_pool.py:458-471`). The Part D pool config is `carried_state_campaign.TUNED` with
  `"T_in": 1` (:110), so the feature vector is the fired mask of one tick: every value is exactly 0.0 or 1.0.

### 1.2 What that does to the read [code, arithmetic]

With F lines firing out of n: the firing lines take ranks 0..F-1 and the silent lines ranks F..n-1, each group in
index order. A silent line with j silent lines of HIGHER index has rank n-1-j, so its kernel is `exp(-(1+j)/8)`,
whatever n and F are. A firing line has rank below F and kernel at most `exp(-(n-F)/8)`, about 6e-13 at n = 256,
F = 31. So:

- A firing line is read only through the silent lines it displaces; its own weight is invisible.
- The kernel mass sits on the highest-index silent lines: the total is `1/(e^(1/8) - 1)` = 7.51, 95.0% of it in the
  last 24 slots and 98.2% in the last 32, at every width. With equal weights the effective line count
  (sum c)^2 / sum c^2 is 16.0.
- Pinning t_post at 256 while n grows gives every rank at or past 256 a kernel of exactly 0.

### 1.3 The measured diagnostics [measured]

PR 33, branch claude/project-thread-mk8trc, commit cd4a1ec5: `docs/handoff/phase-b/widening/RESULT-1205.md` and
`diag_47400-47404.json`, frozen text `PLACEMENT-TEST-AND-DIAGNOSTICS-1205.md` at 82cd7797. Fixture seeds 47400-47404;
widths 256 / 1,024 / 2,048 are concatenated-pool stand-ins, not grown pools.

| reading | 256 | 1,024 | 2,048 |
|---|---|---|---|
| share of feature values exactly 0 or 1 | 1.0 | 1.0 | 1.0 |
| median nonzero features F | 28-31 | 112-118 | 229-237 |
| items whose 50 latest ranks are exactly the 50 highest-index silent lines | 100% | 100% | 100% |
| lines carrying 95% of the winning drive, before / after teaching | 24-25 / 12-13 | 24-25 / 12-13 | 24-25 / 12-13 |
| effective line count after teaching | 7.8-9.1 (all widths) | | |
| answers changed (of 200) by zeroing weights outside the last 32 ranks, per seed | 0, 0, 0, 0, 2 | 0, 0, 0, 3, 0 | 0, 1, 0, 0, 0 |

The arithmetic of 1.2 predicts the "before teaching" row (24 slots hold 95%) from the code alone; the run agrees.

One joined-block placement attempt (seeds 47410-47419) failed its reachable bar: k = 4 mean 0.773, k = 32 mean 0.665,
controls about 0.51. Per its frozen text it is a motivating case only: not evidence about joins, and not evidence for
or against any candidate below.

Related [measured], PR 30 `specs/022-unified-brain-arc/evidence/join-readout-width-probe-1205.md` (dev seed 9000):
three face-value widening rules for this learner were tried (L, K, S); none is both neutral and learnable. PR 29
R1.19 records the same: "every form tried so far has a side effect".

Related [measured, report-only, logged 2026-12-06 as relayed by the coordinator], G10 rung C, PR 28 4b63ddb3. This is
recorded as a known behaviour of the rank code, not as an encoding limit, and it changes nothing in this row: "Under
the frozen recency rank code, a part unit fitted with its words at ranks 2-3 (part first) did not fire when unseen
words occupied ranks 0-1 (0 of 4 on held-out, 4 of 5 pairs). A part unit at ranks 0-1 (part last) carried (4 of 4)."

## 2. Census of readers built on this learner

Every construction of `SpikingInteractionLearner` under `src/` on the landing branch was listed by grep, and the same
grep was run on the head of each open draft branch named below; no branch adds a construction the landing branch
lacks, except PR 33's dormant `readout/block_rank.py` `PlacementLearner` [code].

### 2.1 Pool-fed (in scope)

| reader | where | n_in | t_post | tau | features | status |
|---|---|---|---|---|---|---|
| posed reader (the Brain's posed path; G3 C16, G9, G10's real binding ride it) | `posed_problem.py:103` | 256 | 256.0 | 8 | pool mask, binary | defect of section 1 applies [code + measured] |
| G5 label arms on pool paths: RSTDP_D, NOTUNE, BRAIN, PRODNEUTER, BYPASS, SHUF, @reset, @neuter_carry, @neuter_reset | `g5_part_d_cells.py:261-272` | path width, 256 | 256.0 | 8 | pool mask, binary | same learner, same defect [code]; G5 measured 29-62 of 256 active on fixture 261003 [reported] |
| G5 PD-P1 readout cell | `g5_readout_cells.py:663` | 256 | 256.0 | 8 | pool mask, binary | same [code] |
| G5 EXPANSION_H and EXPANSION_H_TEXTS | `g5_part_d_cells.py:194` takes only `.features` of G2's expansion and feeds `_learner` | 256 | 256.0 | 8 | graded, relu of a median-centred drive, so about half exact zeros | not pool-fed, but the SAME reader: with t_post 256 the kernel sits on the smallest values, which are the tied zeros in index order [code]. Needs the diagnostic (owed, 9.2) |

### 2.2 Not pool-fed (out of build scope; listed so nobody has to ask)

| reader | where | n_in | t_post | features | note |
|---|---|---|---|---|---|
| live chat learner | `engine/live_brain.py:148` | 52 | 6 | hashed word lines, graded by word position | the case the code was designed for |
| text learner (`canonical_incumbent`): G2 taught campaign's incumbent, G3 arm path, G4 O1 cells, G10 TeachArm and generation_twin | `readout/taught_problems.py:508` | 52 | 6 | same as chat | section 5 (shared tie question) |
| taught campaign's frozen front ends (`presized_expansion`, `ngsnn_expansion`) | `instruments/taught_campaign.py:83-85` via `canonical_incumbent(n_in=h)` | H = 64 | 6 | graded relu of a random expansion (presized), LIF rates (ngsnn) | NOT pool-fed (the coordinator's brief had it at pool width; the 256-wide use is G5's EXPANSION_H above, which does not use this reader). Reads only ranks 0-5, the six largest values; no index tie unless fewer than six lines are positive. The window is six at any H. Diagnostic owed (9.2) [code] |
| R2 sleep twin, capacity certificate, inseparable mapping, language self build, naca and stack self-checks | `engine/brain.py:6153`, `growth/capacity_certificate.py:279`, others | 52 or small | 6 or default | text or synthetic | copies of the chat or text learner, or module self-checks |
| grown units on the posed path (`segment_psp`, `t_post_g`) | `posed_problem.py:667` | reads text ranks (`ip.ranks`, 52 lines), not the pool | window 12, t_post_g 13 [reported] | their output enters the pool as feed | their tie behaviour belongs to section 5's owed row |

### 2.3 Reported untouched, confirmed

- CI1 v1 and the CI-IN readout: `instruments/ci_in_readout.py` on PR 17's branch contains no
  `SpikingInteractionLearner` (grep count 0) [code]; it is an online ridge readout on float features with no t_post
  [reported]. CI1 v1 scores the grower's model on the frame, and no reservoir output reaches a scored learner
  [reported, PR 29 R1.21].
- PR 17's widening probe is r5's whole-recording probe over graded segment means, not this learner [reported; the
  grep above agrees].
- Join rung 5a and D3's E1 read pool-level streams (memory capacity, ridge readouts) and do not build this learner
  [code: no construction on PR 31 or PR 34 beyond the landing branch's].

## 3. Requirements

Each is written so a test can fail it.

- **R1 Every line readable.** For every line there is an input on which that line's weight changes the drive by more
  than float noise. Red today: a firing line's kernel is about 6e-13.
- **R2 The read window grows with width.** The number of lines carrying 95% of the winning drive grows in proportion
  to the active count. Red today: 12-13 at 256, 1,024 and 2,048.
- **R3 No answer depends on line numbering.** Stated generally so it can extend to the text and chat learners:
  *relabel the input lines in any order, carrying each line's weight with it, and every drive is unchanged, exactly.*
  Two consequences: lines with equal input get equal spike times, and a line with no input emits no spike (an empty
  slot stays empty; it is never filled from silent lines). Red today: permuting lines changes the drives.
- **R4 Neutral under widening.** Adding lines with weight 0 leaves every existing drive byte-identical, whatever the
  new lines carry. Red today: PR 30's rules L and K.
- **R5 The local three-factor rule is kept.** `w[i] += lr * d * e[i]`, eligibility from the pre spike and the post
  spike of that synapse alone, reward as the third factor. No gradient, no least squares.
- **R6 Cost follows spikes.** Work per read and per deposit is proportional to the number of input spikes, and it can
  be vectorised. Red today: a sort over n plus a loop over n per neuron, to read about 24 lines.
- **R7 Never forget at the switch** (hard, from Luan's goal). A learner that solved a problem keeps answering it
  byte-identically after any encoding is added, made default or retired as a birth option.

Scale (Luan: millions to billions of neurons). At n lines with a fraction a active, `rank.v1` costs O(n log n) per
read and still reads about 24 lines; anything whose window is a constant, or whose tie rule names an index, gets worse
as n grows. A code whose work and whose information both scale with a*n is the only kind that survives. Ceiling named,
not solved here: a dense weight row of n floats per label neuron is itself a limit at 10^9 lines; sparse fan-in for
label neurons is its own later row.

## 4. Candidates

"At 256" means the effect on every pinned number of a pool-fed reader at today's width.

| | candidate | R1 | R2 | R3 | R4 | R5 | R6 | at 256 |
|---|---|---|---|---|---|---|---|---|
| A | rank code, tau = n/32, t_post = n | no | yes | no | no | yes | no | byte-identical (256/32 = 8.0 exactly) |
| C | rank code, early t_post | no | no | no | no | yes | no | every answer changes |
| D | graded features from more than one tick per percept, rank code kept | no | no | no | no | yes | no | every answer AND every pool feature and fingerprint changes |
| G | rank code with ties broken by a per-line hash instead of the index | no | no | no | no | yes | no | every answer changes |
| V | dense rank: tied lines share one time, silent lines spike last | yes | yes | yes | binary only | yes | no | every answer changes |
| **E** | **event code `event.v1`: the pool's own spikes; silent lines emit nothing** | yes | yes | yes | yes | yes | yes | every answer changes |
| E+b | E plus one declared bias line | yes | yes | yes | yes | yes | yes | every answer changes |

All R-columns are [code] reasoning, not results; section 6 measures them.

**A. tau and t_post scaled with width.** The window widens (95% of the mass in 0.094 n slots) but stays on the tied
silent tail in index order, so R3 fails, firing lines stay invisible (R1), and adding a line moves every rank and tau
(R4). Its one virtue is that nothing changes at 256. It cannot repair the reader that exists today.

**C. An early t_post** (the chat learner's choice). With 0/1 values the first ranks are the firing lines in index
order, so a t_post of k reads the k lowest-index firing lines. Fixed window, index ties.

**D. More than one tick per percept.** Values become multiples of 1/T_in. The silent majority is still one tie, and
with t_post = n the kernel still sits on it. It is also not an encoding change: it changes the pool's dynamics, every
feature, every pool fingerprint, and what PR 29 R1.17 says about recurrence on one-turn problems. It belongs to a pool
configuration row. E is defined so that row can use it later (4.1).

**G. Hashed tie-break.** Removes the dependence on index order by replacing it with dependence on a hash; the window
is still two dozen arbitrary lines.

**V. Dense rank.** For 0/1 inputs this is E plus a term for silent lines (they all spike one slot later). It satisfies
R3, but silent lines cost O(n) per read and per deposit, and with graded inputs a new line can insert a new level and
shift later ranks (R4). E is V with the silent spikes removed.

### 4.1 E, the event code, defined

- **Input.** For a percept of T_in ticks, the set of (line i, tick s) at which the pool fired, s in 0..T_in-1. First
  cut: T_in = 1 only, so line i has one spike at tick 0 exactly when its feature is 1.0. A feature that is not
  exactly 0.0 or 1.0 is REFUSED by name; nothing is rounded.
- **Read.** t_post = T_in (the label neuron fires on the tick after the percept ends; today's rule "t_post = length
  of the input time axis" is kept, and the axis is the percept's ticks instead of a rank axis as long as the width).
  Drive = sum over spikes of `w[i] * PSP(t_post - s)`, PSP and tau = 8 unchanged. At T_in = 1 every spike has the
  same kernel c = exp(-1/8) = 0.8825.
- **Learn.** Unchanged calls into `RSTDPNeuron`: `pre_spike(i, s)` for each spike, `post_spike(t_post)`,
  `reward(d)`. A silent line keeps `t_pre None`, gets eligibility 0 and its weight does not move. So
  `w[i] += lr * d * c` on active lines only.
- **Exactness.** The drive is defined as the correctly rounded sum of its terms (`math.fsum` today). A correctly
  rounded sum does not depend on the order of its terms and is unchanged by terms equal to 0.0, which is what makes R3
  and R4 exact properties and not near-misses. At scale the named path is fixed-point weights with integer sums
  (exact, associative, vectorisable; the kernel pool already runs fixed-point); that is its own row.
- **Widening.** Append lines with weight 0, eligibility 0, `t_pre None`. No old term changes; the new terms are 0.0.
- **Cost.** A read multiplies F weights per label neuron, not n. A deposit writes F weights. `_record_synapse_delta`
  already offers only lines whose spike time is not None (`pre_fired`, about :604); under `rank.v1` that is all n
  lines on every deposit, under E it is the lines that fired [code].
- **Where it lives.** An `encoding=` argument on the learner, default `"rank.v1"`, byte-identical when absent.
  `rank_code` is not edited (the chat learner, the text learner and `RankOrderMatcher` share it). Estimated size:
  under 40 lines in `encode`, `_drive`, `_deposit` plus the carrier field of section 7.
- **What is given up, said plainly.** (i) Rank order's invariance to a monotonic gain on the input; a 0/1 mask has no
  gain, so nothing is lost at T_in = 1. (ii) Reading silence: under E a neuron sees which lines fired, not which were
  silent. For 0/1 inputs the two differ by one constant per neuron (sum of its weights), which is what the bias line
  of E+b supplies if the contest shows it matters. (iii) Timing among lines within a percept: at T_in = 1 the pool
  has none to give.
- **Graded inputs** (G5's EXPANSION_H, any T_in above 1) are outside `event.v1`. They stay on `rank.v1` with a limit
  line until a dated line defines their spike times.

### 4.2 E+b, one declared bias line

One extra input per learner that spikes on every percept at tick 0. Its weight is learned by the same rule. It is
declared in the carrier (`bias: true`), stored apart from the pool lines so widening never moves it, and named, so a
retention rule can protect or exempt it on purpose. It is the candidate reviewers A and B asked to see: "one declared
bias line in place of accidental ties" (section 5).

### 4.3 What I read

- Thorpe, Delorme and VanRullen, "Spike-based strategies for rapid processing" (2001), as cited by the repo's own
  `rank_order_coding.py`: rank order is defined for distinct activations; it gives no rule for ties.
- "Analyzing time-to-first-spike coding schemes: a theoretical approach" (Frontiers in Neuroscience 2022,
  PMC9548614), read through a summary: it compares rank-order coding (all M inputs fire, order matters), N-of-M
  (only the first N spikes pass, order ignored) and ranked N-of-M. For the N-of-M family discriminability grows
  without bound as inputs are added (about sqrt(M)); for full rank-order coding it saturates. It assumes a strict
  order and does not treat simultaneous spikes; neurons that do not fire send nothing.
- "Rank-Order N-of-M Codes for Sparse Distributed Memory" (arXiv 2607.02967), read through a summary: codes are the
  top N of M lines with significance alpha^rank; lines outside the N carry nothing. It gives no rule for ties and no
  rule for scaling N or alpha with M. Most of its reported advantage came from the learning rule, not the ordering.
- Maass, Natschlaeger and Markram, "A model for real-time computation in generic neural microcircuits" (NIPS 2002):
  the readout of a liquid state machine reads the circuit's own spike trains through a low-pass filter (30 ms) with
  linear units. No re-encoding of the state into an order.

What I take from it: the literature's answer to "what do silent lines do" is "nothing", its codes that keep scaling
with width are the unordered or event-driven ones, and the standard reservoir readout reads the reservoir's own
filtered spikes. E at T_in = 1 is an unordered F-of-n code read through the existing kernel. None of this is evidence
that E works here; section 6 is.

## 5. The shared question: silent lines when fewer than the window are active

Ruled into this note by reviewers A and B (17:39Z), design only.

1. **Is the tie-by-index rule one shared piece of code? Yes** [code]. The pool reader, the 52-line text learner and
   the live chat learner all encode through `SpikingInteractionLearner.encode`, which is `rank_code`, whose stable
   sort is the tie rule. They differ only in t_post, which decides which END of the tie block the kernel sits on: the
   pool reader (t_post = n) reads the latest ranks, the highest-index silent lines; the text and chat learners
   (t_post = 6) read ranks 0-5, the active word lines and then the LOWEST-index silent lines.
2. **What it does at 52 lines** [code, arithmetic]. The kernel `exp(-(6 - r)/8)` for r = 0..5 is 0.472, 0.535, 0.607,
   0.687, 0.779, 0.882: it grows toward t_post, so the silent fillers that pad the window get LARGER kernels than the
   words. With 2, 3 or 4 active word lines the fillers carry 75%, 59% or 42% of the kernel mass. They are near-constant
   across texts, so they act as an unlabelled bias. That fits what G3 and G10 reported [reported]: the "filler lines"
   are where both shared-weights forgetting routes run, and fixed fillers were worth about 12 presentations in the
   G10 testbed, so the accidental ties do real work today.
3. **The design answer proposed for all three readers.** R3's two consequences: a silent line emits no spike, and an
   unfilled slot stays empty. If a per-label constant is needed, it is ONE declared bias line (4.2): visible in the
   carrier, the same line on every text, learned by the same rule, and nameable by a retention rule. That replaces
   2-4 accidental lines whose identity changes with which words are present.
4. **Dated owed row** (9.3): the text and chat learners keep `rank.v1` and their padding exactly as built. Any change
   to the incumbent text learner needs its own measured test and a dated G2 amendment. Not part of this deliverable.

## 6. The dev contest (pre-written; bars are numbers; nothing has been run)

One attempt. Fixture seeds only, fresh, claimed on the board before any run (10 seeds; ask in section 10). Never
opens a lake, never builds a Brain. A different bar, arm or parameter afterwards is a new dated text and counts as the
one attempt. The text is frozen by commit sha after C and D confirm, before the first run; one smoke run on the
already exposed seed 7300 is allowed to check that the code runs, and is disclosed in the frozen text.

**Shared fixture:** PR 33's, unchanged (`widening_runs.py`: `pools`, `texts`, `feats`): widths 256 / 1,024 / 2,048 as
1, 4, 8 concatenated pools; 200 or 400 distinct texts of 3-6 words from a 60-word vocabulary; each pool reset before
each item. Teaching is 30 epochs through `interact(x, label)`, item order from the learner's own rng.

**Arms:** R = `rank.v1` as built (t_post = n, tau 8). A = rank code with tau = n/32. E = `event.v1`. Eb = E plus the
bias line. R is the planted red for T1, T3 and T5. C, D, G and V are not run: section 4 argues them out from the
code; C and D may ask for any of them as an arm before the freeze.

Bars hold on EVERY seed and EVERY width unless a line says otherwise.

| test | what is done | bar for a candidate | reachable red |
|---|---|---|---|
| **T0 identity** | arm A at 256 against R | drives and answers byte-identical on all items | a planted tau of 8.5 must differ |
| **T1 relabelling (R3)** | after teaching on the 3-label task of T5, permute the lines (features and each neuron's weights together) by `random.Random(s + 5)`; read 20 items | drives byte-identical to the unpermuted read | R must differ on at least 1 of 20 items; if R does not, T1 is VOID |
| **T2 widening (R4)** | append k = 1, 4, 32, 256 lines with weight 0 to a taught learner; read 20 old items with the new lines all 0, all 1, and random 0/1 | drives byte-identical to the unwidened learner's | R widened with t_post following n must differ on at least one case; else VOID |
| **T3 positive control (R1)** | a planted block of k = n/8 lines at the LOWEST indices, in front of the pool lines (32, 128, 256 lines). Two labels A/B by `random.Random(s)`. Planted line j has polarity A for even j and B for odd j, and fires with probability 0.7 on items of its polarity's label and 0.3 otherwise, drawn per item by `random.Random(s + 2)`. 200 train items, 200 distinct test items | test accuracy >= 0.90 | (i) R on the same data <= 0.65: this is what makes the problem "outside today's window"; if R exceeds 0.65, T3 is VOID, not passed. (ii) the candidate with the planted block permuted across items by `random.Random(s + 3)` <= 0.65 |
| **T4 regression** | cells = (problem, seed) pairs from the list below on which R is solved | every R-solved cell is solved by the candidate | the candidate with teaching labels shuffled is unsolved on every cell. If R solves fewer than 10 cells in total, T4 is VOID and cannot pass |
| **T5 window growth (R2)** | PR 33's diagnostic 1: three random labels, 200 items, 30 epochs; lines carrying 95% of the winning neuron's drive, median over items, after teaching | at each width >= 0.5 x that seed's median F (about 14 / 56 / 115), and the 2,048-to-256 ratio >= 4 | R measured 12-13 at every width, a ratio of about 1 |
| **T6 cost (R6)** | count weight multiplications per read with a counter | equals the number of input spikes (plus 1 for Eb) | R counts n |

T3's planted lines are 0/1, so features stay binary. The expected planted firing count is the same for both labels,
so the total activity carries no label. T3 design numbers [estimate, not a result]: the best possible reader of the
planted block alone scores about 0.99 at k = 32 and higher at larger k, so 0.90 is reachable in principle; under R a
low-index line's kernel is about `exp(-0.88 n / 8)`, about 1e-12 at 256.

**T4 cells** (to be fixed before the freeze; Q2): (a) G5's PD-P1 planted stream (`g5_readout_cells.pd_p1_arm`'s
stream builder) taught by label, held-out accuracy, solved = at least 0.90; (b) the Part D label arm RSTDP_D on c1d
and i.S0C1 through `g5_part_d_cells`' own walk and G2's own `solved()` predicate, if the builder confirms that path is
Brain-free; if it is not, (b) is dropped by name before the freeze and the posed door is left to a later test under
its own text. Ten seeds each.

**Decision rule, written now.** A candidate is *adoptable* only if it passes T1-T6 on every seed and width (T0 is
arm A's implementation check). If E and Eb are both adoptable: E for pool readers (fewer parts), and Eb's result goes
to section 5's owed row. If E fails only T4 and Eb is adoptable: Eb. If A alone is adoptable: reported, and the row
returns to debate. If none: no change, the row reports and returns to debate. "Adoptable" licenses a pre-registered
confirmatory reading and an ask to Luan; it changes no default and makes no claim about real problems.

### Sample size (P1)

The contest is a fixture gate, not a campaign: every bar is exact or holds on every seed, no mean is compared and no
variance is used, so no power figure applies. Ten seeds mirrors PR 33's frozen placement test. Any later claim that
`event.v1` solves posed problems better on registered seeds is its own pre-registration with its own measured SD,
sequential looks and cap.

### What the contest cannot show (disclosed)

The widths are concatenated stand-ins, not grown pools. The posed door, grown units' feed and the producer's scalar
channel are not exercised unless T4(b) survives. T3 is a planted problem; it shows a reader CAN use lines outside
today's window, not that any real problem needs them.

## 7. Migration

- **Encoding is fixed at birth and never switched.** There is no conversion: weights learned under `rank.v1` sit on
  the silent tail and mean nothing under `event.v1`. A learner that solved a problem stays on the encoding it solved
  under, for as long as it is kept (R7).
- **A version in every carrier.** The field `encoding` (and `bias` for Eb) joins: the learner's checkpoint tree
  (`state_dict`, schema `r2.v1`), the Part D reader's carrier (`posed_problem.py` `state_dict`, schema
  `g9.part_d.owner.v1`), the posed factory record, and any record G9 or the one-grower ledger keeps about a problem's
  reader. One string per learner, never per synapse.
- **Old carriers.** `_merge_state` refuses a checkpoint whose attribute set differs from the live object's
  (`interaction_learning.py` about :276) [code], so a new attribute would make every existing checkpoint
  unrestorable. The restore therefore takes a named legacy disposition, the pattern `g0c.v1` already uses (:783-789):
  a carrier with no `encoding` field loads as `rank.v1`. A carrier whose `encoding` differs from the learner it is
  loaded into is REFUSED; nothing is converted or guessed.
- **Reds, owed with the build:** (i) a `rank.v1` learner saved before the change and restored after it answers its
  taught items byte-identically; (ii) the same with the default for new learners set to `event.v1`; (iii) a planted
  carrier with the field stripped loads as `rank.v1`; (iv) a planted carrier with the field flipped is refused;
  (v) the sleep-replay ring re-drives stored stimuli through the learner's own encoding (the ring stores the stimulus
  vector, not the code [code, `_remember` :704]).
- **Width.** A `rank.v1` learner cannot be widened neutrally (PR 30, PR 29 R1.19), so it keeps its birth width and
  R1.4's rule stands for it: units past the width are refused by name. An `event.v1` learner widens by appending
  zero-weight lines (T2).
- **P2 (one mechanism survives) against R7.** Proposed reading, for C and D to rule: once a candidate is adopted,
  `rank.v1` is retired as a BIRTH option for pool-fed learners and kept as a read path for the carriers that hold it.
  The code cannot be deleted in any case: the chat and text learners use it.
- **Not this thread's to do, each Luan's own yes:** changing a live default; the first live use of a new encoding;
  anything on the live brain or the real lake. The five brainstem files are never touched.
- **P3.** Nothing is built now, so no dormancy row is owed. An opt-in `event.v1` with no live caller will owe a dated
  `dormancy_gate.EXEMPT` row naming this row and an expiry, or a live caller.

## 8. Plans and pins touched

Dated amendments only; no frozen text is edited. Each line below is a PROPOSED amendment for that plan's own author
and reviewers; this thread writes none of them into another branch.

| plan or pin | where | what changes | how |
|---|---|---|---|
| G5 frozen reader and Part D1 results | PR 25, `g5-readout-variants.md`, DRAFT AMD-5 | the reader stays `rank.v1`; nothing is re-run | AMD-5's INSTRUMENT_LIMIT line cites this note: "read through `rank.v1` at 256: the label neurons read about 24 highest-index silent lines; a null may be the reader's". READOUT_HOLD lifts only by a dated line after this row decides. EXPANSION_H gets its own diagnostic (9.2) before its limit line is worded |
| G9 re-cut pins | PR 29, R1.4, R1.17-R1.21 | R1.21's hold waits on this row's decision | a dated amendment after the contest: R1.4's width rule holds for `rank.v1` learners and is replaced by T2's law for `event.v1` learners; R1.18/R1.19's widening law is stated per encoding; the carrier list gains `encoding` |
| F32 result | PR 30, `f32-carried-vs-reset-probe.md`, `join-readout-width-probe-1205.md` | results stand as read through `rank.v1` | one dated limit line; rules L, K, S are recorded as properties of `rank.v1` |
| D3's E2 | PR 34, `D3-A14-DRAFT-1205.md` Q3 and the 11:37Z decision | E2 reads PosedActor held-out accuracy, so it reads through this learner | E2 is already "not run until re-cut after F32"; the re-cut names the encoding, and T-E2's text gains "read through `rank.v1`" or waits for this row |
| join rung 5b | PR 31, `JOIN-POOL-CONTRAST-PLAN-DRAFT-1205.md` :127 | nothing is built or pinned there now | when its two-turn c1d is pinned, the amendment names the reader's encoding; a joined unit's readout line under `event.v1` follows T2 |
| G3 arm runners and C16 | PR 23, `g3-c16-port-control-1205.md` | the arm path is the 52-line text learner [reported]; C16's posed-door control read the pool through `rank.v1` | C16's record gains one limit line; the arm path is section 5's owed row, no change now |
| G10 harness and real binding | PR 35, PR 40 | the real binding reads through the posed reader [reported]; the fixtures read the text learner | PR 40's record gains the limit line; G10's carriers take `encoding` when the build lands |
| PR 33 placement learner | `readout/block_rank.py`, dormant | superseded as a rule if E is adopted | its own thread retires or keeps it by a dated line; this note cites its result as motivation only |
| CI1 v1, CI-IN readout, PR 17 probe, join 5a, D3 E1 | section 2.3 | untouched | none |

## 9. Owed

### 9.1 Battery
`docs/handoff/READOUT-ENCODING-BATTERY-OWED-1205.md` on this branch.

### 9.2 Diagnostics owed before any limit line is worded (fixture seeds, claimed first)
- G5 EXPANSION_H at 256: PR 33's diagnostic 1 and 2 on its graded features with t_post 256 (share of exact zeros, lines
  carrying 95% of the drive, truncation to the last 32 ranks).
- Taught campaign's presized front end at H = 64, t_post 6: how many lines carry 95% of the drive, how often fewer
  than six lines are positive (the only case with an index tie), and the same at H = 256.

### 9.3 Owed row, dated 2026-12-05: silent-line padding in the text and chat learners
Set by reviewers A and B (merged text, relayed 17:48Z).
- **What.** The 52-line text learner and the live chat learner fill their six-slot window with the lowest-index silent
  lines. Design answer on record: section 5 item 3. This thread keeps the design answer only.
- **Owner.** G2's author (the stack repair thread, PR 19), because the row ends in a dated G2 amendment to the
  incumbent 52-line text learner. The G3 runners thread supplies the measurement input: the retention fixture plus the
  report-only cell where silent lines are not read.
- **Expiry.** 2026-12-31 or the first Brain use of the multi-problem port, whichever comes first. At expiry the test
  has run and the amendment is drafted, or the row is renewed by a dated line with a reason. It never lapses silently.
- **Conditions.** (1) The measured test runs only after G2's stack repair lands. (2) While the row is open, no
  admission rule or readout-side rule is adopted into the incumbent text learner as a fix, and the G10 growth stream
  does not start on that learner. (3) The chat learner is live: the row covers design and measurement only; any change
  reaching the live chat learner is a first restart on a new build and stays Luan's own yes.
- **The test reports both sides:** retention (held items lost with and without the declared bias line) and the cost of
  learning (fixed filler lines were worth about 12 presentations in the G10 testbed read).

## 10. Open questions for C and D

- **Q1** Is Eb an arm (as drafted), or is the bias line left wholly to section 5's owed row?
- **Q2** T4's cells: is (b) (RSTDP_D on c1d and i.S0C1) required, or is PD-P1 alone enough for a dev gate? Is "solved
  by R" the right entry rule, given it can make T4 VOID?
- **Q3** Should C, D, G or V run as arms, or do the [code] arguments in section 4 stand?
- **Q4** T3's parameters (k = n/8, 0.7 / 0.3, bars 0.90 and 0.65): reachable and fair?
- **Q5** At T_in = 1 the kernel c = 0.8825 is a pure gain on lr. Keep the PSP form (extends to more ticks unchanged) or
  define the event weight as 1.0?
- **Q6** Is "correctly rounded sum" the right exactness rule for R3 and R4, with fixed-point as the named path at
  scale?
- **Q7** The P2 reading in section 7 (retire `rank.v1` as a birth option, keep it as a read path).
- **Q8** Graded inputs (EXPANSION_H, T_in above 1) stay outside `event.v1` in the first cut. Agreed?
- **Q9** The row's id, and where its pre-registration will live.

Seed ask (to the coordinator, for the board): 10 fresh fixture seeds, purpose "readout-encoding dev contest, one
attempt, fixtures only"; plus the 9.2 diagnostics, 5 fixture seeds each (10). Nothing runs until the range comes back
and C and D confirm the frozen text.

## 11. Assumptions (stated, so they can be struck)

1. "Pool-fed" means the stimulus is `pool_features` output. G5's EXPANSION arms are treated as the same reader with a
   different feature source.
2. T_in stays 1 for the Part D pool config during this row.
3. A new encoding is never applied to an existing learner; adoption means new learners only.
4. The dev contest may be built on this draft branch as opt-in code with a P3 exemption row, after C and D confirm
   this note. No default changes.

## 12. Decided by reviewers C and D (two rounds, sides swapped; relayed 2026-12-05 17:49Z)

Round 1 confirmed the direction and accepted the census corrections of section 2. The joint text, and what it replaces
above:

1. The event code and its bias-line version (Eb) go to ONE pre-written contest as arms. C, D, G and V are not run. Arm
   A runs only as the identity check at 256. (Answers Q1 and Q3.)
2. **Build form: a subclass.** `SpikingInteractionLearner` and the live chat checkpoint stay byte for byte untouched.
   The encoding name is recorded in the posed reader's carrier only and checked against the class at restore.
   *Replaces* 4.1 "Where it lives" (the `encoding=` argument) and section 7's "a version in every carrier" and its
   legacy-disposition bullet: the shared checkpoint tree gains no attribute, so no old checkpoint changes meaning.
   Default byte-identical with a red; a dated dormancy exemption naming the row; no caller outside the runner; nothing
   live; nothing toward main.
3. **Scale rule.** The frozen text declares the deposit and drive scale options before any run (raw step; step over
   active count; drive over active count), says for each whether widening stays exact and whether it is local under
   R5, and test T7 decides by a rule written in advance. Reason on record: a fixed-scale term such as the bias line
   learns F times slower than the lines beside it. *Adds to* 4.1, which had the raw rule only.
4. **Zero-spike percept:** plain event code refuses the read by name; the bias arm answers by its bias.
5. **T3** gains a non-candidate ceiling reader (plain least squares on the fired mask); a seed it cannot reach 0.90 on
   is VOID for T3; more than two VOID seeds of ten make T3 VOID as a whole.
6. **T4:** same presentation budget; cell (b) kept on RSTDP_D (Brain-free, confirmed from the module); the "solved by
   R" entry rule and VOID under ten cells stay; cells the candidate solves that R does not are reported without a bar
   under the line "fixture data, not evidence of benefit". (Answers Q2.)
7. One report-only positive-control cell with the label on real pool lines outside today's window, with a sentence
   fixed in advance that it decides nothing.
8. **Plain statements:** at one tick no spike timing is left (a linear readout of the fired mask with a reward-gated
   update on active lines); this does not fix one-turn problems using no recurrence; any fixed-scale term added to an
   event-code drive must restate its scale. *Qualifies* section 0's "same kernel" and 4.1 (iii).
9. **Migration** as in section 7 otherwise (fixed at birth, never converted, old carriers load as the old code, the old
   code retired as a birth option for pool-fed learners once a candidate is adopted and kept as a read path; Q7
   agreed), plus a text-only rule: an UNSOLVED old-code learner may be retired and re-posed as a new learner,
   journaled, its carrier kept, its spend counted; built only when a home holds such a learner.
10. Smoke run prints no accuracy, exit status only. Correctly rounded sum for the contest; fixed-point decided before
    any build past fixture sizes. Kernel form kept. (Answers Q5 and Q6.) Graded inputs stay outside (Q8 agreed).
11. **Order:** limit lines now (G5, F32, C16, PR 40's binding record; G5 EXPANSION_H's diagnostic before its line is
    worded); after the contest, G9's re-cut amendment, G3 (d), D3's E2, join 5b, G10's carriers. G5's unrun D1 block:
    reviewers A and B weigh a pre-data reader amendment.
12. **Luan's own yes:** any live default, the first live use, anything on the live brain or the real lake.

Positive-control parameters (Q4) were found fair. The row id (Q9) is being checked and is not written yet.
Losing positions are recorded in the contest text, section 9.
