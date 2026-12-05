"""D10 out-weight probe (coordinator request, before relaying pilot.py report item 1). Read-only instrument.

Question: does GrownUnit.out move during the pilot's own teach (TEACH_EPOCHS = 1)? Is chat_grown_deposit
(posed_problem.py:962, sole call site interaction_learning.py:565 inside SpikingInteractionLearner._deposit,
gated on self._g9_context) reachable from that teach path?

  python out_probe.py TREE OUT.json      one process, one throwaway home per brain; pilot.py imported unchanged.

Counters (call-through wrappers): SpikingInteractionLearner._deposit (with which learner deposited and whether its
_g9_context was set) and posed_problem.chat_grown_deposit (with reward and per-unit latency/eligibility).
Known positives: KP1 the 437 fixture's own _teach (WT only; CTL has no _d10_fixture); KP2 a direct chat learn_turn
on the brain's chat52 learner under the cell's published context (both trees).
"""

import json
import os
import sys

import pilot


def out_max(units):
    return max((abs(v) for u in units for v in u.out), default=0.0)


def main(tree, out_path):
    src = pilot.tree_head(tree)
    from snn_data_lake.engine import brain as brain_mod
    from snn_data_lake.growth import grown_code as gc
    from snn_data_lake.readout import interaction_learning as il
    from snn_data_lake.readout import posed_problem as pp
    from snn_data_lake.readout.posed_problem import units_from_rows
    from snn_data_lake.substrate import home

    pilot.show(brain_mod, gc, il, pp, home, src=src)
    log = {"deposit": [], "chat_grown_deposit": []}
    ctx = {"ixn": None}
    orig_deposit, orig_cgd = il.SpikingInteractionLearner._deposit, pp.chat_grown_deposit

    def deposit(self, li, code, d):
        log["deposit"].append(
            {
                "is_brain_ixn": self is ctx["ixn"],
                "n_in": self.n_in,
                "context_set": self._g9_context is not None,
                "d": float(d),
            }
        )
        return orig_deposit(self, li, code, d)

    def cgd(ixn, li, code, reward):
        c, units, aff = pp._chat_context(ixn)
        lat = [gc.latency(u, code, ixn.tau, afferents=aff) if u.active else None for u in units]
        log["chat_grown_deposit"].append(
            {
                "reward": float(reward),
                "li": li,
                "latency": lat,
                "eligible": [m[li] for m in c["out_eligible"]],
                "out_before": out_max(units),
            }
        )
        r = orig_cgd(ixn, li, code, reward)
        log["chat_grown_deposit"][-1]["out_after"] = out_max(units_from_rows(c["units"], len(ixn.responses)))
        return r

    def mark():
        return len(log["deposit"]), len(log["chat_grown_deposit"])

    def since(m):
        dep = log["deposit"][m[0] :]
        return {
            "deposit_calls": len(dep),
            "deposit_by_brain_ixn": sum(x["is_brain_ixn"] for x in dep),
            "deposit_with_context": sum(x["context_set"] for x in dep),
            "deposit_learners_n_in": sorted({x["n_in"] for x in dep}),
            "deposit_d_values": sorted({x["d"] for x in dep}),
            "chat_grown_deposit_calls": len(log["chat_grown_deposit"]) - m[1],
            "chat_grown_deposit_rows": log["chat_grown_deposit"][m[1] :],
        }

    il.SpikingInteractionLearner._deposit = deposit
    pp.chat_grown_deposit = cgd
    result = {"tree": tree}
    try:
        seed, pid = pilot.PILOT_SEEDS[0], "ii.xor"
        with home.throwaway_home():
            home.require_isolated_home()
            brain = brain_mod.make_brain(seed=seed, persist=True)
            try:
                ctx["ixn"] = brain.brain._ixn
                prob = pilot.problem(pid)
                actor = pilot.bind(brain, prob, seed)
                cell = {
                    "seed": seed,
                    "problem": pid,
                    "out_max_at_bind": out_max(actor.units),
                    "actor_reader_learner_is_brain_ixn": actor.reader.learner is brain.brain._ixn,
                    "actor_reader_learner_type": type(actor.reader.learner).__name__,
                }
                m = mark()
                n = len(actor.reader.learner.neurons)
                for epoch in prob.teach_epochs(seed, pilot.TEACH_EPOCHS):
                    for ep in epoch:
                        brain.learn_part_d_episode(
                            pid,
                            ep,
                            neuron_mask=[True] * n,
                            return_mask=[True] * len(actor.port.rows),
                            return_neutered=False,
                        )
                        actor = brain._g9_actors[pid]
                ctxu = units_from_rows(brain.brain._ixn._g9_context["units"], len(brain.brain._ixn.responses))
                cell.update(
                    since(m),
                    out_max_after_teach_actor=out_max(actor.units),
                    out_max_after_teach_published_context=out_max(ctxu),
                    port_weight_max_after_teach=max(actor.port.weights),
                    teaches=actor.teaches,
                )
                result["cell"] = cell
                # KP2: direct chat deposit route on the brain's own chat52 learner, under the cell's context
                text, label = pilot.on_texts()[0], prob.label(seed, (0, 0))
                m = mark()
                try:
                    brain.brain._ixn.learn_turn(text, label, feedback=label)
                    err = ""
                except Exception as exc:
                    err = f"{type(exc).__name__}: {exc}"
                ctxu = units_from_rows(brain.brain._ixn._g9_context["units"], len(brain.brain._ixn.responses))
                result["kp2_chat_learn_turn"] = {
                    **since(m),
                    "error": err,
                    "out_max_published_context_after": out_max(ctxu),
                }
            finally:
                brain.close()
        if os.path.normcase(os.path.abspath(tree)) == os.path.normcase(os.path.abspath(pilot.WT)):
            sys.path.insert(0, os.path.join(tree, "tests"))
            import test_r2_replay_hydration as r2

            with r2._private_brain() as (brain, _):
                ctx["ixn"] = brain.brain._ixn
                pre, episode, t437 = pilot._fixture437(brain)
                actor = pre["actor"]
                before = [list(u.out) for u in actor.units]
                m = mark()
                t437._teach(brain, actor, episode)
                actor = brain._g9_actors["ii.xor"]
                result["kp1_437_teach"] = {
                    **since(m),
                    "out_before": before,
                    "out_after_actor": [list(u.out) for u in actor.units],
                    "port_weight_max_after": max(actor.port.weights),
                }
    finally:
        il.SpikingInteractionLearner._deposit, pp.chat_grown_deposit = orig_deposit, orig_cgd
    pilot.write_out(out_path, result)
    print(
        json.dumps(
            {
                k: {kk: vv for kk, vv in v.items() if kk != "chat_grown_deposit_rows"}
                for k, v in result.items()
                if isinstance(v, dict)
            },
            indent=1,
            default=str,
        ),
        flush=True,
    )


if __name__ == "__main__":
    main(*sys.argv[1:3])
