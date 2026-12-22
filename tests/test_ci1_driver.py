"""CI1 PREREG v6 (frozen sha256 1ee6d48e...d408): the per-task driver runs tasks 1 and 2 of
E_SCOPED and task 2 of R on one home each, reopening per task. Synthetic SHD-shaped data
(10-frame recordings, raw spike counts), seed 741_001; no SHD file is read."""

import os
import shutil

import numpy as np
import pytest

from snn_data_lake.instruments import ci1_driver as cd
from snn_data_lake.instruments import ci1_stream as cs

SEED = 741_001
N = 240


def _data():
    rng = np.random.default_rng(0)
    labels = rng.integers(0, 20, N)
    speakers = rng.choice([0, 1, 2, 10, 11], N)
    group = 700 // 20

    def frames_of(r):
        g = np.random.default_rng(1000 + int(r))
        f = g.poisson(0.05, (10, 700)).astype(float)
        c = int(labels[r])
        f[:, c * group : (c + 1) * group] += g.poisson(2.0, (10, group))  # class-coded, counts > 1
        return f

    return labels, speakers, frames_of


@pytest.fixture
def home(tmp_path, monkeypatch):
    monkeypatch.setenv("NORD_HOME", str(tmp_path))
    for var in ("SNN_EPROP_CKPT", "SNN_PERCEPTION_PACK", "SNN_EPROP_AUDIO_CKPT", "SNN_SHD_PACK"):
        monkeypatch.setenv(var, os.path.join(str(tmp_path), "absent"))
    return tmp_path


def test_two_tasks_of_e_scoped_reopen_on_one_home(home):
    labels, speakers, frames_of = _data()
    dev = cs.dev_recordings(speakers)[:20]
    out1 = cd.run_task(
        SEED,
        "E_SCOPED",
        1,
        frames_of=frames_of,
        labels=labels,
        speakers=speakers,
        dev=dev,
        max_recordings=8,
    )
    out2 = cd.run_task(
        SEED,
        "E_SCOPED",
        2,
        frames_of=frames_of,
        labels=labels,
        speakers=speakers,
        dev=dev,
        max_recordings=8,
    )
    for out in (out1, out2):
        assert out["fed"] == 80 and out["refits"] >= 1
        assert out["ledger_inputs"] > 0, "the ledger must see the wake-path observes (non-vacuous)"
        assert out["reach"]["ok"] and out["reach"]["P"] > 0, out[
            "reach"
        ]  # KT advances T_in per percept
        assert not any(out["violations"].values()), out["violations"]
        assert "all" in out["accuracy"]


def test_r_replays_past_classes_without_a_violation(home):
    labels, speakers, frames_of = _data()
    dev = cs.dev_recordings(speakers)[:10]
    kw = dict(
        frames_of=frames_of, labels=labels, speakers=speakers, l_peak=8, dev=dev, max_recordings=8
    )
    cd.run_task(SEED, "R", 1, **kw)
    from snn_data_lake.substrate.home import load_state

    store = load_state(cd.REPLAY_STATE)  # the store is IN the lake: raw frames, v1 codec
    assert store and {e["label"] for e in store} == set(cs.task_classes(SEED, 1))
    assert all(e["frames"][0].startswith("v1:") for e in store)
    out = cd.run_task(SEED, "R", 2, **kw)
    assert out["n_replay"] > 0, out
    assert out["fed"] == 80 and not any(out["violations"].values()), out["violations"]


def _stub_phi_into_grower(monkeypatch):
    """The planted red: the pool's state leaks into the grower's features (what v1 does NOT do)."""
    from snn_data_lake.growth.neurogenesis_engine import NeurogenesisSelfImprove

    real = NeurogenesisSelfImprove.observe

    def leaky(self, features, category, origin="live"):
        pool = self._ci1_brain.reservoir
        f = list(features)
        f[0] += float(sum(map(float, pool.v[:4])))
        return real(self, f, category, origin)

    monkeypatch.setattr(NeurogenesisSelfImprove, "observe", leaky)
    from snn_data_lake.engine import brain as brain_mod

    real_init = brain_mod.Brain.__init__

    def init(self, *a, **k):
        real_init(self, *a, **k)
        if self.neuro is not None:
            self.neuro._ci1_brain = self

    monkeypatch.setattr(brain_mod.Brain, "__init__", init)


