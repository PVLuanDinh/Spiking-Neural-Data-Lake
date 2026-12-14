"""G5 / T113 Part D D2: the return path (PD-R4) instrument, step 1 = PD-P2's planted reds on a real Brain.

Frozen plan: specs/022-unified-brain-arc/evidence/g5-readout-variants.md D.6 (D2 waits on G3's port) and D.5
(PD-P2 planted 11464-11471: "return-path neuter and time-shuffle reds"). Design draft:
specs/022-unified-brain-arc/evidence/g5-d2-DESIGN-DRAFT-1214.md (pre-data; nothing here is a D2 claim).

WHAT THIS BUILDS (G3's port is on the compose tree, PR 89):
  * the arms of the return path on ONE trained posed actor, read through the brain's own chat answer (the
    "next answer") and the posed re-attempt (the "next attempt"):
      INTACT   the learned return, as published by `_g9_publish_context`
      NEUTER   `actor.return_neutered = True` and republished (the port drops its pending arrivals)
      ZERO     the same arrivals with zero weight (the untrained return)
      TSHUF    the same learned arrivals delivered at the wrong time: every arrival moves to after its unit's
               integration window closes (first arrival at window + 1, spacing kept), so its PSP is zero at
               every step the unit integrates (grown_code._psp is 0 for dt <= 0); weights, units and the
               count of arrivals are unchanged (`time_shuffled`)
  * PD-P2, the planted positive control: a CONSTRUCTED population (the construction of
    tests/test_g9_posed_actor.py::test_learned_return_changes_brains_own_next_answer..., one rank coordinate
    whose learned return flips the chat answer to a planted target) on a private throwaway Brain per seed.
    PD-P2 MET on a seed iff INTACT gives the target and NEUTER, ZERO and TSHUF all give the baseline answer.
    It shows the instrument can see a return; it claims nothing about the brain's own population.
  * `strict_targets`: note (f) item 3's strict problem target at projection build (KeyError = REFUSAL).

WHAT IT DOES NOT BUILD (named in the design draft, each owed before a counted D2 read): the feed-neuter arm
needs a runtime switch the effect schema does not have (bind-time w_feed = 0 is the only lever); the
lineage-inclusive secondary needs G3's reuse record (absent); counted D2 (11430-11455) needs a labeled
population GROWN by G3's loop for the problem, not a constructed one. The posed reader is the incumbent R, so
every D2 record carries AMD-5's instrument limit.

  python -m snn_data_lake.instruments.g5_part_d2                     # self-check (constructed reds, no Brain)
  python -m snn_data_lake.instruments.g5_part_d2 --planted A B [--out F] [--lead-go]
"""

import copy
import json
import sys

PD_P2_SEEDS = tuple(range(11464, 11472))  # D.5: PD-P2 planted, HELD until the lead's go
FIXTURE_SEEDS = tuple(range(261100, 261108))  # fixture seeds (factory range), never recording seeds
ARMS = ("INTACT", "NEUTER", "ZERO", "TSHUF")
QUERY = "hello unseen return receiver"
INSTRUMENT_LIMIT = (
    "AMD-5 (P8): the posed reader is the incumbent rank-coded learner on binary pool features; D2's "
    "contrasts compare one reader with itself, but absolute numbers are this instrument's"
)


class D2Refused(RuntimeError):
    """The D2 instrument may not run or read: no record is produced."""


def time_shuffled(context):
    """-> a deep copy of a published chat context whose arrivals are delivered after their unit's window:
    per unit, t' = window + 1 + (t - min t), so the first lands at window + 1 and the spacing is kept. Same
    units, same weights, same arrival count, wrong time. Refuses a context with no arrival at all (a vacuous
    shuffle is never a control)."""
    out = copy.deepcopy(context)
    windows = {u["unit_id"]: int(u["window"]) for u in out["units"]}
    moved = 0
    afferents = []
    for uid, pairs in out["afferents"]:
        first = min((float(t) for t, _ in pairs), default=0.0)
        afferents.append([uid, [[windows[uid] + 1 + float(t) - first, w] for t, w in pairs]])
        moved += len(pairs)
    if moved == 0:
        raise D2Refused("TSHUF: the context carries no arrival, so a time shuffle would be vacuous")
    out["afferents"] = afferents
    return out


def zero_return(context):
    out = copy.deepcopy(context)
    out["afferents"] = [[uid, [[t, 0.0] for t, _ in pairs]] for uid, pairs in out["afferents"]]
    return out


def strict_targets(records, problem_id, target_ids, resolve_problem):
    """Note (f) item 3: the projection's targets are labels_by(records, 'problem_id')[P], checked through
    require_labeled_targets at projection build; a KeyError (no unit labelled for P) is a REFUSAL."""
    from snn_data_lake.gates.unit_label_gate import require_labeled_targets
    from snn_data_lake.growth.placement import labels_by

    try:
        want = {int(u) for u in labels_by(records, "problem_id")[problem_id]}
    except KeyError as exc:
        raise D2Refused(f"no unit is labelled for problem {problem_id!r}: REFUSED") from exc
    ids = [int(t) for t in target_ids]
    if set(ids) != want:
        raise D2Refused(
            f"projection targets {sorted(ids)} are not P's labelled units {sorted(want)}"
        )
    require_labeled_targets(ids, records, resolve_problem=resolve_problem)
    return ids


