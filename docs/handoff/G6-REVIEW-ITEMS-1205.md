# G6 (T114) items for the two-reviewer debate, 2026-12-05 (pre-data; no deciding seed read)

Written by the G6 integration harness build (PR 24) under Luan's 2026-12-05 08:39Z standing rule: research
and debate rounds, then proceed on the recommended outcome. Each item: what was found, where, the options
and the builder's recommendation. The build continues on the recommended reading until the debate ends.

## A. A posed read never uses a unit's label ("out") weights

- Found: `readout/posed_problem.py::PosedActor._effect` builds the answer from the pool features (feed x
  segment PSP) and the Part D reader. A unit's `out` weights are read only by the Brain chat path
  (`chat_grown_drives`, `chat_grown_deposit`). The G6 plan names unit / feed / readout / return membership
  as the solved-problem domain (A4 (b)).
- Effect: on a posed problem every readout element costs 1 and changes no read, so every arm drops all
  of them. The saving is real on the posed path and invisible harm on the chat path.
- Options: (1) keep readout elements in the domain and add a chat-path retention read on the same staged
  population (a dropped out weight the chat path uses then fails retention); (2) remove readout elements
  from the solved-problem domain and say so in a dated amendment; (3) leave as is and disclose.
- Built since on reading (1): `g6_posed_binding._legacy_read` reads the chat learner's taught pairs with
  its grown context set to the masked staged actor (put back after each read). It only judges anything
  when the brain has taught pairs and the chat learner is bound to a posed problem's units.
- Recommended: (1). It keeps the plan's domain and makes the search answer for the one consumer of those
  weights. Cost: one more learning-OFF read per evaluation.

## B. A posed read touches no older circuit

- Found: each posed actor owns its pool and reader; `_effect` reads none of the census's legacy
  populations. Each problem has its own actor, so masking one problem cannot change another's read.
  Old-posed-problem retention (`g6_posed_binding.old_task_sets`) is therefore the same for every mask.
- Effect: in the all-eligible arm every legacy unit would drop for free.
- Options: (1) bind A14's legacy tasks as written (the interaction learner's taught pairs, P-LL's tasks;
  held-out items split by index parity in the task's frozen order) before the all-eligible arm may run on a
  real brain; (2) run the all-eligible arm on born units only and report legacy populations as unjudged;
  (3) wait for the one-reservoir change (posed problems read the brain's pool) and re-read then.
- Recommended: (1), with the arm REFUSED on a real brain until those sets are bound.
- Built since (same day): A14's two named tasks are bound (`g6_legacy_adapters.legacy_tasks`). Only the
  interaction learner is read by one of them. **B2, new:** the attractor, percept network (NGSNN), arm
  prototypes, reason codebook, PC, JEPA and episode consolidator have no old task in A14, so
  `eligible_bound` refuses any real brain where they hold units. Options: (a) name one learning-OFF read
  per population (e.g. attractor recall of its stored patterns, percept held-out accuracy at the last
  refit, P-LL-style prototype classification) as a dated pre-data amendment; (b) take those populations
  out of the all-eligible domain and report them "no old task, never masked"; (c) keep the refusal, so
  the all-eligible arm has no real run. Recommended: (b) now so the arm can run on what it can judge,
  with (a) per population as each read is specified. (b) narrows A3's scope, so it needs the amendment.
  Note for (3): after the reservoir ruling (posed reads take a per-episode copy of the brain's pool) the
  pool becomes shared structure; this item should be re-read when that lands.

## C. The P-DP floor control never fires (dev calibration, 8 seeds)

- Found: `dp_floor` reaches its neutered `AttractorNet.sleep` 0 times on dev seeds 12001-12008
  (docs/handoff/G6-DEV-CALIBRATION-1205.md). A2 of the 2026-10-15 amendment already calls this control
  dead and asks for a reviewed sensitive control. `campaign_a` refuses P-DP while `floor_calls == 0`.
- Options: (1) reviewers specify the sensitive control (which call it patches, what it must show), the
  build implements it, pre-data; (2) P-DP is reported as REFUSED in G6 with no verdict.
- Recommended: (1); until then (2) is what the code does.

## D. P-LL sits at its ceiling (40 of 40 on all three tasks, every dev seed)

- Found: same calibration. The live arm cannot show a benefit over OFF at the ceiling; only harm from a
  sabotage twin is visible. Whether the twins move the number is the campaign's own check on its seeds.
- Options: (1) keep the frozen read and accept that P-LL can only earn "no harm"; (2) a harder held-out
  set for P-LL as a dated pre-data amendment (margin and seeds stated before any confirmatory seed);
  (3) decide after the campaign's twin controls report on reds seeds.
- Recommended: (3) first (it costs nothing and may show the read is sensitive), then (2) only if the
  twins cannot move the number.

## Also carried (no decision asked)

- A dropped legacy unit's executed-work saving is not metered (A11 forbids a proxy). A net-savings claim
  over legacy units needs its own meter first.
- A real-population search needs a posed population that has solved its problem (G2 repair, G3 output).
