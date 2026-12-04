"""CI1 PREREG v6 (frozen sha256 1ee6d48e...d408): the per-task driver runs tasks 1 and 2 of
E_SCOPED and task 2 of R on one home each, reopening per task. Synthetic SHD-shaped data
(10-frame recordings, raw spike counts), seed 741_001; no SHD file is read."""

import os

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
    t1 = cs.task_recordings(labels, speakers, SEED, 1)
    store = cd.update_replay_store([], t1, labels, SEED, 1, m=2)
    assert {int(labels[r]) for r in store} == set(cs.task_classes(SEED, 1))
    out = cd.run_task(SEED, "R", 2, replay_store=store, **kw)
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
