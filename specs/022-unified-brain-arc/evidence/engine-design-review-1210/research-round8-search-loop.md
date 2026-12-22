# Research round 8: does an offline search loop fit the engine? (2026-12-11, 02:26 CST)

Luan wrote in the project chat on 2026-12-11 at 02:15 CST: "Readout that forgets by design is not acceptable,
offline search loop needs more review to see if it fits the SNDL Engine" (note N23 in
`pack/RELAYS-coordinator-1211.md`). The coordinator asked this thread to "report a fit/no-fit recommendation".

Docs only. This file decides nothing. It states the loop as a candidate, sets rule text beside each part of it,
says what seven outside sources show, and ends with a recommendation that is labelled as one. Every passage quoted
from a policy, the plan, the spec, the tasks file or the owner's diagram is copied whole in
`pack/EXCERPTS-search-loop-1211.md` (passages X1 to X30). The papers are paraphrased, not quoted. Nothing was
installed or run. The fetched pages are not in the repository.

## Whose words are whose

- The loop is Gemini's, in the advice Luan brought (note N20). Its heading is "Outer Loop: Neuroevolution (Offline
  in Sim)". It evolves the pool's first size, its split of exciting and damping units and its wiring density,
  "using CMA-ES or NEAT". It evolves the time constants, the delays and the spectral radius. It evolves the
  readout's forgetting factor, "STDP learning rates, and neurogenesis error threshold". The candidates are scored
  in a physics simulator of a robot: "Evaluate evolutionary candidates in physics simulators".
- The words scratch brains are not Gemini's. They are this thread's, from round 7's third question, and the
  coordinator's. Gemini wrote of a simulator. This file keeps both readings apart where they differ.
- Luan's ruling (note N23) is on the readout. That it also takes the forgetting factor out of what such a search
  could pick is this thread's reading. The G5 thread's relayed answer was that "only lambda = 1 is admissible"
  (note N22).

## What the engine already has that is a search

The plan and the policy already hold searches. None of them is the loop above. Status lines say where each was
read (rule 5 of the design's section 0).

| Search | Where it is written | What it searches | When it runs | What it must beat | Status as read on 2026-12-11 |
|---|---|---|---|---|---|
| S1. The sleep mask search | Plan row G6 (b): "Neuron-mask annealing by JOINT-MASK VALIDATION" (X22). It is the one search the owner drew: "(Either Simulated Annealing or something different)" (X10) | Which of a solved problem's new neurons and synapses to keep | In sleep, after a solve | "no-prune, the incumbent, greedy and equal-budget random search" (X22); red G-R6 (X23) | G6 thread, pull request 24: unconfirmed, owner idle (design row P13c). The plan's audit says "No simulated annealing exists in the tree." (X24) |
| S2. The lake access search | Plan workstream A, tasks T105 to T107; spec FR-040 and SC-018 (X12, X14, X18, X19) | "derived cache/index/access configurations"; "Annealing searches storage/access configurations, not truth, labels or safety rules." | Offline or in sleep, on copies | "unchanged, LRU/recency, greedy and equal-budget random controls" | All three tasks are unchecked in `tasks.md` on `origin/main` at 6380fd807 (X30). This thread read no owning thread for them |
| S3. The self-build search | Plan Phase 5, tasks T072 to T074; spec FR-025 and OD-2 (X15, X17, X20, X28) | Diffs to the brain's own code "on declared mutation surfaces". Task T100 adds bounded parameter surfaces to it, "only after T073/T074" (X29) | The passages for these tasks name no cadence. The self-build route that exists is "night-cadenced" (X1) | A staged evaluator on evidence the candidate cannot write | Unchecked on `origin/main` (X28). The plan, in a note dated 2026-09-15: "Phase 5 still waits on Phase 4 -- T077-T082 open, no c-exit." (X15). Its audit table: "the self-build route fires, has kept zero self-modifications, breaker latched" (X25). This thread read no later record of either |
| S4. The fitted map | Policy P4d: "anatomical data is a fitted prior that must beat a shuffled copy" (X8) | The passage does not say | The passage does not say | A shuffled copy | Plan row G7, tests T1 to T4. G4 thread: unconfirmed, owner idle (design row P14c) |

Two more lines of the plan bear on the form. The plan uses the words offline design instrument once, for an adjoint
solve, which is "allowed only as an offline design instrument whose tape is confined to fluid state" (X27). And the
plan runs its engine campaign where the candidates of a search would run: "Run in scratch brains (throwaway homes,
never the live lake)" (X16).

