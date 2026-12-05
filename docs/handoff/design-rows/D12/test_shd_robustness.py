"""D12 tests (PREREG e8ad5adc5393): planted reds R1-R5, controls, A5/A6 label blindness, A4 C1 pack asserts, A3 source
scan. Real input sample: 60 dev recordings (TRAIN gz, speakers 10/11) + the E2-G_s0 h64 checkpoint. CPU only."""

import ast
import inspect
import math
import os

import numpy as np
import pytest

import shd_robustness as R

HERE = os.path.dirname(os.path.abspath(__file__))
N_SAMPLE = 60


@pytest.fixture(scope="module")
def dev():
    ids, recs = R.load_dev(limit=N_SAMPLE)
    return ids, recs


@pytest.fixture(scope="module")
def enc():
    return R.load_e2_encoder("E2-G_s0", out_dir=os.path.join(HERE, "out", "test_ckpt"))


@pytest.fixture(scope="module")
def predict(enc):
    return R.make_predict(enc)


# ---------------------------------------------------------------- planted perturbations (the reds)
def noop_perturb(rec, rid, axis, li, level, draw):  # R1: perturbs a copy, returns the clean frame
    frame, st = R.perturb(rec, rid, R.AX_DEL, 0, 0.0, draw)
    return frame, {**st, "removed": 0}


def inverted_perturb(rec, rid, axis, li, level, draw):  # R2: keep with probability p
    return R.perturb(rec, rid, axis, li, 1.0 - level, draw)


def recording_perturb(rec, rid, axis, li, level, draw):  # R3: mask over the RECORDING axis
    rng = np.random.default_rng([R.SEED, axis, li, draw, int(rid)])
    drop = rng.random() < level
    return R.perturb(rec, rid, R.AX_DEL, 0, 1.0 if drop else 0.0, draw)


def units_jitter(rec, rid, axis, li, sigma, draw):  # R4: jitter applied to unit ids, not times
    t, u = rec["times"], rec["units"].astype(np.int64)
    t0, span = R.anchors(t)
    rng = np.random.default_rng([R.SEED, axis, li, draw, int(rid)])
    u2 = np.clip(np.round(u + rng.normal(0, sigma, len(u))), 0, R.CHANNELS - 1).astype(np.int64)
    clean_b = R.bins(t, t0, span)
    st = {"n": len(t), "removed": 0, "moved": 0, "oos": 0, **R.move_stats(rid, t, t0, span, sigma)}
    return R.bin_frame(clean_b, u2), st  # honest wrong-axis: no event changes its TIME bin


def unseeded_perturb(rec, rid, axis, li, level, draw):  # R5: fresh entropy every call
    t, u = rec["times"], rec["units"]
    keep = np.random.default_rng().random(len(t)) >= level
    t0, span = R.anchors(t)
    return R.bin_frame(R.bins(t[keep], t0, span), u[keep]), {"n": len(t), "removed": int((~keep).sum()), "moved": 0,
                                                              "oos": 0}


# ---------------------------------------------------------------- negative control
def test_negative_control_byte_equal(dev):
    ids, recs = dev
    fr, _ = R.level_frames(recs, ids, R.AX_DEL, 0, 0.0, 0)
    assert R.negative_control(fr, ids)
    fj, _ = R.level_frames(recs, ids, R.AX_JIT, 0, 0.0, 0)
    assert np.array_equal(fr, fj)


def test_anchor_binning_equals_stretch_frame(dev):
    _, recs = dev
    for r in recs[:10]:
        t0, span = R.anchors(r["times"])
        a = R.bin_frame(R.bins(r["times"], t0, span), r["units"])
        assert np.array_equal(a, R.F.stretch_frame(r["times"], r["units"]).astype(np.float32))


def test_r2_inverted_fails_negative_control(dev):
    ids, recs = dev
    fr, _ = R.level_frames(recs, ids, R.AX_DEL, 0, 0.0, 0, perturb_fn=inverted_perturb)
    assert not R.negative_control(fr, ids)