def _planted(brain, seed):
    """The constructed population of the return-path software positive, drawn from this seed's episode."""
    from snn_data_lake.growth.grown_code import GrownUnit
    from snn_data_lake.instruments import inseparable_mapping as im
    from snn_data_lake.readout.taught_problems import PROBLEMS

    labels = tuple(brain.brain._ixn.responses)
    baseline = brain.brain._ixn.route_text(QUERY)
    target = next(label for label in labels if label != baseline)
    episode = next(iter(PROBLEMS["ii.xor"].teach_epochs(seed, 1)))[0]
    ranks, future = im.ranks(episode[-1].text), im.ranks(QUERY)
    index = next((i for i, (a, b) in enumerate(zip(ranks, future, strict=True)) if a < b), None)
    if index is None:
        raise D2Refused(f"seed {seed}: no rank coordinate separates the teach text from the query")
    w = tuple(1e-17 if i == index else 0.0 for i in range(52))
    window = ranks[index] + 1
    out = tuple(10000.0 if label == target else 0.0 for label in labels)
    units = (
        GrownUnit(0, w, 5e-18, window, 1, out),
        GrownUnit(1, w, 5e-18, window, -1, (0.0,) * len(out)),
    )
    routing = [
        {"source": label, "target": uid, "sign": 1, "weight": 0.0, "delay": 0, "receipt": "3" * 64}
        for label in labels
        for uid in (0, 1)
    ]
    return baseline, target, episode, units, routing


def _bind_planted(brain, units, routing, seed):
    from snn_data_lake.growth.growth_loop import BudgetValues, Ledger, make_admission
    from snn_data_lake.readout.posed_problem import unit_rows
    from snn_data_lake.readout.taught_problems import PROBLEMS
    from snn_data_lake.substrate import home

    problem = PROBLEMS["ii.xor"]
    labels = tuple(brain.brain._ixn.responses)
    ledger = Ledger(home.knowledge_path(), BudgetValues(52, None))
    ledger.open_problem(problem.id, problem.n_teach_codes(seed))
    admission = make_admission(
        site=(0.5 / 14, 1.5 / 4),
        centre_um=(0.0, 0.0),
        density_per_mm2=_fixture_density(),
        seed=9000,
    )
    rows, ticket = admission(
        units,
        problem.id,
        0,
        resolve_problem=lambda p: p == problem.id,
        known_unit=ledger.known_unit,
    )
    ledger.record_units(units, rows, problem.id, 0)
    ledger.record_spend(problem.id, len(units), 3)
    ticket.consume(rows)
    births = list(ledger.birth_records().values())
    strict_targets(births, problem.id, [r["target"] for r in routing], lambda p: p == problem.id)
    factory = {
        "problem_id": problem.id,
        "labels": list(labels),
        "seed": seed,
        "arm": "RSTDP_BRAIN",
        "population_origin": "born",
        "units": unit_rows(units),
        "birth_rows": births,
        "w_feed": [[0.0 for _ in units] for _ in range(256)],
        "t_post_g": float(max(u.window for u in units) + 3),
        "source_signs": {label: 1 for label in labels},
        "attachments": routing,
        "out_eligible": [[True] * len(labels) for _ in units],
    }
    brain.bind_part_d_reader(factory)
    if brain._r2_fault is not None:
        raise D2Refused(f"seed {seed}: bind left the brain faulted: {brain._r2_fault}")
    return brain._g9_actors[problem.id]


def _fixture_density():
    from snn_data_lake.growth.placement import DENSITY_FIXTURE_PER_MM2

    return DENSITY_FIXTURE_PER_MM2


def arm_answers(brain, actor):
    """The brain's own next chat answer under each arm, from ONE trained actor; restores INTACT after."""
    from snn_data_lake.readout.posed_problem import actor_context

    ixn = brain.brain._ixn
    out = {"INTACT": ixn.route_text(QUERY)}
    actor.return_neutered = True
    brain._g9_publish_context(actor)
    out["NEUTER"] = ixn.route_text(QUERY)
    actor.return_neutered = False
    brain._g9_publish_context(actor)
    learned = copy.deepcopy(actor_context(actor))
    ixn._g9_context = zero_return(learned)
    out["ZERO"] = ixn.route_text(QUERY)
    ixn._g9_context = time_shuffled(learned)
    out["TSHUF"] = ixn.route_text(QUERY)
    brain._g9_publish_context(actor)
    if ixn.route_text(QUERY) != out["INTACT"]:
        raise D2Refused("republishing the learned context did not restore the INTACT answer")
    return out


