"""D4-DYNAMICS Phase A R2: three wrong-reset plug-ins must FAIL (PREREG e28354d7bfcb, section 4 R2
as amended by A1.B5 (behavioural fingerprint), A2.N-5 (top-level optional `model_fp`) and A2.N-4
(R2(iii) is LIF-only in Phase A)).

Each forger registers as "lif" with LIF's exact params and differs ONLY in `reset`:
(a) no reset; (b) v_reset + 0.5 * thr; (c) correct except the highest-index fired unit of each reset
call (at P=1 that is the highest-index fired unit of the tick; at P>1 it is per partition, a fault
at least as large). If any forger does not fire a red, that red is DELETED, not weakened (D-352).

R2(iii) seating, disclosed: A2.N-5 makes `restore` REFUSE a LIF snapshot into a forger (that is
R2(ii)), so the forger's continuation "from the same state" is seated by restoring into a LIF kernel
(accepted) and building the forger kernel over that restored state, carrying tick_index, the
accumulators and the rings (a test-local transplant; no src path does this).
Every train is read through a TickTrace on the KernelState flag (pool arms:
`pool._kt.state.observer`,
never `pool.observer`), installed after restore, reset to None on exit.
"""

from __future__ import annotations

import io

import d4_dynamics_fixtures as fx
import numpy as np
import pytest

from snn_data_lake.gates.replay_gate import SnapshotRefused, capture, restore
from snn_data_lake.reservoir.kernel_state import TickTrace, TraceRefused
from snn_data_lake.reservoir.kernel_tick import (
    LIF,
    NeuronModel,
    behaviour_fingerprint,
    lif_fingerprint,
)

G = fx.golden()["arms"]
KEYS = fx.arm_keys(include_f3=fx.h01_artifact_path() is not None)
REPLAY_KEYS = [k for k in ("F1/P1/T1/R2", "F1/P8/T4/R2", "F2/9101", "F3") if k in KEYS]
CAPTURE_AT, CONTINUE = 100, 100


def test_f3_cover():
    """A8.5: REPLAY_KEYS silently dropped F3 when its data is absent (as identity.py's cover assert
    forbids). Every golden arm must be in KEYS, so an absent F3 artifact REDs here, never skips."""
    assert sorted(G) == sorted(KEYS), (sorted(set(G) ^ set(KEYS)), "golden arm without data")
    assert "F3" not in G or "F3" in REPLAY_KEYS


#: F1 arms of R2(iii), certified saturated over [CAPTURE_AT, end) by the D-383/D-385 certificate
SAT_KEYS = ["F1/P1/T1/R2", "F1/P8/T4/R2"]


def _reset_none(arrays, fired, v_reset, params):
    return None


def _reset_half_thr(arrays, fired, v_reset, params):
    arrays["v"][fired] = v_reset + 0.5 * arrays["thr"][fired]


def _reset_skip_top(arrays, fired, v_reset, params):
    arrays["v"][fired[:-1]] = v_reset


def _reset_correct(arrays, fired, v_reset, params):
    arrays["v"][fired] = v_reset


def _forger(reset):
    return NeuronModel("lif", LIF.fields, LIF.params, LIF.integrate, LIF.fire, reset)


FORGERS = {
    "a_no_reset": _forger(_reset_none),
    "b_half_thr": _forger(_reset_half_thr),
    "c_skip_top": _forger(_reset_skip_top),
}
CONTROL = _forger(_reset_correct)  # same name, same params, CORRECT reset: must be ACCEPTED


# ---- the behavioural fingerprint (A1.B5) ------------------------------------------------------
def test_fingerprint_separates_every_forger_and_not_the_control():
    lif = lif_fingerprint()
    assert behaviour_fingerprint(LIF) == lif
    assert behaviour_fingerprint(CONTROL) == lif, "identical behaviour must share the fingerprint"
    fps = {name: behaviour_fingerprint(m) for name, m in FORGERS.items()}
    assert all(fp != lif for fp in fps.values()), fps
    assert len(set(fps.values())) == len(fps), fps