@pytest.mark.parametrize("planted", [False, True])
def test_invariance_record_restored_vs_reset_pool(tmp_path, monkeypatch, planted):
    for var in ("SNN_EPROP_CKPT", "SNN_PERCEPTION_PACK", "SNN_EPROP_AUDIO_CKPT", "SNN_SHD_PACK"):
        monkeypatch.setenv(var, os.path.join(str(tmp_path), "absent"))
    if planted:
        _stub_phi_into_grower(monkeypatch)
    labels, speakers, frames_of = _data()
    kw = dict(
        homes=(tmp_path / "a", tmp_path / "b"),
        set_home=lambda h: monkeypatch.setenv("NORD_HOME", str(h)),
        frames_of=frames_of,
        labels=labels,
        speakers=speakers,
        dev=cs.dev_recordings(speakers)[:20],
        max_recordings=8,
    )
    if planted:  # phi stubbed into the grower input is caught first by 2.16 (R-FEAT)
        with pytest.raises(ValueError, match="R-FEAT"):
            cd.invariance_record(SEED, "E_SCOPED", (1, 2), **kw)
        from snn_data_lake.instruments import ci1_eval  # then the record itself must still see it

        monkeypatch.setattr(ci1_eval, "feature_equality", lambda *a: True)
        kw["homes"] = (tmp_path / "c", tmp_path / "d")
    out = cd.invariance_record(
        SEED,
        "E_SCOPED",
        (1, 2),
        homes=(tmp_path / "a", tmp_path / "b"),
        set_home=lambda h: monkeypatch.setenv("NORD_HOME", str(h)),
        frames_of=frames_of,
        labels=labels,
        speakers=speakers,
        dev=cs.dev_recordings(speakers)[:20],
        max_recordings=8,
    )
    assert out["equal"] is (not planted), out


def test_planted_red_an_uncounted_kernel_tick_voids_the_task(home, monkeypatch):
    """J5: an uncounted pool step fails the reach count (the check is not true by construction)."""
    from snn_data_lake.instruments import ci1_eval

    real = ci1_eval.accuracy

    def leaky(brain, *a, **k):
        brain.reservoir.step(np.zeros(brain.reservoir.n))  # an uncounted kernel tick
        return real(brain, *a, **k)

    monkeypatch.setattr(ci1_eval, "accuracy", leaky)
    labels, speakers, frames_of = _data()
    with pytest.raises(ValueError, match="VOID: eval reach"):
        cd.run_task(
            SEED,
            "E_SCOPED",
            1,
            frames_of=frames_of,
            labels=labels,
            speakers=speakers,
            dev=cs.dev_recordings(speakers)[:5],
            max_recordings=4,
        )


def test_r_schedule_is_seeded_class_balanced_and_counts_are_reported():
    labels = {r: r % 4 for r in range(200)}
    live = list(range(100))
    store = [(r, labels[r]) for r in range(100, 200)]
    out = cd.schedule("R", live, labels, store, 742_000, 3)
    replay = [x for x in out if x[2] == "replay"]
    kept = [x for x in out if x[2] == "live"]
    assert len(out) == len(live) and len(replay) == 50 and len(kept) == 50
    assert {c: sum(1 for x in replay if x[1] == c) for c in range(4)} == {
        0: 13,
        1: 13,
        2: 12,
        3: 12,
    }
    assert sorted({x[1] for x in kept}) == [0, 1, 2, 3]
    assert out == cd.schedule("R", live, labels, store, 742_000, 3)
    assert out != cd.schedule("R", live, labels, store, 742_001, 3)


def test_planted_red_a_substituted_frame_is_caught_at_site_i(home, monkeypatch):
    """B J1(2): the grower must observe exactly the frame the harness fed, with its label."""
    from snn_data_lake.engine import brain as brain_mod

    real = brain_mod.Brain._wake_tick

    def swap(self, *a, **k):
        g = self.grower
        orig = g.observe
        g.observe = lambda f, c, origin="live": orig([0.5] * len(f), c, origin)
        try:
            return real(self, *a, **k)
        finally:
            g.observe = orig

    monkeypatch.setattr(brain_mod.Brain, "_wake_tick", swap)
    labels, speakers, frames_of = _data()
    out = cd.run_task(
        SEED,
        "E_SCOPED",
        1,
        frames_of=frames_of,
        labels=labels,
        speakers=speakers,
        dev=cs.dev_recordings(speakers)[:5],
        max_recordings=4,
    )
    assert out["violations"]["substitution"]


