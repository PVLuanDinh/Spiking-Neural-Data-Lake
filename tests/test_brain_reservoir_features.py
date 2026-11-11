"""D14 commit (c): the grower consumes the pool (D14 PREREG C3, A1.3, A2.1): the features are
the percept then phi; a pre-D14 growth blob is widened by 256 zero columns and a pre-D14 percept
event is padded with 256 zeros, both IN MEMORY, by ONE rule, in the D14 module (no engine edit).

Run: python -I -B -m pytest tests/test_brain_reservoir_features.py -p no:cacheprovider --no-cov"""

import io
import struct

import numpy as np
import pytest

from snn_data_lake.engine.brain import make_brain
from snn_data_lake.growth.grower import Grower
from snn_data_lake.growth.neurogenesis_engine import (
    NeurogenesisSelfImprove,
    pack_percept,
    unpack_percept,
)
from snn_data_lake.reservoir import brain_reservoir as br
from snn_data_lake.reservoir import recurrent_pool as rp

D, L, M = 7, 5, 3  # a toy grown model: width 7, 5 units, 3 categories


def _blob(d=D, seed=0):
    rng = np.random.default_rng(seed)
    out = io.BytesIO()
    np.savez(
        out,
        fmt=np.array(NeurogenesisSelfImprove.GROWTH_FORMAT),
        W=rng.standard_normal((L, d)).astype(np.float32),
        b=rng.standard_normal(L).astype(np.float32),
        beta=rng.standard_normal((L, M)).astype(np.float32),
        d_in=np.array(d),
        m_out=np.array(M),
        n_units=np.array(L),
        acc=np.array(0.5),
        ticks=np.array(40),
    )
    return out.getvalue()


def _arrays(blob):
    with np.load(io.BytesIO(blob), allow_pickle=False) as z:
        return {k: z[k] for k in z.files}


# ---- the features ----------------------------------------------------------------------------
def test_features_are_the_percept_then_phi_and_a_missing_phi_is_a_zero_tail():
    percept, phi = np.linspace(0.1, 0.9, 9), np.linspace(0.0, 1.0, br.POOL_COLS)
    f = br.features(percept, phi)
    assert len(f) == 9 + br.POOL_COLS and f[:9] == [float(v) for v in percept]
    assert f[9:] == [float(v) for v in phi] and br.POOL_COLS == 256 == rp.N
    assert br.features(percept, None)[9:] == [0.0] * br.POOL_COLS  # "pool absent", never starved
    with pytest.raises(ValueError, match="REFUSED"):
        br.features(percept, np.zeros(255))


# ---- the growth blob: tagged on write, widened by 256 zero columns on read -------------------
def test_widening_a_pre_d14_blob_adds_256_zero_columns_and_leaves_everything_else():
    old = _arrays(_blob())
    new = _arrays(br.widen_growth_blob(_blob()))
    assert new["W"].shape == (L, D + 256) and new["W"].dtype == old["W"].dtype
    assert np.array_equal(new["W"][:, :D], old["W"]) and not new["W"][:, D:].any()
    assert int(new["d_in"]) == D + 256 and int(new[br.GROWTH_TAG]) == 256
    for key in ("b", "beta", "m_out", "n_units", "acc", "ticks", "fmt"):
        assert np.array_equal(new[key], old[key]), key


def test_a_tagged_blob_is_not_widened_again_and_tagging_keeps_W():
    once = br.widen_growth_blob(_blob())
    assert br.widen_growth_blob(once) == once  # idempotent: a post-D14 blob is read as it is
    tagged = br.tag_growth_blob(_blob())
    arrays = _arrays(tagged)
    assert arrays["W"].shape == (L, D) and int(arrays[br.GROWTH_TAG]) == 256
    assert br.tag_growth_blob(tagged) == tagged and br.widen_growth_blob(tagged) == tagged


def test_a_blob_this_rule_cannot_read_is_handed_back_for_the_engine_to_refuse():
    assert br.widen_growth_blob(None) is None and br.widen_growth_blob(b"") == b""
    assert br.widen_growth_blob(b"not an npz") == b"not an npz"
    bad = _arrays(_blob())
    bad["d_in"] = np.array(D + 1)  # W's width disagrees with d_in
    out = io.BytesIO()
    np.savez(out, **bad)
    assert br.widen_growth_blob(out.getvalue()) == out.getvalue()