# ---- R2(i): each forger differs from every fixture -------------------------------------------
@pytest.mark.parametrize("forger", sorted(FORGERS))
@pytest.mark.parametrize("key", KEYS)
def test_r2_forger_differs_from_fixture(key, forger):
    got = fx.record_arm(key, (FORGERS[forger],))
    try:
        TickTrace.compare(fx.golden_trace(G[key]), got["trace"], expect_ticks=fx.n_ticks(key))
        trains_differ = False
    except AssertionError:
        trains_differ = True
    state_differs = got["end_sha"] != G[key]["end_sha"]
    assert trains_differ or state_differs, f"forger {forger} is invisible on {key}"


# ---- R2(ii): restore refuses across a behaviour change, accepts identical behaviour ----
def _warm(key):
    kt, state, tick, inputs, pool = fx.build_arm(key)
    for x in inputs[:CAPTURE_AT]:
        tick(x)
    return kt, inputs, pool


@pytest.mark.parametrize("key", REPLAY_KEYS)
def test_r2_restore_refuses_forgers_accepts_control(key):
    kt, _inputs, _pool = _warm(key)
    snap = capture(kt, {})
    with np.load(io.BytesIO(snap)) as z:
        assert "model_fp" not in z.files, "a LIF kernel must write no new key (A2.N-5)"
    for name, forger in FORGERS.items():
        target, *_ = fx.build_arm(key, (forger,))
        with pytest.raises(SnapshotRefused):
            restore(snap, target)
        # and the reverse: a forger's own snapshot is refused into a LIF kernel
        fsnap = capture(target, {})
        with np.load(io.BytesIO(fsnap)) as z:
            assert "model_fp" in z.files, f"{name}: a non-LIF kernel must write model_fp"
        lif_target, *_ = fx.build_arm(key)
        with pytest.raises(SnapshotRefused):
            restore(fsnap, lif_target)
    control, *_ = fx.build_arm(key, (CONTROL,))
    restore(snap, control)  # must NOT raise


# ---- R2(iii): the replay criterion; the forger continuation from the same state differs ----
def _continue(state, tick, inputs, record=True):
    if not record:
        return fx.run_flag_off(state, tick, inputs)
    trace, _ = fx.run(state, tick, inputs)
    return trace


def _restored(key, snap):
    kt, state, tick, _inputs, pool = fx.build_arm(key)
    restore(snap, kt)
    return kt, state, tick, pool


def _forger_from(key, snap, forger):
    kt, _state, _tick, pool = _restored(key, snap)
    kf = fx.with_models(kt, (forger,))
    kf.tick_index, kf._acc, kf._rings = kt.tick_index, kt._acc, kt._rings
    if pool is not None:
        pool._kt = kf
        return kf.state, pool.step
    return kf.state, kf.tick


#: A4 (D-383/D-385): forgers (b) and (c) must DIVERGE on F2/9101 and F3 only; on the F1 arms,
#: which the certificate shows reset-invariant by construction, it PREDICTS their continuation
#: EQUALS LIF's, and that is asserted. Forger (a) must diverge on all four fixtures. A4.2 C2: ids
#: say which cases are REDS and which are PREDICTION checks; a prediction carries no red credit.
R2III_CASES = [
    (key, name, not (key in SAT_KEYS and name != "a_no_reset"))
    for key in REPLAY_KEYS
    for name in sorted(FORGERS)
]
R2III_IDS = [f"{k}-{n}-{'red' if d else 'prediction'}" for k, n, d in R2III_CASES]


