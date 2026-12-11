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
- Luan's ruling in the same message removes one searched item: a readout that forgets by design is out, so there
  is no forgetting factor left to search.

## What the engine already has that is a search

The plan and the policy already hold searches. None of them is the loop above. Status lines say where each was
read (rule 5 of the design's section 0).

| Search | Where it is written | What it searches | When it runs | What it must beat | Status as read on 2026-12-11 |
|---|---|---|---|---|---|
| S1. The sleep mask search | Plan row G6 (b): "Neuron-mask annealing by JOINT-MASK VALIDATION" (X22). It is the one search the owner drew: "(Either Simulated Annealing or something different)" (X10) | Which of a solved problem's new neurons and synapses to keep | In sleep, after a solve | "no-prune, the incumbent, greedy and equal-budget random search"; red G-R6 (X23) | G6 thread, pull request 24: unconfirmed, owner idle (design row P13c). The plan's audit says "No simulated annealing exists in the tree." (X24) |
| S2. The lake access search | Plan workstream A, tasks T105 to T107; spec FR-040 and SC-018 (X12, X14, X18, X19) | "derived cache/index/access configurations"; "Annealing searches storage/access configurations, not truth, labels or safety rules." | Offline or in sleep, on copies | "unchanged, LRU/recency, greedy and equal-budget random controls" | All three tasks are unchecked in `tasks.md` on `origin/main` at 6380fd807 (X30). This thread read no owning thread for them |
| S3. The self-build search | Plan Phase 5, tasks T072 to T074; spec FR-025 and OD-2 (X15, X17, X20, X28) | Diffs to the brain's own code "on declared mutation surfaces". Task T100 adds bounded parameter surfaces to it, "only after T073/T074" (X29) | By the brain, on its night cadence | A staged evaluator on evidence the candidate cannot write | Unchecked on `origin/main` (X28). The plan: "Phase 5 still waits on Phase 4 -- T077-T082 open, no c-exit." and "the self-build route fires, has kept zero self-modifications, breaker latched" (X15, X25) |
| S4. The fitted map | Policy P4d: "anatomical data is a fitted prior that must beat a shuffled copy" (X8) | The parameters of the wiring rules | Before use, with a control | A shuffled copy | Plan row G7, tests T1 to T4. G4 thread: unconfirmed, owner idle (design row P14c) |

Two more lines of the plan bear on the form. The plan uses the words offline design instrument once, for a fluid
solver: it is "allowed only as an offline design instrument whose tape is confined to fluid state" (X27). And the
plan runs its engine campaign where the candidates of a search would run: "Run in scratch brains (throwaway homes,
never the live lake)" (X16).

## The loop, cut where the rules cut it

The third column is rule text. The fourth is this thread's reading and is marked as a reading.

| Part of the loop | Gemini's form | Rule text | This thread's reading |
|---|---|---|---|
| A. It searches values (time constants, learning rates, the growth threshold) | The winner's values are evolved once, offline | P1: "never keep a constant fixed" (X3). P4d: "each problem's growth spends a budget relative to a persisted running baseline (P1)" (X8) | A value frozen from a search is still a fixed constant. A search could at most pick where a running form starts |
| B. It searches structure (first size, the split, wiring density) | The winner's structure is the starting pool | P4d: "Grow only while a problem's solved predicate fails"; wiring is by rules, "not a copied diagram"; the engine's control is "a presized growth-OFF twin at the same neuron budget; random growth" (X8) | The engine's own size is grown, not searched. The presized twin is the one place where a searched size has a job: it makes the control a fair one |
| C. It searches rules (which plasticity rule, at which rate) | Rates are evolved; the rule is given | P4d: the named mechanisms "are examples, chosen by a benchmark that exists" (X8). P2: "requires a measurement that exists"; "build the benchmark first" (X5) | A rule enters by an A/B in the row that owns it. The G5 thread's answer on a new readout rule was "Not admissible as written." (note N22) |
| D. Who runs it | A person, between releases, in a simulator | P0: the brain is not "a fixed artifact that a human upgrades between releases" (X1). Spec FR-025: "The proposer is INTERNAL-ONLY (owner, 2026-08-19): no external LLM, API, or third-party model generates candidates" (X17) | A search library is not a model, and P7 accepts a library. But a search the brain does not run is the form P0 names as the thing not to build |
| E. Where it runs | A robot simulator | Plan row G9: "Run in scratch brains (throwaway homes, never the live lake)" (X16). P4: one brain is "not a process-wide singleton (the daemon, a chat session, and a test each legitimately own an instance)" (X6) | Many scratch brains built by the one construction path are not a second brain. Their homes are throwaway, so a search's own record has to go in the lake, as S2 and S3 already require |
| F. What leaves it | A configuration that becomes the brain | P2: one mechanism survives, on evidence (X5). Plan A2: "An optimizer returning a lower training objective is not a demonstrated lake improvement." (X14). Spec SC-018: "A lower training objective or a retained incumbent after a failed search is not a passing improvement claim." (X19). Spec OD-2: a diff that touches the evaluator or the envelope "requires per-instance owner approval" (X20) | The output of a search is a challenger. It still owes the row's own test against the incumbent and against a simpler search |
| G. What it is scored on | Tracking error in simulation with random changes | P4d: solved is "scored on data the growth did not fit" (X8). Plan A1: "no held-out query informs the search" (X14). P1 amendment: "A campaign's seed count is a constant like any other, so P1 binds it: derived, never habitual." (X4). P8: "A success criterion with a reachable RED." (X9) | The engine-level score is the G9 campaign, which is on hold: "G9 does not freeze and spends no confirmatory seed until the new readout-encoding row" decides (design row P18). So an engine-level search has no counted score to run on today |
| H. The body | The arm's simulator is the test bed | P0: the envelope is "never a target of it"; "the brain may rewrite what it thinks, never what stops it" (X2). Plan Part I: "a scene or loader change stays an envelope-approval event" (X26) | Randomised arm scenes are scene changes. That part needs Luan's approval each time and is not this thread's to propose |