def planted_seed(seed):
    """One PD-P2 planted seed on a private throwaway Brain -> its record."""
    import gc

    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.substrate import home

    with home.throwaway_home():
        home.require_isolated_home()
        brain = make_brain(seed=seed, persist=True)
        try:
            baseline, target, episode, units, routing = _planted(brain, seed)
            actor = _bind_planted(brain, units, routing, seed)
            before = brain.brain._ixn.route_text(QUERY)
            # teach this seed's first epoch, episode by episode, until a genuine wrong-answer scalar moves a
            # return weight (the test's rule: no reward is assigned); bounded by the epoch
            from snn_data_lake.readout.taught_problems import PROBLEMS

            taught = 0
            for ep in [episode, *next(iter(PROBLEMS["ii.xor"].teach_epochs(seed, 1)))[1:]]:
                brain.learn_part_d_episode(
                    actor.factory["problem_id"],
                    ep,
                    neuron_mask=[True] * len(actor.reader.learner.neurons),
                    return_mask=[True] * len(actor.port.rows),
                    return_neutered=False,
                )
                taught += 1
                if max(actor.port.weights) > 0.0:
                    break
            moved = max(actor.port.weights) > 0.0
            answers = arm_answers(brain, actor) if moved else None
        finally:
            brain.close()
            del brain
            gc.collect()
    return {
        "seed": seed,
        "baseline": baseline,
        "target": target,
        "before_teach": before,
        "return_learned": moved,
        "episodes_taught": taught,
        "answers": answers,
        "met": bool(moved)
        and before == baseline
        and answers["INTACT"] == target
        and all(answers[a] == baseline for a in ("NEUTER", "ZERO", "TSHUF")),
    }


def read_pd_p2(records):
    """PD-P2 MET iff every seed is MET (a positive control has no majority rule); a seed whose return did
    not learn is NOT MET with its reason, never dropped."""
    if not records:
        raise D2Refused("no PD-P2 record to read")
    rows = {r["seed"]: r["met"] for r in records}
    return {"PD-P2": all(rows.values()), "per_seed": rows, "instrument_limit": INSTRUMENT_LIMIT}


def admit(seeds, lead_go=False):
    seeds = tuple(seeds)
    if set(seeds) <= set(FIXTURE_SEEDS):
        return "fixture"
    if not set(seeds) <= set(PD_P2_SEEDS):
        raise D2Refused("only fixture seeds or the PD-P2 planted block 11464-11471 run here")
    if not lead_go:
        raise D2Refused("the PD-P2 planted block needs the lead's written go")
    return "planted"


def self_check():
    """Constructed reds, no Brain: the shuffle moves every arrival past its window and keeps the rest; an
    empty context refuses; the zero return keeps times; a strict target with no labelled unit refuses."""
    ctx = {
        "units": [{"unit_id": 0, "window": 3}, {"unit_id": 1, "window": 5}],
        "afferents": [[0, [[-1.0, 0.5]]], [1, [[-2.0, 0.25], [0.0, 0.1]]]],
    }
    sh = time_shuffled(ctx)
    assert sh["afferents"] == [[0, [[4.0, 0.5]]], [1, [[6.0, 0.25], [8.0, 0.1]]]]
    assert ctx["afferents"][0][1][0][0] == -1.0  # the input is not mutated
    assert zero_return(ctx)["afferents"] == [[0, [[-1.0, 0.0]]], [1, [[-2.0, 0.0], [0.0, 0.0]]]]
    try:
        time_shuffled({"units": ctx["units"], "afferents": [[0, []], [1, []]]})
        raise AssertionError("an empty context must refuse")
    except D2Refused:
        pass
    try:
        strict_targets([], "ii.xor", [0], lambda p: True)
        raise AssertionError("no labelled unit must refuse")
    except D2Refused:
        pass
    assert read_pd_p2([{"seed": 1, "met": True}, {"seed": 2, "met": False}])["PD-P2"] is False
    try:
        admit((11464,))
        raise AssertionError("the planted block needs the lead's go")
    except D2Refused:
        pass
    print(
        "g5_part_d2 self-check OK: TSHUF delivers every arrival after its window and refuses an empty context; "
        "ZERO keeps times; a strict target with no labelled unit refuses; PD-P2 has no majority rule; the "
        "planted block needs the lead's go"
    )
    return 0


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if "--planted" not in argv:
        return self_check()
    i = argv.index("--planted")
    seeds = tuple(range(int(argv[i + 1]), int(argv[i + 2]) + 1))
    try:
        kind = admit(seeds, "--lead-go" in argv)
    except D2Refused as exc:
        print(f"REFUSED: {exc}")
        return 2
    records = [planted_seed(s) for s in seeds]
    reading = read_pd_p2(records)
    payload = {"kind": kind, "records": records, "reading": reading}
    if "--out" in argv:
        with open(argv[argv.index("--out") + 1], "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=1, sort_keys=True)
    print(json.dumps(reading, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
