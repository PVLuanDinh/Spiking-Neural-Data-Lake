# Connection-picking when a new neuron joins the reservoir: research note

2026-12-10, DRAFT r1, before debate. Asked by Luan in the project chat at 21:03Z (3:03 PM CST): "Research the best
method for connection-picking using /webgrab". The coordinator added the scope: the join's draw, weighed against growth
to millions of neurons and against never-forget. Nothing here is decided. No project code was run and none was changed.

Every claim carries one tag:

- **[RECORD]** a project record or code read today. Byte-exact excerpts with line numbers are in
  `pack/EXCERPTS-join-picking-1210.md`, cited as (A1) to (E2).
- **[DERIVED]** my own arithmetic, checked against a throwaway replica (`pack/join-law-replica-1210.md`). Not reviewed
  before this debate. Not a project measurement.
- **[SOURCE a]** an outside source states it. **[SOURCE b]** my inference from a source. Numbers in brackets are entries
  of `SOURCES.md`.
- **[UNSIGNED]** my own reading or proposal. Not decided by anyone.
- **[LUAN]** the owner's own call.

## 0. The answer in short

1. **No method has been measured as best.** [RECORD] No instrument in this project has shown any picking rule doing
   better than a random draw. The one instrument built to test a wiring rule downstream was refused as insensitive.
   The one counted comparison between a designed target and a random draw was about births, not connections, and the
   random draw won it (section 8). What follows is the best-supported choice, not a measured winner.
2. **The project answered this question once already.** [RECORD] On 2026-10-29 it was researched, argued by two
   advocates and ruled by the lane integrator, and the 2026-12-05 join design kept that ruling's draw (section 3).
   Today's research filled only the gaps those records named (section 7).
3. **A join picks three things at random, and only one of them bears on never-forget** (sections 2, 5, 6).
   - *Who the new neuron listens to* (8 sources, uniform over every unit). Keep it. It changes no existing connection
     and costs 16 random draws at any pool size.
   - *Which existing connections are re-pointed so that they now come from the new neuron* (a coin over every existing
     connection, about 8 per join). This pick changes the inputs of old neurons. [DERIVED] With the mix the project's
     test uses for grown units, 8 excitatory to 1 inhibitory, 71% of the born pool's positive-weight connections have
     been re-pointed by the time the pool has doubled, and 92% by the time it has quadrupled. Under that mix the coin
     also stops keeping the drawing law it was chosen to keep (section 6, D2). Its cost on saved problems has never
     been measured. Keep the rule for now, and run no live join before the comparison pre-registered for it on
     2026-10-29 has run with a sample size.
   - *The weights.* Keep as ruled. [DERIVED] Under the same mix the pool's mean weight crosses the line the ruling set
     at about 1,480 units, and the top eigenvalue crosses its line between 1,024 and 2,048. The existing measurement
     looks only at 257 and 512 units, where the arithmetic says there is nothing to find.
4. **The anatomical rule cannot do the picking today** (section 4). [RECORD] POLICIES P4d says "wiring follows rules
   (layer target × distance kernel × shared-partner bonus)". The reservoir's 256 born units have no position or layer,
   the distance record that rule needs was refused on 2026-12-05, and two project records disagree on whether the rule
   applies inside the reservoir at all. [LUAN] That last point is decision 7.
5. **Which family of rule is allowed at all depends on Luan's open decision 2** (section 5.3). [UNSIGNED] If saved
   answers are protected outright, no rule may re-point the inputs of the units those answers read, and the coin is
   out. If answers are re-checked after each sleep, the coin can stay behind the join's retention check.
6. **For millions of neurons the coin needs a different sampler** (section 6, D3 and D4). [DERIVED] As built it spends
   one random draw per sign-matched existing connection at every join: about 2 x 10^12 draws to reach a million units.
   A skip sampler follows the same law with about 9 draws per join. It changes which connections a given seed picks,
   so it is cheapest to adopt before any live join exists.

## 1. Terms, each used one way in this note

- **The pool, the reservoir**: `Brain.reservoir`, the recurrent pool of 256 units ([RECORD] the owner's ruling of
  2026-12-05, C2).
- **Born unit**: one of the first 256. **Joined unit, joiner**: a grown, fed unit that has become pool unit N, with
  N at or above 256.
- **Entry**: one input connection of a unit, a pair (source, weight). Every unit's **row** has exactly k entries
  (k = 8 at the tuned configuration).
- **Re-point**: change an entry's source to the joiner and keep its weight. **The coin**: the per-entry random choice
  of which entries are re-pointed. **Sign-matched**: an entry whose weight sign equals the joiner's Dale sign.
