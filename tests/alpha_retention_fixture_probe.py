"""G10 alpha (a) fixture probe (report-only, dev, brain seed 0, no seeds): real taught parts to 200
epochs on a port Brain; bind candidate P problems; read each posed certificate (B1/B2,
2026-12-07)."""

import sys

sys.path[:0] = ["src", "tests"]
from test_g9_posed_actor import _bind  # noqa: E402

from snn_data_lake.engine.brain import make_brain  # noqa: E402
from snn_data_lake.growth import capacity_certificate as cc  # noqa: E402
from snn_data_lake.readout.taught_problems import PROBLEMS, Turn  # noqa: E402
from snn_data_lake.substrate import home  # noqa: E402


def masks(b, pid):
    a = b._g9_actors[pid]
    return dict(
        neuron_mask=[True] * len(a.reader.learner.neurons),
        return_mask=[True] * len(a.port.rows),
        return_neutered=False,
    )


def items(pid):
    return list(next(iter(PROBLEMS[pid].teach_epochs(0, 1))))


def held(b, pid):
    return [
        b.read_part_d_episode(pid, tuple(Turn(t.text, t.role, None) for t in ep), **masks(b, pid))
        == ep[-1].label
        for ep in items(pid)
    ]


def cert(b, pid):
    a = b._g9_actors[pid]
    eps = [[(t.text, t.role, None) for t in ep] for ep in items(pid)]
    r = a.posed_keys(eps)
    d = cc.diagnose_posed(
        a.reader.learner,
        r["keys"],
        r["turns"],
        tuple(ep[-1].label for ep in items(pid)),
        units=tuple(a.units),
        digests=r["digests"],
    )
    return d.kind, (d.log or {}).get("why")


with home.throwaway_home():
    home.require_isolated_home()
    b = make_brain(seed=0, persist=True, multi_problem_port=True)
    for i, pid in enumerate(("ii.xor", "ii.twin")):
        _bind(b, problem_id=pid, first=10 * i, origin="constructed")
        print(pid, "start held", held(b, pid), "cert", cert(b, pid), flush=True)
        for e in range(200):
            for ep in items(pid):
                b.learn_part_d_episode(pid, tuple(ep), **masks(b, pid))
            h = held(b, pid)
            if all(h):
                print(pid, "solved at epoch", e + 1, flush=True)
                break
        else:
            print(pid, "NOT solved in 200", h)
    for k, pid in enumerate(("i.S0C0", "i.S0C1", "i.S1C1", "ac1d", "aii")):
        try:
            _bind(b, problem_id=pid, first=20 + 10 * k, origin="constructed")
            print(pid, "bound; held", held(b, pid), "cert", cert(b, pid), flush=True)
        except Exception as ex:
            print(pid, "bind/cert", type(ex).__name__, str(ex)[:300], flush=True)
    b.close()