## The loop, cut where the rules cut it

The third column is rule text. The fourth is this thread's reading and is marked as a reading.

| Part of the loop | Gemini's form | Rule text | This thread's reading |
|---|---|---|---|
| A. It searches values (time constants, learning rates, the growth threshold) | The winner's values are evolved offline | P1: "never keep a constant fixed" (X3). P4d: "each problem's growth spends a budget relative to a persisted running baseline (P1)" (X8) | A value frozen from a search is still a fixed constant |
| B. It searches structure (first size, the split, wiring density) | The winner's structure is the starting pool | P4d: "Grow only while a problem's solved predicate fails"; wiring is by rules, "not a copied diagram"; the engine's control is "a presized growth-OFF twin at the same neuron budget; random growth" (X8) | The engine's own size is grown, not searched. The presized twin is the one place where a searched size has a job: it makes the control a fair one |
| C. It searches rules (which plasticity rule, at which rate) | Rates are evolved; the rule is given | P4d: the named mechanisms "are examples, chosen by a benchmark that exists" (X8). P2: "requires a measurement that exists"; "build the benchmark first" (X5) | A rule enters by an A/B in the row that owns it. The G5 thread's answer on a new readout rule was "Not admissible as written." (note N22) |
| D. Who runs it | Offline, in a simulator. The advice does not say who runs it, or when | P0: the brain is not "a fixed artifact that a human upgrades between releases" (X1). Spec FR-025: "The proposer is INTERNAL-ONLY (owner, 2026-08-19): no external LLM, API, or third-party model generates candidates" (X17) | A search library is not a model, and P7 accepts a library. If a person runs the search and installs the winner, that is the form P0 names as the thing not to build |
| E. Where it runs | A robot simulator | Plan row G9: "Run in scratch brains (throwaway homes, never the live lake)" (X16). P4: one brain is "not a process-wide singleton (the daemon, a chat session, and a test each legitimately own an instance)" (X6) | Many scratch brains built by the one construction path are not a second brain |
| F. What leaves it | A configuration that becomes the brain | Plan A2: "An optimizer returning a lower training objective is not a demonstrated lake improvement." (X14). Spec SC-018: "A lower training objective or a retained incumbent after a failed search is not a passing improvement claim." (X19). Spec OD-2: a diff that touches the evaluator or the envelope "requires per-instance owner approval" (X20) | The output of a search is a challenger. It still owes the row's own test against the incumbent and against a simpler search, with the search's cost counted |
| G. What it is scored on | The advice names no score. Candidates are evaluated in simulators with random changes | P4d: solved is "scored on data the growth did not fit" (X8). Plan A1: "no held-out query informs the search" (X14). P1 amendment: "A campaign's seed count is a constant like any other, so P1 binds it: derived, never habitual." (X4). P8: "A success criterion with a reachable RED." (X9) | The engine-level score is the G9 campaign, which is on hold: "G9 does not freeze and spends no confirmatory seed until the new readout-encoding row" decides (design row P18). So an engine-level search has no counted score to run on today |
| H. The body | A physics simulator is the test bed; the advice names no arm | P0: the envelope is "never a target of it"; "the brain may rewrite what it thinks, never what stops it" (X2). Plan Part I: "a scene or loader change stays an envelope-approval event" (X26) | If the test bed is the arm's own scene, a change to it is an approval event. This thread found no text on a scene in a scratch home |

## What the outside sources show

Numbering continues from round 7 (sources 56 to 64). Each line is a paraphrase.

