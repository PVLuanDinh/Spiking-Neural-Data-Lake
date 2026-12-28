"""G6 / T114 part (c): the sleep-pressure harness (C12, A6, A7 C23/C24; clock arm == the clock).

Pre-registration: evidence/g6-sleep-durable-memory.md (2.5, 2.11, 2.16 A6, A7), specs/022.
Brain-backed cases build one short scratch brain each under throwaway_home (never the live lake).
"""

import itertools

import pytest

from snn_data_lake.instruments import sleep_pressure as sp

GATE = ([False] * 6 + [True] * 4) * 5


def test_self_check_runs():
    sp.main()


def test_the_solve_arm_refuses_to_alias_the_oracle():
    """R3 refutation R2: no solved_sink ticks -> the solve arm is refused, not the oracle."""
    with pytest.raises(ValueError):
        sp.run_pressure_arm(None, "solve", 10, lambda b, t: None)


def test_a_request_advances_its_cycle_once_and_keeps_the_budget():
    r = sp.Rescheduler(sp.cycles_from_gate(GATE), len(GATE))
    assert r.request(2) and not r.request(3)
    assert not r.request(7)  # inside the advanced night: absorbed
    plan = r.plan()
    assert plan[2:6] == [True] * 4 and plan[6:10] == [False] * 4
    assert sp.budget(plan) == sp.budget(GATE) and r.absorbed == 2


def test_c12_refuses_an_arm_whose_budget_differs():
    extra = list(GATE)
    extra[0] = True
    ok, ref, bad = sp.check_budgets({"clock": GATE, "same": list(GATE), "extra": extra})
    assert not ok and set(bad) == {"extra"} and ref == (20, 5)


def test_a6_the_shuffle_moves_onsets_but_never_the_budget():
    r = sp.Rescheduler(sp.cycles_from_gate(GATE), len(GATE))
    for t in (3, 14, 33):
        r.request(t)
    for seed in range(5):
        sh = sp.shuffled_plan(sp.cycles_from_gate(GATE), len(GATE), r.advanced, seed)
        assert sp.budget(sh) == sp.budget(GATE)
    with pytest.raises(ValueError):
        sp.shuffled_plan(sp.cycles_from_gate(GATE), len(GATE), {1: 99}, 0)


def test_a7_cold_start_zero_baseline_and_late_admission():
    w = {"a": [0.0], "z": [0.0]}
    m = sp.PressureMeter({"a": lambda: w["a"], "z": lambda: w["z"]})
    for _ in range(sp.K_MIN):
        assert not m.request()
        for _ in range(4):
            w["a"] = [w["a"][0] + 1.0]
            m.observe_wake()
        m.wake_period_done()
    assert m.eligible() == ["a"]  # C23: 'z' has baseline 0 and is never a divisor
    for _ in range(9):  # a heavier wake than the baseline -> a request
        w["a"] = [w["a"][0] + 1.0]
        m.observe_wake()
    assert m.request()
    m.admit("late", lambda: [1e9])
    m.observe_wake()
    assert "late" not in m.eligible()  # C24: silent until its own K_MIN periods


def test_sleep_ticks_never_count_as_load():
    w = {"a": [0.0]}
    m = sp.PressureMeter({"a": lambda: w["a"]})
    m.observe_wake()
    w["a"] = [5.0]
    m.observe_sleep()
    m.observe_wake()  # first wake read after sleep re-anchors; the sleep-time move is not load
    assert m.c["a"]["load"] == 0.0


@pytest.fixture(scope="module")
def short_brain_runs():
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.substrate.home import require_isolated_home, throwaway_home

    out = {}
    for arm, req in (("clock", None), ("oracle", [16, 41])):
        with throwaway_home():
            require_isolated_home()
            b = make_brain(seed=12201)
            gate = sp.clock_gate(b, 60)
            out[arm] = (
                gate,
                sp.run_pressure_arm(b, arm, 60, lambda brain, t: None, requests=req, seed=12201),
            )
            assert "consolidation_gate" not in vars(b.clock), "the gate is restored after the run"
    return out


def test_the_clock_arm_reproduces_the_clocks_own_gate(short_brain_runs):
    gate, run = short_brain_runs["clock"]
    assert run.plan == gate


def test_requests_move_onsets_and_keep_the_budget_on_a_real_brain(short_brain_runs):
    gate, run = short_brain_runs["oracle"]
    assert run.advanced and run.plan != gate
    assert sp.check_budgets({"clock": gate, "oracle": run.plan})[0]


