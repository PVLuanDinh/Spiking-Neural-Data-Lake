"""D3 / D-369 (1)(c): a reservoir record saved under the CONSTANT threshold, frozen on the base
before any D3 rule code (tests/fixtures/d3_legacy_reservoir.json: the D14 record after 16 percepts
and the fingerprint chain of the next 64). D14 now writes such a record to the live lake each night,
so D-371's premise (no constant-threshold binding exists) no longer holds. On this base the record
must restore and replay byte-exactly; Change B must keep that, or refuse it by a ruled rule, never
misread it."""

import io
import json
import zipfile
from pathlib import Path

import numpy as np
import pytest

from snn_data_lake.engine import brain as B

FIXTURE = Path(__file__).parent / "fixtures" / "d3_legacy_reservoir.json"


def _arrays(blob, prefix=""):
    """What a kernel record holds: every array's name, type, shape and bytes, also inside
    state_blob, which is a zip of its own. A zip names the system that wrote it
    (3 on Linux, 0 on Windows), so the raw bytes of the same record differ between machines."""
    out = {}
    with np.load(io.BytesIO(blob), allow_pickle=False) as z:
        for name in z.files:
            data = z[name].tobytes()
            if data.startswith(b"PK"):
                out |= _arrays(data, f"{prefix}{name}/")
            else:
                out[prefix + name] = (z[name].dtype.str, z[name].shape, data)
    return out


def test_the_constant_threshold_record_restores_and_replays_byte_exactly():
    frozen = json.loads(FIXTURE.read_text())
    pool, ticks = B.restore_reservoir(frozen["record"], frozen["brain_seed"])
    assert ticks == 16
    chain = []
    for x in np.random.default_rng(32).uniform(0, 1, (64, 64)):
        pool.percept(x)
        chain.append(pool.fingerprint())
    assert chain == frozen["chain"]


def test_the_frozen_record_is_what_this_code_writes():
    frozen = json.loads(FIXTURE.read_text())
    pool = B.make_reservoir(0)
    for x in np.random.default_rng(31).uniform(0, 1, (16, 64)):
        pool.percept(x)
    written = json.loads(json.dumps(B.reservoir_carrier(pool, 0, 16)))
    # Phase B (A22.4) bumped the writer to v3 with "models"; the frozen v2 record reads as pure LIF,
    # so everything else this code writes must still equal it byte for byte
    from snn_data_lake.growth.neuron_zoo import PURE_LIF

    expect = dict(frozen["record"], schema=B.RESERVOIR_SCHEMA, models=PURE_LIF.record(pool.lam))
    expect = json.loads(json.dumps(expect))
    kernel, frozen_kernel = (bytes.fromhex(r.pop("kernel_hex")) for r in (written, expect))
    assert _arrays(kernel) == _arrays(frozen_kernel)
    assert written == expect


def _as_windows(blob, change=None, prefix=""):
    """The same record as Windows writes it, with the last byte of the array `change` flipped."""
    out = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(blob)) as src, zipfile.ZipFile(out, "w") as dst:
        for name in src.namelist():
            key, array = prefix + name.removesuffix(".npy"), np.load(io.BytesIO(src.read(name)))
            if array.tobytes().startswith(b"PK"):
                inner = _as_windows(array.tobytes(), change, f"{key}/")
                array = np.frombuffer(inner, np.uint8)
            npy = io.BytesIO()
            np.save(npy, array)
            data = bytearray(npy.getvalue())
            data[-1] ^= key == change
            info = zipfile.ZipInfo(name)
            info.create_system = 0
            dst.writestr(info, bytes(data))
    return out.getvalue()


def test_the_array_comparison_ignores_the_writing_system_and_nothing_else():
    blob = bytes.fromhex(json.loads(FIXTURE.read_text())["record"]["kernel_hex"])
    arrays = _arrays(blob)
    assert "state_blob/v" in arrays and len(arrays) == 13
    assert _as_windows(blob) != blob
    assert _arrays(_as_windows(blob)) == arrays
    for name in arrays:
        assert _arrays(_as_windows(blob, name)) != arrays, name


@pytest.mark.parametrize("key", ["thr_c_q", "thr_ext_c_q"])
def test_a_record_that_names_a_deleted_threshold_rule_is_refused_by_name(key):
    """D3's two rules were deleted on 2026-12-28; a record saved under either must never be read as
    the constant threshold."""
    frozen = json.loads(FIXTURE.read_text())
    with pytest.raises(ValueError, match=f"REFUSED: reservoir record bound to {key} 99416"):
        B.restore_reservoir({**frozen["record"], key: 99416}, frozen["brain_seed"])


def test_a_pool_refusal_on_the_live_path_is_named_not_only_counted():
    """Reviewer D: Brain._drive_reservoir catches what the pool raises, so the brain must name the
    reason; otherwise the pool could stop quietly."""
    from snn_data_lake.substrate.home import throwaway_home

    def refuse(*args, **kwargs):
        raise ValueError("REFUSED: planted pool refusal")

    with throwaway_home():
        b = B.make_brain(seed=0, persist=False)
        try:
            b.reservoir.step = refuse
            before = b.state()
            b._drive_reservoir(np.zeros(64))
            after = b.state()
        finally:
            b.close()
    assert after["reservoir_refusals"] == before["reservoir_refusals"] + 1
    assert after["reservoir_last_refusal"] == "ValueError: REFUSED: planted pool refusal"
