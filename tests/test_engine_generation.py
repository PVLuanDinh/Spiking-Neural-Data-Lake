"""engine_generation: the carried-lake driver over a REAL brain in throwaway homes."""

import pytest

from snn_data_lake.instruments import engine_generation as eg
from snn_data_lake.instruments import generation_twin as gt
from snn_data_lake.readout import taught_problems as tp

SEED = 9900
STREAM = [[("ii.twin", SEED)], [("ii.twin", SEED)]]


class TeachArm:
    """Fixture arm: teaches the brain's own learner through tp.Reader with NO grown segment (the
    brain refuses G3's ArmLearner on its learner; see the module note). INCUMBENT-like."""

    def __init__(self, learner, problem, seed):
        self.problem, self.seed, self.reader = problem, seed, tp.Reader(learner)
        (epoch,) = problem.teach_epochs(seed, 1)
        self.texts = tuple(self.reader.text(e) for e in epoch)
        self._schedule = problem.teach_epochs(seed, 10**6)
        self.epochs_taught, self.attempts, self.segment = 0, [], ()

    def attempt(self, epochs):
        for _ in range(epochs):
            for episode in next(self._schedule):
                self.reader.teach(episode, episode[-1].label)
            self.epochs_taught += 1
        reads = tp.read_split(self.problem, self.seed, "validation", self.reader.route)
        solved = tp.solved(self.problem, self.seed, "validation", reads)
        self.attempts.append({"epochs": epochs, "solved": solved})
        return solved


@pytest.fixture
def root():
    from snn_data_lake.substrate import home as H

    with H.throwaway_home() as d:
        yield d


def _engine(root, mode, **kw):
    kw = {
        "bind": TeachArm,
        "B": 400,
        "G": 10_000,
        "teach_ticks": 1,
        "wake_ticks": 3,
        "sleep_ticks": 3,
        **kw,
    }
    return eg.carried_lake_engine(root, SEED, mode, **kw)


def _run(e, mode, stream=STREAM):
    return gt.run_stream(
        stream, mode, e.make_learner, e.make_ledger, e.runner, between=e.between, bind=e.bind
    )


def test_tick_budget_refuses_before_the_spend_that_passes_b():
    b = eg.TickBudget(5)
    b.charge(3, "teach")
    with pytest.raises(eg.BudgetSpent):
        b.charge(3, "teach")
    assert b.spent == 3 and b.left == 2
    with pytest.raises(ValueError):
        eg.TickBudget(0)


def test_engine_refuses_without_bind_or_teach_ticks(root):
    with pytest.raises(eg.EngineRefused, match="ArmLearner refused"):
        eg.carried_lake_engine(root, SEED, "CARRIED", bind=None, B=10, G=10, teach_ticks=1)
    with pytest.raises(ValueError, match="pre-registration"):
        eg.carried_lake_engine(root, SEED, "CARRIED", bind=TeachArm, B=10, G=10, teach_ticks=0)
    with pytest.raises(ValueError):
        eg.carried_lake_engine(root, SEED, "FROZEN", bind=TeachArm, B=10, G=10, teach_ticks=1)


def test_carried_stream_restarts_and_the_fresh_process_reads_the_same_learner(root):
    with _engine(root, "CARRIED") as e:
        rows = _run(e, "CARRIED")
    assert [r["generation"] for r in rows] == [0, 1]
    assert all(r["outcome"]["ticks"] <= 400 for r in rows)
    assert [r["generation"] for r in e.receipts] == [0, 1]
    for rec in e.receipts:
        assert rec["closed"] == rec["child"] and rec["home"] == "carried"
        assert "readout_return_path" in rec["not_on_path"]
        assert rec["metered_sites"] == sorted(eg.METERED_SITES)
        assert rec["gen_refused"] is None and rec["replay_refused"] == []
    from pathlib import Path

    assert sorted(p.name for p in Path(root).iterdir()) == ["carried", eg.HARNESS_FILE]
    assert e.receipts[0]["reboot"] == e.receipts[0]["closed"]
    assert e.receipts[1]["closed"] != e.receipts[0]["closed"]  # generation 1 taught on top
    for g in (0, 1):
        assert e.generation_ticks[g]["wake"] == 3 and e.generation_ticks[g]["sleep"] == 3
        assert e.generation_ticks[g]["replay"] > 0  # sleep replay steps are counted too


def test_amnesic_stream_starts_every_generation_in_a_fresh_home(root):
    with _engine(root, "AMNESIC") as e:
        rows = _run(e, "AMNESIC")
    assert [rec["home"] for rec in e.receipts] == ["amnesic-0", "amnesic-1"]
    assert rows[0]["epochs"] == rows[1]["epochs"]  # same sitting from the same fresh state
    assert e.receipts[0]["closed"] == e.receipts[1]["closed"]


def test_a_sitting_stops_at_b_and_is_unsolved(root):
    with _engine(root, "CARRIED", B=3, fresh_process=False) as e:  # one epoch (4 episodes) costs 4
        rows = _run(e, "CARRIED", [[("ii.twin", SEED)]])
    out = rows[0]["outcome"]
    assert not out["solved"] and out["censored"] and out["ticks"] == 0 and rows[0]["epochs"] == 0
    assert out["admitted"] == 0 and out["cpu_s"] >= 0


def test_red_a_brain_that_under_reports_its_ticks_is_still_stopped_at_b(root, monkeypatch):
    """PR 28's owed red 15: the count is the driver's own count of brain.tick() calls."""
    with _engine(root, "CARRIED", fresh_process=False, wake_ticks=0, sleep_ticks=0) as e:
        e.make_learner()
        brain, real, seen = e.brain, e.brain.tick, {"n": 0}

        def lying_tick():
            seen["n"] += 1
            out = real()
            for name in ("_wake_ticks", "_ticks", "ticks"):  # whatever it keeps, report less
                if isinstance(getattr(brain, name, None), int):
                    setattr(brain, name, 0)
            return out

        monkeypatch.setattr(brain, "tick", lying_tick)
        budget = eg.TickBudget(7)
        with pytest.raises(eg.BudgetSpent):
            e.step(eg.WAKE, 20, "wake", budget=budget)
        assert seen["n"] == 7 and budget.spent == 7 and e.calls == 7