def test_planted_red_a_refused_observe_voids_the_task(home, monkeypatch):
    """B R1: a feed the grower refuses (observe raises) must never count as observed."""
    from snn_data_lake.growth.neurogenesis_engine import NeurogenesisSelfImprove

    real, calls = NeurogenesisSelfImprove.observe, {"n": 0}

    def flaky(self, features, category, origin="live"):
        calls["n"] += 1
        if calls["n"] == 3:
            raise RuntimeError("planted refusal")
        return real(self, features, category, origin)

    monkeypatch.setattr(NeurogenesisSelfImprove, "observe", flaky)
    labels, speakers, frames_of = _data()
    with pytest.raises(ValueError, match="VOID: observed"):
        cd.run_task(
            SEED,
            "E_SCOPED",
            1,
            frames_of=frames_of,
            labels=labels,
            speakers=speakers,
            dev=cs.dev_recordings(speakers)[:5],
            max_recordings=4,
        )


def test_permuted_arm_shuffles_labels_within_the_task_and_keeps_membership():
    import numpy as np

    from snn_data_lake.instruments import ci1_driver as cd

    labels = np.array([0, 1] * 10)
    live = np.arange(20)
    rng = np.random.default_rng(1)
    perm = np.array(labels, copy=True)
    perm[live] = rng.permutation(labels[live])
    a = cd.schedule("PERMUTED", live, perm, [], 741_001, 1)
    assert sorted(lab for _r, lab, _o in a) == sorted(labels.tolist())  # same multiset
    assert [lab for _r, lab, _o in a] != labels.tolist()  # but not the true labels


def test_planted_red_an_uncounted_train_tick_voids_the_train_reach(home, monkeypatch):
    """2.11 train phase: an uncounted step DURING training VOIDs the train count."""
    real = cd.Ledger.pause

    def leaky(self, *a, **k):
        self.brain.reservoir.step(np.zeros(self.brain.reservoir.n))  # uncounted, before eval starts
        return real(self, *a, **k)

    monkeypatch.setattr(cd.Ledger, "pause", leaky)
    labels, speakers, frames_of = _data()
    with pytest.raises(ValueError, match="VOID: train reach"):
        cd.run_task(
            SEED,
            "E_SCOPED",
            1,
            frames_of=frames_of,
            labels=labels,
            speakers=speakers,
            dev=cs.dev_recordings(speakers)[:5],
            max_recordings=4,
        )


@pytest.mark.parametrize(
    ("attr", "value", "tag"),
    [("_persist", False, "R-PERSIST"), ("_audio_enc", object(), "EAR-OFF")],
)
def test_planted_red_brain_header(attr, value, tag):
    """2.1/2.2: no persistence or a loaded ear reds with its own tag; clean passes."""
    import types

    clean = types.SimpleNamespace(
        _persist=True,
        _audio_enc=None,
        reservoir=types.SimpleNamespace(_kt=types.SimpleNamespace(threads=1)),
    )
    assert cd.brain_header(clean)["kt_threads"] == 1
    setattr(clean, attr, value)
    with pytest.raises(ValueError, match=tag):
        cd.brain_header(clean)


def _fe_stub(seed):
    import types

    from snn_data_lake.engine.brain import reservoir_recording_seed
    from snn_data_lake.reservoir.recurrent_pool import w_in

    return types.SimpleNamespace(
        reservoir=types.SimpleNamespace(w_in=w_in(reservoir_recording_seed(seed))),
        _input_map=types.SimpleNamespace(P=cs.projection_matrix(seed)),
    )


@pytest.mark.parametrize(("part", "tag"), [("w", "LT0"), ("p", "LT1")])
def test_planted_red_a_label_fit_front_end_is_refused(part, tag):
    """LT0/LT1: seed-only W_in and P pass; a fitted replacement reds with its own tag."""
    stub = _fe_stub(SEED)
    assert set(cd.front_end_provenance(stub, SEED)) == {"w_in_crc", "P_crc"}
    if part == "w":
        stub.reservoir.w_in = (
            stub.reservoir.w_in + 1e-9
        )  # one ulp-scale label fit is still not the seed draw
    else:
        stub._input_map.P = np.abs(stub._input_map.P) / np.abs(stub._input_map.P).sum(
            1, keepdims=True
        )
    with pytest.raises(ValueError, match=tag):
        cd.front_end_provenance(stub, SEED)


def test_planted_red_r_d1_the_test_split_path_is_refused_before_open(tmp_path):
    """R-D1: a dummy named like the spent split is refused by name; a train path passes."""
    assert cs.refuse_test_split(tmp_path / "framesA_f32.npy").name == "framesA_f32.npy"
    with pytest.raises(ValueError, match="R-D1"):
        cs.refuse_test_split(tmp_path / "shd_test.h5")


