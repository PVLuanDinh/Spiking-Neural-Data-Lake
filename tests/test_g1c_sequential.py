"""G1C-NEW sequential design, SD pilot and null rule (PREREG-NEW.md section 8,
frozen sha256 aa03d0f7...8663): the registered boundaries, the pilot's single
output field and STOP cut, the mde_cap rule at the cap and the futility mdes.

RED FIRST: this file was written before instruments/g1c_sequential.py existed."""

import math

import numpy as np
import pytest

from snn_data_lake.instruments import g1c_sequential as sq


def test_registered_looks_and_final_boundaries():
    assert sq.LOOKS == (6, 13, 19, 26)
    assert sq.BOUNDARIES == (9.12, 3.00, 2.18, 1.82)
    assert sq.HARD_CAP == 26 and sq.PLANNING_SD == 0.0191 and sq.DELTA == 0.0100


def test_look_decision_stops_for_benefit_only_on_a_crossed_boundary():
    assert sq.look_decision(6, 9.13) == "PASS"
    assert sq.look_decision(6, 9.12) == "CONTINUE"  # not strictly above
    assert sq.look_decision(13, 3.01) == "PASS" and sq.look_decision(13, 2.0) == "CONTINUE"
    assert sq.look_decision(19, 2.19) == "PASS" and sq.look_decision(19, 2.18) == "CONTINUE"
    assert sq.look_decision(26, 1.83) == "PASS" and sq.look_decision(26, 1.82) == "CAP"
    with pytest.raises(ValueError):
        sq.look_decision(10, 1.0)  # not a registered look


def test_pilot_output_is_one_field_the_paired_sd_of_twenty_d_values():
    d = np.linspace(-0.02, 0.03, 20)
    out = sq.sd_pilot(d)
    assert list(out) == ["SD_pilot"]
    assert out["SD_pilot"] == pytest.approx(float(np.std(d, ddof=1)))
    with pytest.raises(ValueError):
        sq.sd_pilot(d[:19])  # exactly the 20 POOL-IR recordings


def test_pilot_stops_strictly_above_the_cut_and_a_borderline_sd_runs():
    assert sq.SD_CUT == 0.019052
    assert sq.pilot_stops(0.019053) and not sq.pilot_stops(0.019052) and not sq.pilot_stops(0.0150)


def test_mde_cap_and_the_null_rule_at_the_cap():
    assert sq.mde_cap(0.0191) == pytest.approx(0.01002, abs=1e-5)  # above Delta by 0.00002
    # The exact crossing is about 0.0190532 (0.019053 to six places): the registered
    # cut 0.019052 is rounded DOWN, so a borderline SD stops or reads INCONCLUSIVE
    # rather than running or being called a null.
    assert sq.mde_cap(sq.SD_CUT) <= sq.DELTA < sq.mde_cap(0.01906)
    assert (
        sq.mde_cap(0.019053) < sq.DELTA
    )  # below Delta, yet INCONCLUSIVE by the registered operative rule
    assert sq.cap_disposition(0.0190) == "NULL"
    assert sq.cap_disposition(0.019052) == "NULL"
    assert (
        sq.cap_disposition(0.019053) == "INCONCLUSIVE"
    )  # a borderline SD is INCONCLUSIVE, never a null


def test_futility_mdes_by_look_use_the_fixed_sample_z_approximation():
    got = [round(sq.futility_mde(n), 4) for n in sq.LOOKS]
    assert got == [0.0194, 0.0132, 0.0109, 0.0093]
    eligible = [n for n in sq.LOOKS if sq.futility_mde(n) <= sq.DELTA]
    assert eligible == [26]  # only the cap: the futility bound is empty


def test_harm_reading_is_descriptive_and_only_at_the_cap():
    assert sq.harm_reading(26, -1.71) is True and sq.harm_reading(26, -1.70) is False
    assert sq.harm_reading(26, 2.0) is False
    with pytest.raises(ValueError):
        sq.harm_reading(
            13, -3.0
        )  # t_crit(12) is registered for Gate 1; no harm reading at an early look


def test_sample_size_fields_for_the_evidence_section():
    f = sq.sample_size_fields()
    assert f["n_target"] == 24 and f["hard_cap"] == 26 and f["looks"] == (6, 13, 19, 26)
    assert math.isclose(f["planning_sd"], 0.0191) and f["futility_bound"] == "EMPTY"