def _ulps(a, b):
    ia, ib = a.view(np.int32).astype(np.int64), b.view(np.int32).astype(np.int64)
    return int(np.max(np.abs(ia - ib)))


def test_a_widened_model_predicts_the_same_on_zero_padded_old_inputs():
    # the real engine restores both blobs; the 10-input max-ulp probe is printed BEFORE the byte
    # comparison (reviewer-4 advisory): extra zero terms may change a BLAS summation order
    old_eng, new_eng = NeurogenesisSelfImprove(), NeurogenesisSelfImprove()
    assert old_eng.restore_growth_state(_blob()) and new_eng.restore_growth_state(
        br.widen_growth_blob(_blob())
    )
    assert new_eng._model.d_in == D + 256 and old_eng._model.d_in == D
    x = np.random.default_rng(1).random((10, D)).astype(np.float32)
    x_pad = np.concatenate([x, np.zeros((10, 256), np.float32)], axis=1)
    import torch

    om, nm = old_eng._model, new_eng._model

    def rates(model, inputs):
        with torch.no_grad():
            t = torch.tensor(inputs, device=model.device)
            return model._rates(t, model.W, model.b).cpu().numpy()

    old_r, new_r = rates(om, x), rates(nm, x_pad)
    print("max ulp over the 10-input probe:", _ulps(old_r, new_r))
    assert old_r.shape == new_r.shape and _ulps(old_r, new_r) == 0  # byte-equal on this probe
    old_d = om.decide(torch.tensor(old_r, device=om.device)).cpu().numpy()
    new_d = nm.decide(torch.tensor(new_r, device=nm.device)).cpu().numpy()
    assert np.array_equal(old_d, new_d)


# ---- the percept events: pre-D14 events are padded, the lake record is never touched ---------
def _event(width, kind="percept", encoder=None):
    x = [0.25] * width
    return {
        "kind": kind,
        "x": pack_percept(x),
        "encoder": encoder or f"arm.percept gained width={width}",
        "seq": "1",
    }


def test_pre_d14_percept_events_are_padded_with_256_zeros_and_the_width_they_declare():
    events = [_event(D), _event(D, kind="teach"), _event(D + 2)]
    out = br.pad_percept_events(events, D)
    assert out[0]["encoder"] == f"arm.percept gained width={D + 256}"
    assert unpack_percept(out[0]["x"]) == [0.25] * D + [0.0] * 256
    assert out[1] == events[1]  # another kind passes untouched
    assert out[2] == events[2]  # a stranger width passes untouched: the engine counts it
    assert events[0]["encoder"] == f"arm.percept gained width={D}"  # the input is not mutated
    assert br.pad_percept_events([_event(D + 256)], D) == [_event(D + 256)]  # a post-D14 event


def test_with_no_record_only_a_registered_pre_d14_width_is_padded():
    """t1110-reviewer-b #11334 B1: with no usable projection record (d None) the rule used to pad
    EVERY percept event, so an event a D14 brain wrote (320 wide) became 576 wide, a width nobody
    registered, and the engine refused it. With d None an event is padded only when the width it
    would get is a registered percept encoder (64 -> 320 is; 320 -> 576 and toy widths are not)."""
    from snn_data_lake.substrate.learner_events import KIND_SPECS

    encoders = KIND_SPECS["percept"]["encoders"]
    assert (
        "arm.percept gained width=320" in encoders
        and "arm.percept gained width=576" not in encoders
    )
    d14_written = _event(64 + 256)
    assert br.pad_percept_events([d14_written], None) == [d14_written]  # RED on c5: padded to 576
    out = br.pad_percept_events([_event(64)], None)  # a pre-D14 home: the old event still widens
    assert out[0]["encoder"] == "arm.percept gained width=320"
    assert unpack_percept(out[0]["x"]) == [0.25] * 64 + [0.0] * 256
    strangers = [_event(D), _event(D + 2)]  # widths no registered encoder is 256 above
    assert br.pad_percept_events(strangers, None) == strangers  # RED on c5: both were padded
    mixed = br.pad_percept_events([_event(64), d14_written, _event(64, kind="teach")], None)
    assert [e["encoder"][-3:] for e in mixed] == ["320", "320", "=64"]


