"""G10 N40 (prereg sec 29, 2026-12-15): the cap4d TRAIN pose on a port-on carried home, end to end
on throwaway homes. Reds T1 (golden, first pose and re-pose), T2 (K nowhere on disk or in a
row), T4 (B5: the founder admits, the home restarts, a second TRAIN bind joins and reads the
founder's units), T7 (a crash leaves the run seed VOID: K is never re-drawn nor replayed) and
the driver's NO CARRY SUBSTRATE check. T3 (another rate at the join) waits on G3's rate-lever
build (PR 102 design f2f973f50). The boot seed is G3's G10_SEED; the run seeds are fixture
values, never claimed."""

import json
from pathlib import Path

import pytest
from test_g3_n39_seed_block import G10_SEED
from test_g3_served_sitting import _opened

from snn_data_lake.instruments import engine_generation as eg
from snn_data_lake.instruments import g10_engine_binder as gb

FOUNDER, SECOND = "gen.cap4d.v1.w0.i0", "gen.cap4d.v1.w0.i10"
CLAIM = (9500, 9614)


@pytest.fixture
def root():
    from snn_data_lake.substrate import home as H

    with H.throwaway_home() as d:
        yield Path(d)


def _engine(root, ra, port=True, **extra):
    kw = {"B": 400, "G": 100, "teach_ticks": 1, "wake_ticks": 3, "sleep_ticks": 3, **extra}
    return eg.carried_lake_engine(
        root,
        G10_SEED,
        "CARRIED",
        bind=eg.TaughtPose(gb.train_pose(ra)),
        fresh_process=False,
        port=port,
        **kw,
    )


def _pose_spy(monkeypatch):
    from snn_data_lake.growth.grower import Grower

    seen = []
    real = Grower.pose_taught

    def pose(self, owner, problem, **kw):
        seen.append((problem.id, kw))
        return real(self, owner, problem, **kw)

    monkeypatch.setattr(Grower, "pose_taught", pose)
    return seen


def _train(e, pid, g):
    ixn = e.make_learner()
    return e.runner(e.bind(ixn, e.problem_for(pid), e.seed), e.make_ledger(g))


def _digest(kw):
    """sha256 of a pose dict (its admission closure apart), every value in it."""
    import hashlib

    body = {k: v for k, v in kw.items() if k != "admission"}
    return hashlib.sha256(json.dumps(body, sort_keys=True, default=repr).encode()).hexdigest()


T1_GOLDEN = "f1a3207f00affd567d06d2d313980572ce4f63934b7cdcc6710aa4a4100127ad"  # cloud 3.15t, 1215


