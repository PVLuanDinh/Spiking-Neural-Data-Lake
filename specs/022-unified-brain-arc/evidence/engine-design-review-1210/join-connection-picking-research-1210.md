# Connection-picking when a new neuron joins the reservoir: research note

2026-12-10, DRAFT r2.1, after debate round 1 and two senior reviews. Asked by Luan in the project chat at 21:03Z
(3:03 PM CST) and relayed to this thread by the coordinator:
"Research the best method for connection-picking using /webgrab". The coordinator added the scope: the join's draw,
weighed against growth to millions of neurons and against never-forget. Nothing here is decided. No project code was
run and none was changed.

Debate round 1: two reviewers read the evidence, one of them without ever seeing this note. Their reports are saved
word for word in `debate/join-round1-accuracy.md` and `debate/join-round1-independent.md`, and
`debate/join-round1-fold.md` has one row per finding. All five blocking findings and all seven notes were upheld and
are folded in below, with seven points from a senior review of the fold. The main recommendation of r1 changed
(section 9, R2). A second senior review read r2 as committed and added six points; r2.1 folds them (the same ledger,
rows T1 to T6). The parts that are new since r1 have not been through a debate round yet (section 11).

Every claim carries one tag:

- **[RECORD]** a project record or code read today. Byte-exact excerpts with line numbers are in
  `pack/EXCERPTS-join-picking-1210.md`, cited as (A1) to (E2).
- **[DERIVED]** my own arithmetic, checked against a throwaway replica (`pack/join-law-replica-1210.md`). The accuracy
  reviewer re-derived D1 to D3 and the mean line of D5. Not a project measurement.
- **[SOURCE a]** an outside source states it. **[SOURCE b]** my inference from a source. Numbers in brackets are entries
  of `SOURCES.md`.
- **[UNSIGNED]** my own reading or proposal, or a reviewer's. Not decided by anyone.
- **[LUAN]** the owner's own call.

## 0. The answer in short

1. **No method has been measured as best.** [RECORD] No record read today shows any picking rule doing better than a
   random draw. The one instrument built to test a wiring rule downstream was refused as insensitive before it could
   read anything. The one counted comparison between a designed target and a random draw was about births, not
   connections, and the random draw won it (section 8). What follows is the best-supported reading, not a measured
   winner.
2. **The project answered this question once already.** [RECORD] On 2026-10-29 it was researched, argued by two
   advocates and ruled by the lane integrator, and the 2026-12-05 join design kept that ruling's draw (section 3).
   Today's research filled only the gaps those records named (section 7).
3. **A join makes three picks at random, and only one of them changes an existing connection** (sections 2, 5, 6).
   - *Who the new neuron listens to* (8 sources, uniform over every unit). Keep it. It changes no existing connection
     and costs 16 random draws at any pool size.
   - *Which existing connections are re-pointed so that they now come from the new neuron* (a coin over every existing
     connection, about 8 per join). This is the only pick that changes what an old neuron receives, the only one whose
     draw gets more expensive as the pool grows, and [DERIVED] the pick that makes the pool's top eigenvalue rise as it
     grows (D6). [DERIVED] With the mix the project's test uses for grown units, 8 excitatory to 1 inhibitory, 71% of
     the born pool's positive-weight connections have been re-pointed by the time the pool has doubled, and 92% by the
     time it has quadrupled. What that does to a saved answer has never been measured. Neither has what it buys.
     A join also retires the unit's feed column, whatever it picks. That separate risk, to the unit's own problem, is
     in section 5.3.
   - *The weights.* Keep as ruled.
4. **Recommendation** [UNSIGNED] (section 9). Apply the join design's own staging rule to the re-pointing as one part:
   no live join re-points an old connection until a measured read shows that the re-pointing itself earns it. Two
   small reads would show it: a retention read that grows a pool to double its size with re-pointing on and off, and
   one added arm in the contrast the join thread has already drafted (R5). A join that re-points nothing is a
   candidate, not a pick. By the arithmetic it should leave another problem's saved answer untouched, and its draw costs the
   same at any pool size. It has costs of its own (section 5.4), and nothing has measured it either.
5. **The anatomical rule cannot do the picking today** (section 4). [RECORD] POLICIES P4d says "wiring follows rules
   (layer target × distance kernel × shared-partner bonus)". The reservoir's 256 born units have no position or layer,
   and the distance record that rule needs was refused on 2026-12-05. [LUAN] Decision 7, as written, asks whether that
   rule must hold in the first slice. Whether it applies inside the reservoir at all is a separate question, which two
   project records answer differently (question S).
6. **Which family of rule is allowed at all depends on Luan's open decision 2, and its option (a) can be read two
   ways** (section 5.3).
7. **For millions of neurons** (D3, D4). [DERIVED] The coin as built spends one random draw per sign-matched existing
   connection at every join: about 2 x 10^12 draws to reach a million units. A skip sampler follows the same law with
   about 9 draws per join. [UNSIGNED] A larger cost has not been counted by anyone: a join commits only after earlier
   problems have been re-read.

## 1. Terms, each used one way in this note

- **The pool, the reservoir**: `Brain.reservoir`, the recurrent pool of 256 units ([RECORD] the owner's ruling of
  2026-12-05, C2).
- **Born unit**: one of the first 256. **Joined unit, joiner**: a grown, fed unit that has become pool unit N, with
  N at or above 256.
- **Entry**: one input connection of a unit, a pair (source, weight). Every unit's **row** has exactly k entries
  (k = 8 at the tuned configuration). **Old row, old entry**: one that belongs to a unit already in the pool before
  the join in question.
- **Re-point**: change an entry's source to the joiner and keep its weight. **The coin**: the per-entry random choice
  of which entries are re-pointed. **Sign-matched**: an entry whose weight sign equals the joiner's Dale sign.
- **JOIN-NOCOIN**: a join that re-points nothing. The new unit gets its row and its encoder row, and its feed column is
  retired, exactly as in the join as built. The list of re-pointed entries is empty.
- **Bystander problem**: a saved problem none of whose units is joining.
- **Decision C** here means only the owner's organizing-unit decision of 2026-09-25 (grown columns on an anatomical
  map). The join design's encoder-row choice is called **option (c)**. **Decision 7** is quoted as the review of 12-10
  wrote it (section 4). **Question S** is new in this note: whether decision C's wiring rule applies to connections
  inside the reservoir.
- **Labels.** (A1) to (E2) in brackets are blocks of the excerpt pack. The 10-29 records use some of the same letters
  for their design options. In this note an option is named in words, and its 10-29 name appears only inside a quote
  or after the word option. Option A1 turns the feed column into extra output edges. Option A3 gives a new unit zero
  output edges at birth. Option A4 is the coin. The option called A1-swap is the takeover chosen by activity. Option
  B1 is the uniform row, and option B2 a row of zero weights.
