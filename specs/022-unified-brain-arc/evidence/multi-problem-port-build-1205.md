# Multi-problem posed port: BUILD RECORD (PR 23)

Design: `specs/022-unified-brain-arc/evidence/multi-problem-port-design-1205.md` on PR 30, as confirmed by
reviewers A and B at b86631ef (relay 2026-12-05). One builder: this thread, on PR 23. No second port (P2).
Any departure from the design is a dated amendment to it. First use on a Brain and lifting the live-home
taught refusal are Luan's own yes. Nothing here runs on, reads or writes the live home.

STATUS (2026-12-05, commit clock ~20:20Z): step 0 only (census and checks, below). The code steps wait
for (a) the PR 48 merge into PR 23 and (b) leave to edit `readout/posed_problem.py` and the `_g9_context`
sites of `engine/brain.py`. The steps 6-8 thread gave written leave for both; the tool layer here
refused those edits without the owner's own approval, so a decision card is with Luan.

## Step 0a. Census of `t_post_g` values in use (design r2 item 4: "the build's first step")

Read from code at PR 23 c235f0db (grep of `t_post_g` over src, tests, evidence scripts):

| path | value | how set |
|---|---|---|
| arm path, `instruments/growth_campaign.py` `ArmLearner` | 13.0 | `T_POST_G = 13.0` (V5: one step after `TRAIN["window"] = 12`); refuses `t_post_g <= window` of any unit |
| posed door, `readout/posed_problem.py` `PosedActor` | caller's `factory["t_post_g"]` | no default; must be a finite float above every unit's window (lines ~347, ~537) |
| chat learner context, `posed_problem.py` (`_g9_publish_context` payload) | the actor's factory value | copied; checked again above every window (~999) |
| `instruments/replay_hydration.py` | 15.0 | the only literal in src that builds a posed factory |
| tests (posed fixtures: t6b, certificate probe, g9 adapter, fcc_e2b) | 15.0 | literal |
| tests (`test_g9_posed_actor.py`) | max window + 3 | derived per fixture |

Reading: TWO values are in use for grown units with a 12-step window: 13.0 on the arm path and 15.0 on
every posed factory built in src or the posed fixtures. No caller in src builds a posed factory with 13.0.
So R-SINGLE-IDENTICAL is stated per value: on the posed port it is checked at the factory's own value
(15.0 in every existing caller); the arm path does not go through the port (it is the incumbent learner's
own `_g9_context`, which the design does not replace).
Proposed port rule, for the reviewers (design r2 item 4 asks for "a stated rule with headroom, recorded in
the lake at first bind"): `t_post_g` = the FIRST bind's factory value, recorded on the bind row; every
later admission whose window does not fit under it is refused and counted (never re-timed). With today's
callers that fixes 15.0 (window 12 + 3 steps of headroom). Not built.

## Step 0b. The reuse sentence against PR 45 (reviewer B, open, not blocking)

Design r3 item 3: "a later problem reuses an old unit only by a NEW unit reading it (the PR 45
grown-reads-grown links)". Checked against PR 45's code at cd223d15 (branch claude/grown-cascade-design-1205,
open, base = PR 23's branch, NOT merged into PR 23):
- `growth/grown_cascade.py::check_links(unit, by_id)` resolves each link's source in `by_id`, documented as
  "the admitted segment"; it checks earlier id, active source, sign, nonzero weight, delay by the distance
  law, depth and chain (chain must fit inside the reader's window). Nothing in it names a problem id.
- So the sentence HOLDS IN CODE on one condition: on the port, `by_id` must be the WHOLE committed
  population (all problems), not the asking actor's segment. On today's per-actor segments a link can only
  name a unit of the same problem, so cross-problem reuse is impossible until the port exists.
- Consequence for the build: R-REUSE (r3 form: reuse through a link, old unit's outputs bit-identical) needs
  PR 45 stacked into PR 23 first. Until then R-REUSE is OWED and marked "waits on PR 45".

## Owed scale line (reviewer A)

Working out the frozen set at solve time ("any unit that fires on any taught text of the solved problem")
costs O(units x taught texts) once per solve. On the scale list with the design's 1e3 / 1e4 / 1e5 cost read.