| No. | Source | What was read | Outer loop | Inner loop | What carried over | Limit that bears here |
|---|---|---|---|---|---|---|
| 65 | Najarro and Risi, Meta-learning through Hebbian plasticity in random networks (2020) | Abstract; full text by passage | Evolution strategy over one Hebbian rule per synapse | The rules set the weights during each lifetime | A simulated walking robot adapted to leg damage it was not trained on, with high variance on that case | Every lifetime starts from random weights. Nothing learned in a lifetime is kept |
| 66 | Jordan, Schmidt, Senn and Petrovici, Evolving to learn (2020, arXiv copy) | Abstract; full text by passage | Evolution over short symbolic plasticity rules for spiking networks | The evolved rule trains the network | Rules found on a family of tasks; known rules were found again | The authors name overfitting of the search as open work, and cap rule size to limit it |
| 67 | Jaderberg and others, Population based training (2017) | Abstract; full text by passage | A population trains at once; weak members copy a strong member's weights and settings | Ordinary training | A schedule of settings found during training, not one fixed set | A weak member's own weights are overwritten by the copy |
| 68 | Kumar, Fu, Pathak and Malik, Rapid motor adaptation (2021) | Abstract; full text by passage | All training in simulation over random terrain and body settings | A module estimates the conditions from recent motion; no weight changes on the robot | A legged robot ran on real ground with no further tuning | Training has to span what the robot will meet; the on-robot part does not learn |
| 69 | Tobin and others, Domain randomization (2017) | Abstract only | Training on random simulated images | None | An object detector trained in simulation worked on real images | One vision task. Not a study of a learning robot |
| 70 | Mouret and Clune, MAP-Elites (2015) | Abstract only | An archive of the best candidate per cell of a chosen grid | None | Many different good candidates, not one winner | A search method. The plan already adopts it in task T074 |
| 71 | Cawley and Talbot, On over-fitting in model selection (2010) | Abstract only | Any tuning of settings against a score | Ordinary training | Not applicable | Tuning settings against a score can overfit that score, often by amounts comparable to the gaps between methods |

Read together, as this thread's reading: the outer loops of 65 and 66 output learning rules, which in 65 are fixed
numbers that include learning rates. In 65 every lifetime starts from random weights, which is the opposite of a
brain that lives in one lake. The robot work that carried over from simulation (68, 69) has no learning on the
robot at all. The one method that tunes settings while learning goes on (67) does it by overwriting learners.
Source 71 is about the risk that the plan's rule on held-out data guards against; no passage says the plan took
it from there.

## Three forms the loop could take

- Form 1, the loop as Gemini wrote it, on the reading that the brain does not run it. An evolutionary search runs
  offline in a simulator and the winner's size, wiring, constants and thresholds become the brain. That a person
  runs it between releases is this thread's reading; the advice does not say who runs it, or when.
- Form 2, an instrument. A search runs on scratch brains inside a pre-registered campaign and hands a challenger,
  or a fairly sized control, to the row that owns the comparison. Nothing it outputs enters the live brain except
  through that row's own test.
- Form 3, the brain's own search. The brain searches in sleep or on its night cadence, records the search in the
  lake, and promotes only what passes. Searches S1 to S3 above have this form. None of them searches the pool's
  size, time constants or rates.

## What each answer would lead to (written before the debate)

- If the loop fits as written (form 1): it is a new part that the owner's diagram does not show, so it would need
  a plan row of its own and Luan's word, and an exception to P1 for the frozen values.
- If it does not fit in any form: nothing changes. Searches S1 to S4 stay as they are.
- If it fits only in forms 2 and 3: no new row. Form 3 is already rows G6 (b), A and Phase 5, each waiting on its
  own conditions. Form 2 becomes a question for the threads that own a control or a comparison.

## The debate, and the recommendation

A debate round read this file at commit 1315f0da1. Its result and the recommendation are the last section of this
file. The corrections it led to are listed there, and the text above is the corrected text.

## Not fetched or not read

- The journal page of source 66 refused the fetcher. The arXiv copy was read. This thread did not confirm that the
  two texts are the same.
- Sources 69 to 71 were read as abstracts only.
- No code of any source was read, installed or run. No search was run on any brain.
- This thread read no record of who owns workstream A or Phase 5 today.

## Added 2026-12-11, 02:46 CST: the read, the debate, and the recommendation

