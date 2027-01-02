"""G6 (T114) part (b): the REAL reader/refit binding of `g6_mask_binding` to the posed actors.

Owner ruling 2026-12-05 (Luan, decision card): the per-mask "refit on teaching data" is ONE teaching
pass with the brain's own rule. Here that is `PosedActor._effect` with op "teach": the Part D reader's
reward-modulated STDP and the grown return port's own local rule, both already declared at their sites.
Nothing new learns in this module.

  carrier(actors)       the mask-search population of a registry's CURRENT learned state (all actors)
  PosedReader           `g6_mask_binding`'s reader contract over staged COPIES of the actors
  posed_bound(...)      a `BoundMaskProblem` for one solved problem of a brain's `_g9_actors`

The brain's actors are never driven: every refit restores a fresh `PosedActor` from the state frozen at
construction (`PosedActor.restore`, the engine's own restart path), imposes the mask and teaches the copy.
Reads are learning-OFF `_effect` reads, each set from a snapshot restored before it (A14). Nothing is
journaled: a copy has no owner, so `apply` (the journaled path) is unreachable from here.

Old tasks (A14): every OTHER posed problem of the same registry, `retention_select` = its validation
episodes, `retention_final` = its future episodes. A registry with no other problem is REFUSED (no
retention bound to read). `eligible_judged_bound` is the staged arm "eligible and judged": all-eligible
minus the dated LEFT_OUT list, old tasks = the other posed problems and the chat learner's taught pairs.
"""

from __future__ import annotations

import copy

from snn_data_lake.instruments import g6_mask_binding as g
from snn_data_lake.instruments import joint_mask_search as jms
from snn_data_lake.readout import taught_problems as tp

# distinct-from: growth/growth_loop.py::CanonicalGrowthAdapter._retention_read -- G9's learning-OFF read
#   of the OWNER's live old actor under its R2 lock; this reads staged copies for a mask search and holds
#   no owner. distinct-from: readout/posed_problem.py::PosedActor.expanded -- stages an ADMISSION (more
#   units); this stages a MASK (the same units, some silenced). Sites read 2026-12-05.

GRADIENT_CLAIM = {
    "PosedReader.refit": (
        "NOT_A_RULE",
        "restores a staged PosedActor, imposes the mask and calls PosedActor._effect(op='teach') once per "
        "teach episode: the update itself is the Part D reader's R-STDP and GrownReturnPort.apply, "
        "declared at their own sites. No weight moves in this function's own code",
    ),
}


# A staged copy's teach events need an R2-shaped identity ("<int>-<int>", interaction_learning.event_order);
# they are never journaled. This first field is far above any real boot/session counter, so a staged id
# can never equal a real event id carried in the restored replay ring.
_EVENT_EPOCH = 10**12


def carrier(actors):
    """The mask-search population of a whole registry at its CURRENT learned state: every actor's OWN
    units (its segment; unit_id order, one feed column each), eligibility, and return attachments at the
    port's learned weights. In a grown brain every actor reads one shared population; a unit is listed once,
    under the problem it was born for. Two actors owning one unit is refused, and so is a unit nobody owns."""
    from snn_data_lake.readout.posed_problem import unit_rows

    cols, attachments = {}, []
    for _pid, actor in sorted(actors.items()):
        own = actor.segment_units()
        feed = actor.segment_feed()
        for j, row in enumerate(unit_rows(own)):
            g._need(row["unit_id"] not in cols, f"unit {row['unit_id']} is in two posed actors")
            cols[row["unit_id"]] = (
                row,
                [feed_row[j] for feed_row in feed],
                list(actor.factory["out_eligible"][j]),
            )
        if actor.port is not None:
            mine = {u.unit_id for u in own}
            attachments += [
                {**row, "weight": float(w)}
                for row, w in zip(actor.port.rows, actor.port.weights, strict=True)
                if row["target"] in mine
            ]
    ids = sorted(cols)
    stray = sorted({u.unit_id for a in actors.values() for u in a.units} - set(ids))
    g._need(not stray, f"units {stray} stand in the population and belong to no posed actor here")
    pool = {len(c[1]) for c in cols.values()}
    g._need(len(pool) == 1, "every posed actor must feed a pool of the same width")
    return {
        "units": [cols[u][0] for u in ids],
        "w_feed": [[cols[u][1][i] for u in ids] for i in range(pool.pop())],
        "out_eligible": [cols[u][2] for u in ids],
        "attachments": attachments,
    }


