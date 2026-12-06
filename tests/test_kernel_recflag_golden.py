"""D11-RECFLAG golden byte identity (PREREG section 4 R3, A1.Q1(c), A3 B5).

tests/fixtures/d11_golden.json (sha256 CA2A78DE967E...) was captured on the UNTOUCHED int3 2f5a9c22
tree by lanes/tickets/D11-RECFLAG/golden_capture.py before any src edit; its sha was posted to the
board first. Every item is recomputed here with the flag OFF and with it ON and must equal the
golden; every non-method control must still DIFFER (so the comparator can see).

Item (d) is VOID (its pre-registered control, an all-zero observation rolled by one, is a no-op):
it is read as a regression only and credits nothing. Item (g) is compared on its canonical form
(source_receipt dropped, kernel_hex as npz member content), pending the reviewer's confirmation.
"""

from __future__ import annotations

import d11_recflag_fixtures as fx
import numpy as np
import pytest

import snn_data_lake.reservoir.recurrent_pool as rp
from snn_data_lake.gates.replay_gate import capture
from snn_data_lake.growth.feed_readout import pool_first_spikes
from snn_data_lake.reservoir.kernel_state import TickTrace

G = fx.GOLDEN


@pytest.mark.parametrize("threads", [1, 2])
@pytest.mark.parametrize("flag", ["off", "on"])
def test_a_kernel_trains(threads, flag):
    _, trains = fx.run_net(9001, threads, observer=TickTrace() if flag == "on" else None)
    assert fx.sha(fx.framed(trains)) == G["a"]["golden_t1"] == G["a"]["golden_t2"]


def test_a_control_differs():
    _, trains = fx.run_net(9002, 1)
    got = fx.sha(fx.framed(trains))
    assert got == G["a"]["control_9002"] and got != G["a"]["golden_t1"]


@pytest.mark.parametrize("form", ["carried", "reset", "settled"])
@pytest.mark.parametrize("flag", ["off", "state", "pool"])
def test_b_hosted_percepts(form, flag):
    pool = fx.golden_pool(form=form)
    if flag == "state":
        pool._kt.state.observer = TickTrace()
    elif flag == "pool":
        pool.observer = lambda *_: None
    assert fx.percept_sha(pool) == G["b"][form]["golden"]


def test_b_control_differs():
    got = fx.percept_sha(fx.golden_pool(rp.DEV_SEED + 1))
    assert got == G["b"]["carried"]["control"] and got != G["b"]["carried"]["golden"]


def test_c_records():
    seq = rp.cycled_fixture(fx.PERCEPTS_B)
    assert rp._record(fx.golden_pool(), seq) == G["c"]["hosted"]
    assert rp._record(fx.forward_twin(), seq) == G["c"]["forward"]
    unseeded = rp._float_twin(
        fx.st.POOL, fx.cs.TUNED, rp.DEV_SEED, "carried", window=rp.WINDOW, order="unseeded"
    )
    assert rp._record(unseeded, seq)["steps"] == G["c"]["unseeded_steps"]


def test_c_control_differs():
    import json

    seq = rp.cycled_fixture(fx.PERCEPTS_B)
    hosted = rp._record(fx.golden_pool(rp.DEV_SEED + 1), seq)
    fwd = rp._record(fx.forward_twin(rp.DEV_SEED + 1), seq)
    got = fx.sha(json.dumps({"hosted": hosted, "forward": fwd}, sort_keys=True).encode())
    assert got == G["c"]["control"] and got != G["c"]["golden"]


def test_d_void_regression_only():
    got = pool_first_spikes(fx.fr_pool(), np.zeros(64), np.array([0.6, 0.0, 0.0]))
    assert list(got) == G["d"]["golden"]  # VOID: credits nothing (control cannot differ)


@pytest.mark.parametrize("flag", ["off", "on"])
def test_e_state_blob(flag):
    ks = fx.state_fixture()
    ks.observer = TickTrace() if flag == "on" else None
    blob = ks.to_blob()
    assert fx.sha(blob) == G["e"]["raw_golden"]
    assert fx.npz_members_sha(blob) == G["e"]["members_golden"]


def test_e_control_differs():
    got = fx.npz_members_sha(fx.state_fixture(1.0).to_blob())
    assert got == G["e"]["control_members"] and got != G["e"]["members_golden"]


@pytest.mark.parametrize("flag", ["off", "on"])
def test_f_replay_capture(flag):
    kt, _ = fx.run_net(9001, 1, ticks=50, observer=TickTrace() if flag == "on" else None)
    blob = capture(kt, {})
    assert fx.sha(blob) == G["f"]["raw_golden"]
    assert fx.npz_members_sha(blob) == G["f"]["members_golden"]


def test_f_control_differs():
    kt, _ = fx.run_net(9001, 1, ticks=51)
    got = fx.npz_members_sha(capture(kt, {}))
    assert got == G["f"]["control_members_51"] and got != G["f"]["members_golden"]


@pytest.mark.parametrize("flag", ["off", "on"])
def test_g_engine_path_canonical(flag):
    reader, episode = fx.posed_reader(9001)
    if flag == "on":
        reader.drive._pool._kt.state.observer = TickTrace()
    reader.drive.walk(episode)
    reader.drive._pool._kt.state.observer = None  # the carrier guard refuses an attached recorder
    assert fx.canonical_state_sha(reader) == G["g"]["golden"]["canonical_sha"]


def test_g_control_differs():
    reader, episode = fx.posed_reader(9002)
    reader.drive.walk(episode)
    got = fx.canonical_state_sha(reader)
    assert (
        got == G["g"]["control_9002"]["canonical_sha"] and got != G["g"]["golden"]["canonical_sha"]
    )