def _sleep_cost(root, monkeypatch, plant):
    """Sleep ticks under B=200; `plant` makes each sleep tick ask for 600 more replay steps."""
    from snn_data_lake.engine.brain import Brain

    if plant:
        real = Brain._sleep_tick

        def planted(self):
            self._episode_consolidator.replay(steps=600)
            return real(self)

        monkeypatch.setattr(Brain, "_sleep_tick", planted)
    with _engine(root, "CARRIED", fresh_process=False, wake_ticks=0, sleep_ticks=0) as e:
        e.make_learner()
        assert e.brain._episode_consolidator is not None
        budget = eg.TickBudget(200)
        with pytest.raises(eg.BudgetSpent):
            e.step(eg.SLEEP, 50, "sleep", budget=budget)
        return budget


def test_sleep_replay_steps_are_charged_to_b(root, monkeypatch):
    budget = _sleep_cost(root, monkeypatch, plant=False)
    assert budget.by_kind["replay"] > 0 and budget.by_kind["sleep"] >= 2


def test_red_a_planted_high_replay_ratio_hits_the_budget_at_the_first_sleep_tick(root, monkeypatch):
    budget = _sleep_cost(root, monkeypatch, plant=True)
    assert budget.by_kind["sleep"] == 1 and "replay" in budget.exhausted


def test_red_no_brain_setting_names_the_counter(root):
    """The counter lives in the driver: nothing the brain holds is the budget or the driver."""
    with _engine(root, "CARRIED", fresh_process=False, sitting_sleep=1, B=40) as e:
        _run(e, "CARRIED", [[("ii.twin", SEED)]])
        e.make_ledger(0)
        held = [
            k
            for k, v in vars(e.brain).items()
            if isinstance(v, (eg.TickBudget, eg.CarriedLakeEngine))
        ]
    assert held == []


# ---- rule D (C+D, 2026-12-06): the driver is the reader of numbers compared across reboots ----
def _admit_posed(e):
    import test_g9_growth_adapter as g9

    adapter = g9._bind(e.brain)
    _, units, rows, ticket = g9._batch(e.brain, adapter)
    adapter.admit(units, rows, ticket)


def _void_at_generation_1(e, match):
    with pytest.raises(eg.EngineRefused, match=match):
        e.between(0, e.brain.brain._ixn, None)
    assert [r["generation"] for r in e.receipts] == [0] and e.void.startswith("generation 1")
    assert e.brain is None  # stopped at generation 1's boot: no row, nothing compared across it


def test_red_d_a_changed_harness_sha_voids_at_the_next_generation_boot(root):
    from pathlib import Path

    def plant(engine, g):  # the run's recorded harness moves between generation 0 and 1
        (Path(root) / eg.HARNESS_FILE).write_text('{"harness_sha": "' + "0" * 64 + '"}', "utf-8")

    with _engine(root, "CARRIED", selector=plant) as e:  # generation 0's fresh read is clean
        e.make_learner()
        _void_at_generation_1(e, r"VOID seed 9900: generation 1: .*harness sha at start '0{64}'")
    assert e.receipts[0]["child"] == e.receipts[0]["closed"]


def test_red_d_a_carrier_code_crossing_voids_at_the_next_generation_boot(root):
    from snn_data_lake.substrate import home as H

    def plant(engine, g):  # a saved carrier counts a code crossing (the boot that kept it opted in)
        def walk(o):
            for k, v in o.items() if isinstance(o, dict) else enumerate(o):
                if k == "crossings":
                    o[k] = 1
                elif isinstance(v, (dict, list)):
                    walk(v)

        state = H.load_state("interaction_learner.json")
        walk(state)
        H.save_state("interaction_learner.json", state)

    with _engine(root, "CARRIED", fresh_process=False, selector=plant) as e:
        e.make_learner()
        _admit_posed(e)
        _void_at_generation_1(e, "posed actor ii.xor: kept across 1 code crossing")


def test_red_d_the_fresh_process_child_reports_crossings_and_the_parent_voids(root, monkeypatch):
    real = eg.fresh_process_read

    def planted(home, seed, timeout=900):
        child = real(home, seed, timeout)
        assert child["crossing"]["actors"]["ii.xor"]["code_crossings"] == 0  # clean as sent
        child["crossing"]["actors"]["ii.xor"]["code_crossings"] = 1
        return child

    monkeypatch.setattr(eg, "fresh_process_read", planted)
    with _engine(root, "CARRIED") as e:
        e.make_learner()
        _admit_posed(e)
        with pytest.raises(eg.EngineRefused, match="generation 0: .*kept across 1 code crossing"):
            e.between(0, e.brain.brain._ixn, None)
    assert e.receipts == []  # generation 0's row is not written


def test_red_d_the_harness_file_is_written_only_by_a_new_run(root):
    """C+D fold (a): a resume never records a fresh sha (else a changed code would pass)."""
    from pathlib import Path

    with _engine(root, "CARRIED", fresh_process=False, wake_ticks=0, sleep_ticks=0) as e:
        e.make_learner()
        e.finish()
    path = Path(root) / eg.HARNESS_FILE
    first = path.read_bytes()
    with pytest.raises(eg.EngineRefused, match="resume=True"):  # a second NEW run on the root
        _engine(root, "CARRIED")
    assert path.read_bytes() == first
    with pytest.raises(eg.EngineRefused, match="resume past generation 0 is not built"):
        _engine(root, "CARRIED", resume=True)  # C+D: the root holds generation output
    path.unlink()  # removed: the resume refuses and writes nothing
    with pytest.raises(eg.EngineRefused, match="no saved harness sha"):
        _engine(root, "CARRIED", resume=True)
    assert not path.exists()
    fresh = Path(root) / "harness-only"  # a run that recorded its harness and never booted
    eg.CarriedLakeEngine(fresh, SEED, "AMNESIC", bind=TeachArm, B=1, G=100, teach_ticks=1)
    (fresh / eg.HARNESS_FILE).write_text('{"harness_sha": "' + "1" * 64 + '"}', "utf-8")
    with _engine(fresh, "CARRIED", fresh_process=False, resume=True) as e:
        with pytest.raises(eg.EngineRefused, match=r"VOID seed 9900: generation 0: .*'1{64}'"):
            e.make_learner()  # changed under the run: VOID at the first boot


