"""Step 0 AGREEMENT TABLE (exact design sec 4.2 + sec 9; A+B GO 2026-12-07 10:11Z), report-only,
dev, brain seed 0, no seeds. Same binds as the Step 0' pick (f47df27d: RSTDP_D, silent seed unit).

For each of the 8 candidates: the new in-code verdict (`diagnose_posed`, exact path, 14
perturbations) next to the dev tool's verdict (`tests/branch_k_exact_lp.py` as it stood at f47df27d,
before the move, extracted with `git show f47df27d:tests/branch_k_exact_lp.py` to TOOL_PATH) on the
very inputs `cone_core` received. The tool read runs in a forked child under the same wall cap as
EXACT_BUDGET (600 s; disclosed, chosen at 10:31Z after aii ran past it): capped = "tool over cap".
Side: capacity / separable / unresolved. A side disagreement STOPS
the row; a kind-only difference on the same side is reported and explained. Crash-safe: one JSON
line per candidate, resumed by problem id.

Usage: PYTHONPATH=src:tests python tests/unit_source_step0_agree.py TOOL_PATH OUT.jsonl
"""

import importlib.util
import json
import os
import sys
import time

from unit_source_step0 import CANDIDATES, CHECK3_ARM, _seed_unit, check3_arm

SAME_SEPARABLE = ("SEPARABLE_IN_CONE", "WITNESS_IN_BAND")


def side(kind):
    if kind.startswith("CAPACITY"):
        return "capacity"
    if kind in ("SEPARABLE_IN_CONE", "WITNESS_IN_BAND"):
        return "separable"
    return "unresolved"


TOOL_CAP_S = 600.0


def _tool_child(tool, seen, q):
    t0, p0 = time.time(), tool._STATS["pivots"]
    tr = tool.exact_cone_read(
        w0=seen["w0"],
        e_rows=seen["e_rows"],
        psp=seen["psp"],
        ys=seen["ys"],
        signs=seen["signs"],
        lr=seen["lr"],
        w_max=seen["w_max"],
        warm=True,
    )
    q.put(
        {
            "kind": tr["kind"],
            "why": tr.get("why"),
            "m_cone": None if "m_cone" not in tr else float(tr["m_cone"]),
            "m_band": None if "m_band" not in tr else float(tr["m_band"]),
            "seconds": round(time.time() - t0, 2),
            "pivots": tool._STATS["pivots"] - p0,
        }
    )


def tool_read(tool, seen):
    """The f47df27d tool on cone_core's inputs, in a forked child capped at TOOL_CAP_S wall."""
    import multiprocessing as mp

    ctx = mp.get_context("fork")
    q = ctx.Queue()
    p = ctx.Process(target=_tool_child, args=(tool, seen, q))
    p.start()
    p.join(TOOL_CAP_S)
    if p.is_alive():
        p.terminate()
        p.join()
        return {"kind": "UNRESOLVED", "why": "tool over cap", "seconds": TOOL_CAP_S}
    return q.get() if not q.empty() else {"kind": "UNRESOLVED", "why": "tool child died"}


def row_for(pid, tool):
    from test_g9_posed_actor import _bind

    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.growth import capacity_certificate as cc
    from snn_data_lake.readout import inseparable_problem as ip
    from snn_data_lake.readout.taught_problems import PROBLEMS
    from snn_data_lake.substrate import home

    arm = check3_arm(CHECK3_ARM)
    seen = {}
    real_core = cc.cone_core

    def spy(**kw):
        if kw.get("t_shift") is None:
            seen.update(kw)
        return real_core(**kw)

    with home.throwaway_home():
        home.require_isolated_home()
        b = make_brain(seed=0, persist=True)
        unit = _seed_unit(len(ip._probe().responses))
        _bind(b, problem_id=pid, origin="constructed", arm=arm, population=(unit,))
        a = b._g9_actors[pid]
        (epoch,) = PROBLEMS[pid].teach_epochs(0, 1)
        eps = list(epoch)
        r = a.posed_keys([[(t.text, t.role, None) for t in ep] for ep in eps])
        cc.cone_core = spy
        try:
            p0, t0 = cc._STATS["pivots"], time.time()
            d = cc.diagnose_posed(
                a.reader.learner,
                r["keys"],
                r["turns"],
                tuple(ep[-1].label for ep in eps),
                units=tuple(a.units),
                digests=r["digests"],
                arm=a.reader.arm,
                teach_mask=[True] * len(a.reader.learner.neurons),
            )
            in_s, in_p = round(time.time() - t0, 2), cc._STATS["pivots"] - p0
        finally:
            cc.cone_core = real_core
        log = d.log or {}
        row = {
            "problem": pid,
            "arm": arm,
            "seed_unit": "ungated seed unit (silent)",
            "in_code": {
                "kind": d.kind,
                "why": log.get("why"),
                "decided_by": log.get("decided_by"),
                "base_kind": log.get("base_kind"),
                "sensitivity_verdict": log.get("sensitivity_verdict"),
                "split": log.get("sensitivity_split"),
                "m_cone": log.get("margin_no_band"),
                "m_band": log.get("margin"),
                "T": log.get("threshold"),
                "system_size": log.get("system_size"),
                "seconds_decision": log.get("exact_seconds"),
                "pivots_decision": log.get("exact_pivots"),
                "seconds_total": in_s,
                "pivots_total": in_p,
                "real_read_reached": log.get("real_read_reached"),
            },
        }
        if not seen:  # branch K never reached cone_core (coverage / refusal): no tool read
            row["tool"] = None
            row["agree"] = "n/a (cone_core not reached)"
            return row
        row["tool"] = tool_read(tool, seen)
        tr = row["tool"]
        s_in, s_tool = side(d.kind), side(tr["kind"])
        if s_in != s_tool:
            row["agree"] = "SIDE DISAGREEMENT (stop)"
        elif d.kind == tr["kind"] or (d.kind, tr["kind"]) == (
            "SEPARABLE_IN_CONE",
            "WITNESS_IN_BAND",
        ):
            row["agree"] = "same kind"
        else:
            row["agree"] = "kind only (same side)"
        return row


def main(tool_path, out):
    spec = importlib.util.spec_from_file_location("branch_k_exact_lp_f47df27d", tool_path)
    tool = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tool)
    done = set()
    if os.path.exists(out):
        with open(out) as f:
            done = {json.loads(line)["problem"] for line in f if line.strip()}
    for pid in CANDIDATES:
        if pid in done:
            continue
        r = row_for(pid, tool)
        with open(out, "a") as f:
            f.write(json.dumps(r, sort_keys=True, default=repr) + "\n")
        print(pid, r["in_code"]["kind"], (r["tool"] or {}).get("kind"), r["agree"], flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
