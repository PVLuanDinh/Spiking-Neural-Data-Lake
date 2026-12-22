"""specs/022 T111 (G3) C16: the grown-segment port positive control (g3-c16-port-control-1205.md).

Fixture seed 9900 only; the 9900-9907 run is the campaign's, recorded in evidence/g3-c16/rows.jsonl.
"""

import json
from pathlib import Path

import pytest

from snn_data_lake.instruments import delayed_cue as dc
from snn_data_lake.instruments import growth_campaign as gc
from snn_data_lake.readout import taught_problems as tp

SEED = 9900


def _arm(problem):
    learner = tp.canonical_incumbent(SEED)
    learner.stack = None
    return gc.ArmLearner(learner, tp.PROBLEMS[problem], SEED)


def test_the_embedded_witness_spikes_on_exactly_the_texts_the_hand_unit_fires_on():
    from snn_data_lake.growth.grown_code import latency

    arm = _arm("c1d")
    units = gc.c16_units(arm, "WITNESS", "c1d")
    for unit, hand in zip(units, dc.witness_units("c1d"), strict=True):
        for text in set(arm.texts):
            ranks = list(arm.learner.encode(gc.text_features(text, arm.learner.n_in)))
            assert (latency(unit, ranks, arm.learner.tau) is not None) == hand.fires(dc.code(text))


def test_a_witness_no_first_crossing_unit_can_copy_is_refused_not_approximated():
    with pytest.raises(gc.C16Refused):
        gc.c16_units(_arm("ii.xor"), "WITNESS", "ii")
    assert gc.c16_cell("ii.xor", SEED, "WITNESS")["state"] == "REFUSED"


def test_incapable_units_match_count_and_norm_and_read_one_slot_each():
    arm = _arm("c1d")
    witness, planted = dc.witness_units("c1d"), gc.c16_units(arm, "INCAPABLE", "c1d")
    assert len(planted) == len(witness)
    for unit, hand in zip(planted, witness, strict=True):
        assert sum(1 for x in unit.w_in if x != 0.0) == 1
        assert sum(x * x for x in unit.w_in) == pytest.approx(sum(x * x for x in hand.w))


def test_masked_units_are_the_witness_silenced():
    arm = _arm("c1d")
    masked, live = gc.c16_units(arm, "MASKED", "c1d"), gc.c16_units(arm, "WITNESS", "c1d")
    assert [m.w_in for m in masked] == [u.w_in for u in live] and not any(m.active for m in masked)


def test_the_witness_cell_solves_and_every_red_cell_stays_unsolved_on_the_fixture_seed():
    assert gc.c16_cell("c1d", SEED, "WITNESS", epochs=60)["future_solved"]
    for cell in gc.C16_REDS:
        row = gc.c16_cell("c1d", SEED, cell, epochs=60)
        assert row["state"] == "UNSOLVED" and row.get("diagnosis", "CAPACITY") == "CAPACITY"


def test_a_cell_outside_the_fixture_seeds_is_refused():
    with pytest.raises(PermissionError):
        gc.c16_cell("c1d", 9000, "WITNESS")


def _rows(**change):
    rows = []
    for seed in gc.C16_SEEDS:
        rows.append(
            {
                "problem": "p",
                "seed": seed,
                "cell": "WITNESS",
                "state": "SOLVED",
                "future_solved": True,
            }
        )
        for cell in gc.C16_REDS:
            rows.append(
                {
                    "problem": "p",
                    "seed": seed,
                    "cell": cell,
                    "state": "UNSOLVED",
                    "diagnosis": "CAPACITY",
                }
            )
    for row in rows:
        if (row["seed"], row["cell"]) == change.get("at"):
            row.update(change["to"])
    return rows


def test_the_verdict_passes_only_on_a_clean_block_and_reds_on_each_single_miss():
    assert gc.c16_verdict(_rows()) == {"p": "PASS"}
    misses = [
        (("WITNESS"), {"future_solved": False}),
        (("WITNESS"), {"state": "UNSOLVED"}),
        (("MASKED"), {"state": "SOLVED"}),
        (("NONE"), {"state": "SOLVED"}),
        (("INCAPABLE"), {"diagnosis": "UNRESOLVED"}),
    ]
    for cell, to in misses:
        assert gc.c16_verdict(_rows(at=(9903, cell), to=to)) == {"p": "RED"}
    assert gc.c16_verdict(_rows(at=(9903, "WITNESS"), to={"state": "REFUSED"})) == {"p": "REFUSED"}
    assert gc.c16_verdict(_rows()[:-1]) == {"p": "INCOMPLETE"}


def test_the_recorded_c16_run_reads_pass_on_c1d_and_s0c1_and_refused_on_ii():
    path = Path(__file__).parent.parent / "specs/022-unified-brain-arc/evidence/g3-c16/rows.jsonl"
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    assert len(rows) == 3 * len(gc.C16_SEEDS) * len(gc.C16_CELLS)
    assert gc.c16_verdict(rows) == {"c1d": "PASS", "i.S0C1": "PASS", "ii.xor": "REFUSED"}


def test_the_recorded_reds_stay_unsolved_at_the_confirmatory_horizon():
    path = Path(__file__).parent.parent / "specs/022-unified-brain-arc/evidence/g3-c16"
    lines = (path / "rows-horizon.jsonl").read_text(encoding="utf-8").splitlines()
    rows = [json.loads(line) for line in lines]
    cells = {(r["problem"], r["seed"], r["cell"]) for r in rows}
    want = {(p, s, c) for p in ("c1d", "i.S0C1") for s in gc.C16_SEEDS for c in gc.C16_REDS}
    assert cells == want and len(rows) == len(want)
    assert all(r["state"] == "UNSOLVED" and r["epochs"] == gc.C16_HORIZON == 9200 for r in rows)
    assert all(r["diagnosis"] == "CAPACITY" for r in rows if r["cell"] != "NONE")


def test_masked_cell_goes_through_the_closed_silencer(monkeypatch):
    from snn_data_lake.growth import candidate_lifecycle as cl
    from snn_data_lake.growth.grown_cascade import SILENCING_SITES

    assert SILENCING_SITES["instruments/growth_campaign.py::MASKED"]
    calls = []
    real = cl.silence_units
    monkeypatch.setattr(
        cl, "silence_units", lambda seg, ids: calls.append(list(ids)) or real(seg, ids)
    )
    masked = gc.c16_units(_arm("c1d"), "MASKED", "c1d")
    assert calls == [[u.unit_id for u in masked]] and not any(u.active for u in masked)
