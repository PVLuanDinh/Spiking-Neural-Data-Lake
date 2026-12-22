# Research round 7: the design advice Luan brought from Gemini (2026-12-11, 01:35 CST)

Luan wrote in the project chat on 2026-12-11 at 01:22 CST: "This is what Gemini told me, review using /webgrab". The
message carries a two-loop control design for a growing spiking reservoir (three sections with no source named) and a
list of six code projects. It reached this thread through the coordinator, and it is recorded word for word as note
N20 in `pack/RELAYS-coordinator-1211.md`. This file says what each named project is, what was read, and how each
piece of the advice sits beside the project's rules and records.

Docs only. It decides nothing. By rule 2 of the design's section 0, a paper never moves a row to DECIDED. A source
here can add a candidate or a question for the thread that owns a row, and no more. No reviewer read this file before
it was pushed. The fetched pages are not in the repository (the `sources/` folder stays untracked). Everything below
about an outside source is this thread's paraphrase. No code from any of these projects was installed or run.

Numbering continues from round 6 (sources 48 to 55 in `research-round6-digest.md`).

## The short answer

1. All six named projects were fetched, and so were the two companion projects the message names beside the first.
   Three descriptions hold (sources 56, 61 and 62). Three are wider than the project's own page (sources 59, 60
   and 63). Source 62 is described correctly, but it trains by backpropagation with surrogate gradients.
2. No project in the list, in what was read, grows a reservoir while it runs. None joins the pieces of the two-loop
   design into one system. The three sections of advice name no source. A search of the fetched pages for the
   numbers in them found one: an 80 to 20 split of excitatory to inhibitory units, as a fixed setting in source
   59's paper. It found no passage on a forgetting factor, on the two bands of time constants, or on the control
   rate.
3. Three pieces of the advice sit against a project rule as that rule is written: a readout that forgets by design,
   thresholds evolved offline and then fixed, and a growth trigger and an awake prune that differ from the rule for
   growing and pruning. Each is listed below with the rule's words. None of them is this thread's to decide.
4. Two pieces bear on the join thread's work past 1,024 units: wiring a new unit to inhibition at birth, and a
   homeostat on firing. What the sources show for each is in the section on the join thread.

## What was read, in one table

| No. | Source | What was read | A spiking reservoir? | Does it grow, in what was read? | What it was measured on |
|---|---|---|---|---|---|
| 56 | Bee, a liquid state machine simulator (de Azambuja) | The project page | Yes, a C core with a Python wrapper | No | The author's robot-control papers, as the page lists them |
| 57 | Short-term plasticity in a liquid state machine robot arm controller (de Azambuja, IJCNN 2017), the code project | The project page and its abstract | Yes | No | A simulated arm with two joints; the readout is fitted by linear regression |
| 58 | Degradation of multiple column liquid state machines (de Azambuja, IJCNN 2017), the code project | The project page and its abstract | Yes | No, it removes units | Damage tests: neurons, connections and whole columns removed |
| 59 | NALSM, a neuron-astrocyte liquid state machine (Ivanov and Michmizos, NeurIPS 2021) | The project page; the paper, by passage | Yes, 1,000 and 8,000 units | No | MNIST, N-MNIST and Fashion-MNIST, all image classification |
| 60 | SNN_Arduino (Malviya) | The project page | Small spiking motifs | No | Nothing is reported on the page |
| 61 | Evolving connectivity for recurrent spiking networks (Wang and others, NeurIPS 2023) | The project page; the paper, by passage | A recurrent spiking network, not a reservoir with a trained readout | Not in what was read | Locomotion tasks in a physics simulator |
| 62 | Spiking control (Huebotter and others; arXiv 2509.05356) | The project page; the paper, by passage | No, both networks are trained end to end | No | A planar reaching task and a simulated arm with six joints |
| 63 | FORCE training for spiking networks: a Python port (Yamamoto) of Nicola and Clopath, Nature Communications 2017 | The project page; one script in full; the paper, by passage | Yes, 2,000 units in the script | No | One sine wave in the script; several signals in the paper |
| 64 | Neural heterogeneity promotes robust learning (Perez-Nieves and others, Nature Communications 2021) | The abstract and the opening. Gemini did not name it; this thread looked it up for the claim on time constants | No, trained networks | No | Tasks with a rich temporal structure, as the abstract says |

## The named projects against Gemini's description of them