def test_planted_red_r_t1_a_task_restricted_eval_set(home, monkeypatch):
    """R-T1: an eval set restricted to the current task's classes reds before scoring."""
    labels, speakers, frames_of = _data()
    task = set(cs.task_classes(SEED, 1))
    monkeypatch.setattr(
        cs,
        "dev_recordings",
        lambda s, lab=None: [r for r in range(len(labels)) if int(labels[r]) in task][:4],
    )
    with pytest.raises(ValueError, match="R-T1"):
        cd.run_task(
            SEED,
            "E_SCOPED",
            1,
            frames_of=frames_of,
            labels=labels,
            speakers=speakers,
            max_recordings=4,
        )


def test_planted_red_r_in_k1_a_skipped_chain_break(home, monkeypatch):
    """K1: without break_chain at a recording start, a cross-recording pair is buffered and reds."""
    from snn_data_lake.engine.brain import Brain

    monkeypatch.setattr(Brain, "break_chain", lambda self: None)
    labels, speakers, frames_of = _data()
    with pytest.raises(ValueError, match="R-IN-K1"):
        cd.run_task(
            SEED,
            "E_SCOPED",
            1,
            frames_of=frames_of,
            labels=labels,
            speakers=speakers,
            dev=cs.dev_recordings(speakers)[:5],
            max_recordings=4,
        )


def test_planted_red_lt3_a_future_class_recording_in_the_front_end_fit(home, monkeypatch):
    """LT3: the front-end fit (the learned input stage) reds on a future-class recording."""
    labels, speakers, frames_of = _data()
    real = cs.task_recordings
    future = next(r for r in range(len(labels)) if int(labels[r]) in cs.task_classes(SEED, 2))
    monkeypatch.setattr(cs, "task_recordings", lambda *a, **k: [*real(*a, **k)[:3], future])
    with pytest.raises(ValueError, match="LT3"):
        cd.run_task(
            SEED,
            "E_SCOPED",
            1,
            frames_of=frames_of,
            labels=labels,
            speakers=speakers,
            dev=cs.dev_recordings(speakers)[:5],
            max_recordings=4,
        )


def test_planted_red_a_blind_tick_counter_voids_via_probe_b(home, monkeypatch):
    """2.11: probe B must count once; a probe that never ticks VOIDs the task."""
    monkeypatch.setattr(cd, "planted_tick_b", lambda: None)
    labels, speakers, frames_of = _data()
    with pytest.raises(ValueError, match="VOID: probe B"):
        cd.run_task(
            SEED,
            "E_SCOPED",
            1,
            frames_of=frames_of,
            labels=labels,
            speakers=speakers,
            dev=cs.dev_recordings(speakers)[:5],
            max_recordings=4,
        )


def test_probe_b_counts_once_and_the_counter_releases_its_tool_id():
    """B is one tick by code object; exit frees the monitoring id for the next counter."""
    import sys

    with cd.TickCounter() as c:
        cd.planted_tick_b()
    assert c.n == 1 and sys.monitoring.get_tool(cd.TickCounter.TOOL) is None
    with cd.TickCounter() as c2:
        pass
    assert c2.n == 0


def _run(arm, t, **kw):
    labels, speakers, frames_of = _data()
    return cd.run_task(
        SEED,
        arm,
        t,
        frames_of=frames_of,
        labels=labels,
        speakers=speakers,
        dev=cs.dev_recordings(speakers)[:5],
        max_recordings=4,
        **kw,
    )


def _patch_kwargs(monkeypatch, edit):
    from snn_data_lake.instruments import ci1_arms

    real = ci1_arms.brain_kwargs
    monkeypatch.setattr(ci1_arms, "brain_kwargs", lambda *a, **k: edit(dict(real(*a, **k))))


def test_2_2_i_an_explicit_persist_false_reds(home, monkeypatch):
    _patch_kwargs(monkeypatch, lambda kw: {**kw, "persist": False})
    with pytest.raises(ValueError, match="R-PERSIST"):
        _run("E_SCOPED", 1)


def test_2_2_ii_persist_unset_under_nord_persist_0_reds(home, monkeypatch):
    monkeypatch.setenv("NORD_PERSIST", "0")
    _patch_kwargs(monkeypatch, lambda kw: {k: v for k, v in kw.items() if k != "persist"})
    with pytest.raises(ValueError, match="R-PERSIST"):
        _run("E_SCOPED", 1)