## What the outside sources show

Numbering continues from round 7 (sources 56 to 64). Each line is a paraphrase.

| No. | Source | What was read | Outer loop | Inner loop | What carried over | Limit that bears here |
|---|---|---|---|---|---|---|
| 65 | Najarro and Risi, Meta-learning through Hebbian plasticity in random networks (2020) | Abstract; full text by passage | Evolution strategy over one Hebbian rule per synapse | The rules set the weights during each lifetime | A walking robot adapted to leg damage it was not trained on | Every lifetime starts from random weights. Nothing learned in a lifetime is kept |
| 66 | Jordan, Schmidt, Senn and Petrovici, Evolving to learn (2020, arXiv copy) | Abstract; full text by passage | Evolution over short symbolic plasticity rules for spiking networks | The evolved rule trains the network | Rules found on a family of tasks; known rules were found again | The authors name overfitting of the search as open work, and cap rule size to limit it |
| 67 | Jaderberg and others, Population based training (2017) | Abstract; full text by passage | A population trains at once; weak members copy a strong member's weights and settings | Ordinary training | A schedule of settings found during training, not one fixed set | A weak member's own weights are overwritten by the copy |
| 68 | Kumar, Fu, Pathak and Malik, Rapid motor adaptation (2021) | Abstract; full text by passage | All training in simulation over random terrain and body settings | A module estimates the conditions from recent motion; no weight changes on the robot | A legged robot ran on real ground with no further tuning | Training has to span what the robot will meet; the on-robot part does not learn |
| 69 | Tobin and others, Domain randomization (2017) | Abstract only | Training on random simulated images | None | An object detector trained in simulation worked on real images | One vision task. Not a study of a learning robot |
| 70 | Mouret and Clune, MAP-Elites (2015) | Abstract only | An archive of the best candidate per cell of a chosen grid | None | Many different good candidates, not one winner | A search method. The plan already adopts it in task T074 |
| 71 | Cawley and Talbot, On over-fitting in model selection (2010) | Abstract only | Any tuning of settings against a score | Ordinary training | Not applicable | Tuning settings against a score overfits that score, by amounts as large as the gaps between methods |

Read together, as this thread's reading: the outer loops that carried over (65, 66) output rules, not fixed
values, and their inner learners keep nothing between lifetimes, which is the opposite of a brain that lives in
one lake. The robot work that carried over from simulation (68, 69) has no learning on the robot at all. The one
method that tunes settings while learning goes on (67) does it by overwriting learners. Source 71 is the reason
the plan's own searches forbid the held-out data from informing the search.

## Three forms the loop could take

- Form 1, the loop as Gemini wrote it. A person runs an evolutionary search in a simulator between releases and
  the winner's size, wiring, constants and thresholds become the brain.
- Form 2, an instrument. A search runs on scratch brains inside a pre-registered campaign and hands a challenger,
  or a fairly sized control, to the row that owns the comparison. Nothing it outputs enters the live brain except
  through that row's own test.
- Form 3, the brain's own search. The brain searches in sleep or on its night cadence, records the search in the
  lake, and promotes only what passes. This is searches S1 to S3 above, which the plan already has.

## What each answer would lead to (written before the debate)

- If the loop fits as written (form 1): it is a new part that the owner's diagram does not show, so it would need
  a plan row of its own and Luan's word, and an exception to P1 for the frozen values.
- If it does not fit in any form: nothing changes. Searches S1 to S4 stay as they are.
- If it fits only in forms 2 and 3: no new row. Form 3 is already rows G6 (b), A and Phase 5, each waiting on its
  own conditions. Form 2 becomes a question for the threads that own a control or a comparison.

## The debate, and the recommendation

Not yet written. A debate round reads this file at the commit that first carries it. Its result and the
recommendation are added below under a dated heading.

## Not fetched or not read

- The journal page of source 66 refused the fetcher. The arXiv copy was read. This thread did not confirm that the
  two texts are the same.
- Sources 69 to 71 were read as abstracts only.
- No code of any source was read, installed or run. No search was run on any brain.
- This thread read no record of who owns workstream A or Phase 5 today.