def _impose(population, masked):
    """A masked carrier's units, feed and return weights written into one STAGED population: whoever reads
    it meets the mask. The population's ids and return rows must be the carrier's, for the units it holds."""
    from snn_data_lake.readout.posed_problem import units_from_rows

    col = {r["unit_id"]: j for j, r in enumerate(masked["units"])}
    mine = [u.unit_id for u in population.units]
    if not mine:
        return
    rows = [copy.deepcopy(masked["units"][col[u]]) for u in mine]
    population.units = units_from_rows(rows, len(rows[0]["out"]))
    population.feed = [[feed_row[col[u]] for u in mine] for feed_row in masked["w_feed"]]
    weight = {
        (a["target"], a["source"]): float(a["weight"])
        for a in masked["attachments"]
        if a["target"] in set(mine)
    }
    keys = [(r["target"], r["source"]) for r in population.learned.rows]
    g._need(
        sorted(keys) == sorted(weight), "the masked carrier's attachments are not the port's rows"
    )
    # in place: the learned half (step 2a)
    population.learned.weights[:] = [weight[k] for k in keys]


def _read(actor, turns, n):
    """A judged read on a staged copy: COLD, read_v 2 (ruling H; ruling X, G6 binding note 2026-12-06)."""
    return actor._effect(
        {
            "op": "read",
            "read_v": 2,
            "problem_id": actor.factory["problem_id"],
            "turns": [[t.text, t.role, None] for t in turns],
            "shifted_label": None,
            "neuron_mask": [True] * len(actor.reader.learner.neurons),
            "return_mask": [True] * (0 if actor.port is None else len(actor.port.rows)),
            "return_neutered": False,
        },
        event_id=f"g6.read.off:{n}",
    )