def test_t1_t4_the_train_pose_golden_and_a_second_bind_joins_after_a_restart(
    root, tmp_path, monkeypatch
):
    from snn_data_lake.growth import grower as gr
    from snn_data_lake.growth import growth_loop as gl
    from snn_data_lake.growth.placement import DENSITY_ASSUMED_PER_MM2
    from snn_data_lake.readout import _IXN_INTENTS
    from snn_data_lake.readout import posed_problem as pp

    _opened(monkeypatch)
    ra = gb.RunAdmission(880_201, CLAIM, tmp_path / "run.log")
    adms = []
    real_adm = gl.make_admission

    def adm(**kw):
        adms.append(kw)
        return real_adm(**kw)

    monkeypatch.setattr(gl, "make_admission", adm)
    seen = _pose_spy(monkeypatch)
    with _engine(root, ra) as e:
        row = _train(e, FOUNDER, 0)
        founder = e.brain._g9_actors[FOUNDER]
        units = {u.unit_id for u in founder.population.units}
        assert row["refused"] is None and row["admitted"] > 0 and units
        assert gb.carry_substrate(e.brain, FOUNDER)
        e.finish()
        ixn = e.make_learner()  # the restart: a fresh boot on the same carried home
        problem = e.problem_for(FOUNDER)
        schedule = tuple(
            tuple(tuple(x) for x in ep) for ep in problem.teach_epochs(G10_SEED, gb.TRAIN_EPOCHS)
        )
        m_r = gb.pose_m_r(e.brain, list(_IXN_INTENTS), G10_SEED)
        again = gb.train_pose(ra)(e.brain, problem, e.seed)  # T1 re-pose: the restored factory
        restored = e.brain._g9_actors[FOUNDER].factory
        assert again["factory"] == restored and again["factory"] is not restored
        row2 = e.runner(e.bind(ixn, e.problem_for(SECOND), e.seed), e.make_ledger(1))
        a, b = e.brain._g9_actors[FOUNDER], e.brain._g9_actors[SECOND]
        # T4 (B5), UNSOLVED founder only: gate 10 refuses carry from a SOLVED earlier id (G3 1215)
        assert row2["refused"] is None  # flat-first lets a second positive-spend id grow
        assert a.population is b.population and units <= {u.unit_id for u in b.population.units}
        e.finish()
    # T1: every value of the first pose (N40.1), then the whole dict against its golden
    pid, kw = seen[0]
    f = kw["factory"]
    assert pid == FOUNDER and kw["teach_schedule"] == schedule
    assert (f["arm"], f["units"], f["t_post_g"], f["seed"]) == ("RSTDP_D", [], 15.0, G10_SEED)
    assert (f["teach_cap"], f["m_r"]) == (pp.teach_cap_for(FOUNDER, G10_SEED), m_r)
    assert f["reader_teach"] == pp.READER_TEACH_RULE
    assert f["reader_band"] == {
        "form": pp.READER_BAND_FORM,
        "w_max": pp.canonical_out_w_max(len(_IXN_INTENTS), G10_SEED),
    }
    assert (kw["unit_arm"], kw["k"]) == (gb.SERVED_UNIT_ARM, gb.SERVED_K)
    assert (kw["diagnosis"], kw["epochs"], kw["allowed_block"]) == (False, 1, gl.G10_RUN_BLOCK)
    assert len(kw["projections"]) == 135  # N39.1 item 4's table, as on the served pose
    assert all(w["weight"] == 0.0 for p in kw["projections"].values() for w in p["return"])
    site = dict(
        site=gr.PERCEPT_SITE,
        centre_um=gr.PERCEPT_CENTRE_UM,
        density_per_mm2=DENSITY_ASSUMED_PER_MM2,
    )
    first, repose, second = adms
    assert first == dict(site, seed=gb.admission_seed(ra.key, FOUNDER, CLAIM), **_ledger(first))
    led = "per_problem_ledger"
    assert {k: v for k, v in repose.items() if k != led} == {
        k: v for k, v in first.items() if k != led
    }  # the re-pose draws the same admission, on the restarted home's own ledger
    assert second["seed"] == gb.admission_seed(ra.key, SECOND, CLAIM)
    assert {k: v for k, v in again.items() if k not in ("factory", "admission")} == {
        k: v for k, v in kw.items() if k not in ("factory", "admission")
    }
    assert seen[-1][0] == SECOND
    assert _digest(kw) == T1_GOLDEN, _digest(kw)


def _ledger(adm):
    led = adm["per_problem_ledger"]
    assert led is not None  # B4: the problem's own batch ordinal on the grower's ledger
    return {"per_problem_ledger": led}


def _forms(key):
    import base64

    return (
        key,
        key.hex().encode(),
        key.hex().upper().encode(),
        repr(key).encode(),
        base64.b64encode(key),
        repr(list(key)).encode(),
    )


def test_t2_k_is_in_no_file_of_the_home_and_no_row(root, tmp_path, monkeypatch):
    _opened(monkeypatch)
    ra = gb.RunAdmission(880_202, CLAIM, tmp_path / "run.log")
    with _engine(root, ra) as e:
        row = _train(e, FOUNDER, 0)
        e.finish()
    text = json.dumps(row, default=repr).encode()
    for form in _forms(ra.key):
        assert form not in text
        for path in root.rglob("*"):
            if path.is_file():
                assert form not in path.read_bytes(), path