def test_2_2_iii_explicit_persist_wins_over_nord_persist_0_and_e_default_hydrates(
    home, monkeypatch
):
    """Explicit persist beats the env; E_DEFAULT's task-2 buffer holds task-1 pairs."""
    monkeypatch.setenv("NORD_PERSIST", "0")
    assert _run("E_DEFAULT", 1)["header"]["persist"] is True
    out2 = _run("E_DEFAULT", 2)
    assert out2["violations"]["buffer"], (
        "E_DEFAULT reopened without its task-1 pairs: it did not hydrate"
    )


def test_planted_red_r_s1_a_printed_l_that_is_not_the_built_size(home, monkeypatch):
    """R-S1: the arm is told L = 4 but built at 3 units; the printed-count check reds."""

    def shrink(kw):
        g = dict(kw["grower_kwargs"])
        g.update(presize=3, l_max=3)
        return {**kw, "grower_kwargs": g}

    _patch_kwargs(monkeypatch, shrink)
    with pytest.raises(ValueError, match="R-S1"):
        _run("P_NAIVE", 1, l_peak=4)


def test_planted_red_2_17_a_reset_between_eval_recordings_voids(home, monkeypatch):
    """2.17: a reset between eval recordings rebuilds the KernelTick and VOIDs."""
    from snn_data_lake.instruments import ci1_eval

    real = ci1_eval.predict_recording

    def resetting(brain, frames):
        brain.reservoir.reset_carriers()
        return real(brain, frames)

    monkeypatch.setattr(ci1_eval, "predict_recording", resetting)
    with pytest.raises(ValueError, match="VOID: eval reach"):
        _run("E_SCOPED", 1)


def test_planted_red_2_19_an_eval_that_writes_into_the_cell_home(home, monkeypatch):
    """2.19: one byte written into the cell home during eval reds; clean runs hold."""
    import os

    from snn_data_lake.instruments import ci1_eval

    real = ci1_eval.accuracy

    def writing(brain, *a, **k):
        with open(os.path.join(os.environ["NORD_HOME"], "eval_leak.bin"), "wb") as f:
            f.write(b"x")
        return real(brain, *a, **k)

    monkeypatch.setattr(ci1_eval, "accuracy", writing)
    with pytest.raises(ValueError, match="EVAL-WRITES"):
        _run("E_SCOPED", 1)


def test_distinct_units_counts_a_duplicated_row_once():
    import types

    import torch

    W = torch.tensor([[1.0, 2.0], [1.0, 2.0], [3.0, 4.0]])
    assert cd._distinct_units(types.SimpleNamespace(W=W, b=torch.zeros(3))) == 2
    assert cd._distinct_units(types.SimpleNamespace(W=W, b=torch.tensor([0.0, 1.0, 0.0]))) == 3
    assert cd._distinct_units(None) == 0


def _two(arm, l_peak=4):
    _run(arm, 1, l_peak=l_peak)
    return _run(arm, 2, l_peak=l_peak)


@pytest.mark.parametrize("arm", ["P_SCOPED", "P_NAIVE", "P_DEFAULT"])
def test_2_14_presized_controls_buffer_and_columns_after_the_task_2_reopen(home, arm):
    """2.14a-c: P_SCOPED / P_NAIVE hold 0 past pairs, P_DEFAULT > 0; column reds pass."""
    out = _two(arm)
    assert out["pruned"] == 0 and out["past_columns"]["start"] is not None
    if arm == "P_DEFAULT":
        assert out["violations"]["buffer"], (
            "P_DEFAULT reopened with 0 past pairs: instrument defect"
        )
    else:
        assert not out["violations"]["buffer"], out["violations"]
    if arm == "P_SCOPED":
        assert out["past_columns"]["start"] == out["past_columns"]["end"]


def test_planted_red_r_6b_an_unscoped_refit_on_a_scoped_head(home, monkeypatch):
    """R-6b: P_SCOPED with its scoped refit switched off re-solves past columns and reds."""
    _run("P_SCOPED", 1, l_peak=4)

    def unscope(kw):
        return {**kw, "grower_kwargs": {**kw["grower_kwargs"], "scoped_refit": False}}

    _patch_kwargs(monkeypatch, unscope)
    with pytest.raises(ValueError, match="R-6b"):
        _run("P_SCOPED", 2, l_peak=4)


