"""D11-RECFLAG: one recording flag on KernelState, read by every kernel recorder (D-352).

PREREG lanes/tickets/D11-RECFLAG/PREREG.md (sha 06ef6952), T1-T12 incl. the A1-A3 amendments. Every
red here is a constructed defect that MUST fire; each test asserts both halves (real code passes,
planted defect is caught), so a test that only ever saw green cannot pass for a blind check.
"""

from __future__ import annotations

import copy

import d11_recflag_fixtures as fx
import numpy as np
import pytest

import snn_data_lake.reservoir.recurrent_pool as rp
from snn_data_lake.gates.replay_gate import capture
from snn_data_lake.growth.feed_readout import pool_first_spikes
from snn_data_lake.reservoir.kernel_state import KernelState, TickTrace, TraceRefused
from snn_data_lake.reservoir.recurrent_pool import KernelLsmPool


class _Count:
    """A state-level observer that counts calls and keeps each (fired object, bytes)."""

    def __init__(self):
        self.calls, self.seen = 0, []

    def __call__(self, kt, fired):
        self.calls += 1
        self.seen.append((fired, fired.tobytes()))


# ---- T1: the frame never carries the flag
def test_t1_frame_is_byte_identical_with_flag_on_and_off_and_restores_off():
    off = fx.state_fixture()
    on = fx.state_fixture()
    on.observer = TickTrace()
    assert off.observer is None
    assert on.to_blob() == off.to_blob()
    assert fx.sha(off.to_blob()) == fx.GOLDEN["e"]["raw_golden"]
    back = KernelState.from_blob(on.to_blob())
    assert back is not None and back.observer is None


# ---- T2 (R2): OFF records nothing; ON sees each tick exactly once
def test_t2_flag_off_records_nothing_and_on_sees_every_tick_once():
    kt, rng = fx.golden_net(9001, 1)
    count = _Count()
    kt.state.observer = count
    returned = []
    for _ in range(50):
        returned.append(
            kt.tick(fx.TKT._drive(fx.N_A, rng.choice(fx.N_A, fx.DRIVE_K, replace=False)))
        )
    assert count.calls == 50
    assert all(seen is ret for (seen, _), ret in zip(count.seen, returned, strict=True))
    assert [b for _, b in count.seen] == [r.tobytes() for r in returned]
    kt.state.observer = None
    for _ in range(50):
        kt.tick(fx.TKT._drive(fx.N_A, rng.choice(fx.N_A, fx.DRIVE_K, replace=False)))
    assert count.calls == 50  # +0 with the flag OFF


# ---- T3: the observer is read-only
def _kernel_bytes(kt):
    return (
        {f: a.tobytes() for f, a in kt.state.arrays.items()},
        [a.tobytes() for a in kt._acc],
        repr(kt._rings),
        kt.tick_index,
    )


@pytest.mark.parametrize("threads", [1, 2])
def test_t3_direct_kernel_on_equals_off_and_threads(threads):
    kt_off, off = fx.run_net(9001, threads)
    tr = TickTrace()
    kt_on, on = fx.run_net(9001, threads, observer=tr)
    assert on == off
    assert _kernel_bytes(kt_on) == _kernel_bytes(kt_off)
    assert [b for _, b in tr.rows] == on and [i for i, _ in tr.rows] == list(range(fx.TICKS_A))
    assert fx.sha(fx.framed(on)) == fx.GOLDEN["a"]["golden_t1"]  # threads 1 and 2 both equal golden


@pytest.mark.parametrize("form", ["carried", "reset", "settled"])
@pytest.mark.parametrize("level", ["state", "pool"])
def test_t3_hosted_pool_on_equals_off(form, level):
    off, on = fx.hand_pool(form), fx.hand_pool(form)
    if level == "state":
        on._kt.state.observer = TickTrace()
    else:
        on.observer = lambda _pool, _activity: None
    out_off, out_on = fx.drive_hand(off), fx.drive_hand(on)
    assert [o.tobytes() for o in out_on] == [o.tobytes() for o in out_off]
    assert on.fingerprint() == off.fingerprint()
    assert _kernel_bytes(on._kt)[:3] == _kernel_bytes(off._kt)[:3]


# ---- T4 (R3-v / R3-s, A3 B4): the planted reds against the golden
def _nudge_v_at(ordinal):
    seen = {"n": 0}

    def obs(kt, fired):
        if seen["n"] == ordinal:
            v = kt.state.arrays["v"]
            v[0] = np.nextafter(v[0], np.float32(np.inf))
        seen["n"] += 1

    return obs