def test_resume_never_restarts_the_numbering_under_the_same_run(root):
    """C+D (C): resume past generation 0 is not built, so a resume on a root holding any
    generation's output (CARRIED or AMNESIC homes) refuses rather than numbering from 0 again."""
    from pathlib import Path

    for mode, sub in (("CARRIED", "c"), ("AMNESIC", "a")):
        run = Path(root) / sub
        with _engine(run, mode, fresh_process=False, wake_ticks=0, sleep_ticks=0) as e:
            e.make_learner()
            e.finish()
        with pytest.raises(eg.EngineRefused, match="resume past generation 0 is not built"):
            _engine(run, mode, resume=True)
        assert len(e.receipts) == 1


def test_red_d_the_examinees_void_reaches_the_parent_as_a_void(root):
    """C+D fold (b): the REAL examinee process voids on a crossing (planted: the harness it is
    handed); the parent sees a VOID, not a crash or a pass, and writes no sitting row."""
    import subprocess

    rows = []
    with _engine(root, "CARRIED", fresh_process=False, wake_ticks=0, sleep_ticks=0) as e:
        e.make_learner()
        e.finish()

        def sit(copy, settings, problem, homes):
            argv = e.examinee_argv(copy)[:-1] + ["0" * 64]
            out = subprocess.run(argv, stdin=subprocess.DEVNULL, capture_output=True, text=True)
            assert out.returncode == eg.EXIT_VOID  # a distinct status, never 0 or a crash's 1
            rows.append(problem)
            return out.returncode, out.stdout, out.stderr  # raw: keep reads it, not sit

        with pytest.raises(eg.EngineRefused, match=r"VOID seed 9900: generation 0: .*harness sha"):
            e.keep(0, ["ii.twin", "ii.xor"], None, None, sit, mini=[])
    assert rows == ["ii.twin"] and e.void.startswith("generation 0")  # stopped at the first
    with pytest.raises(eg.EngineRefused, match="crashed"):  # a non-zero exit with no marker
        eg.examinee_result(1, "Traceback ...")
    with pytest.raises(eg.EngineRefused, match="crashed"):  # the marker without its exit status
        eg.examinee_result(0, eg.VOID_PREFIX + "x\n" + eg.RECEIPT_PREFIX + "{}")


def test_red_d_a_sit_returning_the_void_exit_makes_keep_void_with_no_row(root):
    """C+D (D's red): keep reads every sitting's raw exit itself; a sit handing back exit 3 with
    the marker (as an examinee that voided does) cannot be scored."""
    with _engine(root, "CARRIED", fresh_process=False, wake_ticks=0, sleep_ticks=0) as e:
        e.make_learner()
        e.finish()
        void = (eg.EXIT_VOID, "", eg.VOID_PREFIX + "campaign run VOID: planted\n")
        selection = dict(e.ticks)
        with pytest.raises(eg.EngineRefused, match="VOID seed 9900: generation 0: .*planted"):
            e.keep(0, ["ii.twin"], None, None, lambda c, s, p, h: void, mini=[])
    assert e.void == "generation 0: campaign run VOID: planted"
    assert e.ticks["training"] == selection["training"]
    with pytest.raises(eg.EngineRefused, match="crashed"):  # exit 0 with no receipt
        eg.examinee_result(0, "")


def test_red_d_a_child_without_crossing_facts_writes_no_row(root, monkeypatch):
    """C+D fold (c): the fresh-process child prints its crossing facts before any number; a child
    that cannot (planted: the facts line removed) is refused and the generation writes no row."""
    monkeypatch.setattr(eg, "_CHILD", eg._CHILD.replace('print("ENGINE CROSSING "', "("))
    with _engine(root, "CARRIED", wake_ticks=0, sleep_ticks=0) as e:
        e.make_learner()
        with pytest.raises(eg.EngineRefused, match="no crossing facts before its numbers"):
            e.finish()
    assert e.receipts == []


def _planted(monkeypatch):
    from snn_data_lake.engine.brain import Brain

    real = Brain._sleep_tick

    def planted(self):
        self._episode_consolidator.replay(steps=600)
        return real(self)

    monkeypatch.setattr(Brain, "_sleep_tick", planted)


def test_red_a_planted_high_replay_ratio_is_cut_off_at_generation_sleep(root, monkeypatch):
    """Reviewers A+B on PR 40 (HIGH): generation sleep has its own fixed allowance G."""
    _planted(monkeypatch)
    with _engine(root, "CARRIED", fresh_process=False, wake_ticks=0, sleep_ticks=5, G=300) as e:
        e.make_learner()
        e.finish()
    rec = e.receipts[0]
    assert (
        rec["gen_refused"] and rec["gen_ticks"]["sleep"] == 5
    )  # base ticks reserved: all five ran
    assert rec["replay_refused"] and rec["replay_refused"][0]["steps"] == 600


def test_red_g_must_cover_the_fixed_wake_and_sleep_ticks(root):
    with pytest.raises(ValueError, match="cover the fixed"):
        _engine(root, "CARRIED", wake_ticks=3, sleep_ticks=3, G=5)


