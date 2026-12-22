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

## r1 (2026-12-15): what A and B said about r0, and what changes

Verdicts on r0: A said CONFIRM WITH CHANGES, B said CONFIRM WITH CHANGES. Each point below replaces the r0 item it names.

- **D2'/D3' (B1).** A served factory on a port Brain holds no units, attachments or birth_rows; that is refused by name. The join's silence loop is KEPT. With no units, `fires_on_taught([])` returns before it reads any text (posed_problem.py:3248), and the `frozen_by` structural check stays. r0's D3 skip is dropped.
- **D4' (B2).** `held_silence` gets `{pid: owner}`, and `_g9_shared_admit_judge` judges `solved ∩ {pid}`. Both apply only when `is_served(owner.factory)`, and the factory is read from the registry the door is applying.
  - The trial row schema is unchanged. No `served` key is added, because `posed_source` pins the keys at posed_problem.py:1155.
  - `judged: []` shows the limit, and the bind row carries SCORER_V1.
- **D5' (A6, A7).** Two changes.
  - New guard: a served sitting refuses unless the home holds the exam-copy marker `.exam_copy`. Only `CarriedLakeEngine.exam_copy` writes it, into the copy, and a static red pins that it is the only writer. This is what keeps the weaker judge off any carried or live home. r0 wrongly cited `_refuse_live_home` and N9 for this.
  - Disclosure, for G10's N39 text: a served actor's admissions are not judged against other actors (S2 silence and the S3 retention read do not refuse them). Absolute reads (presentations to solve, solved within B, units admitted, E6.8 margins) therefore describe growth that was not judged against other problems. Contrasts between arms are unaffected, because every arm gets the same limit. The receipt adds `judge_skipped`: the sorted ids of the other actors on the copy, read at the end of the sitting.
- **D6' (B6, A9, census).** The examinee takes the port setting from the home, not from argv.
  - `CarriedLakeEngine(..., multi_problem_port=False)` writes a home marker `.multi_problem_port` when the port is on. Its three boots read it: `_boot`, the `_CHILD` fresh-process script, and the examinee. The copy inherits the marker.
  - Nothing changes in argv, so G10's argv builder is untouched.
  - The replay mismatch check stays as the backstop.
  - The receipt echoes `multi_problem_port`, so the driver can check N37.6's pin.
  - CENSUS: `test_no_src_caller_turns_the_port_on` (P3, expiry 2026-12-31) refuses any `multi_problem_port=` that is not a literal False under src. It is amended by a dated line to allow exactly the three engine_generation.py boot sites, which pass the home's marker value. Every other src site still refuses. The live home stays refused by `assert_not_live_home` at all three sites. This amendment needs A and B's sign.
- **D7' (B5, B7).** A served sitting refuses when any posed actor is refused at boot (`brain._g9_refused` non-empty). That catches a port-mismatch boot that refuses each actor by name instead of faulting.
  - Named stream hazard: in port mode a bind waits while any actor is refused, so one refused TRAIN actor on a copy VOIDs every served sitting there.
- **D8 (B3).** Trial path: the served loop refuses trial hooks, so no `trial_open` runs in a sitting. A red spies `trial_open` and expects zero calls.
  - `COMPOSITE_PART_TRIAL` and `G9_TRIAL_UNCOPYABLE` are therefore unreachable.
  - Named precondition: if a served trial is ever added, those refusals VOID the seed on a home with a solved composite.
- **D9 (A8, B4).** Retire and consolidate: no served path calls `retire_posed_unit` or `consolidate_posed`. A red spies both and expects zero calls.
  - R-B3a also checks that the TRAIN unit is still in the served actor's population at the end of the sitting.
  - R-B3b spies the whole sitting for `teach_epochs` on any other id, plus `held_output_record`, `_g9_composite_probe`, and `fires_on_taught` / `may_fire_on_taught` on any other actor.