class PosedReader:
    """The reader contract over staged copies of a whole registry. `refit` returns {problem_id: staged
    actor}: every actor restored and masked, and the SOLVED problem's actor taught one pass; `route`
    reads that actor learning-OFF; `route_old` reads one old problem's episode on its own staged actor."""

    def __init__(self, actors, problem_id, birth_records):
        g._need(problem_id in actors, f"no posed actor for {problem_id!r}")
        for pid, actor in actors.items():
            g._need(
                actor.factory["population_origin"] == "born" and actor.port is not None,
                f"{pid}: the mask search binds a BORN population with its return port",
            )
        g._need(
            actors[problem_id].reader.arm == "RSTDP_BRAIN",
            "the refit teaches with the brain's own rule: the RSTDP_BRAIN arm only",
        )
        self.problem_id, self.birth_records = problem_id, birth_records
        self._saved = {pid: a.state_dict() for pid, a in sorted(actors.items())}
        # since port step 2d-i the actors of a brain read ONE population: it is staged once, beside them
        shared = {id(a.population): a.population for a in actors.values() if a.shared}
        g._need(
            len(shared) == (1 if any(a.shared for a in actors.values()) else 0)
            and len({a.shared for a in actors.values()}) == 1,
            "the actors of one brain read one population, or each its own",
        )
        self._population = next((p.state() for p in shared.values()), None)
        # F32: each staged copy forks the SAME reservoir the brain's actor reads (never the live pool)
        self._reservoir_of = {pid: a.reader.reservoir_of for pid, a in actors.items()}
        self.base = carrier(actors)
        self._events = 0
        self.refits = 0

    def old_problems(self):
        return tuple(pid for pid in self._saved if pid != self.problem_id)

    def _event(self):
        self._events += 1
        return self._events

    def _stage(self, masked):
        """Every actor restored from its frozen state with the mask imposed: {problem_id: actor}. Actors
        that share a population share the staged one too, so a masked unit is off for every reader that
        hears it. The solved problem's reader is opened again on its copy: a solved one takes no lesson."""
        from snn_data_lake.readout.posed_problem import GrownPopulation, PosedActor

        shared = None if self._population is None else GrownPopulation.from_state(self._population)
        col = {r["unit_id"]: j for j, r in enumerate(masked["units"])}
        out = {
            pid: PosedActor.restore(
                copy.deepcopy(saved), self.birth_records, self._reservoir_of[pid], population=shared
            )
            for pid, saved in self._saved.items()
        }
        for population in {id(a.population): a.population for a in out.values()}.values():
            _impose(population, masked)
        for actor in out.values():
            mine = actor.segment_ids()
            actor.factory["units"] = [copy.deepcopy(masked["units"][col[u]]) for u in mine]
            actor.factory["w_feed"] = actor.segment_feed()
            actor.factory["out_eligible"] = [list(masked["out_eligible"][col[u]]) for u in mine]
            actor.port.validate_population(actor.units)
        out[self.problem_id].reader.solved = None
        return out

    def refit(self, masked, teach_epochs):
        self.refits += 1
        out = self._stage(masked)
        staged = out[self.problem_id]
        off = {tuple(k) for k in masked["masked_returns"]}
        eligible = [(r["target"], r["source"]) not in off for r in staged.port.rows]
        for epoch in teach_epochs:
            for episode in epoch:
                staged._effect(
                    {
                        "op": "teach",
                        "problem_id": self.problem_id,
                        "turns": [[t.text, t.role, t.label] for t in episode],
                        "shifted_label": None,
                        "neuron_mask": [True] * len(staged.reader.learner.neurons),
                        "return_mask": eligible,
                        "return_neutered": False,
                    },
                    event_id=f"{_EVENT_EPOCH}-{self._event()}",
                )
        g._need(
            all(w == 0.0 for ok, w in zip(eligible, staged.port.weights, strict=True) if not ok),
            "a masked return attachment was relearned by the refit",
        )
        return out

    def snapshot(self, staged):
        return {pid: a.snapshot() for pid, a in staged.items()}

    def restore(self, staged, state):
        for pid, a in staged.items():
            a.rollback(state[pid])

    def route(self, staged, turns):
        return _read(staged[self.problem_id], turns, self._event())

    def route_old(self, staged, item):
        """One old problem's episode, learning OFF on that problem's staged (masked) actor (A14)."""
        pid, episode = item
        seen, ok = [], True
        for turn in episode:
            seen.append(turn)
            answer = _read(staged[pid], seen, self._event())
            if turn.role == "probe":
                ok = ok and answer == turn.label
        return ok


def old_task_sets(actors, problem_id):
    """A14 for prior problems with G2 splits, frozen BEFORE any search: select = each old problem's
    validation episodes, final = its future episodes, at that actor's own seed."""
    select, final = [], []
    for pid, actor in sorted(actors.items()):
        if pid == problem_id:
            continue
        seed = actor.factory["seed"]
        select += [(pid, tuple(e)) for e in tp.PROBLEMS[pid].episodes(seed, "validation")]
        final += [(pid, tuple(e)) for e in tp.PROBLEMS[pid].episodes(seed, "future")]
    g._need(
        select and final, "A14: no old posed problem to read retention on (refused, not skipped)"
    )
    return jms.RetentionSets(select, final)