def test_metered_sites_match_the_real_replay_signatures():
    import inspect

    from snn_data_lake.sleep.episode_consolidation import EpisodeConsolidator
    from snn_data_lake.sleep.experience_replay import ReplayBuffer

    real = {
        "episode_consolidator.replay": EpisodeConsolidator.replay,
        "buffer.replay": ReplayBuffer.replay,
    }
    for site, (_attr, params, _size) in eg.METERED_SITES.items():
        assert tuple(inspect.signature(real[site]).parameters)[1:] == params, site


def test_red_a_moved_replay_signature_refuses_the_boot(root, monkeypatch):
    attr, _params, size = eg.METERED_SITES["buffer.replay"]
    monkeypatch.setitem(eg.METERED_SITES, "buffer.replay", (attr, ("q", "lr"), size))
    with pytest.raises(eg.EngineRefused, match="moved"):
        with _engine(root, "CARRIED", fresh_process=False) as e:
            e.make_learner()


def test_red_a_replay_outside_a_metered_step_is_not_silent(root):
    with _engine(root, "CARRIED", fresh_process=False, wake_ticks=0, sleep_ticks=0) as e:
        e.make_learner()
        assert e.brain._episode_consolidator.replay(steps=1) is None  # not run, not charged
        with pytest.raises(eg.EngineRefused, match="outside a metered step"):
            e.step(eg.WAKE, 1, "wake", budget=eg.TickBudget(5))
        e.meter_faults.clear()


SET = []


def _note_settings(brain, settings):
    """Fixture apply_settings hook (dotted 'test_engine_generation:_note_settings')."""
    SET.append((id(brain), dict(settings)))


def test_settings_hook_runs_at_every_boot(root):
    SET.clear()
    kw = {"settings": {"r": 2}, "apply_settings": "test_engine_generation:_note_settings"}
    with _engine(root, "CARRIED", fresh_process=False, **kw) as e:
        _run(e, "CARRIED")
    assert [s for _, s in SET] == [{"r": 2}, {"r": 2}] and SET[0][0] != SET[1][0]
    with pytest.raises(ValueError, match="come together"):
        _engine(root, "CARRIED", settings={"r": 2})


def test_red_the_arm_home_must_be_unchanged_after_an_exam_sitting(root):
    with _engine(root, "CARRIED", fresh_process=False) as e:
        e.make_learner()
        with pytest.raises(eg.EngineRefused, match="closed"):
            with e.exam_copy(0):
                pass
        e.finish()
        with e.exam_copy(0) as copy:
            # G10 N39 B3: the copy holds the .exam_copy marker; apart from it, byte-equal to the arm
            assert eg.home_digest(copy, exam_copy=True) == eg.home_digest(e.home(0))
            assert eg.home_digest(copy) != eg.home_digest(e.home(0))
        with pytest.raises(eg.EngineRefused, match="no .exam_copy marker"):
            eg.home_digest(e.home(0), exam_copy=True)
        assert not copy.exists()
        with pytest.raises(eg.EngineRefused, match="changed during an exam"):
            with e.exam_copy(0):
                (e.home(0) / "planted").write_bytes(b"x")


def _raw(ticks, cpu_s, stdout="", rc=0):
    """What a sitting's examinee process returns: (returncode, stdout, stderr with its receipt)."""
    receipt = {"acked": 0, "ticks": ticks, "cpu_s": cpu_s}
    return rc, stdout, eg.RECEIPT_PREFIX + eg.json.dumps(receipt) + "\n"


def test_keep_forks_a_mini_generation_then_sits_from_the_same_state(root):
    with _engine(root, "CARRIED", fresh_process=False) as e:
        e.make_learner()
        e.finish()
        seen = []

        def sit(copy, settings, problem, homes):
            seen.append(homes)
            return _raw(5, 0.25, stdout=eg.home_digest(copy))

        selection = (e.ticks["selection"], e.cpu["selection"])
        got = e.keep(0, ["ii.twin", "ii.xor"], None, None, sit, mini=[("ii.twin", SEED)])
        forks = sum(got["fork"][s]["ticks"] for s in ("before", "after"))
        # red (A+B): every KEEP sitting's ticks and examinee CPU are in totals, beside the forks'
        assert e.totals()["ticks"]["selection"] == selection[0] + forks + 4 * 5
        assert e.cpu["selection"] >= selection[1] + 4 * 0.25
        with pytest.raises(eg.EngineRefused, match="returncode, stdout, stderr"):
            e.keep(0, ["ii.twin"], None, None, lambda c, s, p, h: p, mini=[])
        with pytest.raises(eg.EngineRefused, match="ticks"):  # a receipt without its counts
            bad = (0, "", eg.RECEIPT_PREFIX + '{"acked": 0}')
            e.keep(0, ["ii.twin"], None, None, lambda c, s, p, h: bad, mini=[])
    assert [x["problem"] for x in got["before"]] == ["ii.twin", "ii.xor"]
    assert [x["stdout"] for x in got["before"]] == [x["stdout"] for x in got["after"]]  # one state
    for side in ("before", "after"):
        fork = got["fork"][side]
        assert (
            len(fork["rows"]) == 1 and fork["calls"] > 0
        )  # the mini-generation ran and was counted
        assert fork["receipt"]["gen_ticks"]["sleep"] == 3  # with generation sleep, under the same G
    assert all(h == (eg.Path(root),) for h in seen)  # the scorer gets the ROOT
    assert sorted(p.name for p in eg.Path(root).iterdir()) == ["carried", eg.HARNESS_FILE]


def test_in_process_growth_refuses_selfmod_and_the_brian2_child(monkeypatch):
    from snn_data_lake.growth import brian2_backend

    real = brian2_backend._reference_result
    prev = eg.in_process_growth()
    try:
        with pytest.raises(eg.EngineRefused, match="child process"):
            brian2_backend._reference_result({})
    finally:
        eg.restore_growth_backend(prev)
    assert brian2_backend._reference_result is real
    monkeypatch.setenv("NORD_SELFMOD", "1")
    with pytest.raises(eg.EngineRefused, match="NORD_SELFMOD"):
        eg.in_process_growth()