def test_t7_a_crash_after_the_train_pose_admitted_leaves_the_run_seed_void(
    root, tmp_path, monkeypatch
):
    from snn_data_lake.growth.grower import Grower

    _opened(monkeypatch)
    log = tmp_path / "run.log"
    ra = gb.RunAdmission(880_203, CLAIM, log)
    real = Grower.pose_taught

    def crash(self, owner, problem, **kw):
        loop = real(self, owner, problem, **kw)
        loop.run()  # the pose has run and admitted: the crash comes mid-TRAIN
        raise RuntimeError("driver crash")

    monkeypatch.setattr(Grower, "pose_taught", crash)
    with _engine(root, ra) as e:
        with pytest.raises(RuntimeError, match="driver crash"):
            _train(e, FOUNDER, 0)
        assert e.brain._g9_actors[FOUNDER].population.units  # it did admit before the crash
    assert not ra.stored and not list(tmp_path.glob("**/admission_key.*"))
    with pytest.raises(gb.BinderRefused, match="never re-drawn"):
        gb.RunAdmission(880_203, CLAIM, log)
    with pytest.raises(FileNotFoundError):  # K was never stored: no replay
        gb.RunAdmission.replay(tmp_path / "store", 880_203, log)


def test_a_train_pose_on_a_port_off_home_refuses(root, tmp_path, monkeypatch):
    _opened(monkeypatch)
    ra = gb.RunAdmission(880_204, CLAIM, tmp_path / "run.log")
    with _engine(root, ra, port=False) as e:
        with pytest.raises(gb.BinderRefused, match="port-on home only"):
            _train(e, FOUNDER, 0)
        e.finish()


EXAM = "gen.cap4d.v1.w200.i9"  # a stream world: `pg.parse` takes no other as an EXAM id
INITIAL = {gb.RATE: 0.1, "selfbuild.select_lr": 0.02, "selfbuild.step_size": 0.05}


def _ranges(monkeypatch):
    from snn_data_lake.infra import brain_native_selfbuild as sb
    from snn_data_lake.instruments import g10_arms as ga

    for k, v in ga.FIXTURE_RANGES.items():  # the binder tests' fixture ranges
        monkeypatch.setitem(sb._SETTINGS, k, v)
    _opened(monkeypatch)
    monkeypatch.setattr(gb, "T6B_SHOWN", True)


def _binder(e, ra, tmp_path, train=(FOUNDER,), initial=INITIAL):
    args = (e, tmp_path / "scores", "LOOP:t", lambda g: list(train), lambda g: [EXAM])
    return gb.EngineBinder(*args, lambda g: [EXAM], 40, initial, **ra.binder_kw())


def test_no_carry_substrate_is_a_seed_outcome_before_any_sitting_never_a_void(
    root, tmp_path, monkeypatch
):
    _ranges(monkeypatch)
    ra = gb.RunAdmission(880_205, CLAIM, tmp_path / "run.log")
    monkeypatch.setattr(gb, "carry_substrate", lambda brain, problem: False)
    with _engine(root, ra, settings=dict(INITIAL), apply_settings=gb.HOOK) as e:
        b = _binder(e, ra, tmp_path)
        with pytest.raises(gb.NoCarrySubstrate, match="NO CARRY SUBSTRATE") as why:
            b.begin(INITIAL, 0)
        assert not isinstance(why.value, gb.BinderRefused)  # no `except BinderRefused` voids it
        assert b.void is None and b.outcome.startswith("NO CARRY SUBSTRATE")
        assert b.training[0]["problem"] == FOUNDER and b.sittings == []  # before the EXAM
        for call in (lambda: b.begin(INITIAL, 1), lambda: b.cost(INITIAL, 0)):
            with pytest.raises(gb.NoCarrySubstrate):
                call()


def test_a_finish_fault_after_no_carry_substrate_is_a_seed_void_not_the_outcome(
    root, tmp_path, monkeypatch
):
    """Reviewer D (2026-12-21): finish runs first; a planted finish fault reads SEED VOID,
    never masked as NO CARRY SUBSTRATE."""
    _ranges(monkeypatch)
    ra = gb.RunAdmission(880_208, CLAIM, tmp_path / "run.log")
    monkeypatch.setattr(gb, "carry_substrate", lambda brain, problem: False)
    with _engine(root, ra, settings=dict(INITIAL), apply_settings=gb.HOOK) as e:
        b = _binder(e, ra, tmp_path)
        real_finish = e.finish

        def faulty():
            real_finish()
            raise OSError("planted finish fault")

        monkeypatch.setattr(e, "finish", faulty)
        with pytest.raises(gb.BinderRefused, match="SEED VOID: generation 0 finish faulted") as why:
            b.begin(INITIAL, 0)
        assert not isinstance(why.value, gb.NoCarrySubstrate)
        assert b.outcome is None and b.void.startswith("SEED VOID")
        with pytest.raises(gb.BinderRefused):
            b.begin(INITIAL, 1)
        monkeypatch.setattr(e, "finish", real_finish)  # the context's own close finishes clean


