r"""G10 pre-registration (DRAFT), section 3: the ENGINE BINDER for the arm runners (UNCERTIFIED, no claim).

`g10_arms.run_arm` asks a binder two things: `keep(before, after, generation)` and `cost(values, generation)`.
This binder answers both with SEALED SITTINGS (`sealed_exam.administer`: scorer, examinee and driver are three
processes) on discarded copies of the arm's home (`engine_generation.CarriedLakeEngine.exam_copy`).

A GENERATION here: boot under the values in force, wake, teach that generation's TRAIN problems through the
engine's bind and runner, sleep, close. A KEEP verdict: two copies of that closed state, one per settings; on
each the engine first runs a forked mini-generation on the NEXT generation's TRAIN problems (the same for both
sides, never a KEEP or EXAM problem), then the KEEP problems are sat. Nothing returns to the arm but the
verdict; the fork's ticks are kept in `forks` and are owed equally to every selecting arm.

PINNED HERE: one FRESH copy per problem. Each sitting gets its own copy of the state it starts from (for KEEP,
the forked copy), so no sitting sees another's teaching and the order of the problems cannot matter. (The
other choice, one shared copy in a fixed order, is cheaper by a home copy per problem.)

WHAT A SITTING MEASURES TODAY, and no more: the examinee teaches the bare learner on the structure the brain
already has, with no growth, so the units-admitted guard is vacuous in a sitting, B inside a sitting is a
presentation cap, and the compute limit that binds is the generation's G. The keep rule's margin is OWED
(pinned before data); the rule below has margin zero and is a placeholder.

The score store must lie outside the engine's whole root (checked against the ROOT, not one home). A problem
id is used by one generation only, for KEEP or for EXAM, never both. Throwaway homes only: the engine and the
settings archive both refuse the live home.
"""

from __future__ import annotations

import shutil

from snn_data_lake.infra import brain_native_selfbuild as sb
from snn_data_lake.instruments import sealed_exam as se
from snn_data_lake.readout import taught_problems as tp

KEEP_SPLIT = "validation"
SIDES = ("before", "after")


class BinderRefused(RuntimeError):
    pass


def _mean(xs):
    return sum(xs) / len(xs)


def apply_nothing(brain, settings):
    """FIXTURE settings hook ("...g10_engine_binder:apply_nothing"): checks the names against the closed
    list and applies NOTHING. The sites where the brain reads each setting are owed (prereg section 10)."""
    unknown = sorted(set(settings) - set(sb._SETTINGS))
    if unknown:
        raise BinderRefused(f"not a setting: {unknown}")