def _legacy_read(brain, staged, item):
    """One legacy old-task item, learning OFF. A taught-pair read goes through the chat learner, whose
    drives add the grown units' `out` weights (`chat_grown_drives`): for the read, the learner's grown
    context is the MASKED staged actor of the problem it is bound to, and is put back after. This is the
    one read that sees a dropped readout element (a posed read never uses `out`)."""
    from snn_data_lake.instruments import g6_legacy_adapters as la
    from snn_data_lake.readout.posed_problem import actor_context

    ixn = brain.brain._ixn
    live = getattr(ixn, "_g9_context", None)
    if item[0] != "ixn" or live is None:
        return la.read_legacy(brain, item)
    g._need(live["problem_id"] in staged, "the chat learner's grown context has no staged actor")
    ixn._g9_context = actor_context(staged[live["problem_id"]])
    try:
        return la.read_legacy(brain, item)
    finally:
        ixn._g9_context = live


def _with_taught_pairs(posed, brain):
    """Old posed problems plus the chat learner's taught pairs (index-parity split), when there are any."""
    from snn_data_lake.instruments import g6_legacy_adapters as la

    select, final, _ = la.legacy_task_sets({"ixn": la.legacy_tasks(brain)["ixn"]})
    return jms.RetentionSets(posed._select + tuple(select), posed._final + tuple(final))


def _route(brain):
    def route(r, staged, item):
        if item[0] in ("ixn", "ll"):
            return _legacy_read(brain, staged, item)
        return r.route_old(staged, item)

    return route


def _read_problem(brain):
    """The posed problem whose units' `out` weights a bound old task READS, or None. They are read only
    by the chat learner's taught pairs through its grown context, so: a brain, at least two taught pairs
    (both A14 sets need one) and a grown context. Anything less reads no `out` weight."""
    from snn_data_lake.instruments import g6_legacy_adapters as la

    if brain is None:
        return None
    live = getattr(brain.brain._ixn, "_g9_context", None)
    if live is None or len(la.legacy_tasks(brain)["ixn"]) < 2:
        return None
    return live["problem_id"]


def _without_unread_readouts(domain, birth_records, read_pid):
    """A (2026-12-05, fail closed): a readout element no bound read consumes LEAVES the domain, by name.
    Returns (domain, the removed elements)."""
    keep, gone = [], []
    for e in domain:
        unread = e[0] == "readout" and birth_records[e[1]]["problem_id"] != read_pid
        (gone if unread else keep).append(e)
    return tuple(keep), tuple(gone)


def posed_bound(actors, problem_id, birth_records, *, brain=None):
    """The solved-problem arm (2.4 (i)) of one posed problem of a registry (`Brain._g9_actors` or a
    constructed one): real domain, real refit, real reads. With `brain`, the chat learner's taught pairs
    are an old task too, read through the masked grown context (the readout elements' only consumer).
    Readout elements that no such read consumes are not in the domain (`bound.excluded["readout"]`)."""
    reader = PosedReader(actors, problem_id, birth_records)
    actor = actors[problem_id]
    domain = g.solved_domain(reader.base, birth_records, problem_id)  # other problems: never masked
    domain, unread = _without_unread_readouts(domain, birth_records, _read_problem(brain))
    retention = old_task_sets(actors, problem_id)
    if brain is not None:
        retention = _with_taught_pairs(retention, brain)
    bound = g.BoundMaskProblem(
        reader.base,
        domain,
        tp.PROBLEMS[problem_id],
        actor.factory["seed"],
        reader,
        retention,
        retention_route=_route(brain)
        if brain is not None
        else lambda r, staged, item: r.route_old(staged, item),
    )
    bound.excluded = {"readout": unread}
    return bound