def test_planted_red_r_p9_a_frozen_head_on_p_naive(home, monkeypatch):
    """R-P9: P_NAIVE with a no-op task-2 refit keeps its past columns and reds."""
    from snn_data_lake.growth.neurogenesis_engine import NeurogenesisSelfImprove

    _run("P_NAIVE", 1, l_peak=4)
    real_init = NeurogenesisSelfImprove.__init__

    def frozen(self, *a, **k):  # frozen head: no refit AND no online readout (both move beta)
        real_init(self, *a, **k)
        self.online_readout = None

    monkeypatch.setattr(NeurogenesisSelfImprove, "__init__", frozen)
    monkeypatch.setattr(NeurogenesisSelfImprove, "_refit", lambda self: None)
    with pytest.raises(ValueError, match="R-P9"):
        _run("P_NAIVE", 2, l_peak=4)


def test_planted_red_r_prune_an_event_with_prune_off(home, monkeypatch):
    """2.14(b): one prune event reported while the switch is OFF reds."""
    from snn_data_lake.growth.neurogenesis_engine import NeurogenesisSelfImprove

    real = NeurogenesisSelfImprove._refit

    def pruning(self):
        out = real(self)
        self._pruned = 1
        return out

    monkeypatch.setattr(NeurogenesisSelfImprove, "_refit", pruning)
    with pytest.raises(ValueError, match="R-PRUNE"):
        _run("P_DEFAULT", 1, l_peak=4)


def test_2_14_b_a_prune_on_control_holds_fewer_than_l_units(home, monkeypatch):
    """2.14(b) positive control: prune ON loses units (R-S1 reports the shortfall)."""
    _patch_kwargs(
        monkeypatch, lambda kw: {**kw, "grower_kwargs": {**kw["grower_kwargs"], "prune": True}}
    )
    with pytest.raises(ValueError, match=r"R-S1: P_DEFAULT printed L 8 but holds [0-7] units"):
        _run("P_DEFAULT", 1, l_peak=8)


def test_plant_3_5_r_p1_dropping_the_growth_records_loses_old_classes(tmp_path, monkeypatch):
    """3.5 / R-P1: one task-1 home reopened at task 2 with and without its grower/readout records;
    old-class accuracy must fall on the dropped copy (the lake carries what task 1 learned)."""
    for var in ("SNN_EPROP_CKPT", "SNN_PERCEPTION_PACK", "SNN_EPROP_AUDIO_CKPT", "SNN_SHD_PACK"):
        monkeypatch.setenv(var, os.path.join(str(tmp_path), "absent"))
    kept = str(tmp_path / "kept")
    os.makedirs(kept)
    monkeypatch.setenv("NORD_HOME", kept)
    _run("E_SCOPED", 1)
    dropped, n_dropped = cd.drop_growth_records(kept)
    assert n_dropped > 0 and not dropped.startswith(
        str(tmp_path)
    )  # the copy is the plant's own scratch
    old = sorted(cs.task_classes(SEED, 1))
    labels, speakers, frames_of = _data()
    dev = [r for r in cs.dev_recordings(speakers) if int(labels[r]) in old][:8]
    accs = {}
    for name, h in (("kept", kept), ("dropped", dropped)):
        monkeypatch.setenv("NORD_HOME", h)
        acc = cd.run_task(
            SEED,
            "E_SCOPED",
            2,
            frames_of=frames_of,
            labels=labels,
            speakers=speakers,
            dev=dev,
            max_recordings=4,
        )["accuracy"]
        accs[name] = np.mean([acc[c] for c in old if c in acc])
    shutil.rmtree(os.path.dirname(dropped), ignore_errors=True)
    assert accs["dropped"] < accs["kept"], accs


def test_plant_3_5_refuses_a_home_with_no_growth_record(tmp_path):
    src = tmp_path / "empty"
    src.mkdir()
    (src / "brain_lake.bin").write_bytes(b"")
    with pytest.raises(ValueError, match="R-P1 plant"):
        cd.drop_growth_records(str(src))


def test_plant_3_5_refuses_the_live_home(tmp_path, monkeypatch):
    """The R-P1 plant never copies the live home: G1's shared key refuses it."""
    from snn_data_lake.substrate import home as h

    live = tmp_path / "live"
    live.mkdir()
    (live / "brain_lake.bin").write_bytes(b"")
    monkeypatch.setattr(h, "_default_live_home", lambda: str(live))
    with pytest.raises(h.LiveHomeRefused):
        cd.drop_growth_records(str(live))
    with pytest.raises(h.LiveHomeRefused):
        cd.drop_growth_records(str(live / "inner"))


def test_2_5_e_leak_presents_rs_store_as_live_and_the_ledger_sees_it(home):
    """2.5: E_LEAK (E_SCOPED's body) is fed R's replay store as LIVE pairs at task 2; the run
    completes, the ledger reports past-class inputs, and the scoped head's past columns move."""
    _run("E_LEAK", 1)
    out = _run("E_LEAK", 2)
    assert out["n_replay"] == 0  # the leak carries origin "live", so no replay exemption applies
    assert any(out["violations"].values()), out["violations"]
    assert out["past_columns"]["start"] != out["past_columns"]["end"]