def _fake_take(turns):
    """sealed_exam.take's contract, minimal: teach labelled turns until `stop`, then report."""

    def take(inp, out, route, teach, stop=()):
        n = 0
        try:
            for t in turns:
                teach((t,))
                n += 1
        except stop:
            out.append("spent")
        out.append(route((turns[0],)))
        return n

    return take


def test_examinee_charges_teach_ticks_and_b_stops_the_sitting(root, monkeypatch):
    with _engine(root, "CARRIED", fresh_process=False) as e:
        e.make_learner()
        e.finish()
        (epoch,) = tp.PROBLEMS["ii.twin"].teach_epochs(SEED, 1)
        turns = [ep[-1] for ep in epoch]
        with e.exam_copy(0) as copy:
            out = []
            h = eg.saved_harness(root)
            take = _fake_take(turns)
            got = eg.examinee_session(copy, SEED, 3, 1, None, None, None, out, take, h)
            assert (got["acked"], got["ticks"], out[0]) == (3, 3, "spent") and got["cpu_s"] >= 0
            with pytest.raises(eg.CrossingVoid, match="VOID: harness sha"):  # rule D, C+D
                eg.examinee_session(copy, SEED, 3, 1, None, None, None, [], take, "0" * 64)
            monkeypatch.setattr(eg, "children", lambda: 1)
            with pytest.raises(eg.EngineRefused, match="child process"):
                eg.examinee_session(copy, SEED, 3, 1, None, None, None, [], take, h)
    argv = e.examinee_argv(copy)
    assert argv[argv.index("examinee") + 1 :][1:4] == [str(SEED), "400", "1"]
    assert argv[-1] == eg.saved_harness(root)


def test_red_a_fork_does_not_move_the_arm(root):
    """Reviewer A (PR 40): the same arm with and without keep (settings kept) gives identical
    next-generation receipts and learner digest; else the fork must move to a fresh process."""
    from pathlib import Path

    def select(e, g):
        def sit(c, s, p, h):
            return _raw(0, 0.0)

        return e.keep(g, ["ii.twin"], None, None, sit, mini=[("ii.twin", SEED)])

    got = {}
    for name, selector in (("plain", None), ("keep", select)):
        sub = Path(root) / name
        with _engine(sub, "CARRIED", fresh_process=False, selector=selector) as e:
            _run(e, "CARRIED")
        got[name] = e
    plain, kept = got["plain"], got["keep"]
    for k in ("closed", "posed", "gen_ticks", "reboot"):
        assert plain.receipts[0].get(k) == kept.receipts[0].get(k), k
    for k in ("closed", "posed", "gen_ticks"):
        assert plain.receipts[1][k] == kept.receipts[1][k], k
    sel = kept.receipts[0]["selection"]
    assert sel["fork"]["before"]["receipt"]["fork"] is True
    assert sel["fork"]["before"]["receipt"]["source_generation"] == 0
    assert kept.totals()["ticks"]["selection"] > 0 == plain.totals()["ticks"]["selection"]
    assert kept.totals()["ticks"]["training"] == plain.totals()["ticks"]["training"]
    assert kept.totals()["cpu_s"]["selection"] > 0


# ---- the real binding (one-grower T6b): brain.grower.pose_taught on the grower's own ledger ----
TAUGHT_STREAM = [[("ii.xor", SEED)], [("ii.twin", SEED)]]


def _taught_pose(brain, problem, seed):
    """Fixture pose values (test_one_grower_t6b's shape); the real ones are owed by the prereg."""
    import copy

    from snn_data_lake.growth import growth_loop as gl
    from snn_data_lake.growth.placement import DENSITY_ASSUMED_PER_MM2

    labels = list(brain.brain._ixn.responses)
    factory = {
        "problem_id": problem.id,
        "labels": labels,
        "seed": seed,
        "arm": "RSTDP_BRAIN",
        "population_origin": "born",
        "units": [],
        "birth_rows": [],
        "w_feed": [[] for _ in range(256)],
        "t_post_g": 15.0,
        "source_signs": dict.fromkeys(labels, 1),
        "attachments": [],
        "out_eligible": [],
    }
    if problem.id in brain._g9_actors:  # a re-pose after a restart takes the factory as restored
        factory = copy.deepcopy(brain._g9_actors[problem.id].factory)
    ret = [{"source": lab, "sign": 1, "weight": 0.2, "delay": 0} for lab in labels]
    return {
        "factory": factory,
        "teach_schedule": tuple(
            tuple(tuple(e) for e in epoch) for epoch in problem.teach_epochs(seed, 40)
        ),
        # ruling S (A+B 2026-12-06, 4f0852be7): the table covers the problem's LIFETIME births,
        # 3 x 9 x (52 // 9) = 135 (test_one_grower_t6b's _pose_args); this fixture (ec695b2bf,
        # 2026-12-05) predates the ruling and held 54, refused G9_PROJECTION_TABLE_SHORT
        "projections": {str(i): {"feed": [0.0] * 256, "return": ret} for i in range(135)},
        "unit_arm": "BATCH9",
        "k": 8,
        "diagnosis": False,
        "epochs": 1,
        "admission": gl.make_admission(
            site=(0.5 / 14, 1.5 / 4),
            centre_um=(0.0, 0.0),
            density_per_mm2=DENSITY_ASSUMED_PER_MM2,
            seed=seed,
        ),
    }


def _taught(root, **kw):
    return _engine(root, "CARRIED", bind=eg.TaughtPose(_taught_pose), **kw)