- **R7 (A1, B3, G10's duty).** The batch seed is `admission_seed + ordinal` (0 to 14) taken modulo SEED_BLOCK, not modulo the claim.
  - Every batch stays inside the claim only if G10 claims `[lo, hi + 14)` with `hi + 14 <= 10000`.
  - G10's R7 red uses the largest admission seed, and it is a spy red: batch seeds are written to no row.
- **R5 (A2).** The receipt echo proves the seed was transported, not that it was used. G10 owes a spy on its real pose showing the seed, and `per_problem_ledger=brain.grower.ledger`, reaching `make_admission`.

## r2 (2026-12-15): round 2 (A and B, CONFIRM WITH CHANGES), what changes

- **P3 / Luan (A1, HIGH).** The port flag's P3 line (brain.py:792-796) expires "at Luan's answer or 2026-12-31".
  - If declined or lapsed, the True path is removed, and no reviewer re-date clause applies.
  - A cap4d stream on port-on homes therefore needs Luan's answer before 2026-12-31. Sent to the coordinator.
  - This build adds the first src callers of the port: the 3 instrument boots, which read a scratch home's marker.
  - The census amendment below is signed by A and B, who set the census (ccd72c32b, ec2d66b93). It is written into the brain.py P3 text as well as the test, and it does not take the place of Luan's answer.
- **Door guard (B1, HIGH).** The guard moves into the brain door, `_g9_apply_source`. A bind or admit of a served factory (`is_served`) on a port Brain refuses unless both hold:
  - the boot home holds `.exam_copy`;
  - `_g9_on_live_home()` is false.

  The `_served_sitting` check stays as an early refusal by name. `_boot` refuses an arm home that holds `.exam_copy` (B6).
- **One port reader (B2, B3).** `engine_generation.home_port(home)`:
  - asserts the home is not live;
  - reads `.multi_problem_port` ("1" means on, "0" means off; absent means off, for legacy homes, with the replay mismatch check as the backstop);
  - returns True or False.

  All three boots call it: `_boot`, `_CHILD` (by import), and the examinee. The census accepts `multi_problem_port=home_port(...)` only, and it also scans `_CHILD`'s text.
- **Marker lifecycle (B4).**
  - `CarriedLakeEngine(..., multi_problem_port=False)` writes the marker explicitly (on or off) when it creates a home, AMNESIC homes included.
  - A home whose marker disagrees with the constructor refuses.
  - `fork_generation` passes the engine's value through.
  - D7's refused-actor refusal also applies at `_boot`.
  - Deviation from B4, disclosed: an absent marker reads as off rather than refusing, so homes made before this build keep booting. Every such home is port-off, and a port-on lake booted off refuses at replay.
- **Carry (B5).**
  - R-B3a asserts that the TRAIN unit is in the served actor's population at the end of the sitting.
  - It also asserts that the TRAIN birth rows carry no `scope` that excludes the served id.
  - A read-level non-zero-feed check is NOT built here; it is G10's N37.8 carry red.
- **Wording.**
  - A2: contrasts compare growth unjudged against other problems in every arm. Report `judge_skipped` and the solved count per arm.
  - A4: `judged: []` alone cannot tell "limited" from "nothing solved". The SCORER_V1 bind row and the receipt's `judge_skipped` show it.
  - A3, A5 (VOID counting per arm, ordinal <= 14): G10's.

## r3 question (2026-12-15, build finding; part 1 built at 7a1dbe8fd)

The build hit a precondition that r0, r1 and r2 all missed: **an actor with no units cannot join a port
population.**

`PosedActor.__init__` sets `self.port = None` when the factory holds no units (posed_problem.py ~2381).
`_join` then refuses with `_need(own is not None and shared.learned is not None, "port actors hold units")`
(~2566). It also needs `own._learned` for the vocabulary, sign, rule and wiring checks, and
`own.view_on(sl)` (grown_code.py:932) to build the actor's episode view.

A served actor is fresh: D2' makes it hold nothing. So the served bind on a port copy is refused at the join,
and the carry red (R-B3a) stays red. The same refusal stops any growth-from-empty problem from being a second
bind on a port home, which matters for the TRAIN pose under port (N39.0 A9).

Options:
- **(a) Unit-less join** (recommended). In `_join`, an actor whose own port is None (no units) may join.
  - The append part (units, feed, rows, weights, scopes) is skipped, because there is nothing to append.
  - The vocabulary, sign, rule and wiring checks run against the return spec the factory declares (the
    sources, signs, rule and wiring its port would have had), not against `own._learned`.
  - The actor's view is `type(shared.learned's owning port).view_on(sl)`, or the port kind its factory
    names. Both must agree; if they differ, the join is refused.
  - Every check still runs before any write.
  - Reds: the unit-less join holds equal reads for the existing actors (byte-equal population); the actor reads
    the shared units; a mismatched vocabulary or kind is refused; a restore or replay of a unit-less join
    gives the same result; a first admit after a unit-less join goes through the shared admit.
- **(b)** The served actor binds standalone, and its first admit joins. This is not built, and it is a
  larger change to the door.
- **(c)** The served factory carries a placeholder unit. This is refused: a fake unit is a fixture inside a
  measurement.

Asked of A and B: is (a) sound, and what does the factory-declared return spec mean concretely for a
unit-less actor?

## r3 ruling (A+B, 2026-12-15 ~16:10Z): option (a), unit-less join, plus F6

Both lenses RECOMMEND (a). (b) starts carry late and a bind-nothing sitting would carry nothing; (c) stays refused.
Conditions, all built with reds in tests/test_g3_n39_unitless_join.py:

- F1: one derivation of the return rule (`_return_rule`) feeds the port an actor builds and a unit-less actor's
  `declared_return_spec()` (sources = labels + composite keys, signs restricted, rule; no wiring). The join reads
  `own._learned.factory` or the declared spec. HAZARD for G10: the rule includes `lr`, so a served factory stamped
  with another boot's `reader_lr` than TRAIN's is refused at the join (R3).
- F2: `GrownReturnPort.episode_view(learned)` classmethod, not a bare `__new__`.
- F3: the unit-less path covers attach=True (restore, admitted_onto, retired_onto) too.
- F4: a unit-less join adds no keyed source; own None implies no own units; every check before any write.
- F5: every join checks `t_post_g > max(window)` over the population's units (R4 reaches it only by a planted
  window: the door pins t_post_g at 15.0 and every unit-holding actor checks its own windows).
- F6 (second blocker the r3 question missed): the brain-bound growth adapter's `segment` and `admit` read
  `segment_units()` / `segment_feed()` (equal to units/feed with the port off); before, grower guard 2 refused
  a shared actor ("unit 0 is in the segment with no birth row"). This also blocked TRAIN growth under port.
- F8 precondition: a unit-less actor joins only a population that already holds a learned half; two unit-less
  binds on an empty port home are refused by name (R8). Option (d) (a Brain-level empty learned half) not built.

### r3 as built (A+B CONFIRM WITH CHANGES, folded)

Mutants: removing F5, the rule compare, the sign compare, the out_band check or the F8 message each turns its red
red; reverting the adapter's `segment`/`admit` turns R7 AND the carry e2e red (F6 reached by behaviour). Port
off is byte-unchanged (segment_units/segment_feed equal units/feed, same order, on every call in the adapter
and growth suites). Folds:
- R9 rescoped: a unit-less composite is refused at the bind validation ("composite:") before any join; the
  `_join` keyed-source line is kept as defence only and is NOT red-tested (F4's keyed half).
- R8 split: the first unit-less bind founds the population; the second is the one refused by name.
- Added reds: R6 (first admit after a unit-less join goes through `_g9_population_admit`, segment == [20],
  population [0, 1, 20]); F3 restaging on a TRAIN admit (`admitted_onto`) and a TRAIN retire (`retired_onto`).
- Recorded: F5 now runs on every join incl. restore/restaging; harmless while the t_post_g pin (15.0) holds,
  but a new refusal path on replay if a window ever reaches 15. `own is not None or not own_units` is
  redundant (kept, harmless).
- For G10's pre-registration (claim integrity): (i) pin the sitting's posed reader rate equal to TRAIN's;
  a refusal at the join is a failure of the sitting, never "no carry"; (ii) carry needs TRAIN to have bound
  an actor holding units first; after a unit-less founder a later TRAIN bind is refused ("port actors hold
  units"), a protocol failure, not a result.
- Fixture fix in tests/test_g3_generated_growth_admission.py::test_admit_family_admits_a_solved_generated_actor:
  its stub admit value was `{}`; B3 part 1's judge reads `value["problem_id"]` (the door always passes one),
  so the stub now passes `{"problem_id": pid}`; the assertions are unchanged.
- Regression (port, admit, served, engine suites): 393 pass before folds; after the folds only the 5 known taught-binding reds in test_engine_generation fail (they fail at 248df83f4). Found by the regression, not the lens: B3 part 1's .exam_copy marker made test_red_the_arm_home_must_be_unchanged_after_an_exam_sitting red (copy digest != arm). Fixed by home_digest(path, exam_copy=True): requires the marker, leaves it alone out; the test now also pins that the plain digest differs and that an arm home refuses exam_copy=True.

## PR 102 reviewer folds, intents (2026-12-21; reviewer D = code as built, reviewer C = census reds)

Reds committed before the build (tests/test_g3_n39_served_port.py):
- D1: the door's limited judge (`judged = {pid: old}`) runs only where B3 says it may, a port Brain on an
  exam copy (`self._g9_port_mode and self._g9_exam_copy_home()`); a served actor anywhere else is judged over
  every actor, as before B3. Red: a port-OFF served sitting on an exam copy judges the TRAIN actor too.
- D3: `CarriedLakeEngine.exam_copy` is the only writer of `.exam_copy`, and says so in its docstring; a static
  census of every src writer (keyed by enclosing def) pins the set, so a new writer is red until signed.
- C2: `_g9_exam_copy_home` is a reader of the live predicate (a marker on the live home is no exam copy); red.