- **56 to 58, Bee and its two companions.** The description holds. Bee's page says its neuron model is fixed and
  that short-term plasticity and time delays were left out of the simulator. Source 57's readout is fitted offline
  by linear regression, not by a recursive rule. Source 58 is about surviving damage, and its files name the
  Baxter robot. A note the author added in 2023 says each unit should be given a minimum number of connections to
  neighbours, because a unit without them adds nothing to the pool's dynamics.
- **59, NALSM.** The mechanism is as described: one astrocyte unit sums the activity of the input and of the pool
  and sets the depression rate of the pool's spike-timing rule, which holds the pool near a branching factor of 1.
  Two parts of the description are wider than the source. It is not a robotics project: every result is image
  classification. And it is not free of hand-set values: the project page gives the weight of the astrocyte's
  inputs as 0.015 for pools of 1,000 units and 0.0075 for pools of 8,000, and the page's own words for the tuning
  are minimal, not none. The paper reports its best accuracy slightly above the critical point, at a branching
  factor near 1.2 to 1.3.
- **60, SNN_Arduino.** The project exists. Its page says a network there is a motif of up to 6 neurons with digital
  sensors, and that analog inputs at the network level are still to come. The latest change the page shows is dated
  2015. Calling it a liquid state machine for robots is wider than that page.
- **61, evolving connectivity.** The description is close. What is evolved is a probability for each possible
  connection among a fixed set of units. A connection is present or absent, with no trained weight, and the units
  are split into an excitatory and an inhibitory group that keep their sign. Nothing in what was read adds a unit.
  The search uses no gradient.
- **62, spiking control.** The description holds: PyTorch, a planar reacher and a six-joint arm in a simulator. What
  the description leaves out is how it learns. Both of its networks are trained end to end with surrogate
  gradients, and the policy learns by sending the task error backward through the learned forward model. Gemini
  lists it under neuroevolution, and it is not that.
- **63, FORCE training.** The project exists and is plain NumPy. It is one demonstration on a sine wave, not a
  motor readout. Four facts from its script matter for the advice. Its update has no forgetting factor. Learning
  runs only between second 5 and second 10 of a 15-second run and is then switched off. The readout's output is
  fed back into every unit of the pool through fixed random weights, so the learned weights change the pool's own
  dynamics. And the pool's weights are drawn with mixed signs and each row is shifted to a mean of zero, so no unit
  keeps one sign. The paper says the same of its method: it counts as a success when the network keeps the target
  dynamics after the learning rule is turned off, and it names sign-constrained units as future work.

## The advice, piece by piece

Each row gives the piece in this thread's words, what the sources read this round show, the rule or record that
binds it in this project, and whose call it is. The last column is this thread's reading and nothing more.