def test_taught_binding_runs_on_the_growers_ledger_and_charges_every_taught_episode(
    root, monkeypatch
):
    """T6b re-run of the tick counter: every attempt's episodes are charged before they are taught
    (counted at the brain's own teach door), the loop's ticks reach brain.tick only through step,
    and the pose is a taught_pose row on the grower's ledger."""
    from snn_data_lake.engine.brain import Brain
    from snn_data_lake.growth import grower

    taught, ticks = {"n": 0}, {"n": 0}
    real_learn, real_tick = Brain.learn_part_d_episode, Brain.tick

    def learn(self, *a, **k):
        taught["n"] += 1
        return real_learn(self, *a, **k)

    def tick(self, *a, **k):
        ticks["n"] += 1
        return real_tick(self, *a, **k)

    monkeypatch.setattr(Brain, "learn_part_d_episode", learn)
    monkeypatch.setattr(Brain, "tick", tick)
    with _taught(root, B=60, fresh_process=False) as e:
        e.make_learner()
        ledger = e.make_ledger(0)
        assert ledger is e.brain.grower.ledger
        calls0, ticks0 = e.calls, ticks["n"]
        sitting = e.bind(e.brain.brain._ixn, gt.tp.PROBLEMS["ii.xor"], SEED)
        out = e.runner(sitting, ledger)
        assert ticks["n"] - ticks0 == e.calls - calls0 == 0  # the loop ticks no brain outside step
        assert (
            out["by_kind"].get("teach", 0)
            == taught["n"]
            == sitting.epochs_taught * sitting.per_epoch
        )
        assert out["ticks"] <= 60 and (out["censored"] or out["state"] != "CENSORED")
        rows = [r for r in ledger.rows() if r.get("kind") == grower.POSE_KIND]
        assert [r["problem_id"] for r in rows] == ["ii.xor"]
        with pytest.raises(eg.EngineRefused, match="own ledger"):
            e.runner(e.bind(e.brain.brain._ixn, gt.tp.PROBLEMS["ii.twin"], SEED), object())


def test_taught_binding_refuses_sitting_sleep_and_another_brain(root):
    with pytest.raises(ValueError, match="sitting_sleep"):
        _taught(root, sitting_sleep=2)
    with _taught(root, fresh_process=False) as e:
        e.make_learner()
        with pytest.raises(eg.EngineRefused, match="own brain"):
            e.bind(object(), gt.tp.PROBLEMS["ii.xor"], SEED)


def test_red_a_fork_does_not_move_the_arm_on_the_taught_binding(root):
    """Reviewers' condition (PR 40 at T6b): the fork red re-run on the real binding."""
    from pathlib import Path

    def select(e, g):
        def sit(c, s, p, h):
            return _raw(0, 0.0)

        return e.keep(g, ["ii.twin"], None, None, sit, mini=[("ii.twin", SEED)])

    got = {}
    for name, selector in (("plain", None), ("keep", select)):
        with _taught(Path(root) / name, B=60, fresh_process=False, selector=selector) as e:
            rows = _run(e, "CARRIED", TAUGHT_STREAM)
        got[name] = (e, rows)
    (plain, prow), (kept, krow) = got["plain"], got["keep"]
    assert [r["outcome"] for r in prow] == [
        {**r["outcome"], "cpu_s": p["outcome"]["cpu_s"]} for r, p in zip(krow, prow, strict=True)
    ]
    for k in ("closed", "posed", "gen_ticks", "reboot"):
        assert plain.receipts[0].get(k) == kept.receipts[0].get(k), k
    for k in ("closed", "posed", "gen_ticks"):
        assert plain.receipts[1][k] == kept.receipts[1][k], k
    fork = kept.receipts[0]["selection"]["fork"]["before"]
    assert fork["receipt"]["fork"] is True and fork["ticks"] > 0


def test_taught_binding_save_and_fresh_process_restore_with_admitted_units(root):
    """T6b red (C+D, Dec 5): a generation that ADMITS units on the real binding is read back by a
    fresh process with closed == child and posed == child, for every generation."""
    with _taught(root, B=60) as e:
        for g, pid in enumerate(("ii.xor", "ii.twin")):
            if g == 0:
                e.make_learner()
            sitting = e.bind(e.brain.brain._ixn, gt.tp.PROBLEMS[pid], SEED)
            out = e.runner(sitting, e.make_ledger(g))
            assert out["admitted"] > 0 and e.brain._g9_actors[pid].factory["units"]
            if g == 0:
                e.between(0, e.brain.brain._ixn, None)
    assert [r["generation"] for r in e.receipts] == [0, 1]
    empty = eg.posed_digest(type("B", (), {"_g9_actors": {}})())
    for r in e.receipts:
        assert r["closed"] == r["child"] and r["posed"] == r["child_posed"]
        assert r["posed"] != empty  # the admitted units are in what was read back
    assert (
        e.receipts[0]["reboot_posed"] == e.receipts[0]["posed"]
    )  # the next generation booted on it


def test_taught_re_pose_after_restart_takes_the_restored_factory(root):
    """CONFIG_DRIFT row (Dec 5): re-posing a held problem after a restart with the fixture's FRESH
    factory was refused ("restored factory differs": the restored one carries the admitted units);
    with the factory as restored the grower accepts it, and the fresh one is still refused."""
    from snn_data_lake.readout.posed_problem import PosedRefused

    xor = gt.tp.PROBLEMS["ii.xor"]
    with _taught(root, B=60, fresh_process=False) as e:
        e.make_learner()
        e.runner(e.bind(e.brain.brain._ixn, xor, SEED), e.make_ledger(0))
        e.between(0, e.brain.brain._ixn, None)
        brain = e.brain
        assert brain._g9_actors["ii.xor"].factory["units"]
        stale = _taught_pose(type("B", (), {"brain": brain.brain, "_g9_actors": {}})(), xor, SEED)
        with pytest.raises(PosedRefused, match="restored factory differs"):
            brain.grower.pose_taught(brain, xor, **stale)
        assert brain.grower.pose_taught(brain, xor, **_taught_pose(brain, xor, SEED)) is not None


