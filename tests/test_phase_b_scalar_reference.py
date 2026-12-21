"""D4 A23: the delegating scalar owners against the reference recorded BEFORE delegation.

The record (fixtures/phase_b_scalar_reference.json, commit 14824630) is never regenerated after
delegation. Every owner runs through its SoA plug-in on one unit, at float64 and at float32 (the
kernel's precision), A23.4 (a)-(d).

STORED SINE INPUTS, DATED 2026-12-11 (C+D signed 16:40Z; reds' intents committed before the build).
Cause: on win32 (lane a8c087135, numpy 2.5.1) resonate/sine5's INPUT differs at sample 17 by 1 ulp
(the generator's `math.sin` is the platform libm); the state update matched until step 372.
Fix (C's step 2a, D withdrew the platform pin): record schema v2 stores each resonate sine drive's
exact f64 inputs (`input_hex`, with the generating host and sha), and the free run reads them.
Scope: the stored inputs serve THIS reference test only; nothing in the engine reads input_hex.
Reds:
- V1-EQUAL: v2 with its additions removed and schema v1 re-serialises to v1's exact bytes.
- STORED-DRIVES: the three sine drives come from input_hex, 2,000 samples each.
- GENERATOR (D's form; C's report-only form is the losing position): regenerated sine inputs are
  EXACT on the record's own platform and libm; elsewhere <= 1 ulp per sample, generator only, and
  the largest gap is always reported. A platform truly 2 ulp off gets a dated note with its
  measured gap; the bound is never widened silently.
- TEETH: (a) a planted 1-ulp input at sine5 sample 17 changes the final state (the free-run
  comparison fails); (b) a planted 2-ulp generator change fails the generator red; (c) a planted
  +5% amplitude on one sample before the first spike moves the spike list.
  AMENDED AT BUILD (dated 2026-12-11): (a) and (c) as written had no teeth (measured: no single
  1-ulp sample in the first 400 moves the final state; +5% up to 2x on 1-5 samples before the
  first spike moves no spike). Planted forms now: (a) every sample +1 ulp; (c) the whole drive
  at +5%. (b) unchanged. Record line (C+D 16:46Z, stored_inputs.limits): the final-state check
  does not detect an isolated 1-ulp change at any single sample in the first 400 (rounding absorbs
  it); it guards systematic input changes, not single-sample noise.
- EXCEPTION ENTRIES, DATED 2026-12-11 (C+D 16:46Z; win32 lane 778d0c7c3: generator 2 ulp off on
  62/71/55 samples of sine5/10/15, fixed CRT sin values; the free run on stored inputs passed).
  Reds (intents, committed before the build): an exact per-host exception list in
  fixtures/phase_b_sine_exceptions.json keyed to sys_platform + CRT (ucrtbase version, read at test
  time) / libc + Python build + numpy, citing the lane sha, with its sha256 and the full sequence
  sha256; on a matching key the observed deviation list must EQUAL the stored list; elsewhere exact
  on the record platform, <= 1 ulp otherwise, largest gap always printed; entries checked complete
  and self-consistent; teeth under the entry: (b) +2 ulp at sine5 sample 17 fails, (C) one extra
  1-ulp change at an unlisted sample fails. A CRT or numpy change falls off the key and fails.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import math
import pathlib

import numpy as np
import pytest

FIX = pathlib.Path(__file__).resolve().parent / "fixtures"
REF_V1_PATH = FIX / "phase_b_scalar_reference.json"
REF = json.loads((FIX / "phase_b_scalar_reference_v2.json").read_text())
ONE = slice(0, 1)
SINE_LABELS = ("sine5", "sine10", "sine15")


def _gen():
    spec = importlib.util.spec_from_file_location(
        "_a23_gen", FIX / "make_phase_b_scalar_reference.py"
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


GEN = _gen()
GENERATED = GEN.drives()  # this platform's generator output (the generator red reads it)


def _stored(label):
    return [float.fromhex(x) for x in REF["owners"]["resonate"]["drives"][label]["input_hex"]]


#: the drives every free run uses: the generator's, except the resonate sine drives, which come from
#: the record's stored inputs (2026-12-11, C+D) so every platform runs the same f64 inputs
DRIVES = {
    name: {
        lab: (_stored(lab) if name == "resonate" and lab in SINE_LABELS else d)
        for lab, d in by.items()
    }
    for name, by in GENERATED.items()
}


class Owner:
    """One owner's plug-in on one unit: physical state tuple <-> plug-in arrays (offsets =
    coordinate shifts), and the per-step call the scalar class makes."""

    def __init__(self, model, fields, offsets, decay=0.0, thr=None, fold=None):
        self.model, self.fields, self.offsets, self.decay, self.thr = (
            model,
            fields,
            offsets,
            decay,
            thr,
        )
        self.fold = fold or (
            lambda st: st
        )  # recorded state -> kernel state (izhikevich's pending reset)

    def arrays(self, state, dtype):
        st = self.fold(tuple(state))
        arr = {
            f: np.array([x + o], dtype=dtype)
            for f, x, o in zip(self.fields, st, self.offsets, strict=True)
        }
        arr.setdefault("v", np.zeros(1, dtype))
        if self.thr is not None:
            arr["thr"] = np.array([self.thr], dtype)
        return arr

    def state(self, arr):
        return tuple(float(arr[f][0]) - o for f, o in zip(self.fields, self.offsets, strict=True))

    def step(self, arr, c):
        m = self.model
        m.integrate(arr, ONE, np.array([float(c)]), self.decay, m.params)
        fired = bool(m.fire(arr, ONE, m.params)[0])
        if fired:
            m.reset(arr, ONE, 0.0, m.params)
        return fired


def _owners(neuter=False):
    from snn_data_lake.growth.adex_neuron import adex_model
    from snn_data_lake.growth.alif_neuron import alif_model
    from snn_data_lake.growth.izhikevich_neuron import REGIMES, izhikevich_model
    from snn_data_lake.growth.resonate_and_fire import resonate_model
    from snn_data_lake.growth.srm_neuron import srm_model

    a, b, c, d = REGIMES["regular-spiking"]

    def izh_fold(
        st,
    ):  # the adapter resets at the top of the NEXT step; the kernel in the crossing step
        v, u = st
        return (c, u + d) if v >= 30.0 else (v, u)

    izh = izhikevich_model(scale=1.0)
    if neuter:
        izh = type(izh)(
            izh.name,
            izh.fields,
            tuple((k, 0.0 if k == "d" else x) for k, x in izh.params),
            izh.integrate,
            izh.fire,
            izh.reset,
        )
    return {
        "alif": Owner(
            alif_model(beta=0.0 if neuter else 1.5, tau_a=200.0),
            ("v", "a"),
            (0.0, 0.0),
            decay=math.exp(-1.0 / 10.0),
            thr=1.0,
        ),
        "adex": Owner(
            adex_model(scale=1.0, **({"b": 0.0} if neuter else {})), ("v", "w"), (70.0, 0.0)
        ),
        "resonate": Owner(
            resonate_model(freq_hz=0.0 if neuter else 10.0, scale=1.0), ("v", "y"), (0.0, 0.0)
        ),
        "srm": Owner(
            srm_model(eta0=0.0 if neuter else 2.0), ("psp_m", "psp_s", "eta_r"), (0.0, 0.0, 0.0)
        ),
        "izhikevich": Owner(izh, ("v", "u"), (65.0, 65.0 * b), fold=izh_fold),
    }


def _free_run(owner, drive, dtype):
    arr = {f: np.array([0.0], dtype) for f in owner.fields}
    arr.setdefault("v", np.zeros(1, dtype))
    if owner.thr is not None:
        arr["thr"] = np.array([owner.thr], dtype)
    spikes = [t for t, c in enumerate(drive) if owner.step(arr, c)]
    return spikes, owner.state(arr)


def _ref_spikes(name, label):
    sp = REF["owners"][name]["drives"][label]["spikes"]
    if (
        name == "izhikevich"
    ):  # recorded at the top of the next step; the kernel fires in the crossing step
        return [t - 1 for t in sp]
    return sp


def _tol(ref, before, offset, dtype):
    return 4.0 * float(np.spacing(dtype(max(abs(ref), abs(before), abs(offset), 1e-300))))


def test_record_names_its_unchanged_generator():
    sha = hashlib.sha256((FIX / "make_phase_b_scalar_reference.py").read_bytes()).hexdigest()[:12]
    assert REF["generator_sha12"] == sha and REF["schema"] == "d4.a23.scalar_reference.v2"


def test_v2_minus_its_additions_is_v1_byte_for_byte():
    """V1-EQUAL: the v2 record adds input_hex and stored_inputs only."""
    import copy

    v1 = copy.deepcopy(REF)
    v1["schema"] = "d4.a23.scalar_reference.v1"
    del v1["stored_inputs"]
    for lab in SINE_LABELS:
        del v1["owners"]["resonate"]["drives"][lab]["input_hex"]
    assert (json.dumps(v1, indent=1) + "\n").encode() == REF_V1_PATH.read_bytes()


def test_the_sine_drives_are_the_stored_inputs():
    """STORED-DRIVES; scope: nothing in the engine reads input_hex (this test's fixture only)."""
    meta = REF["stored_inputs"]
    assert meta["labels"] == [f"resonate/{lab}" for lab in SINE_LABELS]
    assert set(meta["host"]) >= {"sys_platform", "os", "libc", "python", "numpy"}
    assert meta["generated_on_commit"] and "nothing in the engine" in meta["scope"]
    assert meta["limits"].startswith("the final-state check does not detect an isolated 1-ulp")
    for lab in SINE_LABELS:
        assert DRIVES["resonate"][lab] == _stored(lab) and len(_stored(lab)) == REF["steps"]


def _ordered(x):
    """IEEE-754 double -> an integer that orders like the value (adjacent doubles differ by 1)."""
    import struct

    i = struct.unpack("<q", struct.pack("<d", float(x)))[0]
    return i if i >= 0 else -(i & 0x7FFFFFFFFFFFFFFF)


def _ulp_delta(generated, stored):
    """Signed distance in ulp steps from the stored value to the generated one (exact integer)."""
    return _ordered(generated) - _ordered(stored)


def _deviations(generated):
    """Sorted [label, sample, signed ulp delta] for each generated sine sample != the stored."""
    return sorted(
        [lab, i, _ulp_delta(g, s)]
        for lab in SINE_LABELS
        for i, (g, s) in enumerate(zip(generated[lab], _stored(lab), strict=True))
        if g != s
    )


def _sha(obj):
    return hashlib.sha256(json.dumps(obj, separators=(",", ":")).encode()).hexdigest()


def _ucrt_version():
    """ucrtbase.dll's file version on win32 (the CRT that supplies math.sin); else None."""
    import sys

    if sys.platform != "win32":
        return None
    try:
        import ctypes
        from ctypes import wintypes

        k32, ver = ctypes.windll.kernel32, ctypes.windll.version
        k32.GetModuleHandleW.restype = ctypes.c_void_p
        k32.GetModuleHandleW.argtypes = [wintypes.LPCWSTR]
        k32.GetModuleFileNameW.argtypes = [ctypes.c_void_p, wintypes.LPWSTR, wintypes.DWORD]
        ver.GetFileVersionInfoSizeW.argtypes = [wintypes.LPCWSTR, ctypes.c_void_p]
        ver.GetFileVersionInfoW.argtypes = [
            wintypes.LPCWSTR,
            wintypes.DWORD,
            wintypes.DWORD,
            ctypes.c_void_p,
        ]
        ver.VerQueryValueW.argtypes = [
            ctypes.c_void_p,
            wintypes.LPCWSTR,
            ctypes.POINTER(ctypes.c_void_p),
            ctypes.POINTER(wintypes.UINT),
        ]
        buf = ctypes.create_unicode_buffer(1024)
        k32.GetModuleFileNameW(k32.GetModuleHandleW("ucrtbase.dll"), buf, 1024)
        size = ver.GetFileVersionInfoSizeW(buf.value, None)
        data = ctypes.create_string_buffer(size)
        ver.GetFileVersionInfoW(buf.value, 0, size, data)
        ptr, n = ctypes.c_void_p(), wintypes.UINT()
        ver.VerQueryValueW(data, "\\", ctypes.byref(ptr), ctypes.byref(n))
        ms = ctypes.c_uint32.from_address(ptr.value + 8).value
        ls = ctypes.c_uint32.from_address(ptr.value + 12).value
        return f"{ms >> 16}.{ms & 0xFFFF}.{ls >> 16}.{ls & 0xFFFF}"
    except Exception as exc:  # an unreadable CRT version keys nothing: the entry cannot match
        return f"unreadable: {type(exc).__name__}"


def _host_key():
    """What an exception entry is keyed to: platform, CRT/libc, Python build, numpy."""
    import platform
    import sys

    gil = getattr(sys, "_is_gil_enabled", lambda: True)()
    return {
        "sys_platform": sys.platform,
        "crt": _ucrt_version() if sys.platform == "win32" else list(platform.libc_ver()),
        "python": platform.python_version() + ("" if gil else " free-threaded"),
        "numpy": np.__version__,
    }


EXCEPTIONS = json.loads((FIX / "phase_b_sine_exceptions.json").read_text())


def _record_host():
    import platform
    import sys

    h = REF["stored_inputs"]["host"]
    return h["sys_platform"] == sys.platform and list(platform.libc_ver()) == h["libc"]


def _generator_red(generated, exact, entry=None):
    """GENERATOR (C+D): with a dated exception ENTRY for this host, the observed deviations must
    equal the stored list EXACTLY (and its sha); else exact on the record's own platform and libm,
    else <= 1 ulp per sample (generator only). Returns the largest |delta|; raises on a breach.
    A host truly further off gets a dated entry, never a wider bound."""
    dev = _deviations(generated)
    worst = max((abs(d) for _l, _i, d in dev), default=0)
    if entry is not None:
        assert dev == entry["deviations"], ("deviations differ from the dated entry", dev)
        assert _sha(dev) == entry["deviations_sha256"]
    elif exact:
        assert dev == [], dev[:10]
    else:
        assert worst <= 1, ("> 1 ulp with no dated entry for this host", dev[:10])
    return worst


def _entry_for(key):
    return next((e for e in EXCEPTIONS["entries"] if e["key"] == key), None)


def test_the_generator_matches_the_stored_inputs():
    key = _host_key()
    entry, exact = _entry_for(key), _record_host()
    worst = _generator_red(GENERATED["resonate"], exact, entry)
    print(
        f"sine generator vs stored inputs: largest gap {worst} ulp; exact required: {exact}; "
        f"dated entry: {entry['dated'] if entry else None}; key {key}"
    )


def test_every_exception_entry_is_complete_and_self_consistent():
    for e in EXCEPTIONS["entries"]:
        assert {"dated", "cites", "cause", "key", "deviations", "deviations_sha256"} <= set(e)
        assert set(e["key"]) == {"sys_platform", "crt", "python", "numpy"}
        assert (
            e["deviations"] == sorted(e["deviations"])
            and _sha(e["deviations"]) == e["deviations_sha256"]
        )
        assert all(d != 0 and lab in SINE_LABELS for lab, _i, d in e["deviations"])


def _entry_under_test():
    """The matching real entry on its host; elsewhere a synthetic one built from this host's
    generator (so the teeth run on every platform)."""
    key = _host_key()
    entry = _entry_for(key)
    if entry is None:
        dev = _deviations(GENERATED["resonate"])
        entry = {"deviations": dev, "deviations_sha256": _sha(dev)}
    return entry


def _planted(label, index, steps):
    out = {lab: list(GENERATED["resonate"][lab]) for lab in SINE_LABELS}
    x = out[label][index]
    for _ in range(abs(steps)):
        x = float(np.nextafter(x, np.inf if steps > 0 else -np.inf))
    out[label][index] = x
    return out


def test_teeth_a_one_ulp_inputs_move_the_final_state():
    """Amended at build (dated 2026-12-11, measured before the commit, disclosed to C+D): a 1-ulp
    change at ONE sample (17, or any of the first 400) never moves sine5's final state -- the
    rounding absorbs it -- so the planted form is every sample +1 ulp, the shape of a platform
    whose libm differs throughout."""
    owner = _owners()["resonate"]
    drive = [float(np.nextafter(x, np.inf)) for x in DRIVES["resonate"]["sine5"]]
    _, final = _free_run(owner, drive, np.float64)
    want = [float.fromhex(x) for x in REF["owners"]["resonate"]["drives"]["sine5"]["final"]]
    assert final != tuple(want)


def test_teeth_b_a_two_ulp_generator_change_fails_the_generator_red():
    """(b) under the entry: +2 ulp at sample 17 fails; with no entry, the <= 1 ulp rule fails it."""
    planted = _planted("sine5", 17, 2)
    with pytest.raises(AssertionError):
        _generator_red(planted, exact=False, entry=_entry_under_test())
    with pytest.raises(AssertionError):
        _generator_red(
            {lab: _stored(lab) for lab in SINE_LABELS} | {"sine5": _planted_stored(17, 2)}, False
        )
    _generator_red({lab: _stored(lab) for lab in SINE_LABELS}, exact=False)  # unplanted passes


def _planted_stored(index, steps):
    x = list(_stored("sine5"))
    for _ in range(steps):
        x[index] = float(np.nextafter(x[index], np.inf))
    return x


def test_teeth_c_prime_one_extra_ulp_at_an_unlisted_sample_fails_the_entry():
    """C's tooth (2026-12-11): under the entry, one more 1-ulp change at a sample the entry does
    not list fails."""
    entry = _entry_under_test()
    listed = {(lab, i) for lab, i, _d in entry["deviations"]}
    idx = next(i for i in range(REF["steps"]) if ("sine10", i) not in listed)
    with pytest.raises(AssertionError):
        _generator_red(_planted("sine10", idx, 1), exact=False, entry=entry)
    _generator_red(GENERATED["resonate"], exact=False, entry=entry)  # unplanted passes


def test_teeth_c_a_spike_moving_perturbation_moves_the_spikes():
    """Amended at build (dated 2026-12-11, measured, disclosed): +5% on ONE sample before the first
    spike (also 1.5x / 2x on the sample 1, 2 or 5 before it) moves no spike, so the planted form is
    the whole drive at +5% amplitude (spikes 43, 69, 203 -> 42, 67, 202)."""
    owner = _owners()["resonate"]
    drive = [x * 1.05 for x in DRIVES["resonate"]["sine5"]]
    spikes, _ = _free_run(owner, drive, np.float64)
    assert spikes != _ref_spikes("resonate", "sine5")


@pytest.mark.parametrize("name", list(REF["owners"]))
def test_a_one_step_is_the_same_equation(name):
    """A23.4 (a): from each recorded before-state, one delegate step reproduces the after-state: f64
    within 4 ulp (of the larger of the values and the coordinate shift); f32 equal to the float32 of
    the f64 step from the same rounded before-state (alif, which steps in f32, within 1 f32 ulp)."""
    owner = _owners()[name]
    for before, after, c in REF["owners"][name]["one_step"]:
        b = [float.fromhex(x) for x in before]
        r = [float.fromhex(x) for x in after]
        arr = owner.arrays(b, np.float64)
        owner.step(arr, c)
        got = owner.state(arr)
        rf = owner.fold(tuple(r))
        for g, x, y, o in zip(got, rf, owner.fold(tuple(b)), owner.offsets, strict=True):
            assert abs(g - x) <= _tol(x, y, o, np.float64), (name, g, x)
        b32 = [
            float(np.float32(x + o)) - o
            for x, o in zip(owner.fold(tuple(b)), owner.offsets, strict=True)
        ]
        a64, a32 = owner.arrays(b32, np.float64), owner.arrays(b32, np.float32)
        owner.step(a64, c)
        owner.step(a32, c)
        for f in owner.fields:
            want = np.float32(a64[f][0])
            assert abs(float(a32[f][0]) - float(want)) <= abs(float(np.spacing(want))), (name, f)


#: A23.4 (b): measured non-equivalences at f64, (owner, drive) -> first-divergence step. An owner
#: with no entry is "parity-certified in free run"; the others are "not parity-certified in free
#: run".
#: Measured 2026-12-05: none, every owner's f64 spike list equals the record on every drive.
NOT_CERTIFIED_F64: dict = {}


def _first_divergence(a, b):
    for x, y in zip(a, b, strict=False):
        if x != y:
            return min(x, y)
    return None if len(a) == len(b) else (a[len(b)] if len(a) > len(b) else b[len(a)])


def test_b_free_run_f64_against_the_record():
    owners, found = _owners(), {}
    for name, owner in owners.items():
        for label, drive in DRIVES[name].items():
            spikes, final = _free_run(owner, drive, np.float64)
            ref = _ref_spikes(name, label)
            if name == "izhikevich":
                spikes = [
                    t for t in spikes if t + 1 < len(drive)
                ]  # the record cannot report the last step
            if spikes != ref:
                found[(name, label)] = _first_divergence(spikes, ref)
            if name in ("alif", "resonate"):
                want = [float.fromhex(x) for x in REF["owners"][name]["drives"][label]["final"]]
                assert final == tuple(want), (name, label)
    assert found == NOT_CERTIFIED_F64, found


#: A23.4 (c): drives below R4's 99% bar at float32, named with their first-divergence step (measured
#: 2026-12-05). All are izhikevich, whose state error grows ~20x per spike at dt 0.5; on each
#: the spike COUNT equals the record's. Label: izhikevich is "not parity-certified in free run"
#: at f32.
BELOW_BAR_F32 = {
    ("izhikevich", "x1.2"): 1870,
    ("izhikevich", "x2"): 1334,
    ("izhikevich", "x4"): 924,
}


def test_c_free_run_f32_meets_r4_or_is_named():
    below = {}
    for name, owner in _owners().items():
        for label, drive in DRIVES[name].items():
            spikes, _ = _free_run(owner, drive, np.float32)
            ref = _ref_spikes(name, label)
            if name == "izhikevich":
                spikes = [t for t in spikes if t + 1 < len(drive)]
            if not ref:
                assert not spikes, (name, label)
                continue
            if len(set(ref) & set(spikes)) / len(ref) < 0.99:
                below[(name, label)] = _first_divergence(spikes, ref)
                assert len(spikes) == len(ref), (name, label)
    assert below == BELOW_BAR_F32, below


def test_d_reds_neuters_fail_the_free_run_and_a_planted_error_fails_one_step():
    for name, owner in _owners(neuter=True).items():
        assert any(
            _free_run(owner, d, np.float64)[0] != _ref_spikes(name, lab)
            for lab, d in DRIVES[name].items()
        ), name
    for name, owner in _owners().items():
        before, after, c = REF["owners"][name]["one_step"][1]
        arr = owner.arrays([float.fromhex(x) for x in before], np.float64)
        owner.step(arr, c)
        f0 = owner.fields[0]
        arr[f0][0] = arr[f0][0] + 1e-6 * max(abs(arr[f0][0]), 1.0)
        got = owner.state(arr)[0]
        r = owner.fold(tuple(float.fromhex(x) for x in after))[0]
        assert abs(got - r) > _tol(r, r, owner.offsets[0], np.float64), name


def test_d_red_the_below_rheobase_drive_stays_silent():
    for name, owner in _owners().items():
        for dtype in (np.float64, np.float32):
            assert _free_run(owner, DRIVES[name]["x0.9"], dtype)[0] == [], (name, dtype)


def test_scalar_classes_route_through_their_plug_ins(monkeypatch):
    """The delegation exists: breaking each plug-in's integrate breaks its scalar class."""
    from snn_data_lake.growth import (
        adex_neuron,
        alif_neuron,
        izhikevich_neuron,
        resonate_and_fire,
        srm_neuron,
    )

    def boom(*a, **k):
        raise RuntimeError("delegated")

    cases = [
        (alif_neuron, "_alif_integrate", lambda: alif_neuron.ALIFNeuron().step(0.5)),
        (adex_neuron, "_adex_integrate", lambda: adex_neuron.AdEx().step(500.0)),
        (
            resonate_and_fire,
            "_res_integrate",
            lambda: resonate_and_fire.ResonateFire(10.0).step(1.0),
        ),
        (srm_neuron, "_srm_integrate", lambda: srm_neuron.SRMNeuron().step(1, (0.5,))),
        (
            izhikevich_neuron,
            "_izh_integrate",
            lambda: izhikevich_neuron.simulate(0.02, 0.2, -65, 8, T=1.0),
        ),
    ]
    for mod, fn, call in cases:
        with monkeypatch.context() as mp:
            mp.setattr(mod, fn, boom)
            with pytest.raises(RuntimeError, match="delegated"):
                call()