| Piece of the advice | What the sources read show | The project's rule or record | This thread's reading, and whose call |
|---|---|---|---|
| A. Time constants spread over a fast band and a slow band | Source 64 supports the direction: its abstract reports that heterogeneity improved performance in trained spiking networks, most on tasks with a rich temporal structure. Source 62 found learnable time constants helped, trained by gradient. A search of the fetched pages found neither band of values. The script of source 63 uses one value, 10 ms | P1: "never keep a constant fixed". P4d: its named mechanisms are "examples, chosen by a benchmark that exists". A search of the design and of the earlier round notes found no line on the pool's spread of time constants; the packs were not searched | A candidate for the reservoir's thread, as a spread that is learned or measured, not two fixed bands. No owner has seen it |
| B. A linear readout trained by recursive least squares (FORCE) | Source 63: it works on a fixed pool of 2,000 units for one signal; it keeps a full matrix with one row and one column for each unit; it feeds the output back into the pool | Plan row G5's incumbent is `OnlineReadout` (delta), with named challenger arms. A whole-word search of the plan on this branch for RLS, for FORCE and for least squares found nothing. P4d: "one tuning rule per readout job". Red G-R5 fails a challenger when "the challenger loses to the delta readout". The policy's register rules on one site, `growth/ng_snn.py::fit`, a direct solve: "NOT a violation". The register covers only the sites it lists, so a recursive least squares readout has no adjudication | It would be a new challenger arm under G-R5, which is the G5 thread's and Luan's to admit. Two things the advice does not say: the matrix must widen at every join (the widening law is "its own row"), and the feedback into the pool is a path P4d's text does not have, since there the readout neurons "return to the brain" |
| C. A forgetting factor below 1 in that rule | The script of source 63 has none. A search of the fetched pages found no passage on a forgetting factor | The plan's reds fail the engine when "an earlier solved problem regresses past its bound" (G-R9 (v)) and when "the old mapping regresses past its bound" (G-R3). P4b: "What the brain learns goes IN the lake." | A conflict as written: a readout built to forget old dynamics works against those two reds, unless an earlier solve is kept by some other means. Luan's call, with the G5 and G10 threads |
| D. An outer loop that evolves size, wiring, time constants and thresholds offline | Source 61 evolves wiring only, on a fixed size, with no gradient, on locomotion. Round 6's sources 49 to 51 are the others read on this | P1, as above: a value evolved once and then frozen is a fixed constant. P4d: growth spends "a budget relative to a persisted running baseline". Round 6 found for NEAT that a population of whole networks "fits only an offline search on scratch brains, not the live path" | The same reading as round 6. An offline search could propose priors that are then measured against a control; it cannot be where a live threshold comes from. Whether to have such a loop at all is Luan's call |
| E. Grow when tracking error passes a threshold and activity is saturated; prune silent units as it runs | No project in this round's list grows or prunes a pool while it runs | P4d: "Grow only while a problem's solved predicate fails", and that predicate is "fixed when the problem is posed and scored on data the growth did not fit". A prune "removes a unit from the active network, never its lake record", and it is sleep that prunes. The plan's G9 campaign: "Run in scratch brains (throwaway homes, never the live lake)" | Three differences from the project's rule: the trigger is a running error, not a held-out predicate; the threshold is evolved and fixed; pruning happens awake. Not checked: what growth while a real arm moves would mean for the safety envelope |
| F. Intrinsic plasticity on thresholds to hold firing rates | No project in the list implements the rule Gemini describes. Source 62 reports that adaptive thresholds raised the share of units taking part and kept activity sparse when well tuned, and that its models stay sensitive to adaptation rates. Source 59 holds activity by a different route, one signal for the whole pool acting on a plasticity rate | The coordinator's note (N20) says reviewers C and D back "the D3 adaptive threshold (an intrinsic-plasticity analogue) as the first homeostatic option" | Bears on the join thread's option, and is theirs to rule. See the next section |
| G. Wire each new excitatory unit to at least one inhibitory unit | No project in the list does this at a unit's birth, because none adds units. Source 61 keeps two sign groups. Source 63 has no fixed signs | The coordinator's update (N20): "The likely cause is that deep new units mostly listen to other new units." | Bears on the join thread's cap, and is theirs to rule. See the next section |
| H. The encoder, the control rate, and training under randomized physics | Not checked against a source this round | Not checked against a record this round | Nothing to report |

## What bears on the join thread's failed gate

The coordinator's note says the join thread's second forcing gate failed on a leftover excess in the deepest band,
and that reviewers C and D back a cap on the share of a new unit's inputs that come from other new units, with an
adaptive threshold as the first homeostatic option. Those rulings are the join thread's and the reviewers'. Three
things from this round's sources sit beside them.

1. **Gemini's wiring rule and the cap pull on different ends of a new unit.** Gemini's rule fixes where a new
   unit's output goes: to at least one inhibitory unit. The cap limits where its input comes from. If the cause is
   that deep new units listen mostly to other new units, Gemini's rule does not reach that cause directly. This is
   this thread's reading of the two rules, not a result.
2. **Two kinds of homeostat appear in the sources, and they act at different levels.** Source 62's adaptive
   threshold acts on each unit. Source 59's astrocyte acts on the whole pool at once: it compares the pool's spike
   count with the input's and turns one plasticity rate up or down. A pool-level signal of that kind would see an
   excess that sits in one deep band only as a small change in the total. That too is a reading, not a result.
3. **Both homeostats came with a value that had to be set.** Source 59's astrocyte weight differs by pool size
   (0.015 at 1,000 units, 0.0075 at 8,000). Source 62 says its models stay sensitive to adaptation rates. Under P1
   a rate of this kind would have to be learned or tied to a running baseline. A pool that keeps growing is the case
   where a value set for one size is most likely to be wrong at the next.

## Questions this round adds

They go to the owning threads through the coordinator. None is asked of Luan here.

1. For the G5 thread: would a recursive least squares readout be admitted as a challenger arm under red G-R5, and
   how would P4d's "one tuning rule per readout job" read a rule whose matrix must widen at every join?
2. For the join thread and reviewers C and D: does anything in sources 59 and 62 (a pool-level homeostat and a
   per-unit one, each with a rate set by hand) bear on the leftover excess at 2,048 units and above?
3. For Luan, at the coordinator's next catch-up: is an offline search on scratch brains wanted at all (piece D), and
   is a readout that forgets by design acceptable beside the retention reds (piece C)?

## What this round changes

- No tag moves and no row changes. Draft d2.6 of the design is not edited for this round (written 2026-12-11,
  01:35 CST).
