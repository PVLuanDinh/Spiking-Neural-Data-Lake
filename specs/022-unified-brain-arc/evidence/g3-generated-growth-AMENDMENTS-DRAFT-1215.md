# G3 amendments (l), (m), (n) for growth inside a G10 sitting: DRAFT r0, 2026-12-15 (PRE-DATA, nothing built or run)

Asked by the coordinator 08:43Z after T6b design r1 (g10-t6b-in-sitting-growth-DESIGN-1215.md sec 4; PR 23 50dd30b02):
draft (1) and (2) now, and (3) a reviewed G3 budget rule as the alternative to waiting on (h)'s read. Code read at
held head H' 248df83f4. When lenses A and B confirm, each enters `g3-growth-loop.md` as a dated amendment; until
then nothing here binds and no code changes. Scope of all three: the ENGINE PATH of G10 (`engine_generation`,
`g10_engine_binder`), on throwaway homes only; the canonical arm path, (h), C16 and CANONICAL_PROBLEMS are unchanged.

## (l) Generated capacity problems may be posed for growth (against the CANONICAL_PROBLEMS pin)

**What changes.** The pin (growth_loop.py:1507-1512) says the posed path's allow-list is closed: "never 'any
Problem', no generated or unregistered problem". (l) adds ONE second closed list, not "any Problem":
`GENERATED_GROWTH_FAMILIES = ("cap4d",)`. An id is admitted for growth iff all of:
1. `pg.is_generated(pid)` and its family is in the list (cap4r and cap4 stay out until named by a dated line);
2. the id is a SERVED id of the committed table (`readout/capacity_table.json`), so its CAPACITY proof and its
   witness check passed at generation time (capacity_family.py: proof, witness, end check);
3. `pg.scoreable(pid)` passes, i.e. `CAP_IN_SET` is True: G2's author's dated line on PR 19 moving the family into
   the registered set is a PRECONDITION; (l) does not set it;
4. the family's C16g control (below) has PASSED, recorded by a dated line naming its sha.
CANONICAL_PROBLEMS and its identity check stay byte-identical; a subclass `GeneratedGrowthAdapter` replaces only
the identity check with 1-4. Every other construction check (canonical learner class, stack, seed, width, t_post,
response order, ONE construction epoch, the COMPLETE ITEM SET: distinct texts == `n_teach_codes`, labels in the
responses) is inherited unchanged. The seed check (`seed_block`) is unchanged.

**Consequent fix, not a rule.** `bind_engine` builds RetentionSets with `tp.PROBLEMS[pid]` for every actor on the
owner (growth_loop.py:1844); under (l) it resolves through `pg.resolve`, so a held generated actor does not break a
later bind. Registered ids resolve exactly as today.

**C16g, the family's port control (C16's row, carried to a capacity family).** On fixture seeds 9900-9907 (C16's
fixture seeds; exposed, never confirmatory) and on N = 8 served cap4d ids drawn by a string-keyed stream from
worlds 0 and 1 only (never a G10 run, check or spent world): the bare canonical learner reading the id's OWN
committed witness units through the grown port learns the id to G2's solved predicate, learning OFF at evaluation.
Reds, each must hold on every cell: (a) the same units masked off: unsolved (the proof says no readout setting
solves it, so this red is certified, not measured); (b) incapable planted units of equal count and norm, each a
function of one word slot and CERTIFIED incapable by the exact lift certificate on the augmented code before the
run: unsolved. Null: port None, byte-identical incumbent. PASS = the witness arm solves on at least 7 of 8 cells
and both reds hold on all 8; a witness that cannot be embedded as first-crossing units (C16 R1) is REFUSED, not a
pass. ACCEPTANCE IS NOT SOLVABILITY: C16g shows the port can carry a solution, not that the grower finds one.

## (m) In a sealed sitting, the attempt epoch is fed by the scorer (against the pre-frozen schedule)