def test_the_rate_is_frozen_before_any_train_bind_and_before_any_fork(root, tmp_path, monkeypatch):
    _ranges(monkeypatch)
    ra = gb.RunAdmission(880_206, CLAIM, tmp_path / "run.log")
    other = dict(INITIAL, **{gb.RATE: 0.2})
    with _engine(root, ra, settings=dict(INITIAL), apply_settings=gb.HOOK) as e:
        b = _binder(e, ra, tmp_path)
        with pytest.raises(gb.BinderRefused, match="SEED VOID: N40: the rate is frozen"):
            b.begin(other, 0)
        assert b.training == [] and b.void.startswith("SEED VOID")
        b.void = None  # the fork half of the red, on the same binder
        monkeypatch.setattr(gb, "carry_substrate", lambda brain, problem: True)
        monkeypatch.setattr(b, "_sit_exam", lambda g, values: [])
        b.begin(INITIAL, 0)
        monkeypatch.setattr(e, "keep", lambda *a, **k: pytest.fail("a fork ran"))
        with pytest.raises(gb.BinderRefused, match="SEED VOID: N40: the rate is frozen"):
            b.keep(INITIAL, other, 0)
        assert b.forks == []


def test_a_served_binder_needs_a_float_starting_rate_one_founder_and_the_n40_pose(
    root, tmp_path, monkeypatch
):
    _ranges(monkeypatch)
    ra = gb.RunAdmission(880_207, CLAIM, tmp_path / "run.log")
    with _engine(root, ra, settings=dict(INITIAL), apply_settings=gb.HOOK) as e:
        with pytest.raises(gb.BinderRefused, match="float"):
            _binder(e, ra, tmp_path, initial=dict(INITIAL, **{gb.RATE: 1}))
        b = _binder(e, ra, tmp_path, train=(FOUNDER, "gen.cap4d.v1.w1.i0"))
        with pytest.raises(gb.BinderRefused, match="ONE TRAIN id"):
            b.begin(INITIAL, 0)
        e._bind_arg = eg.TaughtPose(lambda brain, problem, seed: {})  # no n40_train marker
        b = _binder(e, ra, tmp_path)
        with pytest.raises(gb.BinderRefused, match="only under train_pose"):
            b.begin(INITIAL, 0)


def test_n43_train_rows_carry_taught_and_the_lake_counted_units(root, tmp_path, monkeypatch):
    """N43.2 item 4 (2026-12-21): the yoke reads a TRAIN row's `taught` (episodes actually taught)
    and its lake-counted `units_admitted`, written by the binder's TRAIN loop after the runner. The
    lake must hold the founder's births when the count is taken (not only after close)."""
    from snn_data_lake.growth.grower import TAUGHT_BIRTH_FIELDS

    _ranges(monkeypatch)
    ra = gb.RunAdmission(880_206, CLAIM, tmp_path / "run.log")
    monkeypatch.setattr(gb, "carry_substrate", lambda brain, problem: False)
    with _engine(root, ra, settings=dict(INITIAL), apply_settings=gb.HOOK) as e:
        b = _binder(e, ra, tmp_path)
        with pytest.raises(gb.NoCarrySubstrate):
            b.begin(INITIAL, 0)
        (row,) = b.training
        assert type(row["taught"]) is int and row["taught"] >= 0
        assert type(row["units_admitted"]) is int and row["units_admitted"] >= 0
        _, events = gb._lake_rows(e.home(0), FOUNDER)
        born = {
            r["unit_id"]
            for r in events
            if r.get("kind") == "unit"
            and r.get("problem_id") == FOUNDER
            and all(f in r for f in TAUGHT_BIRTH_FIELDS)
        }
        assert row["units_admitted"] + row["units_unmatched"] == len(born)
        if row["admitted"] > 0:  # net in-process growth must already be in the lake at count time
            assert row["units_admitted"] + row["units_unmatched"] > 0