def test_events_this_rule_cannot_read_pass_untouched():
    bad_x = dict(_event(D), x="%%%not base64%%%")
    bad_enc = _event(D, encoder="synthetic.stream.k5")
    lying = dict(_event(D), encoder=f"arm.percept gained width={D + 1}")  # declared != len(x)
    assert br.pad_percept_events([bad_x, bad_enc, lying], D) == [bad_x, bad_enc, lying]
    assert struct.calcsize("<d") == 8  # pack_percept's float64 contract the padding relies on


# ---- the record is written once, durably, before any widened event ----------------------------
def _stub_save(monkeypatch):
    from snn_data_lake.substrate import home

    calls = []
    monkeypatch.setattr(home, "save_state", lambda name, obj: calls.append((name, obj)) or True)
    return calls


def test_the_record_is_written_when_it_first_exists_and_again_only_when_it_changes(monkeypatch):
    calls = _stub_save(monkeypatch)
    res = br.BrainReservoir(0)
    assert res.flush(True) is False and calls == []  # no P yet: nothing to write
    res.project(np.full(12, 0.5))
    assert res.flush(True) is True and len(calls) == 1
    assert res.flush(True) is False and len(calls) == 1  # unchanged: nothing is written again
    res.proj = res.proj.copy()
    res.d = 13  # a changed record is written
    assert res.flush(True) is True and len(calls) == 2


# ---- through the brain: the grower is fed the percept then phi ---------------------------------
def _ticks_until(brain, condition, limit=240):
    for _ in range(limit):
        brain.tick()
        if condition():
            return
    raise AssertionError("VOID: the condition never held inside the tick budget")


def test_the_grower_is_fed_the_percept_then_the_pools_phi(monkeypatch):
    seen = {"features": [], "phi": []}
    real_observe, real_percept = Grower.observe, rp._Pool.percept

    def observe(self, features, category):
        seen["features"].append(list(features))
        return real_observe(self, features, category)

    def percept(self, x):
        out = real_percept(self, x)
        seen["phi"].append(list(out))
        return out

    monkeypatch.setattr(Grower, "observe", observe)
    monkeypatch.setattr(rp._Pool, "percept", percept)
    brain = make_brain(seed=0, persist=False)
    _ticks_until(brain, lambda: len(seen["phi"]) >= 3)
    d = brain._reservoir.d
    for features, phi in zip(seen["features"], seen["phi"], strict=False):
        assert len(features) == d + 256 and features[d:] == phi  # the percept, then phi, in order
    assert brain.state()["reservoir"]["refusals"] == 0
    brain.close()


def test_a_failing_pool_feeds_the_grower_a_zero_tail_not_nothing(monkeypatch):
    seen = []
    real_observe = Grower.observe
    monkeypatch.setattr(
        Grower, "observe", lambda self, f, c: seen.append(list(f)) or real_observe(self, f, c)
    )

    def boom(self, x):
        raise RuntimeError("kernel fault")

    monkeypatch.setattr(rp._Pool, "percept", boom)
    brain = make_brain(seed=0, persist=False)
    _ticks_until(brain, lambda: len(seen) >= 2)
    assert all(len(f) > 256 and not any(f[-256:]) for f in seen)  # a zero tail: "pool absent"
    assert brain.state()["reservoir"]["faults"] >= 2 and brain._neuro_feed_refusals == 0
    brain.close()


# ---- (c4): events a D14 brain wrote, the tag guard, the failure counter, the first-feed flush --
def test_the_encoder_registry_knows_the_widened_percept_and_nothing_else_new():
    from snn_data_lake.substrate.learner_events import KIND_SPECS

    encoders = KIND_SPECS["percept"]["encoders"]
    assert "arm.percept gained width=64" in encoders  # width-64 events still hydrate
    assert "arm.percept gained width=320" in encoders  # 64 + 256: the percept then phi
    assert "arm.percept gained width=321" not in encoders and len(encoders) == 2