- **Decision C** here means only the owner's organizing-unit decision of 2026-09-25 (grown columns on an anatomical
  map). The join design's encoder-row choice is called **option (c)**. The open question of section 4 is **decision 7**,
  its number in this review's list of Luan's decisions.

## 2. What a join picks today

[RECORD] `reservoir/recurrent_pool.py::KernelLsmPool.draw_join` on main at 6380fd807 (B1, B2).

| Pick | Law | Random draws | Does it change an existing unit's input? |
|---|---|---|---|
| **P-in**: row N, the joiner's k inputs | source = `randrange(N + 1)`: uniform over every existing unit and itself | 2k = 16 | no |
| **P-out**: the coin, the joiner's outputs | every existing entry whose weight sign equals the joiner's sign moves to source N with probability 2/(N+1), weight kept | one per sign-matched entry, about N x k / 2 | yes, about k entries per join |
| **P-w**: the weights | `uniform(-w, w)`; from a joined (signed) source, `sign x abs(u)`; a re-pointed entry keeps its weight | drawn with P-in | no |

- Not drawn at the join: the joiner's sign (its write-once Dale sign), the random stream (`join_stream`, a
  `random.Random` over the string `g3-join|<join_seed>|<n>`), and the encoder row (an argument; the join design chose
  the unit's own trained input row, option (c), with a fallback: C6, r3 item 5).
- Fixed by construction: every row keeps exactly k entries. A row with no entry of the joiner's sign gives it none:
  "counted, never forced".
- Tuned values: k = 8, w = 0.25 (A1 item 4).

## 3. What the project has already decided, and what has run

[RECORD] In date order. The authority of each step is named, because they differ.

- **2026-10-29, research (A2).** "The literature supports **B1 + C (drawn row) + D1**, but only if option A keeps the
  fixed fan-in k." On re-pointing at random: "Cost: about k old edges change per join, so it does not preserve
  function." Gaps it named: for the growing echo-state network, "Whether its new sub-reservoirs couple to the old ones
  is unknown", and "No source found that adds units to an ESN or LSM while it runs."
- **2026-10-29, ruling (A1).** By the lane integrator `claude-engine-1024`, "For the launcher's overrule", accepted by
  the launcher with conditions (D-86, D-89). It is not a ruling by Luan. It quotes the owner's words on the growth
  target: "Grow steadily to build new neurons to eventually gain cognition and consciousness". It rules the coin
  (item 1), the uniform row (item 2), no normalisation (item 4), the feed column retired at the join, "One identity,
  one path (no A2)" (item 5), and "No cap anywhere" (item 7).
  - Its reason for the coin: "A4 claims only that the drawing law is kept; its debt is small".
  - Rejected: edges born at zero weight, because "nothing writes the compiled table ..., so a zero edge stays zero
    (P3 dormancy; both advocates)". The launcher's condition: "zero-init was rejected on a STATIC read only, and it is
    the only function-preserving option", so a runtime test was ordered. That test is on main and asserts that such
    edges stay zero (B3). I did not run it.
  - Reserved: an activity-based choice of which entries to take over. "A1-swap's promotion ... is RESERVED as a later
    pre-registration", with its reds, its controls and its null rule.
  - Its own abandonment test: "**A4-first is wrong if** `retention_ok` ..., measured per join on already-solved
    problems, breaches f_bound under A4 while a feed-kept twin at the same N stays inside it. Then function
    preservation is load-bearing and the criterion is built first".
  - Amendment 1: weights from signed sources are sign-forced, and the deciding comparisons "each owe a Sample size (P1)
    section ... before either can decide; until then one twin pair is descriptive only."
  - D-89: sign-forcing moves the mean weight, so the spectrum is to be measured at N = 257 and 512; a crossing "is a
    FINDING for the growth arc (reported, with the outlier), never a reason to drop Dale's sign."
- **2026-12-05 01:19Z, Luan (C2).** THE reservoir is `Brain.reservoir`, and the feed "grows THIS pool".
- **2026-12-05, join design (C3 to C6).** Decided at reviewer level by reviewers C and D and reported to Luan after.
  A unit joins at the first sleep review that keeps it. A leave restores the re-pointed entries. "The join is applied
  first on a copy inside the sleep transaction and commits only if the solved predicate and the retention bound on
  earlier problems hold." The encoder row is option (c). The join is staged behind a contrast: "If the join shows
  nothing, it is not built into the live path (P8)." "First run on the live brain stays Luan's own yes."
  - It names the cost: "At 10^6 units this is out of reach" (F6).
  - It names what a joined unit inherits as built, "**the id and the Dale sign only**", and says "The judged object is
    not the saved object." (R0).
  - It names the gap this note was asked about (r6): "P4d says wiring follows rules (layer target, distance, shared
    partners), but `KernelLsmPool.draw_join` draws a uniform random row with a sign and no layer."