- Round 6 ranked a paper on criticality first and the owning threads then showed it did not apply. This round ranks
  nothing. The two readings in the section above are marked as readings for that reason.

## Not fetched or not read

- The two IJCNN 2017 papers themselves (sources 57 and 58): only the project pages and their abstracts were read.
- Source 61's code: one file was asked for under a guessed branch name and was not found there. This thread does
  not say the file is absent.
- Source 59's astrocyte source file was fetched and not read.
- Source 64 beyond its abstract and opening.
- Any primary source for intrinsic plasticity, for the forgetting factor's range, for the two bands of time
  constants, or for the control rate. This thread read none this round, so those four stay unsourced claims. The
  phrase intrinsic plasticity appears once in the fetched pages, as the title of a reference in source 59's paper.
- The page of projects by topic that Gemini's message links as its second reference.

## Added 2026-12-11, 01:41 CST: what came back on question 2

Reviewer C answered through the coordinator. The answer is note N21 in `pack/RELAYS-coordinator-1211.md`, word for
word. It says of itself "This is reviewer-level." and that reviewer C read the relay's summary, not this file. In
short, as relayed:

- Nothing from this round should act before the join thread's third forcing gate is read. The leftover excess may
  come from the reference it was measured against, which is what that gate tests.
- The pool-level homeostat of source 59 does not transfer. It works by setting a plasticity rate, and the project's
  pool has fixed weights. Its weight that differs by pool size does not transfer either, because a joined unit here
  has a fixed number of inputs.
- The per-unit adaptive threshold of source 62 is the analogue of the option the join thread already holds as a
  report-only cell. Source 62's sensitivity to adaptation rates is taken as a caution for that cell: fix the rate
  before the data, and report a second rate beside it.
- Gemini's wiring rule acts on outputs and has no claim before that gate.

The coordinator adds, as its own context, that the join thread's design note found the leftover excess is likely
the reference and not the candidates, and that reviewers C and D dropped the cap on a new unit's inputs. This
thread read no record of either.

What that does to the section on the join thread's failed gate above. Its point 1 compares Gemini's
rule with a cap that, by the coordinator's account, is no longer proposed. Its point 2 offered a reading on a
pool-level signal; reviewer C sets that mechanism aside on a ground this thread did not have, that the pool has no
plasticity for it to act on. Its point 3 stands as reviewer C's caution states it. The section is left as written.
Question 1 is out to the G5 thread, and by the coordinator's note "question 3 is with Luan".

## Added 2026-12-11, 01:42 CST: what came back on question 1

The G5 thread answered through the coordinator. The answer is note N22 in `pack/RELAYS-coordinator-1211.md`, word
for word. This thread did not read the file and lines it cites on pull request 25. In short, as relayed:

- A recursive least squares readout is "Not admissible as written." It could enter only by a dated amendment to
  the frozen G5 plan, made before data and confirmed by reviewers, because that plan's set of arms is closed and
  held.
- The shape it would need: a tuning rule on the existing label neurons, with no second readout; no feedback of the
  output into the pool, since "FORCE's feedback is an undrawn connection into the reservoir."; a line of its own in
  the e-prop register, since "Only ng_snn.fit's direct solve is adjudicated."; and red G-R5's controls, with ties
  kept by the incumbent.
- Scale: the rule's matrix has N by N entries for each readout. The answer calls that fine at 256 units, counts 4
  million entries at 2,048, and calls it "not viable toward millions". The matrix would also be a lake record that
  must rebuild exactly at a restart.
- On one rule per readout job: that line picks one surviving rule and does not limit the shape of a rule's state.
  A matrix that widens stays one rule if the widening is fixed before data and journaled with the join. But each
  step moves every weight, so old solved answers can shift after a join: "It owes the G-R9 (v) retention read."
- On the forgetting factor: the G5 thread agrees it forgets by construction against the two reds, says "only
  lambda = 1 is admissible", and adds: "Allowing it is Luan's call."

What that does to rows B and C of the table above. Their readings are borne out by the owning thread's answer as
relayed, which adds the scale limit and the retention read that this thread had not stated. Both rows are left as
written. Question 3 is still Luan's.

## Added 2026-12-11, 02:17 CST: Luan's answer on question 3

Luan wrote in the project chat on 2026-12-11 at 02:15 CST: "Readout that forgets by design is not acceptable,
offline search loop needs more review to see if it fits the SNDL Engine" (note N23). So piece C of the advice is
ruled out by the owner. Piece D gets a review of its own, which is `research-round8-search-loop.md` when written.