def test_red_a_taught_refusal_not_rolled_back_voids_the_seed(root, monkeypatch):
    """T6c guard 2 (A+B): on the Brain's adapter a refused batch cannot be put back (rolled_back
    false), so the home is VOID for the seed and the driver stops; a planted mismatch trips it."""
    from snn_data_lake.growth import grower

    def planted(self, pid, seg, trial=()):  # only once a batch is in: the pose itself stays clean
        return "planted" if seg else None

    monkeypatch.setattr(grower.Grower, "_taught_mismatch", planted)
    with _taught(root, B=10_000, fresh_process=False) as e:
        e.make_learner()
        ledger = e.make_ledger(0)
        sitting = e.bind(e.brain.brain._ixn, gt.tp.PROBLEMS["ii.xor"], SEED)
        with pytest.raises(eg.EngineRefused, match="VOID seed"):
            e.runner(sitting, ledger)
    assert e.void["kind"] == grower.REFUSAL_KIND and e.void["rolled_back"] is False


# ---- generations that grow (`SharedPose`, `grow_stream`): bookkeeping on eight texts ----

GROW = {"exam": "exam.v1", "source": "column.v1"}


def _growing(root, monkeypatch, passes, **kw):
    from tests import test_g3_shared_home as g3

    g3._small(monkeypatch)
    g3._exams(monkeypatch, passes)
    kw = {"B": 10_000, "port": True, "fresh_process": False, **kw}
    return _engine(root, "CARRIED", bind=eg.SharedPose(**GROW), **kw)


def _ids():
    from tests.test_g3_shared_home import ONE, TWO

    return ONE, TWO


def _drop(e):
    """The process of this engine is gone."""
    if e.brain is not None:
        e.brain.close()
        e.brain = None


def _log(e, what):
    return [x for x in eg._stream_log(e.root / eg.GENERATIONS_FILE) if x["what"] == what]


def test_a_generation_grows_units_and_the_next_one_starts_with_them(root, monkeypatch):
    one, two = _ids()
    with _growing(root, monkeypatch, {one: 9, two: 9}) as e:
        rows = eg.grow_stream(e, [[one], [two]])
        assert [x["generation"] for x in _log(e, "start")] == [0, 1]
    first, second = rows
    assert first["carried"] == {} and all(r["solved"] for r in first["rows"] + second["rows"])
    assert first["rows"][0]["admitted"] == 9 == len(first["after"][one]["units"])
    assert (
        second["carried"] == first["after"]
    )  # solved, same units, same answers, after the restart
    assert len(first["after"][one]["answers"]) > 0
    assert second["after"][one] == first["after"][one]  # learning the second changed none of it
    assert len(second["after"][two]["units"]) == 9
    assert not set(second["after"][two]["units"]) & set(first["after"][one]["units"])
    assert [(r["starts"], r["reboot_same"]) for r in rows] == [(1, None), (1, True)]
    for r in first["rows"] + second["rows"]:
        assert r["ticks"] == r["taught"] == r["by_kind"]["teach"] > 0 and not r["censored"]
        assert r["given"] == r["taught"]  # no trial was dropped
    used = {"grown_segment_carry", "readout_return_path"}
    assert not used & set(first["receipt"]["not_on_path"])


def test_a_tuple_in_the_setting_is_the_same_stream_when_it_starts_again(root, monkeypatch):
    """Reviewer C: `block` is a tuple for `teach` and a list in the file. Any tuple shows it."""
    from snn_data_lake.instruments import shared_home as sh

    real = sh.teach
    monkeypatch.setattr(sh, "teach", lambda *a, a_pair=None, **k: real(*a, **k))
    monkeypatch.setitem(GROW, "a_pair", (1, 2))
    one, _ = _ids()
    with _growing(root, monkeypatch, {one: 9}) as e:
        rows = eg.grow_stream(e, [[one]])
    with _growing(root, monkeypatch, {one: 9}, resume=True) as e:
        assert eg.grow_stream(e, [[one]]) == rows


def test_a_stream_stopped_inside_a_problem_goes_on_with_it(root, monkeypatch):
    from tests import test_g3_shared_home as g3

    one, two = _ids()
    with _growing(root, monkeypatch, {one: 9, two: 9}) as e:
        with monkeypatch.context() as m, pytest.raises(g3.Stop):
            g3._stop(m, "before the exam", two, after=1)
            eg.grow_stream(e, [[one], [two]])
        _drop(e)
    path = e.root / eg.GENERATIONS_FILE
    before = path.read_text()
    path.write_text(before + '{"generation": 1, "torn')
    with _growing(root, monkeypatch, {one: 9, two: 9}, resume=True) as e:
        with pytest.raises(eg.EngineRefused, match="another stream"):
            eg.grow_stream(e, [[two], [one]])
        e._bind_arg.setting["seen"] = 5  # A and B have seen the stops: still the same stream
        rows = eg.grow_stream(e, [[one], [two]])
        e._bind_arg.setting.pop("seen")
    assert path.read_text().startswith(before) and len(rows) == 2
    assert len(e.receipts) == 1  # generation 0 was not run again
    row = rows[1]["rows"][0]
    assert row["solved"] and rows[1]["starts"] == 2 and rows[1]["reboot_same"] is None
    assert [x["seen"] for x in _log(e, "start")] == [0, 0, 5]
    assert row["taught"] == row["given"]  # the whole problem's, also those of the lost start


def test_a_stream_stopped_between_the_close_and_the_row_says_so(root, monkeypatch):
    one, two = _ids()
    with _growing(root, monkeypatch, {one: 9, two: 9}) as e:
        real = e._close_generation

        def stop(g):
            receipt = real(g)
            if g == 1:
                raise KeyboardInterrupt
            return receipt

        monkeypatch.setattr(e, "_close_generation", stop)
        with pytest.raises(KeyboardInterrupt):
            eg.grow_stream(e, [[one], [two]])
        _drop(e)
    with _growing(root, monkeypatch, {one: 9, two: 9}, resume=True) as e:
        rows = eg.grow_stream(e, [[one], [two]])
    assert rows[1]["starts"] == 2 and set(rows[1]["carried"]) == {one, two}
    assert rows[1]["rows"][0]["solved"] and rows[1]["rows"][0]["taught"] > 0  # not zero