def test_t4_r3v_one_ulp_membrane_red_breaks_blob_capture_and_v():
    kt_ref, _ = fx.run_net(9001, 1, ticks=11)
    kt_bad, _ = fx.run_net(9001, 1, ticks=11, observer=_nudge_v_at(10))
    kt_bad.state.observer = None
    assert kt_bad.state.to_blob() != kt_ref.state.to_blob()  # (e) bytes
    assert capture(kt_bad, {}) != capture(kt_ref, {})  # (f) bytes
    assert (
        kt_bad.state.arrays["v"].tobytes() != kt_ref.state.arrays["v"].tobytes()
    )  # T3's v compare
    # and the control: the un-nudged twin equals the reference byte for byte
    kt_twin, _ = fx.run_net(9001, 1, ticks=11, observer=_nudge_v_at(10_000))
    kt_twin.state.observer = None
    assert capture(kt_twin, {}) == capture(kt_ref, {})


def _force_spike(first=10, last=20):
    """R3-s: at the first ordinal in [first, last] with a unit that did not fire and has refrac 0,
    set that unit's threshold to -1e30 once. `done` records the ordinal used (None = VOID)."""
    state = {"n": 0, "done": None}

    def obs(kt, fired):
        n = state["n"]
        state["n"] += 1
        if state["done"] is not None or not first <= n <= last:
            return
        fired_set = set(fired.tolist())
        refrac = kt.state.arrays["refrac"]
        free = [j for j in range(kt.state.n_units) if j not in fired_set and refrac[j] == 0]
        if free:
            kt.state.arrays["thr"][free[0]] = np.float32(-1e30)
            state["done"] = n

    return obs, state


def test_t4_r3s_spike_forcing_red_breaks_trains_a():
    obs, st = _force_spike()
    _, trains = fx.run_net(9001, 1, observer=obs)
    assert st["done"] == 10
    assert fx.sha(fx.framed(trains)) != fx.GOLDEN["a"]["golden_t1"]


def test_t4_r3s_is_void_for_b_8_ticks_never_reach_ordinal_10():
    """PREREG A3 B4: no eligible ordinal in [10, 20] -> R3-s is VOID for that item, recorded, never
    credited. Item (b) runs 8 percepts at TUNED T_in = 1: exactly 8 ticks, ordinals 0..7."""
    pool = fx.golden_pool()
    obs, st = _force_spike()
    pool._kt.state.observer = obs
    fx.percept_sha(pool)
    assert st["n"] == 8 and st["done"] is None  # VOID, by count


def test_t4_r3s_is_void_for_g_one_episode_is_3_ticks():
    """PREREG A3 B4, the same VOID-by-count as (b), measured on the first run: one teaching
    episode of problem U drives the engine's pool for exactly 3 ticks (ordinals 0..2), so no
    ordinal in [10, 20] exists. (g) is not credited for trains; it pins the reader's carrier."""
    reader, episode = fx.posed_reader(9001)
    obs, st = _force_spike()
    reader.drive._pool._kt.state.observer = obs
    reader.drive.walk(episode)
    reader.drive._pool._kt.state.observer = None
    assert st["n"] == 3 and st["done"] is None  # VOID, by count


# ---- T5 (R4): the pool-level flag survives reset_carriers
@pytest.mark.parametrize("form", ["reset", "settled"])
def test_t5_pool_flag_survives_rebuilds(form, monkeypatch):
    calls = []
    pool = fx.hand_pool(form)
    pool.observer = lambda _p, a: calls.append(a)
    fx.drive_hand(pool)
    assert len(calls) == fx.HAND_TICKS[form]
    # the planted red: a _start that drops the flag must give a count mismatch
    real = KernelLsmPool._start

    def dropping(self):
        real(self)
        self._kt.state.observer = None

    monkeypatch.setattr(KernelLsmPool, "_start", dropping)
    planted_calls = []
    planted = fx.hand_pool(form)
    planted.observer = lambda _p, a: planted_calls.append(a)
    fx.drive_hand(planted)
    assert len(planted_calls) == 2 != fx.HAND_TICKS[form]