- **Two more labels that could be confused.** D1 to D6 with no other word are the numbered results of section 6; a
  block of the pack's part D is always written pack D1 to pack D8. R1 to R6 are this note's recommendations
  (section 9); an item of the join design's second round is written as the design's R0 or the design's R2.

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
  "counted, never forced" (B2).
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
  - Its reasons for the coin are three. It is the control the reserved activity criterion needs, so it "is built
    first on either path". "A4 claims only that the drawing law is kept; its debt is small". And matching signs
    removes the wrong-signed outputs and the drift both advocates computed.
  - Rejected: zero-init, which is a new unit with zero output edges at birth (option A3) or with zero-weight inputs
    (option B2), because "nothing writes the compiled table ..., so a zero edge stays zero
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
- **2026-12-05 01:19Z, Luan (C2).** Luan's words, on the coordinator's item asking whether the every-tick reservoir is
  the reservoir: "I approve all as recommended". The handoff note that records the ruling reads it as: THE reservoir is
  `Brain.reservoir`, and the feed "grows THIS pool". That last sentence is the handoff note's, not Luan's.
- **2026-12-05, join design (C3 to C6).** Decided at reviewer level by reviewers C and D and reported to Luan after.
  A unit joins at the first sleep review that keeps it. A leave restores the re-pointed entries. "The join is applied
  first on a copy inside the sleep transaction and commits only if the solved predicate and the retention bound on
  earlier problems hold." The encoder row is option (c). The join is staged behind a contrast: "If the join shows
  nothing, it is not built into the live path (P8)." "First run on the live brain stays Luan's own yes."
  - It names the cost: "At 10^6 units this is out of reach" (F6).
  - Its second round named what a joined unit inherited as built then, "**the id and the Dale sign only**", and said
    "The judged object is not the saved object." (C5, the design's R0). r3 answers part of that with the encoder row
    of option (c). The outputs stay a random re-pointing.
  - It names the gap this note was asked about (r6): "P4d says wiring follows rules (layer target, distance, shared
    partners), but `KernelLsmPool.draw_join` draws a uniform random row with a sign and no layer."
- **2026-12-05, contrast draft (C7).** Arms FEED, JOIN and JOIN-RAND; the primary measure is reuse on a second problem;
  the guard is retention on the first. "Nothing is frozen and nothing has run."
- **2026-12-10 21:03Z, Luan.** "The reservoir may grow past its current 256 units when new neurons join it". This came
  through the project chat, relayed by the coordinator. It is in no repository file before this note.

What has run:

- [RECORD] The comparisons that would decide the coin have not run. The build report listed them as "NOT run;
  descriptive until a P1 section sizes them" (A5), and the contrast draft says nothing has run (C7).
- [RECORD] Of the join design's own guards (the transaction, the contrast, the leave), only the leave reds are
  reported as run, on a draft branch: "Fixed, each with a red that fails on
  8df6b749 and passes after" (C6, r5).
- [RECORD] The spectrum measurement exists as a test on main at N = 257 and 512 (B5). It prints one line per size and
  records it as a test property. [UNSIGNED] My search of `specs` and `docs` on main and on the join branch for that
  printed line found none. The same search finds the line's template in the test file, so the search itself works;
  still, a zero from a search is a statement about the search.

## 4. The question as asked: can P4d's wiring rule pick the connections?

[RECORD] P4d: "wiring follows rules (layer target × distance kernel × shared-partner bonus), not a copied diagram."
The same paragraph ties the rule to evidence: "anatomical data is a fitted prior that must beat a shuffled copy; each
part stands on its deciding test (plan G7: T1-T4)".

**What the rule needs (pack D2).** As code it is `growth/wiring_prior.py`: "p(attach u -> v) = layer_target(u, v) x
kernel(tangential distance) x (1 + beta x shared partners)". It needs each unit's layer and its position inside one
map cell, a Part B record for the kernel, and a Part B2 record for beta. "No hand width exists here: a record is
required."

**What exists.**

1. The kernel record: none. G4 Part B "ends REFUSED ... This is a blind instrument, not a null" (pack D4).
2. Positions: "Positions keep their provisional mark and have no reader." The adopted density is "assumed, not
   measured". The one reader of distance between grown units refuses every link, because `MEASURED_PLACEMENT_SOURCES`
   "is empty" (pack D4, pack D8).
3. The shared-partner term: off. W1 "passes NO partner sets, so the shared-partner term is OFF (beta inert) until
   Part B2's record" (pack D6).
4. The reservoir side: the born pool is drawn as indices and weights only (B1). A born unit has no position, no layer
   and no sign ("0 for a born (unsigned) unit", B2). So for 256 of a joiner's possible partners, two of the rule's
   three factors are undefined.

So the rule cannot be computed for a join today. To make it computable would take a placement for the born units (a
new design), a tangential record (the instrument that was refused), and, for scale, "a kernel cutoff ... is owed ...
before any brain-scale use" (pack D6).

**Whether it has to apply.** [LUAN] Two questions, kept apart.

- **Decision 7, as the review of 12-10 wrote it**: "Does decision C have to hold in the first slice?" The review adds:
  "Using plain units first would be a waiver for the slice only". So as that question stands, the rule is the default
  and plain random wiring is the departure that needs a waiver.
- **Question S, new in this note.** Does decision C's wiring rule apply to connections inside the reservoir, or only to
  the brain's grown neurons on the map? Two records read P4d differently.
  - G7 section 4 (pack D1): "The reservoir needs no position; the label travels with the neuron, so a fed population is
    attributable per column batch and per label." It was written for the feed, before the join existed.
  - Join design r6 (C6): "The join design as built and decided does not meet that owner decision. The draw is not
    changed here: changing it needs its own debated design. The coordinator reports the gap to Luan."

[UNSIGNED] My reading of question S, offered for the debate and not as an answer: P4d's sentence sits in the paragraph
on the organizing unit ("grown columns on an anatomical map"), which describes the brain, and P4d calls the reservoir
"a second network". The outside evidence on structure inside a reservoir is mixed and weak (section 7.3). So the
evidence does not ask for the rule inside the reservoir. But the sentence is the owner's, and only the owner can say
what it covers. Until the owner does, the record that stands is r6: a join with a uniform row does not meet decision C.

## 5. The constraint any picking rule works under

### 5.1 What cannot hold in one table

[DERIVED] Inside the pool every unit has exactly k input entries, and an output of the new unit into an old unit is an
input of that old unit. So in one fixed table these two cannot both hold:

