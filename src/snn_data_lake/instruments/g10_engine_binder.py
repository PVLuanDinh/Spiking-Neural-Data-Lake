r"""G10 pre-registration (DRAFT), section 3: the ENGINE BINDER for the arm runners (UNCERTIFIED, no claim).

`g10_arms.run_arm` asks a binder two things: `keep(before, after, generation)` and `cost(values, generation)`.
This binder answers both with SEALED SITTINGS (`sealed_exam.administer`: scorer, examinee and driver are three
processes) on discarded copies of the arm's home (`engine_generation.CarriedLakeEngine.exam_copy`).

PINNED HERE: one FRESH copy per problem. Every sitting of a generation starts from the same closed state, so
no sitting sees another's teaching and the order of the problems cannot matter. (The other choice, one shared
copy in a fixed order, is cheaper by a home copy per problem and makes later sittings depend on earlier ones.)

WHAT A SITTING MEASURES TODAY, and no more: the examinee teaches the bare learner on the structure the brain
already has. It runs no wake, no sleep, no replay and no growth, so of the brain's settings only one read
during teaching (the readout learning rate) can move a KEEP verdict; the units-admitted guard is vacuous in a
sitting; B inside a sitting is a presentation cap, and the compute limit that binds is the generation's G.
OWED on the engine driver (both reviewers, 2026-12-05): each copy first runs one forked mini-generation under
that copy's settings, counted and given equally to every selecting arm, then sits the KEEP problems.

The score store must lie outside the engine's whole root (checked against the ROOT, not one home). A problem
id is used by one generation only, for KEEP or for EXAM, never both. Throwaway homes only: the engine and the
settings archive both refuse the live home.
"""

from __future__ import annotations

from snn_data_lake.infra import brain_native_selfbuild as sb
from snn_data_lake.instruments import sealed_exam as se

KEEP_SPLIT = "validation"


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

    `keep_problems(g)` / `exam_problems(g)` give that generation's problem ids; `cap` is the scorer's fixed
    presentation cap; `tag` names the arm and run. Generation g is run (wake, sleep, close) under the values
    in force when it is first asked for. `sittings` keeps one row per sitting, with the driver's CPU reads."""

    def __init__(self, engine, store, tag, keep_problems, exam_problems, cap):
        if engine.mode != "CARRIED" or engine.apply_settings is None:
            raise BinderRefused("the binder needs a CARRIED engine built with a settings hook")
        se.check_sealed(store, [engine.root])
        self.engine, self.store, self.tag, self.cap = engine, store, tag, cap
        self._problems = {"keep": keep_problems, "exam": exam_problems}
        self._used, self._ran, self.sittings = {}, -1, []

    def _ready(self, g, values):
        if g not in (self._ran, self._ran + 1):
            raise BinderRefused(f"generation {g} asked after generation {self._ran}")
        if g == self._ran + 1:
            self.engine.settings = dict(values)
            self.engine.make_learner()
            self.engine.finish()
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
        _, receipt = se.administer(self.store, [self.engine.root], job, argv)
        closed = se.read_scores(self.store, {k: receipt[k] for k in ("rows", "head")})[-1]
        row = dict(closed, role=role, generation=g, settings=dict(settings))
        row.update({k: receipt[k] for k in receipt if k.startswith("examinee_")})
        self.sittings.append(row)
        return row

    def keep(self, before, after, generation):
        """Kept iff the mean presentations on the KEEP problems are strictly lower under `after` and no
        fewer of them are solved. Both sides sit every problem from the same state, a fresh copy each."""
        self._ready(generation, before)
        got = {"before": [], "after": []}
        for p in self._ids("keep", generation):
            roles = iter(("keep-before", "keep-after"))
            one = self.engine.keep(
                generation,
                [p],
                before,
                after,
                lambda copy, settings, problem, roles=roles: self._sit(
                    next(roles), generation, problem, copy, settings
                ),
            )
            for side in got:
                got[side] += one[side]
        cost = {s: _mean([r["presentations"] for r in got[s]]) for s in got}
        solved = {s: sum(r["solved"] for r in got[s]) for s in got}
        return cost["after"] < cost["before"] and solved["after"] >= solved["before"]

    def cost(self, values, generation):
        """Mean presentations (unsolved censored at the cap) on the generation's EXAM problems."""
        self._ready(generation, values)
        rows = []
        for p in self._ids("exam", generation):
            with self.engine.exam_copy(generation) as copy:
                rows.append(self._sit("exam", generation, p, copy, values))
        return _mean([r["presentations"] for r in rows])


def main():
    """Bare self-check (no brain): the refusals that need no engine process."""

    class _E:
        mode, apply_settings, root = "AMNESIC", "m:f", "."

    try:
        EngineBinder(_E(), "store", "t", None, None, 1)
        raise AssertionError("red: an AMNESIC engine was bound")
    except BinderRefused:
        pass
    _E.mode = "CARRIED"
    try:
        EngineBinder(_E(), "./scores", "t", None, None, 1)
        raise AssertionError("red: a score store under the engine's root was accepted")
    except se.Unsealed:
        pass
    print("g10_engine_binder OK: AMNESIC refused, store under the root refused (no brain run)")
    return 0


if __name__ == "__main__":
    import sys

    sys.exit(main())
