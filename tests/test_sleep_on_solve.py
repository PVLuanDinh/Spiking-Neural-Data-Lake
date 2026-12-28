"""G6 (c), the live input `make_brain(sleep_on_solve=True)`: a solve asks for sleep. Off by default;
the harness's own solve arm is tested in tests/test_sleep_pressure.py. Each brain has a scratch
home; its clock (seed 9900) is asleep before tick 8, at 21-33 and at 46-58.

Design: docs/handoff/G6-SOLVE-SLEEP-DESIGN-1228.md."""

import copy
import random
from types import SimpleNamespace

import pytest
from test_g3_shared_home import _small, _solve_first
from test_r2_replay_hydration import _close_for_restart

from snn_data_lake.engine import brain as br
from snn_data_lake.instruments import shared_home as sh
from snn_data_lake.instruments import sleep_pressure as sp
from snn_data_lake.sleep.circadian_clock import CircadianClock
from snn_data_lake.substrate import home

SEED, TICKS, SOLVED_AT = 9900, 50, 12
SOLVE = SimpleNamespace(problem_id="p")


@pytest.fixture
def scratch(monkeypatch):
    _small(monkeypatch)
    with home.throwaway_home():
        home.require_isolated_home()
        yield monkeypatch


def _make(**kw):
    return br.make_brain(seed=SEED, persist=True, multi_problem_port=True, **kw)


def _drive(brain, ticks, solve_at=None, nights=None):
    """Tick on to index `ticks`, asking as a solve does before tick `solve_at`; asleep per tick."""
    enter = brain._enter_sleep
    brain._enter_sleep = lambda: (nights is None or nights.append(brain._step - 1), enter())
    plan = []
    while brain._step < ticks:
        if brain._step == solve_at:
            brain._solve_asks_sleep(SOLVE)
        plan.append(brain.tick() == "asleep")
    return plan


def _spans(plan):
    return [c[:2] for c in _cycles(plan)]


def _cycles(plan):
    edges = [t for t in range(len(plan)) if plan[t] and (t == 0 or not plan[t - 1])]
    return [(t, next((u for u in range(t, len(plan)) if not plan[u]), len(plan))) for t in edges]


def test_a_real_solve_gives_harness_and_live_brain_the_same_moved_night(scratch):
    """C13: the harness's solve arm and the live input make one plan from one real solve;
    C12: as many sleep ticks and onsets as the clock's."""

    def lessons(brain, t):
        if t == SOLVED_AT - 1:  # after that tick, so the next one is asked for
            sh.mark(brain.grower.ledger)
            _solve_first(brain, scratch)

    brain = _make()
    gate, solves = sp.clock_gate(brain, TICKS), sp.SolveRequests()
    brain.grower.solved_sink = solves.sink
    run = sp.run_pressure_arm(brain, "solve", TICKS, lessons, requests=solves, seed=SEED)
    brain.close()
    assert list(solves.at) == [SOLVED_AT] and len(solves.at[SOLVED_AT]) == 1
    assert _spans(run.plan) == [(0, 8), (12, 25), (46, 50)] and _spans(gate)[1] == (21, 34)
    assert sp.check_budgets({"clock": gate, "solve": run.plan})[0]
    extra = [*run.plan[:30], True, *run.plan[31:]]
    assert not sp.check_budgets({"clock": gate, "solve": extra})[0]

    with home.throwaway_home():
        live, plan = _make(sleep_on_solve=True), []
        for t in range(TICKS):
            plan.append(live.tick() == "asleep")
            lessons(live, t)
        assert plan == run.plan
        assert live.state()["sleep_on_solve"]["moved"] == 1
        live.close()


