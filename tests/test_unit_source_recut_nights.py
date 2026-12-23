"""Re-cut driver NIGHT PHASE reds (INTENTS g3-unit-source-recut-INTENTS-1207.md sec 9.12 + folds
9.12.1, A+B 2026-12-08 00:42-00:45Z). Real port setup, real P bind, real shared-admit door; the
certificate, draw and column are the resume reds' stubs (CAPACITY_IN_BAND until P holds a grown
unit, then a judged lift). The night transaction is stubbed (`hooks["consolidate"]`) except in
N8, which calls the real `Brain.consolidate_posed` with P's teach cap shortened to the reds'
teach phase.

N1 a seed solved in the teach phase runs no night: provenance LEARNED, install night "none";
N2 GROWTH: night 1 refuses to growth, draws and admits; night 2 installs; judge read straight after
   the install, no extra epochs; install night 2, provenance INSTALLED;
N3 (A2) after an install later nights are no-ops: no further night call, no further draw;
N4 BARE never draws at night; a BARE install is labelled "cone moved by teaching" and is not a
   counted solve (every CAPACITY kind reads w0, sec 9.12.1);
N5 (B LOW) the loop stops early, reason recorded, when the night drew nothing and the state digest
   equals the previous night's;
N6 (A3) another actor's held_out moving across an install is a FAULT;
N7 resume: a kill at a night step, resumed, gives rows byte-equal to the uninterrupted run;
N8 the real night transaction on BARE: every night names its refusal; the loop stops early.
Sec 9.12.2 (B HIGH + A, 01:31Z), the ablation rule:
N9 an install whose ablation (admitted units removed, same w0) reads a robust CAPACITY kind is a
   counted solve (the planted unit was necessary); the ablation got the pre-install w0 and the
   admitted unit ids;
N10 an ablation reading SEPARABLE (the cone already separates) is cone-moved, not counted;
N11 an ablation SENSITIVE, UNRESOLVED (budget) or short of 14 licensing reads is not proven
   necessary: cone-moved, not counted;
N12 the ablation feed: `_without_units` zeroes exactly the removed units' columns of the scoped feed
   and restores the real function after.
"""

import json
import pathlib

import pytest
from test_unit_source_recut_resume import _distinct_keys, _hooks

pytestmark = pytest.mark.slow

E_CAP, CHECKPOINT, E_HELD = 4, 2, 2


@pytest.fixture(autouse=True)
def _no_carried_bound(monkeypatch):
    from snn_data_lake.readout import posed_problem as pp

    monkeypatch.setattr(
        pp, "afferent_bound", lambda units, att, tau: {u.unit_id: 0.0 for u in units}
    )
    _distinct_keys(monkeypatch)


def _refuse(kind="CAPACITY_IN_BAND"):
    from snn_data_lake.readout.posed_problem import PosedRefused

    raise PosedRefused(f"CONSOLIDATE_CAPACITY_TO_GROWTH: {kind}; the reader goes to growth")


def _install(brain, night):
    """A stub install: the provenance the real effect writes, nothing else (the door refuses a
    hand-made row, so the stub cannot journal one)."""
    import unit_source_recut as R

    a = brain._g9_actors[R.P]
    a.factory = {**a.factory, "installed": {"night": night, "provenance": "stub"}}
    return {"op": "consolidate", "night": night}


ROBUST_CAP = {
    "kind": "CAPACITY_IN_BAND",
    "sensitivity_verdict": "licenses",
    "sensitivity_reads_run": 14,
    "sensitivity_split": {"CAPACITY_IN_BAND": 14},
}


def _night_hooks(calls, plan, base=None, read=None, ablation=ROBUST_CAP):
    """`plan(brain, night)` -> "install" | "refuse" | "none"; every call is logged in `calls`.
    The ablation certificate is stubbed to `ablation` (default: a robust CAPACITY read)."""
    hooks = dict(base or _hooks())
    hooks["ablation"] = lambda brain, seed, w0, uids: dict(ablation)

    def night(brain, k):
        calls.append(k)
        what = plan(brain, k)
        if what == "install":
            return _install(brain, k)
        if what == "refuse":
            _refuse()
        return None

    hooks["consolidate"] = night
    if read is not None:
        hooks["read"] = read
    return hooks


def _run(out, arm="GROWTH", hooks=None, **kw):
    import unit_source_recut as R

    return R.run_resumable(
        0, arm, out, e_cap=E_CAP, checkpoint=CHECKPOINT, e_held=E_HELD, hooks=hooks, **kw
    )


def _good_read(brain, seed, d1):
    return {"right": 8, "n": 8, "min_lead": 1.0, "all_right": True, "floors": True}


