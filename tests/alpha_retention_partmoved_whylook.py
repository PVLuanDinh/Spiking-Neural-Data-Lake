"""WHY-LOOK on "part moved" (A+B 06:59Z, report-only): deterministic replays of the SPENT runs 50159
(i.S0C0 and i.S0C1) and 50160 i.S0C0 of tests/alpha_retention_port.py (driver 61883f17, unchanged).
Before and after phase 2, each part's held_digest is split into its components (learner weights,
solved stamp, return-port weights split own/other rows, units split own/other, feed split own/other
columns, reservoir fork fingerprint), and each part's held ANSWER is read on every taught item
(read_held, learning off), with Q's composite read (compose_held_read) under each combo. Nothing
here is a verdict; no seed is claimed.

Usage: PYTHONPATH=src:tests python tests/alpha_retention_partmoved_whylook.py OUT.json
"""

import json
import pathlib
import sys

import alpha_retention_port as m

JOBS = ((50159, "i.S0C0"), (50159, "i.S0C1"), (50160, "i.S0C0"))


def _components(brain, pid):
    from snn_data_lake.readout.posed_problem import reservoir_fork, unit_rows

    a = brain._g9_actors[pid]
    own = set(a.segment_ids())
    port = getattr(a.reader, "return_port", None)
    rows = [] if port is None else list(enumerate(port.rows))
    pool = reservoir_fork(a.reader.reservoir_of())
    pool.reset_carriers()
    pool.count = 0
    cols_own = [k for k, u in enumerate(a.units) if u.unit_id in own]
    cols_other = [k for k, u in enumerate(a.units) if u.unit_id not in own]
    return {
        "learner": m._h(a.reader.learner._snapshot()),
        "solved": m._h(a.reader.solved),
        "port_own_rows": m._h([port.weights[k] for k, r in rows if r["target"] in own]),
        "port_other_rows_n": sum(1 for _, r in rows if r["target"] not in own),
        "port_other_rows": m._h([port.weights[k] for k, r in rows if r["target"] not in own]),
        "units_own": m._h(unit_rows(a.segment_units())),
        "units_all_n": len(a.units),
        "feed_own": m._h(a.segment_feed()),
        "feed_other": m._h([[row[k] for k in cols_other] for row in a.feed]),
        "feed_own_cols": len(cols_own),
        "pool": m._h(pool.fingerprint()),
        "held_digest": a.held_digest(),
    }


def _answers(home, pid):
    a = home.brain._g9_actors[pid]
    out = []
    for k, ep in enumerate(m._items(pid)):
        turns = [[t.text, t.role, None] for t in ep]
        out.append({"item": k, "taught": ep[-1].label, "held": a.read_held(turns)})
    return out


def main(out):
    out = pathlib.Path(out)
    if out.exists():
        sys.exit("REFUSED: OUT exists")
    real_digests = m._digests
    rows = []

    def digests(brain, q):
        d = real_digests(brain, q)
        home = digests.home
        d["components"] = {p: _components(brain, p) for p in m.base.PARTS}
        d["answers"] = {p: _answers(home, p) for p in m.base.PARTS}
        d["q_compose"] = {f"{a}+{b}": home.compose(a, b) for a, b in m.base.COMBOS}
        return d

    real_home = m.PortHome

    class Home(real_home):
        def __init__(self, *a, **k):
            super().__init__(*a, **k)
            digests.home = self

    m._digests, m.PortHome = digests, Home
    try:
        for seed, p in JOBS:
            r = m.one_run((seed, p))
            b, a = r["digests"]["before"], r["digests"]["after"]
            moved = {
                pid: sorted(
                    k
                    for k in b["components"][pid]
                    if b["components"][pid][k] != a["components"][pid][k]
                )
                for pid in m.base.PARTS
            }
            changed = {
                pid: [
                    (x, y)
                    for x, y in zip(b["answers"][pid], a["answers"][pid], strict=True)
                    if x["held"] != y["held"]
                ]
                for pid in m.base.PARTS
            }
            row = {
                "seed": seed,
                "P": p,
                "verdict_as_driver": r.get("verdict"),
                "p_bind": r.get("p_bind") or r.get("p_bind_refused"),
                "moved_components": moved,
                "changed_answers": changed,
                "q_compose_before": b["q_compose"],
                "q_compose_after": a["q_compose"],
                "part_teach": r.get("part_teach"),
                "digests": r["digests"],
            }
            rows.append(row)
            print(seed, p, moved, {k: len(v) for k, v in changed.items()}, flush=True)
    finally:
        m._digests, m.PortHome = real_digests, real_home
    out.write_text(json.dumps(rows, indent=1, sort_keys=True, default=repr) + "\n")


if __name__ == "__main__":
    main(sys.argv[1])