# ---------------------------------------------------------------- positive control (p = 1 exact rule) and its reds
def test_p1_green(dev, enc, predict):
    ids, recs = dev
    fr, _ = R.level_frames(recs, ids, R.AX_DEL, len(R.DEL_P) - 1, 1.0, 0)
    assert not fr.any()
    assert R.p1_control(predict(fr), R.b_out_argmax(enc))["ok"]


@pytest.mark.parametrize("fn", [noop_perturb, inverted_perturb])
def test_r1_r2_fail_p1(dev, enc, predict, fn):
    ids, recs = dev
    fr, _ = R.level_frames(recs, ids, R.AX_DEL, len(R.DEL_P) - 1, 1.0, 0, perturb_fn=fn)
    assert not R.p1_control(predict(fr), R.b_out_argmax(enc))["ok"]


def test_r3_passes_p1_but_fails_reach(dev, enc, predict):
    ids, recs = dev
    fr, st = R.level_frames(recs, ids, R.AX_DEL, len(R.DEL_P) - 1, 1.0, 0, perturb_fn=recording_perturb)
    assert R.p1_control(predict(fr), R.b_out_argmax(enc))["ok"]  # disclosed: p = 1 alone cannot catch R3
    _, st5 = R.level_frames(recs, ids, R.AX_DEL, 5, 0.5, 0, perturb_fn=recording_perturb)
    assert not R.reach_deletion(st5, 0.5)["ok"]


def test_reach_deletion_green_and_r1(dev):
    ids, recs = dev
    _, st = R.level_frames(recs, ids, R.AX_DEL, 5, 0.5, 0)
    assert R.reach_deletion(st, 0.5)["ok"]
    _, st1 = R.level_frames(recs, ids, R.AX_DEL, 5, 0.5, 0, perturb_fn=noop_perturb)
    assert not R.reach_deletion(st1, 0.5)["ok"]


# ---------------------------------------------------------------- jitter: reflect, exact expectation, R4
def test_reflect_bounds_and_count():
    t0, span = 0.2, 0.8
    x = np.array([-3.0, -0.1, 0.2, 0.5, 1.0, 1.3, 7.7])
    y = R.reflect(x, t0, span)
    assert ((y >= t0) & (y <= t0 + span)).all() and len(y) == len(x)
    assert np.allclose(R.reflect(np.array([0.5]), t0, span), [0.5])
    assert np.allclose(R.reflect(np.array([1.1]), t0, span), [0.9])


def test_exact_move_expectation_matches_monte_carlo():
    rng = np.random.default_rng(0)
    t = np.sort(rng.random(400)) * 0.9 + 0.05
    t0, span = R.anchors(t)
    for sigma in (0.5, 2.0, 16.0):
        p = R.move_prob(t, t0, span, sigma)
        sd = sigma * span / R.T_BINS
        mc = np.mean([(R.bins(R.reflect(t + rng.normal(0, sd, len(t)), t0, span), t0, span)
                       != R.bins(t, t0, span)).mean() for _ in range(400)])
        assert abs(mc - p.mean()) < 0.01, (sigma, mc, p.mean())


def test_reach_jitter_green_and_r4(dev):
    ids, recs = dev
    li = R.JIT_S.index(2.0)
    _, st = R.level_frames(recs, ids, R.AX_JIT, li, 2.0, 0)
    assert R.reach_jitter(st)["ok"]
    _, st4 = R.level_frames(recs, ids, R.AX_JIT, li, 2.0, 0, perturb_fn=units_jitter)
    assert not R.reach_jitter(st4)["ok"]


def test_jitter_inf_moves_bins(dev):
    ids, recs = dev
    _, st = R.level_frames(recs, ids, R.AX_INF, len(R.JIT_S) - 1, math.inf, 0)
    assert R.reach_jitter(st)["ok"]
    assert all(s["moved"] > 0 for s in st if s["n"] > 1)


# ---------------------------------------------------------------- replay (R5)
def test_replay_green_and_r5(dev):
    ids, recs = dev
    assert R.replay_equal(recs, ids, R.AX_DEL, 5, 0.5)
    assert not R.replay_equal(recs, ids, R.AX_DEL, 5, 0.5, perturb_fn=unseeded_perturb)