# ---- T6: the pool signature, activity bytes and current.s
def test_t6_pool_signature_activity_bytes_and_current_s():
    pool = fx.hand_pool("settled")
    seen = []

    def obs(current, activity):
        assert current is pool and activity.dtype == np.float64
        seen.append((activity.tobytes(), current.s.tobytes(), (activity != 0).tobytes()))

    pool.observer = obs
    returned = [pool._tick(np.asarray(u, dtype=np.float64)).tobytes() for u in rp.HAND_U]
    assert [a for a, _, _ in seen] == returned
    assert all(s == mask for _, s, mask in seen)  # current.s is THIS tick's mask


# ---- T7: the forward twin is still observed through its own site
def test_t7_forward_twin_record_is_golden():
    rec = rp._record(fx.forward_twin(), rp.cycled_fixture(fx.PERCEPTS_B))
    assert rec == fx.GOLDEN["c"]["forward"]
    assert rec["steps"] == fx.PERCEPTS_B


# ---- T8: deepcopy with a pool-level callback
def test_t8_deepcopy_shares_callback_bound_to_copy():
    pool = fx.hand_pool("carried")
    who = []
    pool.observer = lambda current, _a: who.append(current)
    dup = copy.deepcopy(pool)
    assert dup.observer is pool.observer
    dup.percept_drive(rp.HAND_U[0])
    pool.percept_drive(rp.HAND_U[0])
    assert who[:2] == [dup, dup] and who[2:] == [pool, pool]


# ---- T9 (R1, A3 B3): the call-site scan
INCUMBENT_TICK = """
class _Pool:
    def _tick(self, u):
        activity = self.step(u)
        if self.observer is not None:
            self.observer(self, activity)
        return activity
"""

EXPECTED_SITES = {
    ("reservoir/kernel_tick.py", "KernelTick.tick"),
    ("reservoir/recurrent_pool.py", "_FloatTwin.step"),
    ("reservoir/recurrent_pool.py", "KernelLsmPool._adapter"),
    ("growth/feed_readout.py", "pool_first_spikes.collect"),
}

PLANTED = {
    "P-a": "class C:\n    def f(self, x, y):\n        self.observer(x, y)\n",
    "P-a'": "class C:\n    def f(self, x, y):\n        self._observer(x, y)\n",
    "P-b": "class C:\n    def f(self, x, y):\n        o = self.state.observer\n        o(x, y)\n",
    "P-b'": "def f(p):\n    ob, z = p.observer, 1\n    def g():\n        ob(1, 2)\n    return g\n",
    "P-c": "def f(s):\n    getattr(s, 'observer')(1, 2)\n",
}


def test_t9_known_positive_incumbent_tick_is_one_site():
    assert fx.observer_call_sites(INCUMBENT_TICK) == [("_Pool._tick", 6)]


def test_t9_src_has_exactly_the_four_expected_sites():
    sites = fx.src_observer_sites()
    assert len(sites) == 4, sites
    assert {(rel, qual) for rel, qual, _ in sites} == EXPECTED_SITES


@pytest.mark.parametrize("name", sorted(PLANTED))
def test_t9_each_planted_site_adds_exactly_one(name):
    assert len(fx.observer_call_sites(PLANTED[name])) == 1


def test_t9_unrelated_local_call_adds_zero():
    assert fx.observer_call_sites("def f(g):\n    obs = 3\n    g(obs)\n") == []


def test_t9_r1_no_step_appends_its_output_and_the_planted_one_is_caught():
    assert fx.src_appending_steps() == []  # allowlist: exactly 0 entries
    planted = (
        "class P:\n    def step(self, u):\n        s = u > 0\n        self.log.append(s.copy())\n"
        "        return s.astype(float)\n"
    )
    assert fx.appending_steps(planted) == [("step", 4)]
    counter = (
        "class P:\n    def step(self, u):\n        self.multi += int(u.sum())\n        return u\n"
    )
    assert fx.appending_steps(counter) == []


def test_t9_a2_no_standin_trace_class_and_the_planted_one_is_caught():
    assert fx.tree_standin_trace_classes() == []
    planted = (
        "from x import TickTrace\nclass Fake:\n    rows = ()\n"
        "TickTrace.compare(Fake(), Fake(), expect_ticks=1)\n"
    )
    assert fx.standin_trace_classes(planted) == [("Fake", 3)]


# ---- T10 (A1.I, A2): compare's refusals and from_rows
def _live(n=5):
    _, trains = fx.run_net(9001, 1, ticks=n, observer=(tr := TickTrace()))
    return tr