- **2026-12-05, contrast draft (C7).** Arms FEED, JOIN and JOIN-RAND; the primary measure is reuse on a second problem;
  the guard is retention on the first. "Nothing is frozen and nothing has run."
- **2026-12-10 21:03Z, Luan.** "The reservoir may grow past its current 256 units when new neurons join it".

What has run:

- [RECORD] The comparisons that would decide the coin have not run. The build report listed them as "NOT run;
  descriptive until a P1 section sizes them" (A5), and the contrast draft says nothing has run (C7).
- [RECORD] The spectrum measurement exists as a test on main at N = 257 and 512 (B5). It prints one line per size and
  saves it nowhere. [UNSIGNED] My search of `specs` and `docs` on main and on the join branch for that printed line
  found none. The same search finds the line's template in the test file, so the search itself works; still, a zero
  from a search is a statement about the search.

## 4. The question as asked: can P4d's wiring rule pick the connections?

[RECORD] P4d: "wiring follows rules (layer target × distance kernel × shared-partner bonus), not a copied diagram."
The same paragraph ties the rule to evidence: "anatomical data is a fitted prior that must beat a shuffled copy; each
part stands on its deciding test (plan G7: T1-T4)".

**What the rule needs (D2).** As code it is `growth/wiring_prior.py`: "p(attach u -> v) = layer_target(u, v) x
kernel(tangential distance) x (1 + beta x shared partners)". It needs each unit's layer and its position inside one
map cell, a Part B record for the kernel, and a Part B2 record for beta. "No hand width exists here: a record is
required."

**What exists.**

1. The kernel record: none. G4 Part B "ends REFUSED ... This is a blind instrument, not a null" (D4).
2. Positions: "Positions keep their provisional mark and have no reader." The adopted density is "assumed, not
   measured". The one reader of distance between grown units refuses every link, because `MEASURED_PLACEMENT_SOURCES`
   "is empty" (D4, D8).
3. The shared-partner term: off. W1 "passes NO partner sets, so the shared-partner term is OFF (beta inert) until
   Part B2's record" (D6).
4. The reservoir side: the born pool is drawn as indices and weights only (B1). A born unit has no position, no layer
   and no sign ("0 for a born (unsigned) unit", B2). So for 256 of a joiner's possible partners, two of the rule's
   three factors are undefined.

So the rule cannot be computed for a join today. To make it computable would take a placement for the born units (a
new design), a tangential record (the instrument that was refused), and, for scale, "a kernel cutoff ... is owed ...
before any brain-scale use" (D6).

**Whether it should apply.** Two records read P4d differently.

- G7 section 4 (D1): "The reservoir needs no position; the label travels with the neuron, so a fed population is
  attributable per column batch and per label." It was written for the feed, before the join existed.
- Join design r6 (C6): "The join design as built and decided does not meet that owner decision. The draw is not changed
  here: changing it needs its own debated design. The coordinator reports the gap to Luan."

[LUAN] **Decision 7: does P4d's wiring rule bind the connections a joined neuron makes inside the reservoir, or only
wiring on the brain's map?**

[UNSIGNED] My reading, offered for the debate and not as an answer: P4d's sentence sits in the paragraph on the
organizing unit ("grown columns on an anatomical map"), which describes the brain, and P4d calls the reservoir "a
second network". Nothing read today shows a locality rule improving a reservoir (section 7.3). So the evidence does not
ask for the rule inside the reservoir. But the sentence is the owner's, and only the owner can say what it covers.

## 5. The constraint any picking rule works under

### 5.1 Three properties that cannot all hold

[DERIVED] Inside the pool every unit has exactly k input entries. A new unit N can get an output into an existing unit
in two ways only: it takes over one of that unit's entries (the old source is lost), or an entry is added (the row
grows). Either way the existing unit's input changes. So these three cannot all hold:

1. every row keeps exactly k entries;
2. the inputs of existing units never change;
3. the new unit has outputs into existing units.

A picking rule chooses which old inputs change, and how many. It cannot make the change go away.

### 5.2 The forms, and where the records stand