@pytest.mark.parametrize("n", [0, 1, 7])
def test_decide_c_refuses_a_wrong_seed_count(n):
    seeds = [
        {"clock": 0.5 + 0.01 * i, "oracle": 0.6 + 0.01 * i, "pressure": 0.58, "shuffled": 0.5}
        for i in range(8)
    ][:n]
    assert sp.decide_c(seeds)[0] == "REFUSED"


def test_a7_every_wake_tick_of_learning_is_counted_across_sleep_and_restore():
    """Codex panel MAJOR: the first wake tick after sleep, restore and admission was dropped."""
    w = [0.0]
    m = sp.PressureMeter({"c": lambda: list(w)})

    def wake_tick():
        w[0] += 1.0
        m.observe_wake()

    wake_tick()
    wake_tick()  # construction snapshot: BOTH ticks count
    assert m.c["c"]["load"] == 2.0
    m.wake_period_done()
    w[0] += 50.0  # sleep-tick plasticity: never load
    m.observe_sleep()
    wake_tick()  # the first wake tick after sleep counts
    assert m.c["c"]["load"] == 1.0
    restored = sp.PressureMeter({"c": lambda: list(w)}, state=m.state())
    w[0] += 1.0
    restored.observe_wake()  # the first wake tick after a restore counts
    assert restored.c["c"]["load"] == 2.0
    late = [0.0]
    m.admit("late", lambda: list(late))
    late[0] += 4.0
    m.observe_wake()
    assert m.c["late"]["load"] == 4.0


def test_the_pressure_arm_counts_learning_done_on_the_tick_it_is_taught():
    """The meter reads AFTER the tick's teaching (real brain): total load == wake ticks x 1.0."""
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.substrate.home import require_isolated_home, throwaway_home

    probe = [0.0]

    def teach(brain, t):
        probe[0] += 1.0

    with throwaway_home():
        require_isolated_home()
        b = make_brain(seed=12201)
        run = sp.run_pressure_arm(
            b, "pressure", 60, teach, seed=12201, extra_circuits={"probe": lambda: list(probe)}
        )
    row = run.carrier["probe"]
    total = (
        row["baseline_load_per_wake"] * row["n_wake_periods"] + row["load_since_last_wake_onset"]
    )
    assert total == pytest.approx(sum(1 for a in run.plan if not a))


def _drive(m, w, script):
    """Replay a wake/sleep/onset script on meter `m` over weight cell `w`; return its trace."""
    trace = []
    for kind, dw in script:
        w[0] += dw
        if kind == "wake":
            m.observe_wake()
        elif kind == "sleep":
            m.observe_sleep()
        else:  # onset
            m.wake_period_done()
        trace.append((m.state(), m.request()))
    return trace


def test_a7_a_restored_meter_continues_exactly_like_the_uninterrupted_one():
    """Codex panel MAJOR (safety#4) REFUTED: a meter restored from `state()` over the same weights
    re-snapshots them (PressureMeter.__init__), so the next wake update is kept. Written red-able;
    it passed on its first run, so the claim is refuted and this stays as a regression pin.
    """
    script = [("wake", 1.0), ("wake", 1.0), ("onset", 0.0), ("sleep", 50.0), ("wake", 1.0)]
    tail = [("wake", 2.0), ("wake", 0.5), ("onset", 0.0), ("sleep", 9.0), ("wake", 3.0)]
    w1 = [0.0]
    whole = sp.PressureMeter({"c": lambda: list(w1)})
    _drive(whole, w1, script)
    full = _drive(whole, w1, tail)
    w2 = [0.0]
    head = sp.PressureMeter({"c": lambda: list(w2)})
    _drive(head, w2, script)
    restored = sp.PressureMeter({"c": lambda: list(w2)}, state=head.state())
    assert _drive(restored, w2, tail) == full


def test_a7_a_circuit_admitted_after_a_restore_carries_the_true_tick_not_zero():
    """The tick cursor is not an A7 carrier field; the restorer supplies it (Codex safety#4)."""
    w = [0.0]
    m = sp.PressureMeter({"c": lambda: list(w)})
    for _ in range(5):
        m.observe_wake()
    restored = sp.PressureMeter({"c": lambda: list(w)}, state=m.state(), tick=m.tick)
    restored.admit("late", lambda: [0.0])
    assert restored.state()["late"]["admission_tick"] == 5