def test_j_offline_ceiling_fits_every_task_at_once(home):
    """0a row J: task 1 builds the front end; task 2 jointly fits all ten tasks."""
    _run("J", 1, l_peak=8)
    labels, speakers, frames_of = _data()
    out = cd.run_task(
        SEED,
        "J",
        2,
        frames_of=frames_of,
        labels=labels,
        speakers=speakers,
        dev=cs.dev_recordings(speakers)[:5],
        max_recordings=12,
        l_peak=8,
    )
    assert out["n_units"] <= 8
    assert any(out["violations"].values())  # the joint fit sees classes outside task 2
    with pytest.raises(ValueError, match="J is two tasks"):
        _run("J", 3, l_peak=8)


def test_2_6_lt2_label_fit_p_plant_cannot_move_the_grower(home, monkeypatch, tmp_path):
    """2.6 / LT2 plant (test-only): a LABEL-FIT P (class-mean rows over all 20 classes) replaces
    the seeded P. P feeds only the pool, off the grower's route (J1), so accuracies AND LT2 stay
    byte-equal to the clean run: the plant is blind by construction (r4 R4.6)."""
    labels, speakers, frames_of = _data()
    clean = _run("E_SCOPED", 1)
    means = np.stack([frames_of(int(np.flatnonzero(labels == c)[0])).mean(0) for c in range(20)])
    fit = np.zeros((64, 700))
    fit[:20] = means / np.linalg.norm(means, axis=1, keepdims=True)
    monkeypatch.setattr(cs, "projection_matrix", lambda seed: fit)
    monkeypatch.setenv("NORD_HOME", str(tmp_path / "planted"))
    os.makedirs(tmp_path / "planted")
    planted = _run("E_SCOPED", 1)
    assert planted["header"]["P_crc"] != clean["header"]["P_crc"]  # the plant took
    assert planted["accuracy"] == clean["accuracy"] and planted["lt2"] == clean["lt2"]


def test_2_6_lt2_exact_check_reds_on_a_planted_future_category():
    """LT2 exact check (r4 R4.16): the grower's category set must hold no not-yet-trained class; one
    planted future category reds. The beta columns are disclosed, not judged: a moved untrained
    column alone is not a red."""
    import torch

    model = type("_M", (), {})()
    model.beta = torch.zeros(6, 8)
    model.beta[:, :4] = 1.0
    model.beta[:, 5:] = -0.25  # untrained columns moved together, as the online readout moves them
    clean = cd.lt2_exact(model, {0, 1, 2, 3}, [5, 6, 7, 9])
    assert (
        clean["seen"] == [] and clean["beta_nonzero"] == [5, 6, 7] and clean["beta_patterns"] == 1
    )
    assert cd.lt2_exact(model, {0, 1, 2, 3, 7}, [5, 6, 7, 9])["seen"] == [7]  # the plant
    assert cd.lt2_exact(None, set(), [5])["seen"] == []


def test_2_6_the_online_readout_moves_a_never_seen_column():
    """Why the exact check is not "future beta column == 0" (r4 R4.16): the online delta rule's
    softmax gradient moves every unfrozen column, and only seen classes are frozen, so never-trained
    columns leave zero, all by the same amount."""
    import torch

    from snn_data_lake.readout.online_readout import OnlineReadout

    model = type("_M", (), {})()
    model.beta = torch.zeros(3, 6)
    model.beta[:, 0] = 1.0
    OnlineReadout().learn(model, torch.tensor([1.0, 0.5, 0.0]), 1, frozen=[0])
    b = model.beta
    assert (
        torch.all(b[:, 0] == 1.0)
        and bool(torch.any(b[:, 4] != 0))
        and torch.equal(b[:, 4], b[:, 5])
    )