1. the inputs of old units never change;
2. the new unit has outputs into old units.

Fixed fan-in only decides how the second is paid for: the new unit takes over an old entry (the old source is lost), or
the old row grows. A picking rule chooses which old inputs change, and how many. It cannot make the change go away.

There are two ways around the conflict. The new unit can have outputs only into units that no saved answer reads yet:
later joiners, or the joiners of the same sleep. Or the pool can keep more than one table, so that a saved problem is
read on the pool as it stood when the problem was saved.

### 5.2 The forms, and where the records stand

| Form | What it changes in old rows | Where the records stand |
|---|---|---|
| The coin: take over about k old entries, chosen at random among sign-matched ones | about k entries per join (8 to 14 under the 8 to 1 mix, D2) | Ruled 2026-10-29 by the integrator (A1); kept by the 2026-12-05 join design (C6) |
| Take over entries chosen by activity (the option called A1-swap) | the same number, chosen by a criterion | Reserved on 2026-10-29 as a later pre-registered method with its own reds (A1) |
| Append the unit's feed column as new entries (option A1; J2's output half) | every old row it feeds grows | "**A1 as written does not**" keep the fixed fan-in (A2). r3 keeps re-pointing (item 2) and takes J2's input half as option (c) (item 5); it does not mention J2's output half (C5, C6) |
| Re-point nothing (JOIN-NOCOIN): the joiner listens, and later joiners and readouts read it | nothing | No record proposes it under that name. At birth it has option A3's output side with the ruled row; the ruling rejected A3 for a reason that carries over only in part (section 5.4). The one growing-reservoir paper read today builds its reservoir this way (section 7.1), and the grown cascade decided the same shape for links between grown units (pack D8) |
| Re-point nothing, and wire the joiners of one sleep among themselves | nothing | [UNSIGNED] From the block form of the same paper (section 7.1), raised by the accuracy reviewer. No record |
| Re-point, and read each saved problem on the pool as it stood at its save | old rows change, but a saved problem's read masks later joiners and uses the prior sources the join row stores | [UNSIGNED] The accuracy reviewer's idea. A new mechanism; no record. The parts it needs are the leave's (C6, r3 item 2 and r5) |
| No join: the unit stays feed-only (J3) | nothing on any other problem's turns | The control arm of the contrast draft, and "what G3's fed arm measures today" (C5, C7) |

