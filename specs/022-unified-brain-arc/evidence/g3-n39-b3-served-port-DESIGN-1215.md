# G3 code for G10 N39 B3: a served sitting on a multi-problem-port copy (design r0, 2026-12-15)

Asked by G10 prereg N39.3 B3 (section 28, docs PR 92 db0d693d1; A's route, ruled jointly in round 2).
- Nothing in this note is built yet. The reds' intents come first, in their own commit.
- Code is read at PR 102 head plus the B1/B4/B2 commits on branch g3-lmn-build (03aa727f9).
- UNCERTIFIED.

## Ask (N39.3 B3, quoted)

"G3 amends `bind_engine` (growth_loop.py:1994-1997) to admit a served sitting on a port-on copy, joining via
`_g9_port_join`, with the shared-admit judge limited to the served id; the examinee boots with the home's port
setting (engine_generation.py:383; replay refuses a mismatch, brain.py:6755-6763)." R9: "on a port-on home a
served sitting for a later id reads units admitted in TRAIN for an earlier id (N37.8's carry red); the judge
never reads other problems' texts or labels; a port-off examinee boot of a port-on home refuses."

## What reads other problems' texts or labels on a port Brain today

| site | when | what it reads |
| --- | --- | --- |
| S1 `_g9_port_join` silence loop (brain.py ~6950-7010) | bind, port on, other actors present | each solved actor's taught texts (`fires_on_taught` -> `teach_epochs`), and each composite's texts |
| S2 `held_silence` (posed_problem.py:129) on the admit path (brain.py ~7825) | every admit | every solved or composite actor sharing the population: taught texts; every other unsolved actor: taught texts (count only) |
| S3 `_g9_shared_admit_judge` (brain.py:7513) | admit with a shared population | every SOLVED actor: held items **with labels** (`teach_epochs`, `_g9_held`), composite probes, and held_out.v1 records |
| S4 `_g9_scope_tripwire` | inside S3 | structural only (feeds and scopes, no text) |

The served actor is never `reader.solved`, because a served solve is SOLVED_SERVED in the ledger only.

## Design

D1. **How a served actor is recognised.** A served actor is one whose bound factory carries
`engine_binding.schedule == SCORER_V1`.
- Add one predicate, `posed_problem.is_served(factory)`.
- It is exact: `type(eb) is dict and eb.get("schedule") == SCORER_V1`.

D2. **`bind_engine`.**
- Drop the (m) refusal `not owner._g9_port_mode`.
- Add one refusal: a served factory on a port Brain must hold no units (`factory["units"] == []`). A fresh actor has none, so the join's silence check has nothing to judge.

D3. **Join (S1).** In `_g9_port_join`, a served factory skips the per-actor silence loop. Nothing it reads matters, because no unit is new.
- These checks still run: no refused actor; one population; id order; guard 2 over the population prefix; mid-episode records.
- Effect: the served id joins the ONE population, so it reads every unit admitted in TRAIN for earlier ids. That is N36.2's carry.

D4. **Admit (S2 + S3) when the admitting actor is served.**
- `held_silence` gets only `{pid: owner}`. The served owner is unsolved and not composite, so nothing is refused or counted.
- `_g9_shared_admit_judge` judges only `[pid]` if it is solved. A served pid never is, so the judged set is empty and no other actor's records, held items or labels are read.
- Staging (`_g9_population_admit`), the SHARED_ADMIT "admitting actor not solved" check, and the scope tripwire (S4, structural) stay.
- The trial record says `"judged": []` and `"served": true`, so the row shows the judge was limited.

D5. **What this gives up, on the copy only.**
- No other actor is protected from the served id's admissions. A served unit may change a TRAIN actor's answers on the copy.
- That is acceptable only because the copy is discarded. N4: the receipt reports units on the copy, never on the home.
- The live-home refusal (`_refuse_live_home`) and N9 (a fresh id) stand, so the limit never reaches a carried or live home.

D6. **Examinee port setting.**
- Recommended: `examinee_session(..., multi_problem_port=False)` boots `make_brain(seed, persist=True, multi_problem_port=...)`, carried by an optional argv after the served JSON. G10's binder sends the run's N37.6 port pin.
- If the home's bind rows disagree, the existing replay check refuses with MULTI_PROBLEM_PORT_MISMATCH. That is R9's third red.
- Alternative: read the setting off the home's lake before boot. That is rejected: it needs a second lake reader before boot.
- `carried_lake_engine(..., multi_problem_port=False)` gains the same option, so a port-on TRAIN home can be built. The default stays off, and every current caller is byte-equal.

D7. **Not changed.**
- Non-served admits and binds on a port Brain are judged exactly as today. The new branches are taken only when `is_served(owner.factory)`.
- Port-off served sittings are unchanged.

## Reds (intents next commit)

- R-B3a: on a port-on carried home with one TRAIN-admitted unit for an earlier id, a served sitting binds through `_g9_port_join`, and its actor's population holds that unit (carry).
- R-B3b: during the served sitting, no other problem's `teach_epochs`, `_g9_held` or `held_output_record` is called. A spy on `taught_problems.Problem.teach_epochs` records the ids.
- R-B3c: a port-off examinee boot of a port-on home refuses MULTI_PROBLEM_PORT_MISMATCH.
- R-B3d: a served factory with units on a port Brain is refused. A non-served bind on a port Brain still runs the silence loop. Pin: a spy shows `fires_on_taught` was called.
- R-B3e: the served admit's trial record says `judged: []`, `served: true`.

## Questions for A and B

- Q1: Is skipping S1 and S2 for other actors, and limiting S3 to the served id, the reading of "the shared-admit judge limited to the served id"?
- Q2: D6. Is the port setting by argv (G10 sends the pin) acceptable, given the home check stays as the refusal?
- Q3: Is any other per-read or per-teach site on a port Brain reading other actors' texts or labels during a served sitting, which R-B3b should name?