def test_t10_compare_refusals_and_verdicts():
    a, b = _live(), _live()
    assert TickTrace.compare(a, b, expect_ticks=5) is None
    with pytest.raises(TraceRefused, match="empty"):
        TickTrace.compare(TickTrace(), b, expect_ticks=5)
    with pytest.raises(TraceRefused, match="partial"):
        TickTrace.compare(a, b, expect_ticks=6)
    rows = list(a.rows)
    gapped = TickTrace.from_rows(
        [rows[0], rows[1], (3, rows[2][1]), (4, rows[3][1]), (5, rows[4][1])]
    )
    with pytest.raises(TraceRefused, match="contiguous"):
        TickTrace.compare(gapped, b, expect_ticks=5)
    flipped = rows[:4] + [
        (4, bytes([rows[4][1][0] ^ 1]) + rows[4][1][1:] if rows[4][1] else b"\x01")
    ]
    with pytest.raises(AssertionError, match="ordinal 4"):
        TickTrace.compare(TickTrace.from_rows(flipped), b, expect_ticks=5)


def test_t10_from_rows_a2():
    live = _live()
    with pytest.raises(TraceRefused):
        TickTrace.compare(TickTrace.from_rows([]), live, expect_ticks=5)
    r = list(live.rows)
    with pytest.raises(TraceRefused):
        TickTrace.compare(TickTrace.from_rows([r[0], r[1], (3, r[3][1])]), live, expect_ticks=3)
    assert TickTrace.compare(TickTrace.from_rows(live.rows), live, expect_ticks=5) is None
    with pytest.raises(TypeError):
        TickTrace.from_rows([(0, "not-bytes")])
    with pytest.raises(TypeError):
        TickTrace.compare(live.rows, live, expect_ticks=5)  # never a stand-in


# ---- T11 (A3 B1): a correct multi-percept run passes; a dropped tick refuses
def _traced(form, wrap=None):
    pool = fx.hand_pool(form)
    tr = TickTrace()
    old_style = []

    def obs(kt, fired):
        old_style.append((kt.tick_index - 1, fired.tobytes()))
        tr(kt, fired)

    pool._kt.state.observer = obs if wrap is None else wrap(obs)
    fx.drive_hand(pool)
    return tr, TickTrace.from_rows(old_style)


@pytest.mark.parametrize("form", ["carried", "reset", "settled"])
def test_t11_correct_multi_percept_run_passes(form):
    a, old_a = _traced(form)
    b, _ = _traced(form)
    assert TickTrace.compare(a, b, expect_ticks=fx.HAND_TICKS[form]) is None
    if form != "carried":  # the superseded kt.tick_index - 1 numbering, reconstructed: it refuses
        with pytest.raises(TraceRefused, match="contiguous"):
            TickTrace.compare(old_a, b, expect_ticks=fx.HAND_TICKS[form])


def _skip_4th(obs):
    n = {"k": 0}

    def w(kt, fired):
        n["k"] += 1
        if n["k"] != 4:
            obs(kt, fired)

    return w


def _double_4th(obs):
    n = {"k": 0}

    def w(kt, fired):
        n["k"] += 1
        obs(kt, fired)
        if n["k"] == 4:
            obs(kt, fired)

    return w


@pytest.mark.parametrize("form", ["reset", "settled"])
@pytest.mark.parametrize("wrap", [_skip_4th, _double_4th])
def test_t11_dropped_or_doubled_tick_refuses(form, wrap):
    good, _ = _traced(form)
    bad, _ = _traced(form, wrap)
    assert len(bad.rows) == fx.HAND_TICKS[form] + (1 if wrap is _double_4th else -1)
    with pytest.raises(TraceRefused, match="partial"):
        TickTrace.compare(bad, good, expect_ticks=fx.HAND_TICKS[form])


# ---- T12 (A3 B2): a state-level recorder survives reset and join; deepcopy and mixing refuse
def _section1_start(real):
    def planted(self):  # the superseded section-1 body: adapter-or-None only
        real(self)
        self._kt.state.observer = self._adapter if self._observer is not None else None

    return planted


def test_t12_reset_carries_state_level_recorder(monkeypatch):
    pool = fx.hand_pool("reset")
    tr = TickTrace()
    pool._kt.state.observer = tr
    fx.drive_hand(pool)
    assert len(tr.rows) == 6
    monkeypatch.setattr(KernelLsmPool, "_start", _section1_start(KernelLsmPool._start))
    planted = fx.hand_pool("reset")
    ptr = TickTrace()
    planted._kt.state.observer = ptr
    fx.drive_hand(planted)
    assert len(ptr.rows) == 2
    with pytest.raises(TraceRefused, match="partial"):
        TickTrace.compare(ptr, tr, expect_ticks=6)