# ---------------------------------------------------------------- A5 / A6 label blindness
def test_predict_signature_takes_no_labels(predict):
    assert list(inspect.signature(predict).parameters) == ["frames"]


def test_call_record_rejects_labels(predict, dev):
    with pytest.raises(AssertionError):
        predict(R.DEV_LABELS)
    with pytest.raises(AssertionError):
        predict(R.DEV_LABELS.copy())


def test_blindness_green_and_planted_leak(dev, predict):
    ids, recs = dev
    fr, _ = R.level_frames(recs, ids, R.AX_DEL, 3, 0.3, 0)
    assert R.blindness_check(predict, fr)["ok"]

    def leaky(frames):  # A6: reaches labels through the module global, never an argument
        return np.asarray(R.DEV_LABELS[: len(frames)], np.int64).copy()

    leaky = R.guard(leaky)
    assert list(inspect.signature(leaky).parameters) == ["frames"]
    leaky(fr)  # passes the signature + call-record assertions ...
    assert not R.blindness_check(leaky, fr)["ok"]  # ... only the byte-identity check catches it

    holder = {"y": R.DEV_LABELS}  # closure form

    def leaky2(frames):
        return np.asarray(R.DEV_LABELS if holder["y"] is not None else None, np.int64)[: len(frames)].copy()

    assert not R.blindness_check(R.guard(leaky2), fr)["ok"]


# ---------------------------------------------------------------- A4 C1 pack asserts
def test_pack_asserts(tmp_path):
    good = np.zeros((3, 100, 700), np.float32)
    y = np.array([0, 1, 2], np.int64)
    R.assert_pack(good, y)
    for bad, yy in ((good.astype(np.float64), y), (good[:, :50], y), (good, y.astype(np.int32)),
                    (np.full((3, 100, 700), -1, np.float32), y), (np.full((3, 100, 700), np.nan, np.float32), y)):
        with pytest.raises(AssertionError):
            R.assert_pack(bad, yy)


# ---------------------------------------------------------------- summary statistic
def test_r_scores_known_curve():
    accs = {("del", p): 50.0 - 45.0 * p for p in R.DEL_P}  # linear in p -> R_del = 0.5
    accs.update({("jit", s): 50.0 for s in R.JIT_S})
    out = R.r_scores(accs, a0=50.0, c=5.0)
    assert abs(out["R_del"] - 0.5) < 1e-12 and abs(out["p50"] - 0.5) < 1e-12
    assert out["R_jit"] == 1.0 and out["f_rate"] == 1.0 and out["sigma50"] is None


def test_decision_rule():
    assert R.decision([0.0, 0.01, -0.01, 0.0], [0.0, 0.0, 0.0, 0.01])["verdict"] == "ACCEPT"
    assert R.decision([0.3, 0.31, 0.29, 0.3], [0.0, 0.0, 0.0, 0.0])["verdict"] == "REJECT"
    assert R.decision([0.06, 0.2, -0.1, 0.1], [0.0, 0.0, 0.0, 0.0])["verdict"] == "INCONCLUSIVE"
    assert R.decision([0.0, 0.0], [0.0, 0.0])["verdict"] == "INCONCLUSIVE"  # n < 3


# ---------------------------------------------------------------- A3: the official test file is never referenced
FORBIDDEN = ("TEST" + "_GZ", "shd" + "_test", "test" + "_read")


def _scan(text):
    return [f for f in FORBIDDEN if f in text]


def test_source_never_references_test_file():
    assert _scan("x = F." + "TEST" + "_GZ")  # planted positive: the scan fires
    for name in ("shd_robustness.py", "brain_check.py"):
        src = open(os.path.join(HERE, name), encoding="utf-8").read()
        assert not _scan(src), name
        for node in ast.walk(ast.parse(src)):
            if isinstance(node, ast.Call) and getattr(node.func, "attr", getattr(node.func, "id", "")) == "read_recordings":
                a = node.args[0]
                assert isinstance(a, ast.Attribute) and a.attr == "TRAIN_GZ", name