def test_the_live_rule_is_the_harnesss_rescheduler_for_any_solves():
    """200 random clocks and solve times, no brain: one plan by both, the clock never moved."""
    for seed in range(200):
        rng = random.Random(f"solve-sleep:{seed}")
        total, schedule = 90, lambda t: 0.8 if (t // 11) % 2 else 0.1
        clock = CircadianClock(intrinsic=rng.uniform(15, 30), seed=seed)
        twin, gate = copy.deepcopy(clock), []
        for t in range(total + 60):
            twin.step(schedule(t))
            gate.append(twin.is_rest())
        # whole cycles only: the harness's plan ends with its run, the live one never does
        end = max(b for a, b in _cycles(gate) if b < total)
        asks = {rng.randrange(end) for _ in range(rng.randrange(1, 8))}
        harness = sp.Rescheduler(sp.cycles_from_gate(gate[:end]), end)
        live = SimpleNamespace(
            clock=clock, _schedule=schedule, _step=0, _asleep=False, _moved_night=None,
            _sleep_asks={"moved": 0, "absorbed": 0},
        )  # fmt: skip
        plan = []
        for t in range(end):
            if t in asks and t and not plan[-1]:  # lessons run on wake ticks only, in both
                harness.request(t)
                br.Brain._solve_asks_sleep(live, SOLVE)
            clock.step(schedule(t))
            live._step += 1
            live._asleep = br.Brain._sleeps_at(live, t)
            plan.append(live._asleep)
        assert plan == harness.plan(), seed
        assert live._sleep_asks["moved"] == len(harness.advanced), seed


def test_a_second_solve_waits_for_the_old_nights_end_where_nights_are_short():
    """Night 20-24 moved to 5-9: awake at 12, but this cycle's night is spent until 24."""
    clock = SimpleNamespace(next_night=lambda schedule, t: (20, 24) if t < 24 else (40, 44))
    live = SimpleNamespace(
        clock=clock, _schedule=None, _step=5, _asleep=False, _moved_night=None,
        _sleep_asks={"moved": 0, "absorbed": 0},
    )  # fmt: skip
    for step, moved, start in ((5, 1, 5), (12, 1, 5), (23, 1, 5), (24, 2, 24)):
        live._step = step
        br.Brain._solve_asks_sleep(live, SOLVE)
        assert (live._sleep_asks["moved"], live._moved_night["from"]) == (moved, start), step


@pytest.mark.parametrize("cut", [16, 28], ids=["in the moved night", "in the old night"])
def test_a_restart_goes_on_with_the_moved_night(scratch, cut):
    """The interrupted brain sleeps as its twin and starts no night the twin does not."""
    nights = []
    brain = _make(sleep_on_solve=True)
    plan = _drive(brain, cut, SOLVED_AT, nights)
    _close_for_restart(brain)
    again = _make(sleep_on_solve=True)
    assert again._was_asleep is (cut == 16)  # at 28 the clock alone would say night
    assert again.clock.consolidation_gate() is (cut == 28)
    plan += _drive(again, TICKS, None, nights)
    assert "moved_night" not in home.load_state(br.CIRCADIAN_STATE)  # over: no longer written
    again.close()
    assert _spans(plan) == [(0, 8), (12, 25), (46, 50)]
    assert nights == [12, 46]


def test_the_nights_work_runs_once_in_the_moved_night_and_not_at_the_old_time(scratch):
    """Every tick kind and every onset's work, against the twin nothing was solved for."""
    counted = {}
    for name, solve_at in (("clock", None), ("moved", SOLVED_AT)):
        with home.throwaway_home():
            brain, nights = _make(sleep_on_solve=True), []
            plan = _drive(brain, 45, solve_at, nights)
            counted[name] = (nights, brain._nights, sum(plan))
            brain.close()
    assert counted["clock"][0] == [21] and counted["moved"][0] == [12]
    assert counted["clock"][1:] == counted["moved"][1:]


def test_a_solve_while_asleep_or_a_second_one_in_the_cycle_is_absorbed(scratch):
    brain = _make(sleep_on_solve=True)
    _drive(brain, 3)
    brain._solve_asks_sleep(SOLVE)  # the first night
    _drive(brain, SOLVED_AT, None)
    brain._solve_asks_sleep(SOLVE)
    brain._solve_asks_sleep(SOLVE)
    _drive(brain, 28)
    brain._solve_asks_sleep(SOLVE)  # awake where the clock's night was: this cycle's night is spent
    shown = brain.state()["sleep_on_solve"]
    assert (shown["moved"], shown["absorbed"]) == (1, 3)
    assert shown["night"] == {"problem_id": "p", "from": 12, "to": 25, "until": 34}
    brain.close()


@pytest.mark.parametrize(
    "night",
    [[12, 25, 34], {"from": 12, "to": 25}, {"from": 25, "to": 12, "until": 34},
     {"from": "12", "to": 25, "until": 34}],
)  # fmt: skip
def test_a_malformed_moved_night_makes_the_whole_record_malformed(scratch, night):
    brain = _make(sleep_on_solve=True)
    _drive(brain, 16, SOLVED_AT)
    _close_for_restart(brain)
    rec = home.load_state(br.CIRCADIAN_STATE)
    assert rec["moved_night"]["to"] == 25
    home.save_state(br.CIRCADIAN_STATE, dict(rec, moved_night=night))
    again = _make(sleep_on_solve=True)
    assert again._moved_night is None and "malformed" in again.state()["circadian_restore"]
    again.close()


def test_off_by_default_a_solve_asks_nothing_and_nothing_is_shown_or_saved(scratch):
    brain = _make()
    assert brain.grower.solved_sink is None and "sleep_on_solve" not in brain.state()
    plan = _drive(brain, SOLVED_AT)
    sh.mark(brain.grower.ledger)
    _solve_first(brain, scratch)
    plan += _drive(brain, 28)
    assert _spans(plan) == [(0, 8), (21, 28)]
    brain.close()
    assert "moved_night" not in home.load_state(br.CIRCADIAN_STATE)