@pytest.mark.parametrize("call, why", [(3, "did not carry"), (4, "did not stay")])
def test_red_a_brain_that_forgot_ends_its_stream_with_a_row(root, monkeypatch, call, why):
    """Another answer to one saved text is enough, with "solved" and the units as they were."""
    one, two = _ids()
    with _growing(root, monkeypatch, {one: 9, two: 9}) as e:
        real, calls = eg.grown, []

        def forgot(brain):
            calls.append(1)
            now = real(brain)
            if len(calls) == call:
                now[one]["answers"][0] = "another answer"
            return now

        monkeypatch.setattr(eg, "grown", forgot)
        with pytest.raises(eg.StreamEnded, match=why):
            eg.grow_stream(e, [[one], [two]])
        (ended,) = _log(e, "ended")
        assert ended["generation"] == 1 and one in ended["why"]
        _drop(e)
        with pytest.raises(eg.StreamEnded, match="is over"):
            eg.grow_stream(e, [[one], [two]])


def test_red_a_restart_that_changed_the_learner_ends_the_stream(root, monkeypatch):
    one, two = _ids()
    with _growing(root, monkeypatch, {one: 9, two: 9}) as e:
        real = e._boot

        def moved(g):
            ixn = real(g)
            if g == 1:
                e.boot_digest = "another learner"
            return ixn

        monkeypatch.setattr(e, "_boot", moved)
        with pytest.raises(eg.StreamEnded, match="changed the learner"):
            eg.grow_stream(e, [[one], [two]])


def test_red_a_fresh_process_that_reads_another_brain_ends_the_stream(root, monkeypatch):
    """Found at the close: a run that goes on may not turn it into a normal row (E, 2026-12-28)."""
    one, two = _ids()
    stream = [[one], [two]]
    with _growing(root, monkeypatch, {one: 9, two: 9}, fresh_process=True) as e:
        child = {"learner": "another learner", "posed": "", "fault": None, "crossing": {}}
        monkeypatch.setattr(eg, "fresh_process_read", lambda *a, **k: child)
        monkeypatch.setattr(eg, "void_on_crossing_facts", lambda *a: None)
        with pytest.raises(eg.StreamEnded, match="fresh process differs"):
            eg.grow_stream(e, stream)
        assert len(_log(e, "ended")) == 1 and not _log(e, "row")
    with _growing(root, monkeypatch, {one: 9, two: 9}, fresh_process=True, resume=True) as e:
        with pytest.raises(eg.StreamEnded, match="is over"):
            eg.grow_stream(e, stream)


def test_red_a_stream_goes_on_with_its_own_ticks_only(root, monkeypatch):
    one, two = _ids()
    with _growing(root, monkeypatch, {one: 9, two: 9}) as e:
        eg.grow_stream(e, [[one]])
    with _growing(root, monkeypatch, {one: 9, two: 9}, resume=True, B=20_000) as e:
        with pytest.raises(eg.EngineRefused, match="another stream"):
            eg.grow_stream(e, [[one]])


def test_red_a_lost_brain_is_taught_no_further_problem(root, monkeypatch):
    from snn_data_lake.instruments import shared_home as sh

    one, two = _ids()
    with _growing(root, monkeypatch, {one: 9, two: 9}) as e:
        real, asked = sh.outcome, []

        def lost(brain, pid):
            asked.append(pid)
            return {**real(brain, pid), "result": sh.BRAIN_LOST}

        monkeypatch.setattr(sh, "outcome", lost)
        with pytest.raises(eg.StreamEnded, match="brain lost"):
            eg.grow_stream(e, [[one, two]])
        assert asked == [one] and len(_log(e, "ended")) == 1


def test_red_a_refusal_that_was_not_rolled_back_voids_a_shared_stream(root, monkeypatch):
    """T6c, as `_run_taught` reads it (reviewer C, 2026-12-29): the stream ends with that name."""
    from snn_data_lake.growth import grower

    one, two = _ids()
    monkeypatch.setattr(
        grower.Grower,
        "_taught_mismatch",
        lambda self, pid, seg, trial=(): "planted" if pid == one and seg else None,
    )
    with _growing(root, monkeypatch, {one: 9, two: 9}) as e:
        with pytest.raises(eg.StreamEnded, match="VOID seed .*not rolled back"):
            eg.grow_stream(e, [[one], [two]])
        assert e.void["rolled_back"] is False and _log(e, "row") == []
        (ended,) = _log(e, "ended")
        assert ended["why"].startswith("VOID seed")


def test_red_a_grown_home_without_its_stream_is_not_started_from_zero(root, monkeypatch):
    one, two = _ids()
    with _growing(root, monkeypatch, {one: 9, two: 9}) as e:
        eg.grow_stream(e, [[one]])
    (e.root / eg.GENERATIONS_FILE).unlink()
    with _growing(root, monkeypatch, {one: 9, two: 9}, resume=True) as e:
        with pytest.raises(eg.EngineRefused, match="names no stream"):
            eg.grow_stream(e, [[one]])


def test_red_shared_generations_refuse_what_they_cannot_do(root, monkeypatch):
    from pathlib import Path

    one, _ = _ids()
    root = Path(root)
    with pytest.raises(eg.EngineRefused, match="port=True"):
        _engine(root / "a", "CARRIED", bind=eg.SharedPose(**GROW))
    with pytest.raises(eg.EngineRefused, match="CARRIED"):
        _engine(root / "b", "AMNESIC", bind=eg.SharedPose(**GROW), port=True)
    with _growing(root / "c", monkeypatch, {one: 9}, B=100) as e:
        for bad in ([["ii.xor"]], [[one], [one]], [[one], []]):
            with pytest.raises(eg.EngineRefused, match="names each gs. problem once"):
                eg.grow_stream(e, bad)
        with pytest.raises(eg.EngineRefused, match="does not cover its whole allowance"):
            eg.grow_stream(e, [[one]])
        with pytest.raises(eg.EngineRefused, match="no fork"):
            e.fork_generation(root, None, [])