def _join_run(tr):
    pool = rp.make_pool("lsm", rp_tuned(), rp.DEV_SEED, "carried", window=4)
    pool._kt.state.observer = tr
    pool.percept(rp.cycled_fixture(1)[0])
    before = len(tr.rows)
    pool.join(-1, 4100, rp.w_in(rp.DEV_SEED, rp.N + 1)[rp.N], coin=True)
    installed = pool._kt.state.observer is tr
    pool.percept(rp.cycled_fixture(2)[1])
    return before, installed, len(tr.rows), pool


def rp_tuned():
    from snn_data_lake.instruments import carried_state_campaign as cs

    return cs.TUNED


def test_t12_join_carries_state_level_recorder(monkeypatch):
    before, installed, after, pool = _join_run(TickTrace())
    assert installed and after == before + pool.t_in
    monkeypatch.setattr(KernelLsmPool, "_start", _section1_start(KernelLsmPool._start))
    p_before, p_installed, p_after, _ = _join_run(TickTrace())
    assert not p_installed and p_after == p_before  # the planted defect is visible


def test_t12_deepcopy_refuses_state_level_and_planted_copy_is_caught(monkeypatch):
    pool = fx.hand_pool("carried")
    pool._kt.state.observer = TickTrace()
    with pytest.raises(ValueError, match="deepcopy"):
        copy.deepcopy(pool)
    real = KernelLsmPool.__deepcopy__

    def planted(self, memo):  # the superseded body: no refusal, the recorder silently dropped
        held = self._kt.state.observer
        self._kt.state.observer = None
        try:
            return real(self, memo)
        finally:
            self._kt.state.observer = held

    monkeypatch.setattr(KernelLsmPool, "__deepcopy__", planted)
    dup = copy.deepcopy(pool)  # no refusal: the red the real code prevents
    assert dup.observer is None and pool.observer is not None


def test_t12_mixing_refuses_everywhere():
    from snn_data_lake.readout.posed_problem import PosedRefused

    pool = fx.hand_pool("carried")
    pool._kt.state.observer = TickTrace()
    with pytest.raises(ValueError, match="one install point"):
        pool.observer = lambda *_: None
    assert isinstance(pool.observer, TickTrace)  # the getter shows the state-level recorder
    other = fx.hand_pool("reset")
    other.observer = lambda *_: None
    other._kt.state.observer = TickTrace()  # overwrites the adapter behind the pool's back
    with pytest.raises(ValueError, match="overwrote"):
        other.reset_carriers()
    reader, _ = fx.posed_reader(9001)
    reader.drive._pool._kt.state.observer = TickTrace()
    with pytest.raises(PosedRefused):
        reader.state_dict()
    fr = fx.fr_pool()
    fr._kt.state.observer = TickTrace()
    with pytest.raises(ValueError, match="one install point"):
        pool_first_spikes(fr, np.zeros(64), np.array([0.6, 0.0, 0.0]))


def test_t12_pool_level_survives_join():
    pool = rp.make_pool("lsm", rp_tuned(), rp.DEV_SEED, "carried", window=4)
    seen = []
    pool.observer = lambda current, _a: seen.append(current.n)
    pool.percept(rp.cycled_fixture(1)[0])
    pool.join(-1, 4100, rp.w_in(rp.DEV_SEED, rp.N + 1)[rp.N], coin=True)
    pool.percept(rp.cycled_fixture(2)[1])
    assert seen == [rp.N] * pool.t_in + [rp.N + 1] * pool.t_in


def test_t12_getter_refuses_a_pool_callback_overwritten_at_state_level():
    """#8831 N1: a state-level recorder written over a pool-level adapter silently drops the pool
    callback. The getter refuses instead of returning the dead callback."""
    pool = fx.hand_pool("carried")
    cb = lambda *_: None  # noqa: E731
    pool.observer = cb
    assert pool.observer is cb  # control: intact pool-level install reads back
    pool._kt.state.observer = TickTrace()  # overwrites the adapter behind the pool's back
    with pytest.raises(ValueError, match="overwrote"):
        _ = pool.observer
    cleared = fx.hand_pool("carried")
    cleared.observer = cb
    cleared._kt.state.observer = None  # cleared at state level: the callback is dead too
    with pytest.raises(ValueError, match="overwrote"):
        _ = cleared.observer
    bare = fx.hand_pool("carried")
    assert bare.observer is None  # control: nothing installed, nothing refused