def _bad_read(brain, seed, d1):
    return {"right": 3, "n": 8, "min_lead": -1.0, "all_right": False, "floors": False}


def _installed_read(brain, seed, d1):
    """Bad until the stub install, good after: the seed reaches the nights unsolved."""
    import unit_source_recut as R

    if "installed" in brain._g9_actors[R.P].factory:
        return _good_read(brain, seed, d1)
    return _bad_read(brain, seed, d1)


def _grown(brain):
    import unit_source_recut as R

    return len(brain._g9_actors[R.P].segment_units()) > 1


def test_n1_solved_in_the_teach_phase_runs_no_night(tmp_path):
    calls = []
    r = _run(tmp_path, hooks=_night_hooks(calls, lambda b, k: "install", read=_good_read))
    assert calls == [] and r["nights"] == []
    assert r["install_night"] == "none" and r["provenance"] == "LEARNED"
    assert r["tier"] == "SOLVED-HELD" and r["counted_solve"] is True


def test_n2_growth_refuses_then_installs_judged_straight_after(tmp_path):
    calls, reads = [], []

    def read(brain, seed, d1):
        reads.append(_grown(brain))
        installed = "installed" in brain._g9_actors["i.S1C0"].factory
        return _good_read(brain, seed, d1) if installed else _bad_read(brain, seed, d1)

    def plan(brain, k):
        return "install" if _grown(brain) else "refuse"

    hooks = {**_night_hooks(calls, plan, read=read), "teach_draws": False}
    r = _run(tmp_path, hooks=hooks)
    assert calls[:2] == [1, 2]
    assert r["nights"][0]["outcome"].startswith("CONSOLIDATE_CAPACITY_TO_GROWTH")
    assert r["nights"][0]["offers"] and r["nights"][0]["offers"][0]["outcome"] == "admitted"
    assert r["nights"][1]["outcome"] == "installed"
    assert r["install_night"] == 2 and r["provenance"] == "INSTALLED"
    assert r["loop"]["epoch"] == E_CAP and r["held_read"] is None
    assert r["tier"] == "SOLVED-HELD" and r["counted_solve"] is True


def test_n3_after_an_install_later_nights_are_no_ops(tmp_path):
    calls = []
    r = _run(
        tmp_path,
        hooks={**_night_hooks(calls, lambda b, k: "install", read=_bad_read), "teach_draws": False},
    )
    draws = r["loop"]["draws"]
    assert calls == [1]
    assert [n["outcome"] for n in r["nights"]] == ["installed"]
    assert any("install not held at the judge read" in f for f in r["faults"])
    assert r["night_stop"] == "installed: later nights are no-ops"
    assert r["loop"]["draws"] == draws and r["install_night"] == 1


def test_n4_bare_never_draws_and_its_install_is_cone_moved_not_counted(tmp_path):
    calls = []
    plan = {1: "refuse", 2: "install"}
    hooks = _night_hooks(calls, lambda b, k: plan[k], read=_installed_read)
    r = _run(tmp_path, "BARE", hooks=hooks)
    assert r["loop"]["draws"] == 0 and all(not n["offers"] for n in r["nights"])
    assert r["install_night"] == 2 and r["tier"] == "SOLVED-HELD"
    assert r["cone_moved_by_teaching"] is True and r["counted_solve"] is False
    assert not r["faults"]


def test_n5_the_loop_stops_early_when_nothing_moves(tmp_path):
    calls = []
    r = _run(tmp_path, "BARE", hooks=_night_hooks(calls, lambda b, k: "refuse", read=_bad_read))
    assert calls == [1, 2]
    assert r["night_stop"].startswith("early stop: no draw and the state digest equals night 1's")
    assert r["install_night"] == "none" and r["tier"] == "NOT SOLVED"


def test_n6_another_actor_moving_across_an_install_is_a_fault(tmp_path):
    calls = []

    def plan(brain, k):
        q = brain._g9_actors["c1d"]
        real = q.held_output

        def moved(episodes, parts_list=None):
            items = real(episodes, parts_list)
            return [["PLANTED", d] for _, d in items]

        q.held_output = moved  # the install "moves" c1d
        return "install"

    hooks = {**_night_hooks(calls, plan, read=_installed_read), "teach_draws": False}
    r = _run(tmp_path, "BARE", hooks=hooks)
    assert any("held_out moved at install night 1" in f for f in r["faults"]), r["faults"]