| Form | Keeps | Gives up | Where the records stand |
|---|---|---|---|
| The coin: take over about k entries, chosen at random among sign-matched ones | 1, 3 | 2 | Ruled 2026-10-29 by the integrator (A1); kept by the 2026-12-05 join design (C6) |
| Take over entries chosen by activity (A1-swap) | 1, 3 | 2 | Reserved on 2026-10-29 as a later pre-registered method with its own reds (A1) |
| Append the unit's feed column as new entries (A1; J2's output half) | 3 | 1, 2 | "**A1 as written does not**" keep the fixed fan-in (A2); J2 was an option in r2 and was not adopted in r3 (C5, C6) |
| No outputs into existing units; later joiners and readouts read the new unit | 1, 2 | 3 | Zero-weight birth was rejected on 2026-10-29 as dormancy; the launcher called it "the only function-preserving option"; the test on main asserts such edges stay zero (A1, B3) |
| No join: the unit stays feed-only (J3) | 1, and 2 on every other problem's turns | 3 outside its own problem | The control arm of the contrast draft, and "what G3's fed arm measures today" (C5, C7) |

On the last row [RECORD] (C7): "A fed unit drives the pool only through its feed column, and only on turns of the
problem it was grown for". So a feed-only unit leaves the pool untouched on every other problem's turns.

### 5.3 What each form does to a saved problem

[UNSIGNED] A saved problem's readout was fitted on what the pool did when the problem was solved.

- **The coin.** Every later join changes the source of about k entries somewhere in the pool. The decided guard is the
  join transaction (C6, r3 item 3). What that guard costs has not been measured: it has to read every saved problem at
  every join, and a join that fails it leaves the unit feed-only.
- **Feed-only, and the no-outputs form.** Nothing in the old pool changes, so other problems need no such guard.
- **The unit's own problem, under every join form.** The feed column the unit was judged on is retired at the join
  (A1 item 5), and the unit's new outputs, if it has any, are unrelated to that column. The join design says so:
  "The judged object is not the saved object." (C5, R0). The contrast draft's same-process re-read measures exactly
  this (C7 section 4). A prediction to check, not a finding: a unit is kept at sleep because its problem needs it, so
  the re-read of its own problem right after the join is where a join is most likely to fail.

[LUAN] The link to decision 2, as it was put to Luan in the review of 12-10: "(a) saved answers are protected, and
feeding, sleep plasticity and pruning are barred from the units those answers read; (b) nothing is barred, and old
answers are re-checked and repaired after each sleep; (c) measure the damage first." [UNSIGNED] Under (a), by the same
logic, a join could not re-point the entries of units a saved answer reads. That rules out the coin and the activity
swap and leaves feed-only or the no-outputs form. Under (b) the coin fits, behind the join transaction. Under (c) the
contrast runs first. The 2026-12-05 join design, decided at reviewer level, already works the way (b) and (c) would.

### 5.4 The no-outputs form: what the literature does, and why this note does not propose it

[UNSIGNED] Every growing reservoir read today uses this form (section 7.1). It is the only join that leaves the pool
untouched for every saved problem. This note still does not propose it, for four reasons taken from the records.

1. The 10-29 process rejected it. Zero outgoing edges at birth was option A3, turned down as dormancy: "a zero edge
   stays zero (P3 dormancy; both advocates)" (A1). A new index with no outputs is also the red of the project's own law test:
   "naive append, where the new index has out-degree 0" (A2). In this form a joined unit is read only by later joiners
   and by readouts.
2. It has no clean answer for the feed column. The ruling retires the column at the join (A1 item 5). With no outputs
   into existing units, that removes the unit's whole effect on the pool for its own problem. Keeping the column
   instead would keep the judged object, but it leaves one id with two bodies, a fed unit and a pool unit, which is
   what "One identity, one path (no A2)" excludes.
3. It overlaps a decided design. Grown-cascade option A already gives a grown unit frozen, acyclic links to earlier
   kept units (D8). Two mechanisms for one job is the defect P2 names.
4. It freezes the recurrent wiring among the 256 born units for good. Whether that is acceptable for a pool meant to
   "Grow steadily" is the owner's call.

It stays in the table of 5.2 as the corner the comparison would point to if the coin fails its retention test, and as
one of the two forms left if decision 2 is answered with (a).

## 6. Numbers for the law as built