@pytest.mark.parametrize("bad", [-1, 2.5, "3", None, True])
def test_a7_the_restored_tick_cursor_must_be_a_non_negative_int(bad):
    """R3 on 08d5592c: `int(tick)` accepted a negative or fractional cursor."""
    with pytest.raises(ValueError):
        sp.PressureMeter({}, tick=bad)


def test_a_restored_row_without_a_bound_reader_refuses_pressure():
    """Codex fold lens M3: a restored circuit with no reader kept its stale load and still drove the
    median (kept 0 and removed 100, only `kept` bound -> pressure 50, request True). Refuse until
    every restored row has a reader; with all rows bound the same carrier is evaluated normally."""
    row = {
        "baseline_load_per_wake": 1.0,
        "n_wake_periods": sp.K_MIN,
        "admission_tick": 0,
    }
    carrier = {
        "kept": {**row, "load_since_last_wake_onset": 0.0},
        "removed": {**row, "load_since_last_wake_onset": 100.0},
    }
    half = sp.PressureMeter({"kept": lambda: [0.0]}, state=carrier)
    with pytest.raises(ValueError, match="removed"):
        half.pressure()
    with pytest.raises(ValueError, match="removed"):
        half.request()
    full = sp.PressureMeter({"kept": lambda: [0.0], "removed": lambda: [0.0]}, state=carrier)
    assert full.pressure() == 50.0 and full.request()


def _fake_runner(calls, totals=None):
    """Stands in for run_seed_arm: records each call; pressure carries an `advanced` map."""

    def run(seed, arm, *, total=900, shuffle_from=None):
        calls.append((seed, arm, shuffle_from))
        base = {"clock": 5, "oracle": 7, "pressure": 6, "shuffled": 5, "solve": 6}[arm]
        r = sp.PressureRun(seed=seed, arm=arm)
        r.advanced = {2: 3} if arm == "pressure" else {}
        return r, [base + seed % 3, (totals or {}).get(arm, 10)]

    return run


def test_campaign_c_pipes_the_pressure_offsets_into_the_shuffled_twin():
    """The shuffled arm replays the PRESSURE arm's advances (A6), so it runs after it."""
    calls = []
    rows = sp.campaign_c(range(12001, 12009), runner=_fake_runner(calls))
    assert len(rows) == 8 and set(rows[0]) == {"clock", "oracle", "pressure", "shuffled"}
    assert all(c[2] == {2: 3} for c in calls if c[1] == "shuffled")
    assert all(c[2] is None for c in calls if c[1] != "shuffled")
    assert rows[0]["oracle"] == pytest.approx((7 + 12001 % 3) / 10)
    verdict, _, _ = sp.decide_c(rows)
    assert verdict in {"REFUSED", "NULL", "PRESSURE-SPECIFIC"}


def test_campaign_c_refuses_an_arm_that_read_nothing():
    """A zero-item read is no rate: dividing it would hide a dead workload as a 0 or a crash."""
    with pytest.raises(ValueError, match="read nothing"):
        sp.campaign_c([12001], runner=_fake_runner([], {"clock": 0}))


def test_campaign_c_runs_the_solve_arm_only_when_asked():
    calls = []
    rows = sp.campaign_c([12001], runner=_fake_runner(calls), solve=True)
    assert set(rows[0]) == {"clock", "oracle", "pressure", "shuffled", "solve"}
    assert calls[-1][:2] == (12001, "solve")


def test_a_real_solve_makes_the_solve_arms_request_tick_and_no_solve_is_refused(monkeypatch):
    """G3's own event, not a list: solved after tick 11, so tick 12 is asked for; C12 holds."""
    from test_g3_shared_home import _small, _solve_first

    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.instruments import shared_home as sh
    from snn_data_lake.substrate.home import throwaway_home

    _small(monkeypatch)

    def lessons(brain, t):
        if t == 11:
            sh.mark(brain.grower.ledger)
            _solve_first(brain, monkeypatch)

    with throwaway_home():
        brain = make_brain(seed=9900, persist=True, multi_problem_port=True)
        with pytest.raises(ValueError, match="no solve"):
            sp.run_pressure_arm(brain, "solve", 1, lambda b, t: None, requests=sp.SolveRequests())
        brain.close()
    with throwaway_home():
        brain = make_brain(seed=9900, persist=True, multi_problem_port=True)
        gate, solves = sp.clock_gate(brain, 40), sp.SolveRequests()
        brain.grower.solved_sink = solves.sink
        run = sp.run_pressure_arm(brain, "solve", 40, lessons, requests=solves, seed=9900)
        brain.close()
    assert {t: len(ids) for t, ids in solves.at.items()} == {12: 1}
    assert gate[21:34] == [True] * 13 and run.plan[12:25] == [True] * 13
    assert not any(run.plan[25:]) and not any(run.plan[8:12])
    assert sp.check_budgets({"clock": gate, "solve": run.plan})[0]