@pytest.mark.parametrize(("key", "forger", "diverges"), R2III_CASES, ids=R2III_IDS)
def test_r2_replay_continuation(key, forger, diverges):
    kt, inputs, pool = _warm(key)
    snap = capture(kt, {})
    tail = inputs[CAPTURE_AT : CAPTURE_AT + CONTINUE]
    original = _continue(kt.state, pool.step if pool is not None else kt.tick, tail)
    _kt2, state2, tick2, _p2 = _restored(key, snap)
    replay = _continue(state2, tick2, tail)
    TickTrace.compare(original, replay, expect_ticks=CONTINUE)  # byte-identical
    fstate, ftick = _forger_from(key, snap, FORGERS[forger])
    wrong = _continue(fstate, ftick, tail)
    if diverges:
        with pytest.raises(AssertionError):  # a parity FAILURE, never a TraceRefused
            TickTrace.compare(original, wrong, expect_ticks=CONTINUE)
    else:  # the certificate's checked prediction on F1: byte-EQUAL to LIF
        TickTrace.compare(original, wrong, expect_ticks=CONTINUE)


@pytest.mark.parametrize("key", REPLAY_KEYS)
def test_flag_off_refuses(key):
    """R6, replay family: the same continuation compare with the flag OFF raises TraceRefused."""
    kt, inputs, pool = _warm(key)
    snap = capture(kt, {})
    tail = inputs[CAPTURE_AT : CAPTURE_AT + CONTINUE]
    original = _continue(kt.state, pool.step if pool is not None else kt.tick, tail, record=False)
    _kt2, state2, tick2, _p2 = _restored(key, snap)
    replay = _continue(state2, tick2, tail, record=False)
    with pytest.raises(TraceRefused):
        TickTrace.compare(original, replay, expect_ticks=CONTINUE)


# ---- D-383: the F1 saturation CERTIFICATE for R2(iii) (constructive, not "happened not to differ")
#
# Induction over the window [start, end): suppose every rule (LIF, forger b, forger c) has produced
# the LIF train so far. Then every rule's accumulator holds the SAME integers (sums of the same
# spikes through the same int64 bundles), so every rule sees the same `inj` and the same `refrac`
# (set only by spikes). Each rule's membrane is the kernel's exact op `f32(v * decay + inj / scale)`
# (inj int64, scale = 2**frac_bits, decay and thr the kernel's own), monotone non-decreasing in v
# (IEEE round-to-nearest is monotone), so applying that SAME op to a lower bound L and an upper
# bound U over the rules' membranes keeps every rule's v in [L, U]. A unit-tick is CERTIFIED when
# its fire decision cannot depend on the rule:
#   (i)   refractory: refrac > 0 before the tick (identical under all rules; no rule fires);
#   (ii)  crossing:   f32(L * decay + inj / scale) >= thr -- the input alone crosses from the
#                     LOWEST membrane any rule can have left, so every rule fires;
#   (iii) identical:  L == U bitwise (no rule-dependent reset has reached this unit's v yet);
#   (iv)  sub-threshold (admitted by orchestrator D-385): f32(U * decay + inj / scale) < thr --
#                     below threshold from the HIGHEST membrane any rule can have left, so no rule
#                     fires.
# Anything else is uncovered, and is exactly "observable": L' < thr <= U' (some rule may fire,
# another not).
# After a spike the bounds take the post-spike values of the three rules: LIF v_reset, forger b
# f32(v_reset + 0.5 * thr), forger c v_reset, or v' (in [L', U']) for the highest-index fired unit
# of its partition. Full coverage => every rule's train equals LIF's in the window BY CONSTRUCTION.
# Disclosed reading: the orchestrator's (iii) says "did not spike in the window"; here it is "no
# rule-dependent reset has reached this unit yet" (L == U bitwise, a superset); the strict count
# (`identical_strict`, units with no spike in [start, t)) is reported beside it.
KP_KEYS = [k for k in ("F2/9101", "F3") if k in KEYS]
WINDOW_END = CAPTURE_AT + CONTINUE


