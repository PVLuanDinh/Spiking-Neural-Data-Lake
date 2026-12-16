"""G11 scale run: each planted red is flagged through the real path and its clean twin is not
(SCALE-RUN-DESIGN-1216.md section 7)."""

import os

import pytest

from snn_data_lake.instruments import g11_scale_run as g

pytestmark = pytest.mark.pool  # fresh brain processes: serial tier


@pytest.mark.parametrize(
    ("plant", "want"),
    [
        ("drop_grown", "REFUSED"),  # R1: the params_crc binding refuses, fresh 256 pool
        ("edit_grown", "REFUSED"),  # R2: one grown value is not its seed's draw
        ("extra_tick", "CONTINUATION_DIFFERS"),  # R3: the restored pool advances before its read
        ("none", "PASS"),  # twin
    ],
)
def test_restart_reds_through_the_real_path(plant, want):
    assert g.red_chain(plant) == want


def test_r4_dense_tick_flagged_and_active_only_twin_not():
    assert g.red_dense(True) is True
    assert g.red_dense(False) is False


def test_r5_memory_error_is_a_machine_limit_and_the_run_goes_on():
    steps = g.chain(g.RED_N, None, g.SEED, ticks=1, joins0=0, restarts=0, plants={0: "memerror"})
    assert steps[-1]["limit"] == "MACHINE"
    findings = g.read({g.RED_N: steps})["findings"]
    assert findings[0][0] == "MACHINE_LIMIT"


def test_r6_unguarded_or_unset_home_is_refused(tmp_path):
    assert g.red_guard({"NORD_HOME": None, "SNDL_LIVE_HOME_GUARD": "1"}) == "refused"
    assert g.red_guard({"NORD_HOME": str(tmp_path), "SNDL_LIVE_HOME_GUARD": None}) == "refused"
    assert g.red_guard({"NORD_HOME": str(tmp_path), "SNDL_LIVE_HOME_GUARD": "1"}) == "runs"


def test_born_n_brain_restores_its_planted_pool_and_reads_nf_pass():
    steps = g.chain(g.RED_N, None, g.SEED, ticks=2, joins0=1, restarts=1)
    born, restart = steps
    assert born["restore_note"] is None and born["restored_n"] == g.RED_N
    assert restart["restored_n"] == g.RED_N + 1 and restart["restored_joins"] == 1
    assert restart["nf"] == "PASS" and not restart["save_failed"]


def test_read_fits_reports_intervals_and_extrapolation_labelled():
    chains = {
        n: [{"step": s, "wake_tick_s": 1e-6 * n * (1 + 0.01 * s)} for s in range(4)]
        for n in (2_560, 10_000, 100_000)
    }
    out = g.read(chains)
    f = out["fits"]["wake_tick_s"]
    assert f["exponent"] == pytest.approx(1.0, abs=0.01)
    lo, hi = f["interval"]
    assert lo <= f["exponent"] <= hi
    assert "1000000000" in out["EXTRAPOLATION (report-only)"]["wake_tick_s"]


def test_scratch_homes_are_removed(tmp_path):
    g.chain(g.RED_N, str(tmp_path), g.SEED, ticks=1, joins0=0, restarts=0)
    left = [d for d in os.listdir(tmp_path) if d.startswith("g11_scale_")]
    assert left == []  # (the test harness's own nord_home may sit beside them)