def test_2_6_lt2_band_is_bonferroni_over_every_pair_and_excludes_unseen_class_wins():
    """LT2 band (r4 R4.16): edge at 1 - 0.025/m with m = every (t, k) pair read (45 for a ten-task
    arm when every task has dev recordings, 9 for J); hits on a class the grower never saw are
    reported, never counted."""
    labels = np.array([c for c in range(20) for _ in range(15)])
    dev = list(range(len(labels)))
    assert cd.lt2_m(dev, labels, SEED, "E_SCOPED") == 45 and cd.lt2_m(dev, labels, SEED, "J") == 9
    assert cd.lt2_reading({}, dev, labels, SEED, 2, "J") is None  # J's task 2 trains every class
    c3 = cs.task_classes(SEED, 3)
    edge = cd._band_hi(30, alpha_each=0.025 / 45)
    assert edge == 7 and cd._band_hi(30) == 4  # uncorrected 4 of 30 vs corrected 7 of 30
    acc = {c3[0]: 8 / 15}
    out = cd.lt2_reading(acc, dev, labels, SEED, 1, "E_SCOPED")
    assert out["m"] == 45 and out["tasks"][3] == {
        "hits": 8,
        "hits_unseen": 0,
        "n": 30,
        "band_hi": 7,
    }
    assert out["above"] == [3]
    art = cd.lt2_reading(acc, dev, labels, SEED, 1, "E_SCOPED", unseen={c3[0]})
    assert art["tasks"][3]["hits_unseen"] == 8 and art["above"] == []


def test_2_6_lt2_stream_leak_plant_moves_a_future_column(home, monkeypatch, capsys):
    """LT2's realistic plant (r4 R4.16, replaces the scorer-rewrite plant): 5 recordings of one
    task-3 class are injected into task 2's training. The exact check reds on exactly that class at
    the end of task 2; the clean run sees no future class. The Bonferroni band's outcome on this
    synthetic fixture is printed, not asserted: whether it catches the leak at n_k = 30 is measured
    on real data on seed 741_001."""
    labels, speakers, frames_of = _data()
    dev = cs.dev_recordings(speakers)
    kw = dict(frames_of=frames_of, labels=labels, speakers=speakers, dev=dev, max_recordings=8)
    cd.run_task(SEED, "E_SCOPED", 1, **kw)
    clean = cd.run_task(SEED, "E_SCOPED", 2, **kw)
    assert clean["lt2_exact"]["seen"] == [], clean["lt2_exact"]
    assert clean["lt2"]["m"] == cd.lt2_m(dev, labels, SEED, "E_SCOPED")
    os.makedirs(home / "p")
    monkeypatch.setenv("NORD_HOME", str(home / "p"))
    cd.run_task(SEED, "E_SCOPED", 1, plant="lt2_leak", **kw)
    planted = cd.run_task(SEED, "E_SCOPED", 2, plant="lt2_leak", **kw)
    leaked = planted["plant"]["leaked_class"]
    assert leaked == min(cs.task_classes(SEED, 3))
    assert planted["lt2_exact"]["seen"] == [leaked], planted["lt2_exact"]
    assert any(c == leaked for c, _o in planted["violations"]["input"])  # the ledger sees it too
    with capsys.disabled():
        print(
            "\nLT2 leak plant, synthetic: band row task 3 =",
            planted["lt2"]["tasks"].get(3),
            "above =",
            planted["lt2"]["above"],
        )


def test_2_6_lt2_exact_check_still_names_a_task_2_leak_after_two_reopens(home, monkeypatch):
    """Reviewer A's condition on R4.16: the grower's category set must cover the whole run, not one
    process. A class from task 5 is leaked into task 2; at the end of task 4, two reopens later, the
    exact check must still name it (`_categories` is refilled at hydration from the lake's percept
    events, `restore_transitions`, by union)."""
    labels, speakers, frames_of = _data()
    dev = cs.dev_recordings(speakers)
    kw = dict(frames_of=frames_of, labels=labels, speakers=speakers, dev=dev, max_recordings=8)
    real = cd.lt2_leak
    monkeypatch.setattr(cd, "lt2_leak", lambda *a, **k: real(*a, from_task=5, **k))
    leaked = min(cs.task_classes(SEED, 5))
    outs = [cd.run_task(SEED, "E_SCOPED", t, plant="lt2_leak", **kw) for t in (1, 2, 3, 4)]
    assert outs[0]["lt2_exact"]["seen"] == []
    assert [o["lt2_exact"]["seen"] for o in outs[1:]] == [[leaked]] * 3, [
        o["lt2_exact"] for o in outs
    ]


def test_unseen_wins_split_future_recordings_from_the_rest():
    """Reviewer B (R4.16): argmax wins on never-seen classes are counted beside ACC, split into wins
    on that class's own recordings and wrong answers on other classes' recordings."""
    preds = [(3, 3), (3, 9), (9, 9), (9, 4), (4, None), (5, 9)]
    assert cd.unseen_wins(preds, {9}) == {"total": 3, "on_future": 1, "on_other": 2}