def _lif_record(key, end=WINDOW_END):
    """One LIF run over [0, end): per tick, the state BEFORE it (v, refrac, owner accumulator +
    drive = inj, all state reads) and the fired units, read from a TickTrace on the state flag."""
    kt, state, _tick, inputs, pool = fx.build_arm(key)
    if pool is not None:
        inputs = [pool._quantize_drive(pool.g * np.asarray(u, np.float64)) for u in inputs]
    n = state.n_units
    owner = np.arange(n) % kt.p_parts
    rec = {"v": [], "refrac": [], "inj": [], "kt": kt, "inputs": inputs[:end]}
    tr = TickTrace()
    state.observer = tr
    try:
        for x in inputs[:end]:
            inj = np.stack(kt._acc)[owner, np.arange(n)]
            rec["inj"].append(inj if x is None else inj + x)
            rec["v"].append(state.arrays["v"].copy())
            rec["refrac"].append(state.arrays["refrac"].copy())
            kt.tick(x)
    finally:
        state.observer = None
    rec["trace"] = tr
    rec["fired"] = [np.frombuffer(b, dtype=np.int64) for _, b in tr.rows]
    return rec


def _certificate(rec, start, end=WINDOW_END, bounds=None):
    kt = rec["kt"]
    thr, p_parts = kt.state.arrays["thr"], kt.p_parts
    scale = float(1 << kt.syn.frac_bits)
    v_reset = np.float32(kt.v_reset)
    b_post = (kt.v_reset + 0.5 * thr).astype(np.float32)  # what forger b stores
    lo, hi = rec["v"][start].copy(), rec["v"][start].copy()
    spiked = np.zeros(kt.state.n_units, dtype=bool)
    keys = ("refractory", "crossing", "identical", "identical_strict", "subthreshold", "observable")
    tally = dict.fromkeys(keys, 0)
    tally["total"], first = 0, None
    for t in range(start, end):
        cur = rec["inj"][t] / scale
        lo2 = (lo * kt.decay + cur).astype(np.float32)
        hi2 = (hi * kt.decay + cur).astype(np.float32)
        gated = rec["refrac"][t] > 0
        crossing = ~gated & (lo2 >= thr)
        identical = ~gated & ~crossing & (lo2.view(np.uint32) == hi2.view(np.uint32))
        # (iv) D-385: f32(U * decay + cur) < thr -- sub-threshold under every rule, no rule fires
        subthreshold = ~gated & ~crossing & ~identical & (hi2 < thr)
        observable = ~gated & (lo2 < thr) & (hi2 >= thr)
        uncovered = ~(gated | crossing | identical | subthreshold)
        assert (uncovered == (observable & ~identical)).all(), f"class partition broken at {t}"
        fired = np.zeros_like(gated)
        fired[rec["fired"][t]] = True
        # LIF itself must agree with every certified class (its v is inside [L, U])
        assert not (crossing & ~fired).any() and not (gated & fired).any(), f"unsound at {t}"
        assert not (identical & fired).any() and not (subthreshold & fired).any(), f"unsound {t}"
        masks = (gated, crossing, identical, identical & ~spiked, subthreshold, observable)
        for name, mask in zip(keys, masks, strict=True):
            tally[name] += int(mask.sum())
        tally["total"] += int(gated.size)
        if first is None and uncovered.any():
            u = int(np.flatnonzero(uncovered)[0])
            first = {"tick": t, "unit": u, "class": "observable"}
        top = np.zeros_like(fired)
        for p in range(p_parts):
            fp = rec["fired"][t][rec["fired"][t] % p_parts == p]
            if fp.size:
                top[fp.max()] = True
        maybe = fired | observable  # units some rule may have fired
        lo = np.where(maybe, np.minimum(lo2, v_reset), lo2).astype(np.float32)
        hi_post = np.where(top | observable, np.maximum(b_post, hi2), b_post)
        hi = np.where(maybe, hi_post, hi2).astype(np.float32)
        spiked |= fired
        if bounds is not None:
            bounds.append((lo.copy(), hi.copy()))
    covered = tally["refractory"] + tally["crossing"] + tally["identical"] + tally["subthreshold"]
    return {"covered": covered, "first_uncovered": first, **tally}