All [DERIVED]: hand arithmetic for the law in section 2, each checked against the replica (16 runs per setting; on
every comparison the replica's mean agrees with the law within about 2.4 standard errors). None is a project
measurement. *The pool* here is the weight table only. *The 8 to 1 mix* is the one the project's test uses for grown
units, batches of 8 excitatory then 1 inhibitory (B4). The build report adds that "the live batch size is the
admission's" (A5), so the live mix is not fixed yet.

**D1. How much of the born wiring stays in place.** A sign-matched entry survives the join that makes unit n with
probability 1 - 2/(n+1). Shares of born entries still on their original source:

| Pool size | all born entries, balanced mix | all born entries, 8 E to 1 I | positive-weight, 8 to 1 | negative-weight, 8 to 1 |
|---|---|---|---|---|
| 512 | 0.50 | 0.58 | 0.29 | 0.86 |
| 1,024 | 0.25 | 0.41 | 0.085 | 0.74 |
| 2,048 | 0.125 | 0.33 | 0.025 | 0.63 |
| 4,096 | 0.0625 | 0.27 | 0.007 | 0.54 |

For a balanced mix the share is 256/N. This matches advocate 2 (A4): "any option that keeps the in-degree law must end
with about half of the original entries pointing at grown units by N=512". For a problem solved when the pool had N_s
units, the same law gives N_s/N as the share of the wiring its readout was fitted on that is still in place.

**D2. Under the 8 to 1 mix the coin stops keeping the drawing law.** The ruling chose the coin for one property: "A4
claims only that the drawing law is kept; its debt is small" (A1). The law is kept while half of all entries match the
joiner's sign. The coin's docstring says so (B2): "2/(N+1), so with half the entries sign-matched each ends at N w.p.
1/(N+1)". The ruling's "Expected out-degree of N is about `N*k/(N+1) ~ k`" (A1 item 1) rests on the same half. The
test on main checks the law for "One join from the born pool" (B6), where the half holds exactly. As the pool grows
under an unbalanced mix, two things move away from it.

1. *Where an entry's source is depends on the sign of its weight.* Under a fresh draw at 512 units, any entry has a
   joined unit as its source with probability one half. Under the 8 to 1 mix, a positive-weight born entry does with
   probability 0.71 and a negative-weight one with probability 0.14 (D1). Over all entries, born and joined rows
   together, the replica's share with a joined source is 0.45 at 512 units, 0.68 at 1,024 and 0.90 at 4,096, against
   0.50, 0.75 and 0.94 under the law.
2. *The matched share is no longer one half.* Amendment 1's sign-forcing makes positive weights the majority as joined
   rows accumulate. The positive share of all entries is 0.56 at 512 units, 0.66 at 1,024, 0.80 at 4,096, and it
   tends to 0.89. So an excitatory joiner takes about 9.0, 10.5 and 12.8 entries at those sizes (limit 14.2), and an
   inhibitory joiner about 7.0, 5.5 and 3.2 (limit 1.8). The replica's count of re-pointed entries per join rises the
   same way: 8.25 averaged over the joins up to 512 units, 9.06 up to 1,024, 10.72 up to 4,096.

With joiners alternating in sign, both stay at the fresh-draw values (replica: 8.0 re-pointed per join at every size,
and the joined-source shares 0.50, 0.75 and 0.94). [UNSIGNED] A coin of k divided by the number of sign-matched entries
would give every joiner about k outputs whatever the mix. It would not repair point 1. Either change alters the ruled
law, so it is the join thread's call. No claim is made here that the drift matters for behaviour: that is what the
comparison of section 3 would measure.

**D3. The cost of the coin as built.** Row N costs 2k = 16 draws. The coin costs one `rng.random()` per sign-matched
entry, and `draw_join` first builds the list of all of them (B2). Replica counts under the 8 to 1 mix: 410 thousand
coin draws to grow from 256 to 512 units against 4,096 row draws, and 47 million by 4,096 units. For a balanced mix the
total is k N^2 / 4: 2 x 10^8 draws to reach 10,000 units, 2 x 10^10 to reach 100,000, 2 x 10^12 to reach a million.
Under the 8 to 1 mix the same arithmetic gives 1.6 times that, 3.2 x 10^12 (it reproduces the replica's four counts
within 0.2%). The join design says it in its own words: "At 10^6 units this is out of reach" (C3, F6). Its scale
clause keeps "the per-row result bit-identical" (C4). That removes the scan but keeps every draw, because the same
draws must be consumed in the same order.

**D4. A skip sampler follows the same law with about 9 draws per join.** Independent coins of probability p over a list
are the same law as jumping ahead by geometric gaps: one draw per selected entry, plus one. Replica check over 2,000
matched entries at p = 2/501, 20,000 trials: the selected count has mean 8.02 against 8.00 for the coins (law 7.98) and
variance 7.93 against 7.86 (law 7.95); the first selected position averages 247 against 249; draws per join are 9.0
against 2,000. [SOURCE a, 36] Generators of this kind run in time linear in the size of what they generate.

- What it needs: the sign-matched entries as two append-only lists in rows-then-slots order. That is possible because
  a weight never changes sign and no entry is ever deleted (B2: a re-pointed entry keeps its weight).
- What it changes: which entries a given seed selects. So it is not the bit-identical change clause C5 asks for, and
  every pinned join fingerprint in the tests moves.
- What it does not change: a rebuild. `apply_join` applies journaled rows and "neither draws" (B2). The one place a
  join is drawn at boot is a unit with a kept judgment and no join row yet, which "joins deterministically (the same
  draw, same seed)" (C5, R4); that path must then use the same sampler.