def test_d14_written_events_pass_the_padding_rule_untouched_and_pre_d14_ones_are_padded():
    d14_event = _event(
        D + 256, encoder=f"arm.percept gained width={D + 256}"
    )  # what the sink writes
    assert br.pad_percept_events([d14_event], D) == [d14_event]  # true width: nothing to do
    old = _event(D)
    padded = br.pad_percept_events([old, d14_event], D)
    assert padded[0]["encoder"] == f"arm.percept gained width={D + 256}" and padded[1] == d14_event
    # an event whose declared width misstates its x (the shape the (c4) rule used to repair) is no
    # longer rewritten: the sink cannot write one now, so it passes and the engine counts it
    liar = _event(D + 256, encoder=f"arm.percept gained width={D}")
    assert br.pad_percept_events([liar], D) == [liar]


def test_the_tag_is_written_only_on_a_feature_wide_model_and_a_failed_widening_is_counted():
    before = br._COUNTERS["growth_widen_failures"]
    narrow = br.tag_growth_blob(_blob(), D)  # W is d wide: not d + 256, so it is never tagged
    assert (
        br.GROWTH_TAG not in _arrays(narrow) and br._COUNTERS["growth_widen_failures"] == before + 1
    )
    wide = br.widen_growth_blob(_blob())
    assert br.tag_growth_blob(wide, D) == wide  # a tagged blob is returned as it is
    untagged_wide = _arrays(wide)
    del untagged_wide[br.GROWTH_TAG]
    out = io.BytesIO()
    np.savez(out, **untagged_wide)
    assert br.GROWTH_TAG in _arrays(br.tag_growth_blob(out.getvalue(), D))  # W == d + 256: tagged
    assert br.GROWTH_TAG in _arrays(br.tag_growth_blob(_blob(), None))  # d unknown: legacy tagging
    assert br.widen_growth_blob(b"not an npz") == b"not an npz"
    assert br._COUNTERS["growth_widen_failures"] > before + 1
    assert (
        br.BrainReservoir(0).state()["growth_widen_failures"]
        == br._COUNTERS["growth_widen_failures"]
    )


def test_the_record_is_flushed_before_the_grower_journals_even_when_the_pool_faults(monkeypatch):
    from snn_data_lake.substrate import home

    saved = []
    monkeypatch.setattr(home, "save_state", lambda name, obj: saved.append(obj) or True)

    def boom(self, x):
        raise RuntimeError("kernel fault")

    monkeypatch.setattr(rp._Pool, "percept", boom)
    brain = make_brain(seed=0, persist=True)  # persisting, so the flush is live (throwaway home)
    seen = []
    real_observe = Grower.observe

    def observe(self, features, category):
        seen.append(len(saved))  # how many records were durable when the grower was fed
        return real_observe(self, features, category)

    monkeypatch.setattr(Grower, "observe", observe)
    _ticks_until(brain, lambda: len(seen) >= 2)
    assert (
        brain.state()["reservoir"]["faults"] >= 2 and saved
    )  # a record exists although the pool faulted
    assert seen[0] >= 1  # and it was durable BEFORE the first widened event was fed
    brain.close()


# ---- (c5): no double widening after a base-tree round trip, blocked padding, zero tails -------
def _stub_record(monkeypatch, d):
    import json

    from snn_data_lake.substrate import home

    rec = {"d": d, "crc32": 1, "recording_seed": br.SEED_BASE, "format_version": 1}
    monkeypatch.setattr(home, "load_named_state", lambda name, path=None: json.dumps(rec).encode())


def test_an_untagged_wide_blob_is_not_widened_again_when_the_lake_records_d(monkeypatch):
    # reviewer-b #11269 N1: a BASE build ignores the tag, restores the wide model, re-saves it
    # untagged; widening it again would make d + 512
    _stub_record(monkeypatch, D)
    wide_untagged = _arrays(br.widen_growth_blob(_blob()))
    del wide_untagged[br.GROWTH_TAG]
    out = io.BytesIO()
    np.savez(out, **wide_untagged)
    assert br.widen_growth_blob(out.getvalue()) == out.getvalue()  # d_in 263 != the recorded 7
    assert _arrays(br.widen_growth_blob(_blob()))["W"].shape == (L, D + 256)  # a narrow one widens