# B2 (2026-12-05, reviewers C and D; G6-AMENDMENTS-1205.md): the staged arm "eligible and judged" =
# all-eligible MINUS this named list. No all-eligible claim is made from it. A path leaves the list only
# when a learning-OFF read of it has shown a reachable red on dev seeds. Dated expiry: after it the arm
# refuses until the list is re-read. Re-read 2026-12-23: all seven stay out, the attractor for a new
# reason. Re-read 2026-12-26 after the pinned P-DP dev read: all seven stay out. Re-read again before the
# counted read of part (b), whatever the date.
# Brain._grid_held (new since) is NOT listed: a brain that holds grid readers is refused by name.
LEFT_OUT = {
    "Brain.attractor": "no old task binds its part (a) read (its red is shown on the pinned dev read, 2026-12-26)",
    "Brain.neuro._model": "its part (a) read (held-out refit accuracy) owes a reachable red first",
    "AutonomousArm.learner (brain.brain.arm.learner)": "no old task reads it",
    "Brain._reason": "no old task reads it",
    "LiveBrain._pc (brain.brain._pc)": "no old task reads it",
    "AutonomousArm.jepa (brain.brain.arm.jepa)": "no old task reads it",
    "Brain._episode_consolidator": "no old task reads it",
}
LEFT_OUT_EXPIRES = "2027-02-28"


def eligible_judged_bound(brain, problem_id, birth_records, *, today=None):
    """The staged arm "eligible and judged" (all-eligible minus LEFT_OUT) on a real brain: born units of
    every posed problem plus every legacy population a bound old task reads (today: the interaction
    learner, by its taught pairs). REFUSED when a population with units is neither judged nor on the
    list, and after the list's expiry. The left-out populations are watched: their state digest must
    not move under any mask. `bound.excluded` names what is outside the domain, with unit counts.
    The lifelong tasks read no masked population (`_ll` has no overlay) and are not in this arm."""
    import datetime

    from snn_data_lake.instruments import g6_legacy_adapters as la

    today = today or datetime.date.today().isoformat()
    g._need(
        today <= LEFT_OUT_EXPIRES,
        f"the left-out list expired {LEFT_OUT_EXPIRES}: re-read it before this arm runs",
    )
    actors = brain._g9_actors
    reader = PosedReader(actors, problem_id, birth_records)
    adapters = la.adapters_for(brain)
    taught = len(la.legacy_tasks(brain)["ixn"]) >= 2
    judged = {p: a for p, a in adapters.items() if la.JUDGED_BY.get(p) == "ixn" and taught}
    unjudged = sorted(p for p, a in adapters.items() if p not in judged and a.elements())
    stray = sorted(set(unjudged) - set(LEFT_OUT))
    g._need(
        not stray, f"eligible-and-judged arm refused: {stray} is neither judged nor on the list"
    )
    watch = {p: a for p, a in adapters.items() if p not in judged}
    domain = g.eligible_domain(reader.base, birth_records, judged, left_out=tuple(watch))
    domain, unread = _without_unread_readouts(domain, birth_records, _read_problem(brain))
    bound = g.BoundMaskProblem(
        reader.base,
        domain,
        tp.PROBLEMS[problem_id],
        actors[problem_id].factory["seed"],
        reader,
        _with_taught_pairs(old_task_sets(actors, problem_id), brain),
        retention_route=_route(brain),
        adapters=judged,
        watch=watch,
    )
    bound.excluded = {
        "readout": unread,
        "left_out": {p: len(a.elements()) for p, a in sorted(watch.items())},
    }
    return bound


