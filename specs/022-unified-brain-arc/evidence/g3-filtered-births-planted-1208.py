"""G3 filtered births dev gate, planted reds (DESIGN g3-filtered-births-DESIGN-1208.md r1: R1, R2, R5, R7).

Replays a live cold run's own rows (the cold SHAM rows the learnability replay wrote) up to, not through,
`draw:N`, then plants that draw's recorded candidate and column through the filter's real stager
(`growth_loop.staged_pair_dphi` + `pair_clauses`, the stuck pair from a cold read taken there) and reports
both clauses. R5: the actor snapshot and the population's units/feed digest are compared before and after.

usage: python g3-filtered-births-planted-1208.py SEED ARM ROWS.jsonl DRAW_N OUT.json   (from the repo root)
"""

import hashlib
import json
import pathlib
import re
import shutil
import sys
import tempfile

sys.path[:0] = ["src", "tests"]
import unit_source_recut as R  # noqa: E402


class Stop(Exception):
    pass


def main(seed, arm, rows_path, draw_n, out):
    seed = int(seed)
    from snn_data_lake.growth import growth_loop as gl
    from snn_data_lake.readout import posed_problem as pp

    tmp = pathlib.Path(tempfile.mkdtemp(prefix="planted-")) / f"{seed}-{arm}.rows.jsonl"
    shutil.copyfile(rows_path, tmp)
    recs = [json.loads(x) for x in open(tmp)]
    target = f"draw:{draw_n}"
    res = next(r["result"] for r in recs if r["step"] == target)
    platform = recs[0]["platform"]
    real_pk, real_step, real_bind = pp.platform_key, R.Stepper.step, R._bind_p
    pp.platform_key = lambda: platform
    state = {}

    def bind(brain, s):
        state["brain"] = brain
        orig = brain.bind_part_d_reader  # cold, as the run had it
        brain.bind_part_d_reader = lambda f: orig({**f, "teach_key": pp.TEACH_KEY_COLD})
        return real_bind(brain, s)

    def step(self, name, compute=None, apply=None):
        if name == target:
            raise Stop(name)
        rec = self.rows.recorded[self.rows.i] if self.rows.i < len(self.rows.recorded) else None
        local = self.digest
        self.digest = (lambda: rec["digest"]) if rec is not None else local
        try:
            return real_step(self, name, compute, apply)
        finally:
            self.digest = local

    R._bind_p, R.Stepper.step = bind, step
    try:
        R.run(seed, arm, tmp)
        verdict = "RAN_TO_END (draw not reached)"
    except Stop:
        verdict = f"stopped before {target}"
    finally:
        R._bind_p, R.Stepper.step, pp.platform_key = real_bind, real_step, real_pk
    brain = state["brain"]
    a = brain._g9_actors[R.P]

    def live():
        snap = re.sub(r" at 0x[0-9a-fA-F]+", "", json.dumps(a.snapshot(), default=repr, sort_keys=True))
        pop = json.dumps([repr(u) for u in a.population.units] + [a.population.feed], default=repr)
        return hashlib.sha256((snap + pop).encode()).hexdigest()

    eps, episodes, labels = R._episodes(seed)
    pairs = gl.conflicting_pairs([[t.text for t in ep] for ep in eps], labels)
    leads = [i["lead"] for i in R.rr._read(brain, R.P, seed)[1]]
    stuck = gl.stuck_pair(pairs, leads)
    before = live()
    base = gl.staged_pair_dphi(a, episodes, pairs)
    unit = R._unit(res["cand"], len(a.reader.learner.responses))
    staged = gl.staged_pair_dphi(a, episodes, pairs, unit, res["column"])
    after = live()
    c1, c2, trivial = gl.pair_clauses(pairs, base, staged, stuck)
    rep = {
        "seed": seed, "arm": arm, "draw": target, "verdict": verdict, "uid": res["cand"]["uid"],
        "fires_on": res["cand"]["fires_on"], "stuck": stuck, "leads": leads, "trivial": trivial,
        "pairs": [{"pair": p, "base": base[p], "staged": staged[p]} for p in pairs],
        "clause1": c1, "clause2": c2, "r5_live_unchanged": before == after,
    }
    json.dump(rep, open(out, "w"), indent=1)
    print(json.dumps({k: rep[k] for k in ("seed", "draw", "uid", "stuck", "clause1", "clause2",
                                          "r5_live_unchanged")}),
          [(p, round(base[p], 4), round(staged[p], 4)) for p in pairs], flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