**What changes.** `bind_engine` requires a "pre-frozen teaching schedule" (growth_loop.py:1784-1789): the adapter
teaches its own epochs. In a sealed sitting the scorer serves and labels every presentation, so (m) defines a
second schedule kind, `scorer_v1`, allowed only inside `engine_generation.examinee_session` (refused elsewhere):
1. **Frozen by the scorer, not the examinee.** The item order is the scorer's, fixed by the job (problem, seed,
   split, cap) before the examinee boots. The examinee never chooses, reorders or skips an item, and teaches only
   items the scorer served in THIS sitting (no held-out or validation text is ever taught).
2. **One attempt = one scorer pass** of `n_teach_codes` consecutive taught presentations (cap4d: 4). After each
   attempt the loop does exactly what GrowthLoop does after a failed attempt: judge (the problem's solved
   predicate on the taught items, learning off), diagnose, and grow under the problem's budget (rule (n)).
3. **Every presentation is charged.** Each scorer presentation is charged `teach_ticks` to the sitting's B before
   it is taught (as today). Any training of a candidate unit or replay inside growth (the unit arm's training
   epochs, refit) is a presentation of an already-served item: it is charged `teach_ticks` each BEFORE it runs,
   and reported apart as `replay_presentations`. Whether G10's cost counts them is G10's line (owed, N36 sec 25),
   not G3's; G3 only guarantees none is free and none is hidden.
4. **Same writer.** Births are G3/G7 rows written through the existing lake writer before installation; guard 2
   and `taught_refusal` apply unchanged.

## (n) A flat budget for generated growth on one home (the alternative to beta; against (h) 1 and 9)

**What it replaces, in scope only.** (h) 1: "second growing problems stay refused" until beta is read; (h) 9: G3
gives no part-, run- or dated-scoped value and does not count pre-opening. (n) is a NEW RULE for one scope, by its
own reviewed amendment, not a value of beta and not a pre-opening:
1. **Scope marker.** A ledger is in (n)'s scope iff its FIRST row is a `budget_rule` row `{"rule":
   "flat_first_gen_v1"}`, written before any problem row, one-way (never removed, never written later; a ledger
   with problem rows refuses it). Only the G10 engine path writes it, on a fresh throwaway home at generation 0.
2. **The rule.** On such a ledger every problem's budget is `values.first` (FIRST_BUDGET, 52, G3's pre-registered
   value), whatever was solved before; `k_max` fresh budgets per problem lifetime as now; beta never enters.
   Only ids admitted by (l) may be opened there (a registered id refuses).
3. **Walls.** (h)'s setting and check halves refuse a ledger carrying the marker (as (h) 10 for composites); a
   marked ledger's spend is never (h)'s m, never a baseline for any unmarked ledger, and is labelled
   "flat budget (n), not beta" in every report. Composite rows refuse on a marked ledger.
4. **Why flat, stated.** (n) gives up beta's adaptivity: a later problem never gets more or less than 52. Total
   growth on a home is bounded by 52 x k_max per problem opened, so it grows with the number of problems, not
   capped per home (the owner's scale goal). The cost of a too-small 52 is a censored, unsolved sitting, read as
   such; the cost of a too-large one is units, counted on every row.

**Alternative (n'), not recommended.** A per-id budget from the certificate: whole batches covering the id's
smallest witness k* times a fixed margin. It is tighter but the margin is a new hand value.

**Alternative (n''), wait.** G waits on (h)'s read, whose preconditions (points 4, 5, 8) are open.

## Questions for the lenses

Q1. (l): are conditions 1-4 and C16g enough to replace the pin's "never generated" for this scope? Is N = 8 ids x
8 seeds and 7 of 8 right?
Q2. (m): is `scorer_v1` a faithful replacement for "pre-frozen" (no examinee choice, no leak, nothing free)?
Q3. (n): is a scoped flat-first rule admissible as a reviewed amendment against (h) 1 and 9, with the walls in 3?
Or (n') / (n'')?
Q4. Anything here that changes a G10 value rather than a G3 one.