def _planted_registry(lake):
    """Self-check fixture (the test module's registry): two born PosedActors, ii.xor (units 0, 1) and
    ii.twin (units 2, 3), on one ledger lake, read through the brain's own reservoir factory. The
    population is NOT taught to solve its problem: mechanics only."""
    from snn_data_lake.engine.brain import make_reservoir
    from snn_data_lake.growth.grown_code import GrownUnit
    from snn_data_lake.growth.growth_loop import BudgetValues, Ledger, make_admission
    from snn_data_lake.readout import _IXN_INTENTS
    from snn_data_lake.readout.posed_problem import PosedActor, unit_rows

    ledger = Ledger(lake, BudgetValues(52, None))
    labels = tuple(_IXN_INTENTS)
    admission = make_admission(**g._SITE, seed=9000)  # g6_mask_binding's planted site
    factories = {}
    for pid, ids in (("ii.xor", (0, 1)), ("ii.twin", (2, 3))):
        units = tuple(GrownUnit(i, (0.1,) * 52, 0.5, 12, 1, (0.0,) * len(labels)) for i in ids)
        ledger.open_problem(pid, tp.PROBLEMS[pid].n_teach_codes(0))
        rows, ticket = admission(
            units, pid, 0, resolve_problem=lambda p, pid=pid: p == pid, known_unit=ledger.known_unit
        )
        ledger.record_units(units, rows, pid, 0)
        ledger.record_spend(pid, len(units), 3)
        ticket.consume(rows)
        w_feed = [[0.0] * len(units) for _ in range(256)]
        for j in range(len(units)):
            w_feed[j][j], w_feed[j + 7][j] = 0.3, 0.2
        factories[pid] = {
            "problem_id": pid,
            "labels": list(labels),
            "seed": 0,
            "arm": "RSTDP_BRAIN",
            "population_origin": "born",
            "units": unit_rows(units),
            "birth_rows": [r for r in ledger.birth_records().values() if r["problem_id"] == pid],
            "w_feed": w_feed,
            "t_post_g": 15.0,
            "source_signs": {label: 1 for label in labels},
            "attachments": [
                {"source": s, "target": u.unit_id, "sign": 1, "weight": 0.2, "delay": 0}
                | {"receipt": "1" * 64}
                for s in labels[:2]
                for u in units
            ],
            "out_eligible": [[True] * len(labels) for _ in units],
            "trace": "per_event",
        }
    births = ledger.birth_records()
    pool = make_reservoir(12101)
    actors = {pid: PosedActor(f, births, lambda: pool) for pid, f in factories.items()}
    return actors, births


def main():
    """Self-check on the planted registry: (1) a registry with no old problem is REFUSED; (2) the
    domain is the problem's own units only; (3) the refit teaches a STAGED copy and the live actors'
    state is unchanged, with a planted red (teaching a live actor) showing that comparison can fail."""
    from pathlib import Path

    from snn_data_lake.substrate.home import require_isolated_home, throwaway_home

    with throwaway_home() as d:
        require_isolated_home()
        actors, births = _planted_registry(Path(d) / "lake.bin")
        try:
            posed_bound({"ii.xor": actors["ii.xor"]}, "ii.xor", births)
            raise AssertionError("a registry with no old problem must be refused")
        except g.MaskRefused as e:
            assert "no old posed problem" in str(e)
        before = {pid: copy.deepcopy(a.state_dict()) for pid, a in actors.items()}
        bound = posed_bound(actors, "ii.xor", births)
        assert {e[1] for e in bound.domain} == {0, 1}, "the other problem's units are outside"
        full = jms._full(bound.n)
        staged = bound.reader.refit(g.apply_mask(bound.factory, bound.domain, full), bound._teach)
        assert staged["ii.xor"] is not actors["ii.xor"]
        assert staged["ii.xor"].teaches == sum(len(epoch) for epoch in bound._teach) > 0
        assert staged["ii.twin"].teaches == 0, "an old problem is restored and masked, never taught"
        bound.evaluate(full)
        assert {pid: a.state_dict() for pid, a in actors.items()} == before, "live actors untouched"
        # planted red: the same teaching applied to a LIVE actor moves its state
        planted = copy.deepcopy(actors["ii.xor"])
        before_p = copy.deepcopy(planted.state_dict())
        episode = bound._teach[0][0]
        planted._effect(
            {
                "op": "teach",
                "problem_id": "ii.xor",
                "turns": [[t.text, t.role, t.label] for t in episode],
                "shifted_label": None,
                "neuron_mask": [True] * len(planted.reader.learner.neurons),
                "return_mask": [True] * len(planted.port.weights),
                "return_neutered": False,
            },
            event_id=f"{_EVENT_EPOCH}-selfcheck-planted",
        )
        assert planted.state_dict() != before_p, "planted red: teaching a live actor is visible"
    print("g6_posed_binding self-check: refusal, own-units domain, staged refit, planted red: OK")


if __name__ == "__main__":
    main()