- Why now: [RECORD] by the records of 12-05 no join has run on a real brain, and the first one is Luan's own yes (C6).
  So no stored join row depends on the current sampler.

**D5. The mean weight and the top eigenvalue under growth.** Law: born rows keep mean zero, so the ruling's "no mean
drift by construction" is right for them. A joined row's entry from a joined source has mean (net sign of the joined
units) x w/2.

| Pool size | abs(mean weight), 8 to 1 | top eigenvalue, 8 to 1 | abs(mean weight), all E | top eigenvalue, all E | top eigenvalue, alternating E and I |
|---|---|---|---|---|---|
| 512 | 0.0151 | 0.425 | 0.0192 | 0.434 | 0.427 |
| 1,024 | 0.0394 | 0.500 | 0.0505 | 0.650 | 0.418 |
| 2,048 | 0.0599 | 0.624 | 0.0769 | 0.798 | 0.415 |
| 4,096 | 0.0744 | 0.691 | 0.0955 | 0.886 | 0.414 |

Lines from the records (A1, B5): predicted bulk 0.408, mean-drift line 0.051, outlier line 1.5 x bulk = 0.612. The
mean columns are the law, which is exact in expectation (the replica agrees within 0.0005). The eigenvalue columns are
the replica's estimate (standard error 0.008 or less; the estimator is in the pack file). The born pool alone reads
0.421.

1. Under the 8 to 1 mix the mean line is crossed at about 1,480 units, and the outlier line between 1,024 and 2,048
   (the estimate at 2,048 is 0.624 against the line at 0.612). With only excitatory joiners the outlier line is
   crossed between 512 and 1,024 and the mean line at about 1,040.
2. The project's measurement runs at 257 and 512: "Measurement points, never caps: 257 is the smallest N above the born
   256, 512 its first doubling" (B3). At both sizes the replica shows the top eigenvalue at the born pool's level and
   the mean far under its line. So that test should report no finding, and the crossing the law predicts lies past its
   last point.
3. D-89 estimates the shift as "about (w/2)(frac_exc - frac_inh)" (A1). That is the mean of the newest joined row,
   which is 0.049 at 512 units under the 8 to 1 mix, just under the 0.051 line. The test reads the "mean over all n*k
   entries" (A5), which is 0.015 there, because the 256 born rows keep mean zero and the earlier joined rows carry
   less.
4. Advocate 2's earlier figure, "about N=434 if r ~ 1" (A4), was for a variant in which every re-pointed weight was
   sign-forced. Under the law as ruled the crossing comes later.
5. The report's rule for a homogeneous ensemble, "the outlier is at c<J>" (A2), understates here. At 1,024 units with
   only excitatory joiners, k x mean is 0.40, inside the bulk, while the replica's top eigenvalue is 0.650. [UNSIGNED]
   The likely reason is that the mean is not spread evenly. It sits in the columns of the joined units: through the
   sign-forced entries of joined rows, and through the positive entries of every row that the coin has moved onto
   excitatory joiners.
6. With joiners alternating in sign, nothing moves at any size.

What the records say a crossing means: it "is a FINDING for the growth arc (reported, with the outlier), never a reason
to drop Dale's sign", and the outlier line is "never a stopping rule or a cap" (A1). Advocate 2: "the owner decides
between Dale on recurrent edges and zero mean. It never becomes a cap." (A4).

Limit: this is the plain weight matrix. The research report itself warns: "The pool is a thresholded, quantized spiking
host, so the linear spectral radius is only a proxy" (A2).

## 7. What the outside literature adds

Only the gaps the 2026-10-29 report named were fetched. `SOURCES.md` marks which sources were read as abstracts only.

**7.1 Growing reservoirs do not wire new units back into old ones.** [SOURCE a, 30] Dang and Wang's recurrent stochastic
configuration networks add reservoir nodes one at a time, or in blocks, while the network is being trained. In the
node-by-node form the reservoir matrix is lower-triangular in order of addition: a new node receives from the existing
nodes and from itself, and no existing node receives from it. In the block form each added sub-reservoir has its own
input and recurrent weights and no coupling to earlier blocks; a candidate is drawn several times and kept only if it
satisfies an inequality on the remaining error; the echo state property is proved block by block. [SOURCE a, 13]
Progressive networks freeze earlier columns and give each new column lateral inputs from them. [SOURCE b] Both are the
form of section 5.2 that gives a new unit no outputs into existing units. They close part of the 10-29 report's gap:
units are added during training, though not during free running. The growing echo-state network of Qiao and others,
which the 10-29 report could read only as an abstract, is still unread.