def test_red_13a_twin_yoke_reads_the_binders_real_train_rows_not_void(root, tmp_path, monkeypatch):
    """N43.2 item 4 end to end (the loss the PR 103-head merge into PR 148 caused): 13a's twin
    generation reads its yoke source from the binder's own TRAIN rows, as the binder writes them
    (`taught` and the lake-counted `units_admitted`), through `twin_yoke`; it reads YOKED, never
    "yoke source missing"."""
    _ranges(monkeypatch)
    ra = gb.RunAdmission(880_210, CLAIM, tmp_path / "run.log")
    monkeypatch.setattr(gb, "carry_substrate", lambda brain, problem: False)
    with _engine(root, ra, settings=dict(INITIAL), apply_settings=gb.HOOK) as e:
        b = _binder(e, ra, tmp_path)
        with pytest.raises(gb.NoCarrySubstrate):
            b.begin(INITIAL, 0)
    got = gb.twin_yoke(b.training, 0, [FOUNDER])
    assert got["status"] == "YOKED", got
    (row,) = b.training
    assert got["yoke"] == [
        {"problem": FOUNDER, "taught": row["taught"], "units": row["units_admitted"]}
    ]


def test_the_arms_of_one_seed_hold_one_generation_0_population_digest(tmp_path, monkeypatch):
    """Engine thread ask (d), 2026-12-21: two arms of one run seed close generation 0 on equal
    founder populations (equal `gen0_population_digest`); a planted extra unit changes it."""
    from snn_data_lake.substrate import home as H

    _ranges(monkeypatch)
    ra = gb.RunAdmission(880_209, CLAIM, tmp_path / "run.log")
    digests, states = [], []
    for arm in ("a", "b"):
        with H.throwaway_home() as d:
            with _engine(Path(d), ra, settings=dict(INITIAL), apply_settings=gb.HOOK) as e:
                b = _binder(e, ra, tmp_path / arm)
                monkeypatch.setattr(b, "_sit_exam", lambda g, values: [])
                real_finish = e.finish

                def finish(real_finish=real_finish, e=e):
                    if e.brain is not None:  # the context's own close finishes a closed brain
                        states.append(e.brain._g9_actors[FOUNDER].population.state())
                    real_finish()

                monkeypatch.setattr(e, "finish", finish)
                assert b.gen0_population_digest is None and b.n40_path is None
                b.begin(INITIAL, 0)
                assert b.n40_path is True
                monkeypatch.setattr(e, "finish", real_finish)
                digests.append(b.gen0_population_digest)
    assert len(digests[0]) == 64 and digests[0] == digests[1]
    assert gb.population_digest(states[0]) == digests[0]
    planted = json.loads(json.dumps(states[0]))
    top = max(u["unit_id"] for u in planted["units"])
    planted["units"].append(dict(planted["units"][0], unit_id=top + 1))
    assert gb.population_digest(planted) != digests[0]


def test_13c_one_twin_generation_is_yoked_shuffled_and_priced_without_a_score(
    root, tmp_path, monkeypatch
):
    """13a on the real pose: FROZEN's generation 0 closes, then the twin runs on a home of its own:
    at most FROZEN's lessons and units, one shuffled label per text in every epoch, only seconds."""
    from snn_data_lake.substrate import home as H

    _ranges(monkeypatch)
    ra = gb.RunAdmission(880_211, CLAIM, tmp_path / "run.log")
    seen = _pose_spy(monkeypatch)
    frozen = []
    for arm in ("FROZEN", "TWIN"):
        with H.throwaway_home() as d:
            with _engine(Path(d), ra, settings=dict(INITIAL), apply_settings=gb.HOOK) as e:
                b = _binder(e, ra, tmp_path / arm)
                if arm == "FROZEN":
                    monkeypatch.setattr(b, "_sit_exam", lambda g, values: [])
                    b.begin(INITIAL, 0)
                    frozen = b.training
                else:
                    got = b.twin_price(frozen)
                    with pytest.raises(gb.BinderRefused, match="home of its own"):
                        b.twin_price(frozen)
                    assert b.sittings == [] and b.void is None
                    born = gb.grown_units(e.home(0))
    assert got["status"] == "PRICED" and got["wall_s"] > 0 and got["cpu_s"] > 0
    (row,), (yoke,) = got["rows"], got["yoke"]
    assert row["taught"] == yoke["taught"] == frozen[0]["taught"] > 0
    assert 0 < row["units_admitted"] <= yoke["units"] == frozen[0]["units_admitted"]
    assert len(born) == row["units_admitted"]
    (_, true), (_, twin) = seen
    labels = twin["twin"]["labels"]
    assert len(twin["teach_schedule"]) * len(labels) == yoke["taught"]
    for mine, theirs in zip(twin["teach_schedule"], true["teach_schedule"], strict=False):
        assert [ep[-1].text for ep in mine] == [ep[-1].text for ep in theirs]
        assert all(ep[-1].label == labels[ep[-1].text] for ep in mine)
    was = {ep[-1].text: ep[-1].label for ep in true["teach_schedule"][0]}
    assert sorted(labels.values()) == sorted(was.values())