On the last row [RECORD] (C7): "A fed unit drives the pool only through its feed column, and only on turns of the
problem it was grown for". So a feed-only unit leaves the pool untouched on every other problem's turns. [UNSIGNED]
That holds for reads on a reset copy of the pool, which is what the join design uses for posed reads ("the
actor-carried feed through `percept_fed` on F32's reset fork of THE reservoir", C6 r4). Whether reads keep state from
one turn to the next is an open measurement elsewhere in this review.

### 5.3 What each form does to a saved problem

[UNSIGNED] A saved problem's readout was fitted on what the pool did when the problem was solved. Three things in a
join can change that (the independent reviewer's list, checked against the records):

1. a re-pointed entry, on every problem's turns;
2. the retired feed column, on the turns of the unit's own problem only;
3. a later leave, which puts the prior sources back.

The decided guard is the join transaction (C6, r3 item 3). What follows a failed check is in the design's second
round, which r3 does not change on this point: "Otherwise no join row is written and the unit stays feed-only."
(C5, the design's R2). None of it has run except the leave reds.

- **The coin.** Every join changes the source of about k entries somewhere in the pool, and the effect can spread
  through the recurrent connections. So the transaction has to re-read "the retention bound on earlier problems"
  (C6, r3 item 3): every earlier problem, at every sleep that joins a unit.
- **A join that re-points nothing.** [DERIVED] No old row changes. The new unit's activity reaches no old unit, and the
  transaction reads the readout "with a zero weight for the new unit, by name". So on a bystander problem's turns the
  old units should fire exactly as they would in a pool that never joined anything, and the saved answer should be
  unchanged, exactly. This is a prediction from the weight table and from the code excerpts. It has not been run, and
  it is no argument for dropping the transaction's re-read. It comes with its red: after a join applied with an empty
  re-point list, the born units' spike trains must equal a never-joined twin's on the same input, and the same join
  with the coin on must break that equality. The comparator exists already: the leave reds define restore as "the
  born units' spike trains equal a never-joined twin's on the same input, and a left unit never fires" (C6, r5).
- **Feed-only.** Nothing in the old pool changes on another problem's turns (section 5.2, last row).
- **The unit's own problem, under every join form.** The feed column the unit was judged on is retired at the join
  (A1 item 5), and the unit's new outputs, if it has any, are unrelated to that column. The join design's second round
  said so: "The judged object is not the saved object." (C5, the design's R0). The contrast draft's same-process
  re-read measures exactly this (C7 section 4). A prediction to check, not a finding: a unit is kept at sleep because
  its problem needs it, so the re-read of its own problem right after the join is where a join is most likely to
  fail, whether or not it re-points anything.

**The re-read is the cost that grows fastest.** [UNSIGNED] If every sleep that joins a unit re-reads every earlier
problem, the number of re-reads grows with the square of the number of saved problems. If the prediction above is
confirmed on the host, the re-reads of bystander problems would have nothing to find for a join that re-points
nothing. That is a reason to run its red first. It is not a licence to skip a re-read. Whether the difference matters
also depends on decision 2: under its option (b) every sleep re-checks every answer anyway, whatever the join does.
Nobody has counted either cost.

[LUAN] **Decision 2**, as it was put to Luan in the review of 12-10: "(a) saved answers are protected, and feeding,
sleep plasticity and pruning are barred from the units those answers read; (b) nothing is barred, and old answers are
re-checked and repaired after each sleep; (c) measure the damage first." [UNSIGNED] Option (a) can be read two ways,
and the reading decides what is left.

- *Read literally*, (a) bars the feed first. "`w_feed` holds one entry per pool unit" (A3, advocate 1), a saved
  answer's readout reads the pool's units, and every unit feeds before it joins: "until then it drives the pool
  through its feed column" (C3). So the literal reading leaves no form of the table in 5.2, not even feed-only.
- *Read per turn*, an answer is disturbed only if the pool's activity on that problem's own turns changes. The feed
  acts only on its own problem's turns, so feed-only survives, and so does a join that re-points nothing, for every
  bystander problem. The coin and the activity swap do not survive it.

Under (b) the coin fits, behind the join transaction. Under (c) a measurement comes first. The 2026-12-05 join design,
decided at reviewer level, already works the way (b) and (c) would. Which reading of (a) is meant is Luan's to say.

### 5.4 The join that re-points nothing: what speaks for it, and what it costs

[UNSIGNED] r1 did not propose this form. Both reviewers showed that r1's first reason against it was too quick, and
the independent reviewer reached the form on its own. It is still only a candidate.

**How it relates to what the 10-29 process rejected.** At birth the form has option A3's output side, with the ruled
uniform row. The builder's list describes A3 as "zero output edges at birth ..., grown later by plasticity" (C1). The
ruling rejected it together with the zero-weight row: "Zero-init (A3/B2) is rejected: nothing writes the compiled
table ..., so a zero edge stays zero (P3 dormancy; both advocates)" (A1). Both reviewers said that this form is not
A3 as it was judged. The records bear that out in part.

- What does not carry over. A3 as judged waited for plasticity to grow its outputs, and nothing on this host writes
  the table. This form does not wait. Its own row is drawn with real weights (the ruled row, not the zero-weight row
  of option B2), so it takes real input from its first tick. Its outputs arrive as later joiners draw it as a
  source: Amendment 1 itself counts that by 512 "a unit joined at 257 gains ~k ln(512/257) ~ 5.5 such edges" (A1).
  So "a zero edge stays zero" does not describe it.
- What carries over. Nothing writes the table here either, so no old unit ever gets an edge from the new one (the
  third cost below), and the form fails the law test's red by design (the fifth cost).

The ruling did not weigh the form in those terms. Whether such a unit charges anything has not been measured; the
reads of R5 would show it. The launcher's reopen clause does not cover it either: "If zero-init proves trainable, the
choice REOPENS with a retention comparison (zero-init vs A4, same f_bound twin)" (A1). A join that trains nothing
never meets that trigger.

**What speaks for it.**

1. Another problem's saved answer is predicted to be untouched, by construction (section 5.3).
2. The draw costs 16 random numbers at any pool size. There is no scan of old entries, no list of re-pointed entries
   to journal, and nothing for a leave to restore.
3. The top eigenvalue does not rise, whatever the sign mix (D6).
4. [SOURCE a, 30] The one growing-reservoir paper read today builds its reservoir this way (section 7.1).
5. [RECORD] The grown cascade decided the same shape for links between grown units: "Links run between nodes and are
   acyclic", "Kept sources only", and the losing position was "B, a journaled link table with cycles: unbounded cost,
   and no pre-registered need for recurrence." (pack D8).

**What it costs.** Reasons 2 to 4 of r1 stand.

1. *It has no clean answer for the feed column.* The ruling retires the column at the join (A1 item 5). With no
   outputs into old units, that removes the unit's whole effect on the old pool for its own problem. Keeping the
   column would keep the judged object, but it leaves one id with two bodies, a fed unit and a pool unit, which is
   what "One identity, one path (no A2)" excludes.
2. *It overlaps a decided design.* Grown-cascade option A already gives a grown unit frozen, acyclic links to earlier
   kept units (pack D8). Two mechanisms for one job is the defect P2 names.
3. *No old unit ever hears a new one.* The recurrent wiring among existing units is frozen for good, and the joiners
   form a feed-forward extension of the born pool (unless the joiners of one sleep are wired among themselves, the
   fifth row of 5.2). P4d says the brain "feeds them into the LIQUID RESERVOIR". After such a join the unit no longer
   drives any unit that was there before it. Whether that still counts as feeding the reservoir is the owner's call
   (section 10).
4. *It leaves the family of pools the tuned configuration was selected in.* Advocate 2's point for the coin was that
   "A4 keeps grown pools inside the ensemble that selection evidence covers" (A4). Under the 8 to 1 mix the coin
   leaves that family too (D2), so this cost is shared.
5. *It fails the project's law test by design.* The red of that test is "naive append, where the new index has
   out-degree 0" (A2).

One cost is the same for every join form and absent from feed-only: each joined unit is one more input for every
later learner. [RECORD] On the one fixture where that was read, "eight irrelevant units beside two useful ones already
cost the learner a quarter of its seeds, and fifty-two cost all of them" (pack D7).

## 6. Numbers for the law as built

All [DERIVED]: hand arithmetic for the law in section 2, each checked against the replica (16 runs per setting). The
replica prints sixty comparisons of a mean with its law. A script over its output finds 53 of them within 2.4 standard
errors. The other seven are all the absolute mean weight at settings where the law is about zero; an absolute value
cannot average to zero, so those sit at the noise floor the replica file describes (3 to 6 standard errors above the
law). None is a project measurement. *The pool* here is the weight table only. *The 8 to 1 mix* is the one the
project's test uses for grown units, batches of 8 excitatory then 1 inhibitory (B4). The build report adds that "the
live batch size is the admission's" (A5), so the live mix is not fixed yet. Leaves are not modelled.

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

**D2. Under the 8 to 1 mix the coin stops keeping the drawing law.** One of the ruling's reasons for the coin was that
"A4 claims only that the drawing law is kept; its debt is small" (A1). The law is kept while half of all entries match
the joiner's sign. The coin's docstring says so (B2): "2/(N+1), so with half the entries sign-matched each ends at N
w.p. 1/(N+1)". The ruling's "Expected out-degree of N is about `N*k/(N+1) ~ k`" (A1 item 1) rests on the same half.
The test on main checks the law for "One join from the born pool" (B6), where the half holds. As the pool
grows under an unbalanced mix, three things move away from it.

1. *The matched share is no longer one half.* This part is the coin's own. Amendment 1's sign-forcing makes positive
   weights the majority as joined rows accumulate. The positive share of all entries is 0.56 at 512 units, 0.66 at
   1,024, 0.80 at 4,096, and it tends to 0.89. So an excitatory joiner takes about 9.0, 10.5 and 12.8 entries at those
   sizes (limit 14.2), and an inhibitory joiner about 7.0, 5.5 and 3.2 (limit 1.8). The replica's count of re-pointed
   entries per join rises the same way: 8.25 averaged over the joins up to 512 units, 9.06 up to 1,024, 10.72 up to
   4,096. [UNSIGNED] A project check exists (the accuracy reviewer's): the law test of B6, run at a later join under
   the test's own sign mix, should read about 10.5 against 8.0 at 1,024 units, outside its tolerance of 1.41.
2. *Where an entry's source is depends on the sign of its weight.* Most of this is the sign rule, not the coin. A fresh
   draw at 512 units that obeys Amendment 1's sign rule would put a joined unit behind a positive-weight entry with
   probability 0.64 and behind a negative-weight one with probability 0.18. Under the coin a born entry gets 0.71 and
   0.14 (D1). At 1,024 units the pairs are 0.84 and 0.40 against 0.92 and 0.26. Over all entries, born and joined rows
   together, the replica's share with a joined source is 0.45 at 512 units, 0.68 at 1,024 and 0.90 at 4,096, against
   0.50, 0.75 and 0.94 under a fresh draw.
3. *The argument that the law is kept needs an independence the ruled coin does not have.* Advocate 2's induction says
   "the coins and weights stay independent" (A4). The coin as ruled is chosen by the sign of the weight, so an entry's
   source and the sign of its weight are dependent from the first join (the independent reviewer's point).

With joiners alternating in sign, the shares stay at the fresh-draw values (replica: 8.0 re-pointed per join at every
size, and the joined-source shares 0.50, 0.75 and 0.94). [UNSIGNED] A coin of k divided by the number of sign-matched
entries would give every joiner about k outputs whatever the mix. It would not repair point 2. Either change alters
the ruled law, so it is the join thread's call. No claim is made here that the drift matters for behaviour: that is
what a retention read would measure (R5).

**D3. The cost of the coin as built, and the other costs that grow.** Row N costs 2k = 16 draws. The coin costs one
`rng.random()` per sign-matched entry, and `draw_join` first builds the list of all of them (B2). Replica counts under
the 8 to 1 mix: 410 thousand coin draws to grow from 256 to 512 units against 4,096 row draws, and 47 million by 4,096
units. For a balanced mix the total is k N^2 / 4: 2 x 10^8 draws to reach 10,000 units, 2 x 10^10 to reach 100,000,
2 x 10^12 to reach a million. Under the 8 to 1 mix the same arithmetic gives 1.6 times that, 3.2 x 10^12 (it
reproduces the replica's four counts within 0.2%). The join design says it in its own words: "At 10^6 units this is
out of reach" (C3, F6). Its scale clause keeps "the per-row result bit-identical" (C4). That clause is a
recommendation of the design's first round; the second round records that reviewer C confirmed it (C5), and r3's own
scale item lists other work and does not repeat it (C6). It removes the scan but keeps every draw, because the same
draws must be consumed in the same order.

[RECORD] Three more costs grow with the pool under every join form (C3, C6): the whole table is recompiled at each
join and at each replayed row at boot; the readout gains a weight per unit; and the transaction re-reads earlier
problems. [UNSIGNED] The last one is not in any count, and by section 5.3 it is the one the choice of form changes
most. So r1's headline, that the coin needs a different sampler, is true of its draws only; it does not show that the
draws are the cost that matters.

**D4. A skip sampler follows the same law with about 9 draws per join.** Independent coins of probability p over a list
are the same law as jumping ahead by geometric gaps: one draw per selected entry, plus one. Replica check over 2,000
matched entries at p = 2/501, 20,000 trials: the selected count has mean 8.02 against 8.00 for the coins (law 7.98) and
variance 7.93 against 7.86 (law 7.95); the first selected position averages 247 against 249; draws per join are 9.0
against 2,000. [SOURCE a, 36] Generators of this kind run in time linear in the size of what they generate.

- What it needs: the sign-matched entries as two append-only lists in rows-then-slots order. That is possible because
  a weight never changes sign and no entry is ever deleted (B2: a re-pointed entry keeps its weight).
- What it changes: which entries a given seed selects. So it is not the bit-identical change the join design's scale
  clause asks for (C4), and every pinned join fingerprint in the tests moves.
- What it does not change: any stored join. `apply_join` applies journaled rows and "neither draws" (B2), and the
  journal row holds "the retargeted (row, slot) list" (A1 item 6). So swapping the sampler later invalidates nothing
  that was stored. r1 said the swap was cheapest before the first live join. That did not follow, and it is withdrawn.
- When: the join design puts its scale work "owed before a live caller runs beyond fixture sizes, not before the first
  build" (C4). The sampler belongs there, as a replacement (P2: one sampler survives), gated on the law test (B6) and
  its biased-coin red.

**D5. The mean weight and the top eigenvalue under growth, with the coin as built.** Law: born rows keep mean zero, so
the ruling's "no mean drift by construction" (A1 item 1) is right for them. A joined row's entry from a joined
source has mean (net sign of the joined units) x w/2.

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

1. Under the 8 to 1 mix the mean line is crossed at about 1,480 units. The outlier line is crossed somewhere between
   1,024 and 4,096 units: at 2,048 the replica reads 0.624 against the line at 0.612, which is too close to place,
   and the accuracy reviewer's own estimate puts 2,048 just under the line. With only excitatory joiners the outlier
   line is crossed between 512 and 1,024 and the mean line at about 1,040.
2. The project's measurement runs at 257 and 512: "Measurement points, never caps: 257 is the smallest N above the born
   256, 512 its first doubling" (B3). At both sizes the replica shows the top eigenvalue at the born pool's level and
   the mean far under its line. So that test should report no finding, and the crossing the law predicts lies past its
   last point.
3. D-89 estimates the shift as "about (w/2)(frac_exc - frac_inh)" (A1). That is the mean of the newest joined row,
   which is 0.049 at 512 units under the 8 to 1 mix, just under the 0.051 line, and tends to 0.097. The test reads the
   "mean over all n*k entries" (A5), which is 0.015 at 512, because the 256 born rows keep mean zero and the earlier
   joined rows carry less.
4. Advocate 2's earlier figure, "about N=434 if r ~ 1" (A4), was for a variant in which every re-pointed weight was
   sign-forced. Under the law as ruled the crossing comes later.
5. The report's rule for a homogeneous ensemble, "the outlier is at c<J>" (A2), does not describe this table. At 1,024
   units with only excitatory joiners, k x mean is 0.40, inside the bulk, while the replica's top eigenvalue is 0.650.
   D6 shows why: the mean alone does nothing; the rise needs loops through the joined units.
6. With joiners alternating in sign, nothing moves at any size.

What the accepted record says a crossing means: it "is a FINDING for the growth arc (reported, with the outlier), never
a reason to drop Dale's sign", and the outlier line is "never a stopping rule or a cap" (A1). Advocate 2 alone wrote
that "the owner decides between Dale on recurrent edges and zero mean. It never becomes a cap." (A4).

**D6. With the coin switched off, the top eigenvalue does not rise.** If no old row is ever changed, each joiner
listens only to units that joined before it, and to itself. In order of joining the weight matrix is then block
lower-triangular, and its eigenvalues are those of the born block plus, for each joiner, the sum of its weights onto
itself. One self-entry is at most w = 0.25 in size. To pass the born pool's 0.421 a joiner would have to draw itself
at least twice, which has a chance of about 28/N^2 per join, and draw large weights both times. So for any sign mix
and any size the top eigenvalue stays the born pool's, except in well under one run in a hundred.

The replica's second run changes one line (the coin's chance is set to zero) and keeps everything else, random stream
included, so the two runs draw the same rows and the same weights and differ only in the re-pointing.

| Pool size | top eigenvalue, coin as built, 8 to 1 | coin off, 8 to 1 | coin as built, all E | coin off, all E | abs(mean weight), all E, both runs |
|---|---|---|---|---|---|
| 512 | 0.425 | 0.421 | 0.434 | 0.421 | 0.019 |
| 1,024 | 0.500 | 0.421 | 0.650 | 0.421 | 0.050 |
| 2,048 | 0.624 | 0.421 | 0.798 | 0.421 | 0.077 |
| 4,096 | 0.691 | 0.421 | 0.886 | 0.421 | 0.096 |

So the rise in D5 is made by the re-pointing. It closes loops through the joined units: an old unit now listens to a
joiner, which listens to old units. The sign rule alone moves the mean weight and nothing else.

What does not go away with the coin off:

- The mean weight is the same in both runs, because it comes from the sign rule in the joiners' own rows. The test's
  mean line (0.051) is still crossed near 1,480 units, with no eigenvalue behind it. A detector on the mean alone
  would report a finding that means nothing for this form.
- A late joiner's mean input is its 8 sources times a mean weight that tends to 0.097: about 0.78 of its sources'
  mean activity per step (the independent reviewer's figure, which it read as an outlier; with the coin as built the
  replica's 0.50, 0.62 and 0.69 do head that way). Below 1, so the drive does not build up along chains of joiners.
  With only excitatory joiners the figure is 1.0, which is the edge. Whether late joiners fire more than born units
  is a question about the spiking host.

Limit, for D5 and D6 alike: this is the plain weight matrix. The research report itself warns: "The pool is a
thresholded, quantized spiking host, so the linear spectral radius is only a proxy" (A2).

## 7. What the outside literature adds

Only the gaps the 2026-10-29 report named were fetched. `SOURCES.md` marks which sources were read as abstracts only.

**7.1 The one growing-reservoir paper read today does not wire new units back into old ones.** [SOURCE a, 30] Dang and
Wang's recurrent stochastic configuration networks add reservoir nodes one at a time, or in blocks, while the network
is being trained. In the node-by-node form the reservoir matrix is lower-triangular in order of addition: a new node
receives from the existing nodes and from itself, and no existing node receives from it. In the block form each added
sub-reservoir has its own input and recurrent weights and no coupling to earlier blocks in either direction; a
candidate is drawn several times and kept only if it satisfies an inequality on the remaining error; the echo state
property is proved block by block. [SOURCE a, 13] Progressive networks, which are not reservoirs, freeze earlier
columns and give each new column lateral inputs from them. [SOURCE b] Both are the form of section 5.2 that re-points
nothing. They close part of the 10-29 report's gap: units are added during training, though not during free running.

Two limits on what this shows. It is one reservoir paper, read by passage, plus one abstract. And that paper refits
its whole readout on all the data after every addition, so it never holds a saved readout: it says nothing about
never-forget. The growing echo-state network of Qiao and others, which the 10-29 report could read only as an
abstract, is still unread.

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

**7.3 Does structure beat a random draw in a reservoir?** The evidence read is mixed and weak. [SOURCE a, 37] Dale and
others compared ring, lattice, torus and fully connected echo state networks of 16 to 400 nodes on task-independent
measures. Sparse simple topologies reached quality similar to complex ones, restricted topologies limited behaviour, a
few percent of extra connections made all topologies converge, and the authors read their results as small-world-like
connectivity giving no more dynamical freedom than a fully connected network. At equal size the fully connected
networks scored highest. The same paper cites two earlier studies in which scale-free or small-world reservoirs
improved performance on certain benchmark tasks. [SOURCE b] A locality rule is a restriction of the same kind, so this
is weak evidence that a distance rule would not improve the pool as a reservoir in general, and it leaves room for a
gain on particular tasks. Limits: rate-based networks, at most 400 nodes, no spiking, no growth. [RECORD] The 10-29
report holds one more result in the other direction, an online rewiring rule reported to improve a liquid at fixed
size (Roy and Basu 2016, A2); the ruling reserved that route (A1). It was not re-read today.

**7.4 Scale.** [SOURCE a, 36] as in D4. [SOURCE a, 38] The creation and deletion of synapses has been simulated for up to
a billion neurons with a variant of the Barnes-Hut algorithm, with a proved cost of n log^2 n later tightened to
n log n. [SOURCE b] Barnes-Hut is a method for interactions that depend on distance, so I read this as distance-based
partner choice at scale; the abstract does not say so in those words. If Luan's answer to question S makes a distance
rule bind, a known method exists to make it scale. It would still need a position for every unit.

[UNSIGNED] One engineering point for the far end, separate from reservoir quality. The table stores 8 entries per
unit, today as a 64-bit source and a 64-bit weight each: about 130 bytes per unit, so about 130 GB at a billion units,
ten times what one 12 GB card holds. A pool that size is split across devices, and a uniform draw has no locality, so
almost every entry would cross a device boundary. That is a reason a distance rule could matter at that size whatever
it does for the reservoir's quality. It needs positions too.

## 8. Has any picking rule beaten a random draw in this project?

[RECORD] In the records read today. Section 11 lists the threads not read.

- **G4 Part D** tried to test the wiring kernel downstream with W1, a kernel-weighted draw of a new unit's afferents
  (pack D5), "an INSTRUMENT ARM in G3's runner, not the engine's live join rule" (pack D6). Its positive control
  failed: "PC-R: FAIL, so the positive control reads REFUSED (insensitive instrument)". After the dilution sweep,
  "T2 cannot be read with G3's present learner at any dilution the W1 world produces" (pack D7), and the test itself
  never ran. So there is no reading either way: a blind instrument, not a null.
- **G3 births** (E1) compared which new units to admit, not which connections to draw: "growing new neurons from
  random-feedback births with a random pick let the brain's own reader learn and hold the problem on 23 of 24 seeds,
  against 0 of 24 for today's per-text witness target". The designed target lost and "retires as the default draw".
  The same record adds "Not shown: that these births beat a single random birth (SHAM, report-only, also 23/24)", and
  the pair filter was carried as "a pre-stated safety trigger, not a measured gain" (E2).
- **G4 T3** (pack D3) read which kernel shape fits the H01 anatomy data. It says nothing about a network doing better with
  that kernel.
- **The join itself**: nothing has run (section 3).

[UNSIGNED] P2's guard says that "Better" requires "a measurement that exists". By that guard no rule can be called
better than the uniform draw today, and no form of section 5.2 can be called better than another.

## 9. Recommendation

All [UNSIGNED]. Nothing here changes a file outside this folder, and nothing here is a decision. The join thread owns
the join and its contrast; proposals go to it through the coordinator.

- **R1. The joiner's inputs (P-in): keep the uniform draw as the working draw.** It changes no existing connection,
  costs 16 draws at any size, and stays inside what the 10-29 research supports ("B1 | **Supported**", A2). The
  outside evidence on structured draws is mixed and weak (section 7.3), and the project has no measurement
  (section 8). On authority: as the records stand a join with a uniform row "does not meet that owner decision" (C6,
  r6), and decision 7 as written makes plain random wiring "a waiver for the slice only". So fixtures and scratch
  brains can use the uniform row, and a live join with a uniform row needs Luan's word first: the waiver of
  decision 7, or Luan's answer to question S.
  - *The strongest case against R1, stated so the debate can test it.* P4d's sentence is the owner's, and a uniform
    draw is the absence of a rule. Biology does not wire new neurons uniformly: the 10-29 report's biology section
    describes silent first synapses and survival by competition (A2). A uniform draw also has no locality, which
    matters once the pool is split across devices (section 7.4).
  - *What would overturn R1.* A project measurement in which a structured draw beats the uniform one on the
    contrast's own endpoints. Looked for: in part. The outside evidence is mixed (section 7.3), and the project has
    no such measurement (section 8).
- **R2. The joiner's outputs (P-out): apply the join design's staging rule to the re-pointing as one part.** This
  replaces r1's recommendation to keep the coin's law for now. The join design already says: "The join is staged
  behind a named, pre-registered dev-seed contrast (joined vs kept feed-only, plus a same-process re-read). If the
  join shows nothing, it is not built into the live path (P8)." (C6, r3 item 6). P8 asks for attribution of "which
  part of the invention produced the gain, by per-item neuter rather than by the total moving". A join is three parts
  at once: the unit enters the pool with its row and its encoder row, its feed column is retired, and old entries are
  re-pointed. The contrast as drafted moves all three together. So: no live join re-points an old entry until a read
  attributes a gain to the re-pointing itself (R5).
  - This is not a new default and not a pick. The standing ruling (A1) and r3 keep the coin. A join that re-points
    nothing is a candidate with costs of its own (section 5.4).
  - If the reads come out underpowered, the result is "INCONCLUSIVE, not a null" (POLICIES P8 amendment) and licenses
    nothing in either direction. Seeds and sizing are the join thread's, under P1.
  - If the join shows nothing at all, the later records already say what follows: "Otherwise: NOT MET; the join is
    not wired live; the seam's deletion is proposed (P8)." (C7).
  - If JOIN and JOIN-NOCOIN read the same on reuse, in a comparison whose planted case has shown that it can see an
    effect (R5 b) and that is sized to see the claimed gain, that is a null for the re-pointing as one part. The
    policy then applies as written: the null is recorded with the scale it was measured at, the re-pointing stays
    off the live path, and deleting it waits for one re-test at least ten times larger (POLICIES P8 amendment, items
    1 to 3). A live join without the coin would depart from item 1 of the standing ruling, so that call belongs to
    the join thread and the integrator.
  - If Luan's answer to the fourth question of section 10 makes the re-pointing part of the drawn feed, another clause
    would be the one to read: a measured null "never deletes an owner-drawn part", "its implementation is reverted,
    it is not claimed, and the owner decides on the evidence" (POLICIES P4d). That clause names the two networks, the
    reservoir and the return path. Whether the feed belongs with them is also Luan's to say.
  - If the dose read shows a retention breach under the coin while the coin-off twin holds: the standing ruling wrote
    its abandonment test for a different twin, one that keeps the feed, and gave the consequence as "Then function
    preservation is load-bearing and the criterion is built first" (A1). Whether that sentence covers a breach read
    against a coin-off twin is the integrator's call. The criterion it names is the reserved takeover by activity,
    which still changes old rows; a join that re-points nothing is not on that path.
  - If re-pointing shows both a reuse gain and a retention cost, the trade is decision 2, which is Luan's.
- **R3. The weights (P-w): keep as ruled.** Ask the join thread to add sizes past 512 to the spectrum test (for example
  1,024, 2,048 and 4,096), because the law puts the first crossing at about 1,480 units and the test's last point is
  512. What a crossing means is already on record: "never a reason to drop Dale's sign" (A1).
- **R4. Scale, in two parts.**
  - *The coin's rate* (D2, point 1). At the contrast's own size the question does not bite: with m joiners on 256
    units the matched share is still about one half, and both rate rules take about k entries. It bites past the first
    doubling (9 against 8 at 512 units, 10.5 at 1,024, 14 in the limit). So it has to be settled before any read or
    any growth that goes past the first doubling, the dose read of R5 included.
  - *The sampler* (D4). On the scale clause's own timing, as a replacement, gated on the law test.
- **R5. Two reads to add.** Both are proposals to the join thread.
  - **(a) A retention dose read.** This is the kind of measurement the 10-29 abandonment test asked for (retention on
    already-solved problems as joins accumulate), with a different twin, at the size where the arithmetic says the
    damage would be. Take one saved problem Z whose readout was fitted on the 256-unit pool. Let seed-law joins under
    the test's sign mix take the pool to its first doubling at least; the tests' own helper already does this for the
    table (B4). Run two arms on the same seeds: the coin as built, and the same joins with an empty re-point list.
    Re-read Z's held-out accuracy at marks along the way, learning off, on a reset copy.
    - Positive control: the contrast draft's planted harm, "joins whose re-pointed entries carry flipped weights"
      (C7), must fail it.
    - Sanity check: the empty-list arm is predicted to read exactly its pre-join value at every mark (section 5.3).
      If it does not, the instrument is wrong or this note's derivation is.
    - Why a dose: the contrast joins m units onto 256, so it re-points about 8m of 2,048 entries. A clean result at
      that dose says nothing about 512 units, where the law leaves 29% of the positive born entries in place
      ("Every null names its scale", POLICIES P8 amendment).
    - Cost: it needs no grown unit and no teaching after Z is saved, and by the excerpts no change to project source.
      The law test already swaps the coin's rate in a test-only subclass (`_BiasedCoin` overrides `_retarget_p`, B6).
      A subclass that returns 0 is the coin-off twin: it consumes the same random draws, so both arms draw the same
      rows and the same weights. An empty re-point list is also what a drawn join gives by chance about once in three
      thousand, and the refusals that `apply_join`'s docstring lists do not include it (B2). I did not run it.
    - Reading: this is the build report's item 2, `retention_ok` "before vs after each join", with the coin-off twin
      in place of the feed-kept twin (A5). "It can stop a join; it decides nothing" until it is sized.
    - Limit: seed-law joiners are not grown units, and they may fire differently. This read shows what re-pointing
      does at dose. The bystander read of (b) covers grown units, at the contrast's small dose.
  - **(b) In the contrast, one arm and one read.**
    - The arm JOIN-NOCOIN (section 1). JOIN minus JOIN-NOCOIN on the primary is what re-pointing adds to reuse.
      JOIN-NOCOIN minus FEED is what entering the pool adds without it.
    - The read: a bystander problem Z, re-read in every arm right after the joins and before the same-process re-read
      of problem A. JOIN minus FEED on Z is the cost of re-pointing at the contrast's dose. JOIN-NOCOIN minus FEED on
      Z is predicted to be exactly zero, which checks the instrument.
    - A red the arm owes. The draft's planted reuse effect makes B's labels "a function of the joined units' input
      slots" (C7). The readout can read the joined units directly in JOIN and in JOIN-NOCOIN alike, so that plant
      cannot tell the two arms apart. The new comparison needs a planted effect that can reach the readout only
      through re-pointed entries, on which JOIN must beat JOIN-NOCOIN. One possible form: the draft's plant, read with
      the readout held at zero weight on the joined units. Without such a red, a zero difference is a blind
      instrument, the failure of section 8.
    - How the arm enters the draft's decision rule is the join thread's to write.
    - A precondition for both exact-zero predictions, here and in (a): Z's readout reads only units that existed when
      Z was saved, with zero weight on later joiners by name.
  - **(c) A caution about the draft's stop rule.** "a drop beyond V-M is reported and stops that seed's JOIN arm
    (recorded as a miss)" (C7). If the prediction of section 5.3 holds, a kept unit's own problem drops when its feed
    column is retired, in JOIN and in JOIN-NOCOIN alike. Then both arms stop before problem B is taught and the reuse
    difference is never read. Z, read before the stop, is the read that survives. JOIN against JOIN-NOCOIN cannot
    tell such a miss from the feed's retirement, because the retirement is common to both. The arm r1 proposed can: a
    join that keeps the feed column, for the instrument only, since it can never be a live design ("One identity, one
    path", A1).
- **R6. Questions for the join thread.**
  1. The retention check compares "before vs after each join" (A5). With a bound above zero, losses could add up over
     many joins unless the reference is each problem's score when it was saved. Which reference does the transaction
     use?
  2. Is a refused join retried? The join's random stream is keyed by N (B1), so a retry at a larger N draws anew. The
     effective rule is then a coin draw that is kept only if the guard passes, which is a different law from the coin.
  3. Are refusals reported per pool size? A refusal rate that rises as saved problems accumulate would be a cap in
     effect, against "No cap anywhere" (A1).
  4. When a sleep joins several units and the check fails, which join is refused?

## 10. What is Luan's

1. **Decision 2** (section 5.3): may a saved answer be disturbed by what comes later, and, if the answer is (a), which
   reading of (a) is meant. It decides which family of output rule is allowed at all.
2. **Decision 7, as written** (section 4): may the first slice use plain random wiring. A live join with a uniform row
   is plain random wiring.
3. **Question S, new** (section 4): does decision C's wiring rule apply to connections inside the reservoir?
4. **Does a join that re-points nothing still count as feeding the reservoir** (section 5.4)? After such a join no
   unit that was there before it hears the new one. P4d's drawing is the owner's.
5. **The first live join** (C6: "First run on the live brain stays Luan's own yes").

Not pending, listed so it is not a surprise: if old entries are re-pointed, growth under the test's mix crosses the
spectrum test's lines somewhere past 1,000 units (D5). The accepted record says a crossing is reported and is "never a
reason to drop Dale's sign" (A1).

## 11. Limits of this note

- No project code was run. The replica is not the pool: it has its own random stream, no spiking host, no gain, no
  encoder, no feed and no leaves, and its eigenvalue is an estimate. Whether a re-pointed connection changes a saved
  answer at all is a question about the spiking host, and nothing here answers it. The prediction that a join which
  re-points nothing leaves bystander answers untouched is in the same position.
- That prediction assumes reads on a reset copy of the pool and nothing in the pool's step that couples all units.
  The ruling has no normalisation (A1 item 4), and the leave reds point the same way. Neither is a run of this case.
- The 8 to 1 mix is the test's mix. The live mix depends on the admission's batch size, which is not fixed.
- Sources 31 to 36 and 38 were read as abstracts only, source 30 by passage, source 37 in part. Two sources could not
  be read (`SOURCES.md`).
- The 10-29 files live outside git. They are copied into the pack with their hashes.
- Not read: the survival-draw design of 12-08, the G9 re-cut beyond its width lines, and the encoder thread (PR 14).
- I did not check whether any join has run on a real brain. The records of 12-05 say the first one is Luan's own yes.
- The accuracy reviewer did not check the eigenvalue columns beyond its own estimate, whether any gate redraws from a
  journaled seed, or whether a leave changes the weight table.
- The parts that are new since r1 (D6, the baseline in D2, sections 5.3 and 5.4, and R2, R4 and R5) have been through
  no debate round: neither debate reviewer saw them. One senior review read them as committed in r2 and found the two
  gaps that r2.1 closes (the branches of R2, and the red that R5 (b) owes). Nobody has reviewed those two additions.
  All of it goes to debate round 2 together with the engine design draft.
- Whose words each quote is was checked a second way for r2.1. A script maps every quote to the pack block that holds
  it, and each mismatch with the label cited beside it was read by eye. Three attributions were sharpened: the
  design's second round against its decided third round, twice, and the standing of the scale clause.

## 12. Ambition record

Axis: depth. Rungs: (1) summarise what papers say about choosing connections; (2) map every candidate onto this pool's
code and records, derive its guarantees and costs by hand, check the arithmetic a second way, and specify the read
that would decide; (3) run the deciding comparison on the project's own pool. Picked: rung 2. Rung 3 is ruled out here
by this thread's standing instruction (no code changes, no heavy jobs), by the leak warning on the host, and because
the contrast and its seeds belong to the join thread. Outside judge: the pool's code on main, the cited sources, the
replica as a second derivation, a script over the quotes, and two reviewers who did not write this, one of whom never
saw it.

Range pass. The artifact is a rule that wires one new unit into a table of fixed fan-in, for a pool that must keep
saved answers and grow to millions. Methods borrowed: random-graph generation (the skip sampler, D4), random-matrix
spectra (D5, D6), dose-response from pharmacology (R5 a), and an adversarial pre-mortem of the join's own guard
(section 5.3, R5 c, R6).

## 13. Sources

`SOURCES.md`, round 4 (entries 30 to 38), and entry 13. Saved pages stay local and are not committed.
