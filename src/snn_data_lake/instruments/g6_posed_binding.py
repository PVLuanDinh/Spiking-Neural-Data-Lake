"""G6 (T114) part (b): the REAL reader/refit binding of `g6_mask_binding` to the posed actors.

Owner ruling 2026-12-05 (Luan, decision card): the per-mask "refit on teaching data" is ONE teaching
pass with the brain's own rule. Here that is `PosedActor._effect` with op "teach": the Part D reader's
reward-modulated STDP and the grown return port's own local rule, both already declared at their sites.
Nothing new learns in this module.

  carrier(actor)        the mask-search population of a live actor's CURRENT learned state
  PosedReader           `g6_mask_binding`'s reader contract over staged COPIES of the actors
  posed_bound(...)      a `BoundMaskProblem` for one solved problem of a brain's `_g9_actors`

The brain's actors are never driven: every refit restores a fresh `PosedActor` from the state frozen at
construction (`PosedActor.restore`, the engine's own restart path), imposes the mask and teaches the copy.
Reads are learning-OFF `_effect` reads, each set from a snapshot restored before it (A14). Nothing is
journaled: a copy has no owner, so `apply` (the journaled path) is unreachable from here.

Old tasks (A14): every OTHER posed problem of the same registry, `retention_select` = its validation
episodes, `retention_final` = its future episodes. A registry with no other problem is REFUSED (no
retention bound to read). Legacy tasks' held-out sets (the interaction learner's taught pairs, P-LL's
tasks) are NOT bound here: owed before the all-eligible arm may run on a real brain.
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


def carrier(actor):
    """The population `solved_domain` / `apply_mask` work on: units, feed, eligibility and the return
    attachments at their CURRENT learned weights (the port's row order)."""
    from snn_data_lake.readout.posed_problem import unit_rows

    rows = [] if actor.port is None else actor.port.rows
    weights = [] if actor.port is None else actor.port.weights
    return {
        "units": unit_rows(actor.units),
        "w_feed": copy.deepcopy(actor.feed),
        "out_eligible": copy.deepcopy(actor.factory["out_eligible"]),
        "attachments": [{**row, "weight": float(w)} for row, w in zip(rows, weights, strict=True)],
    }


def _read(actor, turns, n):
    return actor._effect(
        {
            "op": "read",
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
    """The reader contract over staged copies. `refit` returns the staged, taught actor of the problem;
    `route` reads it learning-OFF; `route_old` reads one old problem's episode on its own staged copy."""

    def __init__(self, actors, problem_id, birth_records):
        g._need(problem_id in actors, f"no posed actor for {problem_id!r}")
        actor = actors[problem_id]
        g._need(
            actor.factory["population_origin"] == "born" and actor.port is not None,
            "the mask search binds a BORN population with its return port",
        )
        g._need(
            actor.reader.arm == "RSTDP_BRAIN",
            "the refit teaches with the brain's own rule: the RSTDP_BRAIN arm only",
        )
        self.problem_id, self.birth_records = problem_id, birth_records
        self._saved = actor.state_dict()
        self.base = carrier(actor)
        self._old = {
            pid: type(a).restore(a.state_dict(), birth_records)
            for pid, a in sorted(actors.items())
            if pid != problem_id
        }
        self._events = 0
        self.refits = 0

    def old_problems(self):
        return tuple(self._old)

    def _event(self):
        self._events += 1
        return self._events

    def refit(self, masked, teach_epochs):
        from snn_data_lake.readout.posed_problem import PosedActor, units_from_rows

        self.refits += 1
        staged = PosedActor.restore(copy.deepcopy(self._saved), self.birth_records)
        staged.units = units_from_rows(masked["units"], len(staged.reader.labels))
        staged.factory["units"] = copy.deepcopy(masked["units"])
        staged.feed = copy.deepcopy(masked["w_feed"])
        staged.factory["w_feed"] = copy.deepcopy(masked["w_feed"])
        staged.factory["out_eligible"] = copy.deepcopy(masked["out_eligible"])
        port = staged.port
        port.validate_population(staged.units)
        keys = [(r["target"], r["source"]) for r in port.rows]
        g._need(
            keys == [(a["target"], a["source"]) for a in masked["attachments"]],
            "the masked carrier's attachments are not the port's rows",
        )
        off = {tuple(k) for k in masked["masked_returns"]}
        port.weights = [float(a["weight"]) for a in masked["attachments"]]
        eligible = [k not in off for k in keys]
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
            all(w == 0.0 for k, w in zip(keys, port.weights, strict=True) if k in off),
            "a masked return attachment was relearned by the refit",
        )
        return staged

    def snapshot(self, staged):
        return staged.snapshot(), {pid: a.snapshot() for pid, a in self._old.items()}

    def restore(self, staged, state):
        staged.rollback(state[0])
        for pid, a in self._old.items():
            a.rollback(state[1][pid])

    def route(self, staged, turns):
        return _read(staged, turns, self._event())

    def route_old(self, staged, item):
        """One old problem's episode, learning OFF on that problem's staged copy (A14)."""
        pid, episode = item
        actor, seen, ok = self._old[pid], [], True
        for turn in episode:
            seen.append(turn)
            answer = _read(actor, seen, self._event())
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


def posed_bound(actors, problem_id, birth_records):
    """The solved-problem arm (2.4 (i)) of one posed problem of a registry (`Brain._g9_actors` or a
    constructed one): real domain, real refit, real reads."""
    reader = PosedReader(actors, problem_id, birth_records)
    actor = actors[problem_id]
    domain = g.solved_domain(reader.base, birth_records, problem_id)
    return g.BoundMaskProblem(
        reader.base,
        domain,
        tp.PROBLEMS[problem_id],
        actor.factory["seed"],
        reader,
        old_task_sets(actors, problem_id),
        retention_route=lambda r, staged, item: r.route_old(staged, item),
    )