Three read-only readers took this file at commit 1315f0da1 from 02:29 CST. Two were each assigned a side and one
checked the quotes. Their reports are typed in full in `debate/r8-search-loop-for.md`,
`debate/r8-search-loop-against.md` and `debate/r8-search-loop-accuracy.md`. Reviewers C and D answered the same
file through the coordinator (note N25, which is the coordinator's summary and not their own text). There was one
round and no second read: no reviewer has read the corrected text above or this section.

### What the accuracy read found, and what was done

It checked 44 quotes and 42 cells about the outside sources and reported 17 findings. All 17 are accepted and
corrected in the text above:

- Three about quotes: one passage number was wrong (S1), one quote was said of the wrong thing (the adjoint solve,
  not the fluid solver), and one status line dropped the date of the plan note it came from (S3).
- Three about the table of searches: a sentence on P2 cited a passage that does not hold it (cut), two cells of
  S4 said more than the passage says (cut back), and the night cadence of S3 came from an uncited passage about
  the route that exists, not about its tasks.
- Four where this thread's words stood in the column for Gemini's form: a person, between releases, once, a
  tracking-error score, and the arm. The advice says none of these.
- Two about Luan's ruling: it was cited to the wrong note, and its reach to the forgetting factor was this
  thread's inference written as the ruling's own.
- Five about the outside sources: two cells left out a limit the page states (65, 71), and three sentences of the
  closing paragraph said more than the pages or the plan show.

Three readings in the fourth column were also cut or changed because a debater found no text for them: where a
running form starts (part A), the search's record going in the lake (part E), and the missing cost (part F).

### What the two sides and reviewers C and D agree on

1. The loop as written, with a winner installed as the brain, does not fit. The reader assigned to defend it
   reported "CANNOT DEFEND". Every side names P0; reviewers C and D, as relayed, and the reader against also name
   P1. P0 applies only on the reading that the brain does not run the search. This thread's message to reviewers C
   and D carried that reading as if it were the advice's own, and the advice does not say who runs the search.
2. No passage prohibits a search used as an instrument on scratch brains (form 2). It is admitted only inside a
   row that owns a comparison and asks for it, and nothing it outputs reaches the live brain except through that
   row's own test. No new plan row is needed for it. This thread read no row that asks for one.
3. The conditions, taken together from the three sources. From reviewers C and D as relayed: development data
   only, disjoint from the row's confirmatory and held-out items; a matched tuning budget fixed before data, for
   both arms or for neither; the searched twin or challenger frozen before any confirmatory seed. From the reader
   against: a named consumer, the search's cost charged, and an equal-budget simpler search beside it. From the
   reader for a fit: built in the governed tree, and deleted on a null.
4. The brain's own search (form 3) has the form of rows S1 to S3, each waiting on its own conditions. None of the
   three searches the pool's size, time constants or rates. Adding those would be a new declared surface, which
   needs the owner's approval (X17), behind tasks T073 and T074 (X29).

### Where they differ, and what this thread got wrong

- The presized twin. Reviewers C and D, as relayed, and the reader for a fit treat the twin as a place where a
  search has a job. The reader against says the twin's size is given by the words "at the same neuron budget"
  (X8), so there is no size to search. This thread's reading in part B took the first view without saying it was
  disputed. It is a question for whoever owns the G9 comparison.
- How far P1 reaches. The reader for a fit found no text saying a membrane time constant or a learning rate is one
  of the values P1 binds. The reader against holds that an evolved constant is none of P1's permitted cases. This
  thread's part A took the second view. The text does not settle it.
- The precedents. The reader against rates S1 and S3 as weak precedents, S2 as a precedent for procedure only, and
  S4 as not a precedent, because it is a fit to data with a control and not a search over candidates. This thread
  listed all four as searches the engine already has. S4 should not have been in that table.
- A fifth entry. Reviewer C, as relayed, adds the settings that row G10 lets the brain set for itself. This thread
  had read no record of those settings when the debate ran. It read one afterwards (the last section below).
- One point runs against a plain no. Both debaters read P0's row on future avenues, "a newly identified channel
  joins this list and is built" (X1), as covering a search the brain runs over its own pool's settings. On that
  text such a search is open work to be named, not an idea to decline.

### Recommendation (this thread's; it decides nothing)

To the question as Luan put it: the offline search loop does not fit the engine in the form the advice gives it,
and it should not be adopted in that form. Two grounds hold whoever runs the search. Its winner is a challenger
that still owes the owning row's test (part F). And an evolved growth threshold conflicts with P4d, which grows
"only while a problem's solved predicate fails" and against a budget "relative to a persisted running baseline
(P1)" (X8); both debaters stopped there. A third ground, P0, holds only if a person runs the search and installs
the winner, which the advice does not say.

Two narrower things do fit. Both forms are this thread's constructions, not the advice's. Neither needs anything
started now, and neither needs a decision from Luan.

1. As an instrument. Nothing to add to the plan. If a thread that owns a comparison wants a searched control or a
   searched challenger, the conditions in point 3 above are what its pre-registration would carry. That is the
   owning thread's choice, row by row.
2. As the brain's own search over its settings. This already has a design and an owner: the G10 thread's draft
   (the last section below). At sleep the brain proposes one change to one value on a short closed list, tries
   it, and keeps or reverts it by a rule fixed before data. So no new line is needed, and a second one beside it
   would be additive under P2. Most of what the advice would search is not on that list. Whether any of it
   should join the list later is the G10 thread's question, and how far P1 reaches (above) stands in front of it.

Not part of the recommendation: any run. No search was run, and nothing here says a search would improve the
brain. The sources this thread read show such loops working on simulated tasks and on one legged robot. None of
them shows one on a system that must keep what it has learned from one run to the next.

## Added 2026-12-11, 02:50 CST: a record read after the debate, and what it changes

After the section above was first pushed (commit df2b7780a), this thread read the record behind reviewer C's fifth
entry: the G10 thread's amendment draft, `rsi-top-goal-amendment-DRAFT-2026-12-05.md`, on pull request 28 at
66cecbabd. It was read by passage (its head, decisions D5 and D6, part (b) and the section on scale), not whole.
It is not on `main`. Its status line ends "No pre-registration is frozen and no brain has been run." Plan row
G10 adopts that thread's record as it stands (design row P17).

- Its decision D5 is a closed set of values the brain may write: "growth batch size", "teaching-to-replay ratio at
  sleep", "readout learning rate", and two values of the chooser's own. It also lists what is out, among them "the
  prune threshold" and "any owner-ruled constant".
- Its part (b): "At sleep the chooser proposes ONE change to ONE value in the writable set (D5). It is tried on the
  next generation's fresh problems and kept or reverted by a rule fixed before data."
- Its decision D6: "Arming on the live brain is always the owner's own yes."

What it changes in this file:

1. The table of searches at the top lacks this entry, and it is the nearest one to the loop: a search over
   settings that the brain runs, in sleep. Reviewer C's addition is borne out by the record.
2. D5's list holds one learning rate, the readout's, and one size, the growth batch. The pool's time constants,
   delays, spectral radius, wiring density and plasticity rates are in neither of its columns.
3. The first version of recommendation item 2 proposed one new line in Phase 5 and a decision for Luan. Both are
   withdrawn. The item above is the corrected text.
4. One question goes to the G10 thread through the coordinator: whether any of the pool's settings should ever
   join the writable set, given that the reach of P1 over them is not settled.

No reviewer has read this section.

## Added 2026-12-11, 03:19 CST: Luan's answer

Luan wrote in this thread on 2026-12-11 at 03:19 CST: "I approve as recommended". The recommendation Luan had in
front of them is the section above headed Recommendation, as pushed at commit b5d6f0dd6. This thread reads the
approval as covering that section and no more:

1. The offline search loop is not adopted in the form the advice gives it.
2. Nothing is added to the plan for a search used as an instrument. A thread that owns a comparison may ask for
   one, under the conditions listed above.
3. No new line is written for the brain's own search over its settings. That stays with the G10 thread's draft.

It approves no run and no build, and this thread starts none. The design and the plan are not edited for it. The
design's draft 2.7 already points here for this half of Luan's earlier message.

## Added 2026-12-11, 03:20 CST: the G10 thread's answer

The question this file sent to the G10 thread is answered (note N26). This thread read the answer on pull request
28 at 6d590aabf: one paragraph added under decision D5 of the amendment draft. It is a draft on a branch, not on
`main`. In that paragraph's words:

- "the reservoir's own settings (membrane time constants, delays, spectral radius, wiring density, pool plasticity
  rates): OUT." The reason it gives: "one change moves the read of every saved problem at once (P4b)."
- "OUT means the chooser does not write the value"; the pool's existing plasticity "keeps running under its own
  rules and reds, and that is not a D5 move."
- "Pool size N (new units joining the reservoir) is growth, governed by P4d".
- Joining the set later "needs its own dated amendment after rung 3", with six conditions. The first is "P1's
  reach over them ruled". Another is a rule fixed before data that a change is kept "only on zero loss" in a full
  read of every saved problem.

What it does to this file. It settles, for the brain's own search, the point this file left to the G10 thread:
the pool's settings are not something the brain searches now. Recommendation item 2 stands as written. The open
difference about how far P1 reaches is not settled by it; the paragraph names that ruling as a condition.