def test_the_skip_of_an_untagged_blob_of_another_width_is_counted(monkeypatch):
    # reviewer-b #11401: every other refusal on this path is counted; the skip when W's width
    # differs from the recorded d returned the blob with no counter naming the cause
    _stub_record(monkeypatch, D)
    wide_untagged = _arrays(br.widen_growth_blob(_blob()))
    del wide_untagged[br.GROWTH_TAG]
    out = io.BytesIO()
    np.savez(out, **wide_untagged)
    before = br._COUNTERS["growth_widen_failures"]
    assert br.widen_growth_blob(out.getvalue()) == out.getvalue()  # still skipped, never widened
    assert br._COUNTERS["growth_widen_failures"] == before + 1  # RED on 4ca86806: uncounted
    br.widen_growth_blob(_blob())  # the recorded width: widened, and that is not a failure
    assert br._COUNTERS["growth_widen_failures"] == before + 1


def test_with_no_record_an_untagged_blob_is_a_pre_d14_model_and_widens(monkeypatch):
    from snn_data_lake.substrate import home

    monkeypatch.setattr(home, "load_named_state", lambda name, path=None: None)
    assert _arrays(br.widen_growth_blob(_blob()))["W"].shape == (L, D + 256)


def test_the_disclosed_no_record_asymmetry_between_the_model_rule_and_the_event_rule(monkeypatch):
    """t1110-reviewer #11388 finding (b), DISCLOSED in the PREREG and pinned here so it cannot
    change silently: with NO projection record an untagged model that is already 320 wide is
    widened again to 576 (the model rule has no registry check), while a 320-wide event passes
    untouched (the
    event rule has one). Reached only with no record AND an untagged 320-wide blob, i.e. after a
    base-build round trip of a D14 home whose record never landed."""
    from snn_data_lake.substrate import home

    monkeypatch.setattr(home, "load_named_state", lambda name, path=None: None)
    assert _arrays(br.widen_growth_blob(_blob(d=320)))["W"].shape == (L, 576)
    event = _event(320)
    assert br.pad_percept_events([event], None) == [event]


def test_a_blocked_brain_pads_nothing_and_counts_the_zero_tails(monkeypatch):
    # reviewer-b #11334 (iii): the block comes from a REFUSED lake record, not a flag set by hand
    from snn_data_lake.substrate import home

    monkeypatch.setattr(home, "load_named_state", lambda name, path=None: b"\xff not a record")
    res = br.BrainReservoir(0)
    events = [_event(D), _event(D + 256, encoder=f"arm.percept gained width={D}")]
    assert res.restore().startswith("refused") and res.blocked and res.d is None
    res.project(np.full(D, 0.5))  # a blocked brain still runs: P is drawn at the first percept
    assert res.d == D and res.blocked
    assert res.pad_events(events) == events  # a refused record: the events pass untouched
    res.blocked = False
    assert res.pad_events(events) != events  # unblocked with the recorded d: they are fixed
    assert res.zero_tails == 0
    res.features([0.1] * 3, None)
    res.features([0.1] * 3, np.zeros(256))
    assert res.zero_tails == 1 and res.state()["zero_tails"] == 1  # only the absent phi counts


def test_a_d14_brain_journals_its_percepts_under_their_true_width(monkeypatch):
    # reviewer #11250 B1: the slot said 64 while x held 320 floats, so every restart refused them
    from snn_data_lake.substrate import home

    seen = []
    real = home.save_episode

    def spy(event):
        if event.get("kind") == "percept":
            seen.append(dict(event))
        return real(event)

    monkeypatch.setattr(home, "save_episode", spy)
    brain = make_brain(seed=0, persist=True)
    _ticks_until(brain, lambda: len(seen) >= 3)
    for event in seen:
        x = unpack_percept(event["x"])
        assert event["encoder"] == f"arm.percept gained width={len(x)}"
        assert len(x) == brain._reservoir.d + 256
    brain.close()