**7.2 New neurons that take over connections, and forgetting.** [SOURCE a, 35] In mice, raising the number of adult-born
neurons lowered the excitatory synaptic input and the spine density of mature neurons, and removing new neurons raised
the input; the authors read this as existing synapses being redistributed to the new neurons. [SOURCE a, 34] In adult
mice, raising neurogenesis after a memory had formed was enough to cause forgetting, and in infant mice lowering it
reduced forgetting. [SOURCE a, 31] Frankland and others state it as a hypothesis: as new cells form input and output
connections they remodel the circuit, and that makes it less likely that a cue brings back an old pattern.
[SOURCE a, 32] A model result in the same direction: after neurogenesis new memories are kept better, while older ones
suffer an interference produced by the birth and growth of new units. [SOURCE a, 33] The opposite strategy, as a
hypothesis with a simulation: old neurons stay stable and keep their encoding, new plastic neurons take the new
features, and catastrophic interference is avoided.

[SOURCE b] The mapping is loose, and its limits are these. The sources are about animal hippocampus and small models,
not a spiking reservoir. The takeover in [35] concerns the inputs a new neuron wins from old neurons, while the coin
gives the new unit outputs by replacing old sources. What carries over is one general point: integration by takeover
changes what old cells receive, and the forgetting hypothesis rests on that kind of remodeling.

**7.3 Does structure beat a random draw in a reservoir?** [SOURCE a, 37] Dale and others compared ring, lattice, torus
and fully connected echo state networks of 16 to 400 nodes on task-independent measures. Sparse simple topologies
reached quality similar to complex ones, restricted topologies limited behaviour, a few percent of extra connections
made all topologies converge, and the authors read their results as small-world-like connectivity giving no more
dynamical freedom than a fully connected network. [SOURCE b] A locality rule is a restriction of the same kind, so this
is weak evidence that a distance rule would not improve the pool as a reservoir. Limits: rate-based networks, at most
400 nodes, no spiking, no growth. [RECORD] The 10-29 report holds one result in the other direction, an online
rewiring rule reported to improve a liquid at fixed size (Roy and Basu 2016, A2); the ruling reserved that route (A1).
It was not re-read today.

**7.4 Scale.** [SOURCE a, 36] as in D4. [SOURCE a, 38] The creation and deletion of synapses has been simulated for up to
a billion neurons with a variant of the Barnes-Hut algorithm, with a proved cost of n log^2 n later tightened to
n log n. [SOURCE b] Barnes-Hut is a method for interactions that depend on distance, so I read this as distance-based
partner choice at scale; the abstract does not say so in those words. If decision 7 makes a distance rule bind, a known
method exists to make it scale. It would still need a position for every unit.

## 8. Has any picking rule beaten a random draw in this project?

[RECORD]

- **G4 Part D** tested the wiring kernel downstream with W1, a kernel-weighted draw of a new unit's afferents (D5), "an
  INSTRUMENT ARM in G3's runner, not the engine's live join rule" (D6). Its positive control failed: "PC-R: FAIL, so
  the positive control reads REFUSED (insensitive instrument)". After the dilution sweep, "T2 cannot be read with G3's
  present learner at any dilution the W1 world produces" (D7). So there is no reading either way: a blind instrument,
  not a null.
- **G3 births** (E1) compared which new units to admit, not which connections to draw: "growing new neurons from
  random-feedback births with a random pick let the brain's own reader learn and hold the problem on 23 of 24 seeds,
  against 0 of 24 for today's per-text witness target". The designed target lost and "retires as the default draw".
  The same record adds "Not shown: that these births beat a single random birth (SHAM, report-only, also 23/24)", and
  the pair filter was carried as "a pre-stated safety trigger, not a measured gain" (E2).
- **G4 T3** (D3) read which kernel shape fits the H01 anatomy data. It says nothing about a network doing better with
  that kernel.
- **The join itself**: nothing has run (section 3).

[UNSIGNED] P2's guard says that "Better" requires "a measurement that exists". By that guard no rule can be called
better than the uniform draw today.

## 9. Recommendation

All [UNSIGNED] until the debate. Nothing here changes a file outside this folder. Proposals to other threads go through
the coordinator.