class EngineBinder:
    """`keep` and `cost` for `g10_arms.run_arm` over a CARRIED `engine` whose brain is closed.

    `train_problems(g)` / `keep_problems(g)` / `exam_problems(g)` give that generation's problem ids; `cap`
    is the scorer's fixed presentation cap; `tag` names the arm and run. Generation g is run under the
    values in force when it is first asked for. `sittings` keeps one row per sealed sitting (with the
    driver's CPU reads), `training` the engine runner's row per taught TRAIN problem, `forks` one row per
    forked mini-generation (its ticks by kind)."""

    def __init__(self, engine, store, tag, train_problems, keep_problems, exam_problems, cap):
        if engine.mode != "CARRIED" or engine.apply_settings is None:
            raise BinderRefused("the binder needs a CARRIED engine built with a settings hook")
        se.check_sealed(store, engine.scorer_homes())
        self.engine, self.store, self.tag, self.cap = engine, store, tag, cap
        self._problems = {"train": train_problems, "keep": keep_problems, "exam": exam_problems}
        self._used, self._ran, self._copies = {}, -1, 0
        self.sittings, self.training, self.forks = [], [], []

    def _ready(self, g, values):
        if g not in (self._ran, self._ran + 1):
            raise BinderRefused(f"generation {g} asked after generation {self._ran}")
        if g == self._ran + 1:
            self.engine.settings = dict(values)
            e = self.engine
            ixn = e.make_learner()
            for p in self._ids("train", g):
                row = e.runner(e.bind(ixn, tp.PROBLEMS[p], e.seed), None)
                self.training.append(dict(row, generation=g, problem=p))
            e.finish()
            self._ran = g

    def _ids(self, role, g):
        ids = list(self._problems[role](g))
        for p in ids:
            if self._used.setdefault(p, (role, g)) != (role, g):
                raise BinderRefused(f"problem {p} was already used as {self._used[p]}")
        return ids

    def _sit(self, role, g, problem, copy, settings):
        job = {
            "tag": f"{self.tag}:g{g}:{role}",
            "problem": problem,
            "seed": self.engine.seed,
            "split": KEEP_SPLIT,
            "cap": self.cap,
        }
        argv = self.engine.examinee_argv(copy, settings)
        _, receipt = se.administer(self.store, self.engine.scorer_homes(), job, argv)
        closed = se.read_scores(self.store, {k: receipt[k] for k in ("rows", "head")})[-1]
        row = dict(closed, role=role, generation=g, settings=dict(settings))
        row.update({k: receipt[k] for k in receipt if k.startswith("examinee_")})
        self.sittings.append(row)
        return row

    def _fresh(self, role, g, problem, state, settings):
        """Sit `problem` on its own copy of `state`, discarded afterwards."""
        self._copies += 1
        copy = self.engine.root / f".sit-{self._copies}"
        shutil.copytree(state, copy)
        try:
            return self._sit(role, g, problem, copy, settings)
        finally:
            shutil.rmtree(copy, ignore_errors=True)

    def keep(self, before, after, generation):
        """PLACEHOLDER margin zero: kept iff the mean presentations on the KEEP problems are strictly lower
        under `after` and no fewer of them are solved."""
        self._ready(generation, before)
        e, sides = self.engine, iter(SIDES)
        state = {"copy": None, "side": None}

        def sit(copy, settings, problem, homes):
            if copy != state["copy"]:
                state.update(copy=copy, side=next(sides))
            return self._fresh(f"keep-{state['side']}", generation, problem, copy, settings)

        mini = [(p, e.seed) for p in self._ids("train", generation + 1)]
        got = e.keep(generation, self._ids("keep", generation), before, after, sit, mini=mini)
        for side, fork in got["fork"].items():
            ticks = fork["receipt"]["gen_ticks"]
            self.forks.append({"generation": generation, "side": side, "ticks": ticks})
        cost = {s: _mean([r["presentations"] for r in got[s]]) for s in SIDES}
        solved = {s: sum(r["solved"] for r in got[s]) for s in SIDES}
        return cost["after"] < cost["before"] and solved["after"] >= solved["before"]

    def cost(self, values, generation):
        """Mean presentations (unsolved censored at the cap) on the generation's EXAM problems."""
        self._ready(generation, values)
        rows = []
        for p in self._ids("exam", generation):
            with self.engine.exam_copy(generation) as copy:
                rows.append(self._sit("exam", generation, p, copy, values))  # one fresh copy each
        return _mean([r["presentations"] for r in rows])


def main():
    """Bare self-check (no brain): the refusals that need no engine process."""

    class _E:
        mode, apply_settings, root = "AMNESIC", "m:f", "."

        def scorer_homes(self):
            return (self.root,)

    try:
        EngineBinder(_E(), "store", "t", None, None, None, 1)
        raise AssertionError("red: an AMNESIC engine was bound")
    except BinderRefused:
        pass
    _E.mode = "CARRIED"
    try:
        EngineBinder(_E(), "./scores", "t", None, None, None, 1)
        raise AssertionError("red: a score store under the engine's root was accepted")
    except se.Unsealed:
        pass
    print("g10_engine_binder OK: AMNESIC refused, store under the root refused (no brain run)")
    return 0


if __name__ == "__main__":
    import sys

    sys.exit(main())
