"""G3 learnability, feature-level pair measure (B, report-only, 2026-12-08).

Replays one counted (seed, arm) from its stored rows (warm, exact) to just after its LAST
draw-related step
(draw/recert/jitter), then for each conflicting pair of P's held items (same probe text, opposite
labels):
  |dphi| = || phi(key_i) - phi(key_j) || on the reader's features (PSP(t_post - rank), the
  learner's own),
  |dphi_nofeed| = the same with every grown unit's feed row zeroed (the units' drive removed from
  the pool),
  unit_share = 1 - |dphi_nofeed| / |dphi| (the part of the pair's separation the grown units put
  there).
Keys are read with posed_keys(held_check=False) on a copy of the fork (nothing on the actor
changes).

usage: python g3-learnability-pairfeature-1208.py SEED ARM OUT.json [ROWS.jsonl] [cold]   (from the
repo root)
ROWS.jsonl + cold (context-witness r1 dev gate): replay a LIVE cold run's own rows (e.g. the
CONTEXT rows the
learnability replay wrote) with `teach_key: cold_v1` added at bind, as that run had it.
"""

import gzip
import json
import math
import pathlib
import shutil
import sys
import tempfile

sys.path[:0] = ["src", "tests"]
import unit_source_recut as R  # noqa: E402

ROWS = pathlib.Path("specs/022-unified-brain-arc/evidence/unit-source-recut-counted/rows")


class Stop(Exception):
    pass


def main(seed, arm, out, rows_path=None, mode="warm"):
    seed = int(seed)
    from snn_data_lake.readout import posed_problem as pp

    tmp = pathlib.Path(tempfile.mkdtemp(prefix="pairfeat-")) / f"{seed}-{arm}.rows.jsonl"
    if rows_path:
        shutil.copyfile(rows_path, tmp)
    else:
        with gzip.open(ROWS / f"{seed}-{arm}.rows.jsonl.gz", "rt") as f, open(tmp, "w") as g:
            shutil.copyfileobj(f, g)
    steps = [json.loads(x)["step"] for x in open(tmp)]
    platform = json.loads(open(tmp).readline())["platform"]
    last = max(i for i, s in enumerate(steps) if s.startswith(("draw:", "recert:", "jitter")))
    stop_at = steps[last]
    real_pk, real_step = pp.platform_key, R.Stepper.step
    pp.platform_key = lambda: platform
    state = {}

    def bind(brain, s):
        state["brain"] = brain
        if mode == "cold":  # as in g3-learnability-replay-1208.py
            orig = brain.bind_part_d_reader
            brain.bind_part_d_reader = lambda f: orig({**f, "teach_key": pp.TEACH_KEY_COLD})
        return real_bind(brain, s)

    def step(self, name, compute=None, apply=None):
        rec = self.rows.recorded[self.rows.i] if self.rows.i < len(self.rows.recorded) else None
        local = self.digest
        self.digest = (
            (lambda: rec["digest"]) if rec is not None else local
        )  # cross-platform repr (disclosed)
        try:
            r = real_step(self, name, compute, apply)
        finally:
            self.digest = local
        if name == stop_at:
            raise Stop(name)
        return r

    real_bind = R._bind_p
    R._bind_p, R.Stepper.step = bind, step
    try:
        R.run(seed, arm, tmp)
        verdict = "RAN_TO_END (stop step not reached)"
    except Stop:
        verdict = f"stopped after {stop_at}"
    finally:
        R._bind_p, R.Stepper.step, pp.platform_key = real_bind, real_step, real_pk
    brain = state["brain"]
    a = brain._g9_actors[R.P]
    learner = a.reader.learner
    eps, episodes, labels = R._episodes(seed)

    def phis():
        keys = a.posed_keys(episodes, held_check=False)["keys"]
        return [[learner._psp(learner.t_post - t) for t in k] for k in keys]

    full = phis()
    feed = a.feed
    a.feed = [[0.0] * len(row) for row in feed]
    try:
        nofeed = phis()
    finally:
        a.feed = feed
    # column k of feed = unit k (posed_problem's unit-removal check); zero one unit at a time
    per_unit = {}
    for k, u in enumerate(a.units):
        a.feed = [[0.0 if c == k else x for c, x in enumerate(row)] for row in feed]
        try:
            per_unit[u.unit_id] = phis()
        finally:
            a.feed = feed
    texts = [[t.text for t in ep] for ep in eps]
    pairs = [
        (i, j)
        for i in range(len(eps))
        for j in range(i + 1, len(eps))
        if texts[i][-1] == texts[j][-1] and labels[i] != labels[j]
    ]

    def dist(p, i, j):
        return math.sqrt(sum((x - y) ** 2 for x, y in zip(p[i], p[j], strict=False)))

    res = {
        "seed": seed,
        "arm": arm,
        "verdict": verdict,
        "units": [u.unit_id for u in a.units],
        "pairs": [
            {
                "i": i,
                "j": j,
                "probe": texts[i][-1],
                "ctx_i": texts[i][:-1],
                "ctx_j": texts[j][:-1],
                "dphi": dist(full, i, j),
                "dphi_nofeed": dist(nofeed, i, j),
                "unit_share": 1 - dist(nofeed, i, j) / dist(full, i, j)
                if dist(full, i, j)
                else None,
                "without_unit": {u: dist(p, i, j) for u, p in per_unit.items()},
            }
            for i, j in pairs
        ],
    }
    json.dump(res, open(out, "w"), indent=1)
    print(
        json.dumps({k: res[k] for k in ("seed", "arm", "verdict", "units")}),
        [(p["i"], p["j"], round(p["dphi"], 4), round(p["dphi_nofeed"], 4)) for p in res["pairs"]],
        flush=True,
    )


if __name__ == "__main__":
    main(*sys.argv[1:])