# ---- the lesson plan (A and B, 2026-12-28: `learn_turn`, for a saving brain refuses `interact`)
GATE_900 = ([True] * 12 + [False] * 13) * 36


def _lessons(plan):
    """The lesson plan over `plan`'s wake ticks on a stand-in brain: [(text, label)] as taught."""
    from types import SimpleNamespace as NS

    taught = []
    ixn = NS(learn_turn=lambda text, firewall_intent: taught.append((text, firewall_intent)))
    brain = NS(brain=NS(_ixn=ixn, route=lambda text: None))
    lessons = sp.BurstWorkload(12201, sp.cycles_from_gate(GATE_900), ["A", "B", "C"], len(plan))
    for t, asleep in enumerate(plan):
        if not asleep:
            lessons(brain, t)
    return taught, lessons


def test_every_arms_plan_gives_the_registered_lessons_in_the_registered_order():
    cycles = sp.cycles_from_gate(GATE_900)
    clock, lessons = _lessons(GATE_900)
    bursts = len(range(2, len(cycles), sp.BURST_EVERY))
    assert len(clock) == bursts * sp.BURST_ITEMS * (sp.BURST_REPS + 1)
    plans = {}
    for arm, asks in (("oracle", lessons.ends()), ("solve", [192, 465]), ("pressure", [90, 592])):
        sched = sp.Rescheduler(cycles, len(GATE_900))
        for t in asks:
            assert sched.request(t)
        plans[arm] = sched.plan()
    plans["shuffled"] = sp.shuffled_plan(cycles, len(GATE_900), sched.advanced, 12201)
    for arm, plan in plans.items():
        assert plan != GATE_900 and _lessons(plan)[0] == clock, arm


def test_both_doors_teach_the_same_and_every_repeat_of_a_burst_still_teaches():
    """On a brain that saves nothing both doors work: the same lessons leave the same weights."""
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.readout.interaction_learning import text_features
    from snn_data_lake.substrate.home import throwaway_home

    ended = []
    for door in ("learn_turn", "interact"):
        with throwaway_home():
            brain = make_brain(seed=12201, persist=False)
            ixn, label = brain.brain._ixn, brain.brain._ixn.responses[1]
            weights = [ixn.weights()]
            for _ in range(sp.BURST_REPS):
                for text in ("w1 w2 w3", "w4 w5 w6"):
                    if door == "learn_turn":
                        ixn.learn_turn(text, firewall_intent=label)
                    else:
                        ixn.interact(text_features(text, ixn.n_in), label)
                weights.append(ixn.weights())
            assert all(a != b for a, b in itertools.pairwise(weights)), door
            ended.append(weights[-1])
            brain.close()
    assert ended[0] == ended[1]


def test_a_burst_teaches_a_saving_brain_and_its_retention_read_writes_nothing():
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.instruments.sleep_plasticity_ab import state_digest
    from snn_data_lake.substrate.home import iter_episodes, throwaway_home

    with throwaway_home():
        brain = make_brain(seed=12201, persist=True)
        lessons = sp.BurstWorkload(
            12201, sp.cycles_from_gate(GATE_900), list(brain.brain._ixn.responses), 900
        )
        start = brain.brain._ixn.weights()
        assert lessons(brain, lessons.order[0]) is None
        assert brain.brain._ixn.weights() != start
        assert len(list(iter_episodes(kinds={"turn"}))) == sp.BURST_ITEMS * sp.BURST_REPS
        before = state_digest(brain), len(list(iter_episodes()))
        right, n = sp.BurstWorkload._read(brain, lessons.items[lessons.order[0]])
        assert n == sp.BURST_ITEMS and right > 0
        assert (state_digest(brain), len(list(iter_episodes()))) == before
        brain.close()