def _onset(rec):
    """The earliest start whose certificate covers every unit-tick up to WINDOW_END."""
    for t0 in range(WINDOW_END):
        c = _certificate(rec, t0)
        if c["covered"] == c["total"]:
            return t0
    return None


@pytest.mark.parametrize("key", SAT_KEYS)
def test_f1_saturation_certificate_covers_continuation(key):
    rec = _lif_record(key)
    bounds = []
    cert = _certificate(rec, CAPTURE_AT, bounds=bounds)
    assert cert["observable"] == 0, f"{key}: reset observable in the window: {cert}"
    assert cert["covered"] == cert["total"], f"{key} NOT certified saturated: {cert}"
    onset = _onset(rec)
    assert onset is not None and onset <= CAPTURE_AT, f"{key}: onset {onset} after capture"
    # soundness witness: each forger seated on the captured state stays inside [L, U] on every
    # window tick and its train equals LIF's (the certificate's claim, observed)
    kt, _inputs, _pool = _warm(key)
    snap = capture(kt, {})
    window = rec["inputs"][CAPTURE_AT:WINDOW_END]
    lif_rows = [(i, b) for i, (_, b) in enumerate(rec["trace"].rows[CAPTURE_AT:WINDOW_END])]
    for name, forger in FORGERS.items():
        if name == "a_no_reset":
            continue  # not covered by the certificate: (a) diverges on F1 (4/4)
        fstate, ftick = _forger_from(key, snap, forger)
        tr = TickTrace()
        fstate.observer = tr
        try:
            for (lo, hi), x in zip(bounds, window, strict=True):
                ftick(x)
                v = fstate.arrays["v"]
                assert (lo <= v).all() and (v <= hi).all(), f"{name} left [L, U]"
        finally:
            fstate.observer = None
        TickTrace.compare(TickTrace.from_rows(lif_rows), tr, expect_ticks=CONTINUE)
    print(f"\nD383 {key} certificate {cert} onset {onset}")


@pytest.mark.parametrize("key", SAT_KEYS)
def test_f1_certificate_red_inside_transient(key):
    """Planted red: a window starting at tick 0 (inside the transient) must FAIL coverage."""
    cert = _certificate(_lif_record(key), 0)
    assert cert["covered"] < cert["total"], f"{key}: certificate covered the transient {cert}"
    print(f"\nD383 {key} start=0 certificate {cert}")


@pytest.mark.parametrize("key", KP_KEYS)
def test_certificate_known_positive_fails_on_f2_f3(key):
    """Known positive: on F2/F3 (where forgers b and c DO diverge in R2(iii)) the certificate must
    find >= 1 unit-tick where the reset is observable, else it is vacuous."""
    cert = _certificate(_lif_record(key), CAPTURE_AT)
    assert cert["observable"] >= 1 and cert["covered"] < cert["total"], cert
    print(f"\nD383 {key} certificate {cert}")


@pytest.mark.parametrize("forger", sorted(FORGERS))
def test_each_forger_diverges_in_r2_iii_somewhere(forger):
    """D-383 (2): every forger's R2(iii) continuation diverges on >= 1 replay fixture."""
    fired_on = []
    for key in REPLAY_KEYS:
        kt, inputs, pool = _warm(key)
        snap = capture(kt, {})
        tail = inputs[CAPTURE_AT:WINDOW_END]
        original = _continue(kt.state, pool.step if pool is not None else kt.tick, tail)
        fstate, ftick = _forger_from(key, snap, FORGERS[forger])
        try:
            TickTrace.compare(original, _continue(fstate, ftick, tail), expect_ticks=CONTINUE)
        except AssertionError:
            fired_on.append(key)
    assert fired_on, f"forger {forger} never diverged in R2(iii)"
    print(f"\nD383 {forger} diverges on {fired_on}")