def test_red_13c_a_twin_without_its_yoke_is_not_priced(root, tmp_path, monkeypatch):
    _ranges(monkeypatch)
    ra = gb.RunAdmission(880_212, CLAIM, tmp_path / "run.log")
    with _engine(root, ra, settings=dict(INITIAL), apply_settings=gb.HOOK) as e:
        got = _binder(e, ra, tmp_path).twin_price([])
        assert got["status"] == "NOT RECORDED" and "yoke source missing" in got["why"]
        pose = gb.twin_pose(
            lambda *a: {"teach_schedule": (("x", "y"),)}, 0, [{"problem": "p", "taught": 3}]
        )
        with pytest.raises(gb.BinderRefused, match="no whole epochs"):
            pose(None, type("P", (), {"id": "p"}), 1)


def test_13b_a_new_problem_grows_beside_two_silenced_ones(root, tmp_path, monkeypatch):
    """Reviewer C: an admission compares each older actor's own rows with the shared population."""
    _opened(monkeypatch)
    ra = gb.RunAdmission(880_201, CLAIM, tmp_path / "run.log")
    with _engine(root, ra) as e:
        for g, p in enumerate((FOUNDER, SECOND)):
            _train(e, p, g)
            gb.carry_substrate(e.brain, p)
            e.finish()
        ixn = e.make_learner()
        ids = sorted(u.unit_id for u in e.brain._g9_population.units)
        eg.silence_carried(e.brain, ids)
        third = e.problem_for("gen.cap4d.v1.w0.i20")
        row = e.runner(e.bind(ixn, third, e.seed), e.make_ledger(2))
        assert row["refused"] is None and row["admitted"] > 0
        off = [u.unit_id for u in e.brain._g9_population.units if not u.active]
        assert sorted(off) == ids  # the carried ones, and no new one
        e.finish()


def test_13c_the_silenced_sitting_keeps_seconds_and_drops_its_row(root, tmp_path, monkeypatch):
    """The binder's half: the ids come from the closed home's lake, the row is dropped."""
    _ranges(monkeypatch)
    ra = gb.RunAdmission(880_213, CLAIM, tmp_path / "run.log")
    with _engine(root, ra, settings=dict(INITIAL), apply_settings=gb.HOOK) as e:
        b = _binder(e, ra, tmp_path)
        with pytest.raises(gb.BinderRefused, match="has closed"):
            b.silenced_price()
        monkeypatch.setattr(
            b,
            "_sit_exam",
            lambda g, values: [{"trained_under": dict(values), "wall_s": 3.0, "cpu_s": 2.5}],
        )
        b.begin(INITIAL, 0)
        asked = []

        def sit(role, g, problem, copy, settings, raw=None, silenced=None):
            asked.append((role, g, problem, silenced))
            raw.update(returncode=0, stderr=eg.RECEIPT_PREFIX + "{}")
            b.sittings.append({"presentations": 7})
            b.growth_evals["selection"] += 5
            return {"wall_s": 2.0, "cpu_s": 1.5, "presentations": 7, "solved": True}

        monkeypatch.setattr(b, "_sit", sit)
        got = b.silenced_price()
        ids = gb.grown_units(e.home(0))
    assert asked == [("silenced", 0, EXAM, ids)] and ids
    assert got == {
        "status": "PRICED", "wall_s": 2.0, "cpu_s": 1.5, "generation": 0, "units": len(ids),
        "ordinary": {"wall_s": 3.0, "cpu_s": 2.5},
    }  # fmt: skip
    assert b.sittings == [] and b.growth_evals["selection"] == 0