- **R1. The joiner's inputs (P-in): keep the uniform draw.** It changes no existing connection, costs 16 draws at any
  size, stays inside what the 10-29 research supports ("B1 | **Supported**", A2), and nothing read today favours a
  structured draw for a reservoir (sections 7.3 and 8). Revisit only if decision 7 says the anatomical rule binds
  here; section 4 lists what that would take.
  - *The strongest case against R1, stated so the debate can test it.* P4d's sentence is the owner's, and a uniform
    draw is the absence of a rule. Biology does not wire new neurons uniformly: the 10-29 report's biology section
    describes silent first synapses and survival by competition (A2). A uniform draw also has no locality, which would
    matter if the pool were ever split across devices; this note did not study that.
  - *What would overturn R1.* A ruling on decision 7, or a project measurement in which a structured draw beats the
    uniform one on the contrast's own endpoints. Looked for: in part. The outside evidence read today points weakly
    the other way (section 7.3), and the project has no such measurement (section 8).
- **R2. The joiner's outputs (P-out): keep the coin's law for now, and treat it as unproven.** Before any live join:
  (a) the comparison pre-registered for it runs with its sample size (A1's abandonment test, C7's guard); (b) the
  sampler question of D4 is settled; (c) the join thread has seen D2, because the one property the coin was chosen for
  does not hold under the 8 to 1 mix. If the comparison shows a retention cost, the records already name the next
  candidate, the reserved activity criterion (A1). The no-outputs form is not proposed (section 5.4).
- **R3. The weights (P-w): keep as ruled.** Ask the join thread to add sizes past 512 to the spectrum test (for example
  1,024, 2,048 and 4,096), because the law puts the first crossing at about 1,480 units. [LUAN] The choice the records
  reserve for the owner, Dale's sign on recurrent connections or a zero mean, would then arrive with a measured number.
- **R4. Scale.** Adopt the skip sampler (D4) before the first live join, and decide in the same change whether the
  coin's rate should follow the realised sign-matched count (D2).
- **R5. One attribution arm for the contrast (C7).** A join changes two things for the unit's own problem at once: the
  feed column is retired, and about k old entries are re-pointed. An instrument-only arm that joins the units and keeps
  their feed columns would separate the two. Its difference from FEED is the cost of re-pointing plus the joined units'
  always-on activity. Its difference from JOIN is the cost of retiring the feed. It can never be a live design ("One
  identity, one path", A1). This is P8's per-item attribution. The join thread owns the contrast and decides.
- **R6. One question for the join thread.** The retention check compares "before vs after each join" (A5). With a bound
  above zero, losses could add up over many joins unless the reference is each problem's score when it was saved.
  Which reference does the transaction use?

## 10. What is Luan's

1. **Decision 7** (section 4): does P4d's wiring rule bind a joined neuron's connections inside the reservoir?
2. **Decision 2** (section 5.3): it decides which family of output rule is allowed at all.
3. **Dale's sign or a zero mean**, when growth reaches the crossing (section 6, D5). The records reserve it for the
   owner.
4. **The first live join** (C6: "First run on the live brain stays Luan's own yes").

## 11. Limits of this note

- No project code was run. The replica is not the pool: it has its own random stream, no spiking host, no gain, no
  encoder and no feed, and its eigenvalue is an estimate. Whether a re-pointed connection changes a saved answer at all
  is a question about the spiking host, and nothing here answers it.
- The 8 to 1 mix is the test's mix. The live mix depends on the admission's batch size, which is not fixed.
- Sources 31 to 36 and 38 were read as abstracts only, source 30 by passage, source 37 in part. Two sources could not
  be read (`SOURCES.md`).
- The 10-29 files live outside git. They are copied into the pack with their hashes.
- Not read: the survival-draw design of 12-08, the G9 re-cut beyond its width lines, and the encoder thread (PR 14).
- I did not check whether any join has run on a real brain. The records of 12-05 say the first one is Luan's own yes.

## 12. Ambition record

Axis: depth. Rungs: (1) summarise what papers say about choosing connections; (2) map every candidate onto this pool's
code and records, derive its guarantees and costs by hand, and check the arithmetic a second way; (3) run the deciding
comparison on the project's own pool. Picked: rung 2. Rung 3 is ruled out here by this thread's standing instruction
(no code changes, no heavy jobs), by the leak warning on the host, and because the contrast and its seeds belong to
the join thread. Outside judge: the pool's code on main, the cited sources, the replica as a second derivation, and two
reviewers who did not write this.

Range pass. The artifact is a rule that wires one new unit into a table of fixed fan-in, for a pool that must keep
saved answers and grow to millions. Methods borrowed: random-graph generation (the skip sampler, D4), random-matrix
spectra (D5), and an adversarial pre-mortem of the join's own guard (section 5.3 and R6).

## 13. Sources

`SOURCES.md`, round 4 (entries 30 to 38), and entry 13. Saved pages stay local and are not committed.