def test_n7_kill_at_a_night_and_resume_byte_identical(tmp_path):
    import unit_source_recut as R

    def plan(brain, k):
        return "install" if _grown(brain) else "refuse"

    def hooks():
        return {**_night_hooks([], plan, read=_bad_read), "teach_draws": False}

    ref = tmp_path / "ref"
    r_ref = _run(ref, hooks=hooks())
    rows_ref = pathlib.Path(ref, "0-GROWTH.rows.jsonl").read_text().splitlines()
    steps = [json.loads(x)["step"] for x in rows_ref]
    assert "night:2" in steps, steps
    cut = tmp_path / "cut"
    with pytest.raises(R.Kill):
        _run(cut, hooks=hooks(), kill=lambda step: step == "night:1")
    r = _run(cut, hooks=hooks())
    assert pathlib.Path(cut, "0-GROWTH.rows.jsonl").read_text().splitlines() == rows_ref
    assert r["nights"] == r_ref["nights"] and r["install_night"] == r_ref["install_night"]


def test_n8_the_real_night_transaction_on_bare_names_its_refusal(tmp_path, monkeypatch):
    from snn_data_lake.readout import posed_problem as pp

    monkeypatch.setattr(pp, "teach_cap_for", lambda pid, seed: E_CAP * 8)
    r = _run(tmp_path, "BARE", hooks=_hooks())
    outcomes = [n["outcome"] for n in r["nights"]]
    assert outcomes and all(o.startswith("CONSOLIDATE_") for o in outcomes), outcomes
    assert r["night_stop"].startswith("early stop") and len(outcomes) == 2
    assert all(n["seconds"] > 0 for n in r["nights"])


def _growth_install_at_2(tmp_path, ablation, seen=None):
    def plan(brain, k):
        return "install" if _grown(brain) else "refuse"

    hooks = {**_night_hooks([], plan, read=_installed_read, ablation=ablation)}
    hooks["teach_draws"] = False
    if seen is not None:

        def abl(brain, seed, w0, uids):
            seen.append(
                (w0, uids, [list(n.w) for n in brain._g9_actors["i.S1C0"].reader.learner.neurons])
            )
            return dict(ablation)

        hooks["ablation"] = abl
    return _run(tmp_path, hooks=hooks)


def test_n9_a_robust_capacity_ablation_makes_a_counted_solve(tmp_path):
    seen = []
    r = _growth_install_at_2(tmp_path, ROBUST_CAP, seen)
    assert r["install_night"] == 2 and r["tier"] == "SOLVED-HELD"
    assert r["counted_solve"] is True and r["cone_moved_by_teaching"] is False
    ((w0, uids, live),) = seen
    admitted = [o["uid"] for o in r["nights"][0]["offers"] if o["outcome"] == "admitted"]
    assert uids == admitted == r["ablation"]["removed"] and uids
    assert w0 == live  # the stub install writes no weights: w0 is the reader's weights at the night


def test_n10_an_ablation_that_already_separates_is_cone_moved(tmp_path):
    sep = {
        "kind": "SEPARABLE_IN_CONE",
        "sensitivity_verdict": "licenses",
        "sensitivity_reads_run": 14,
    }
    r = _growth_install_at_2(tmp_path, sep)
    assert r["install_night"] == 2 and r["tier"] == "SOLVED-HELD"
    assert r["cone_moved_by_teaching"] is True and r["counted_solve"] is False
    assert not r["faults"]


@pytest.mark.parametrize(
    "abl",
    [
        {
            "kind": "UNRESOLVED",
            "why": "UNRESOLVED-SENSITIVE",
            "sensitivity_verdict": "UNRESOLVED-SENSITIVE",
        },
        {"kind": "UNRESOLVED", "why": "exact core over budget"},
        {**ROBUST_CAP, "sensitivity_reads_run": 13},
    ],
    ids=["sensitive", "budget", "short"],
)
def test_n11_an_ablation_not_robustly_capacity_is_cone_moved(abl):
    import unit_source_recut as R

    assert R.necessary(abl) is False and R.necessary(ROBUST_CAP) is True


def test_n12_the_ablation_feed_zeroes_exactly_the_removed_columns():
    import unit_source_recut as R

    from snn_data_lake.readout import posed_problem as pp

    class U:
        def __init__(self, uid):
            self.unit_id = uid

    class Pop:
        units = [U(7), U(8), U(9)]

    class B:
        _g9_population = Pop()

    feed = [[1.0, 2.0, 3.0], [4.0, 5.0, 6.0]]
    real = pp.scoped_feed
    with R._without_units(B(), [8]):
        got = pp.scoped_feed(feed, (None, None, ("i.S1C0",)), "i.S1C0")
    assert got == [[1.0, 0.0, 3.0], [4.0, 0.0, 6.0]]
    assert pp.scoped_feed is real
    assert pp.scoped_feed(feed, (None, None, ("x",)), "i.S1C0") == [
        [1.0, 2.0, 0.0],
        [4.0, 5.0, 0.0],
    ]
