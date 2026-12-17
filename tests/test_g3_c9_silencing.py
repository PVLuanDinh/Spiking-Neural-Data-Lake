"""specs/022 T111 (G3) C9: the gain needs the new units (g3-c9-c11-notes-1205.md).

Fixture seed 9900: the solved arm is C16's witness cell (planted units, learned outputs).
"""

from snn_data_lake.instruments import growth_campaign as gc
from snn_data_lake.readout import taught_problems as tp

SEED = 9900


def _solved_arm(problem, witness):
    learner = tp.canonical_incumbent(SEED)
    learner.stack = None
    arm = gc.ArmLearner(learner, tp.PROBLEMS[problem], SEED)
    arm._install(gc.c16_units(arm, "WITNESS", witness))
    assert arm.attempt(gc.EPOCHS)
    return arm


def test_silencing_every_grown_unit_fails_future_and_leaves_the_learner_as_it_was():
    arm = _solved_arm("c1d", "c1d")
    before = (arm.learner.state_dict(), arm.learner._g9_context)
    row = gc.c9_read(arm)
    assert row["state"] == "READ" and all(row["hits"]) and not all(row["all_silenced"])
    assert len(row["hits"]) == len(row["all_silenced"]) == len(row["items"])
    assert (arm.learner.state_dict(), arm.learner._g9_context) == before
    assert gc._future_hits(arm) == row["hits"]
    assert row["control"] in ("matched", "no matched pair") and row["k"] == len(row["pairs"])
    assert gc.c9_verdict(row) in ("PASS", "RED", "UNCONTROLLED")


def test_a_cell_without_distractor_slots_is_labelled_no_matched_control():
    row = gc.c9_read(_solved_arm("i.S0C1", "S0C1"))
    assert row["control"] == "no matched control" and not all(row["all_silenced"])
    assert gc.c9_verdict(row) == "UNCONTROLLED"


def test_an_unsolved_arm_is_refused_never_read_as_a_silencing_result():
    learner = tp.canonical_incumbent(SEED)
    arm = gc.ArmLearner(learner, tp.PROBLEMS["c1d"], SEED)
    arm.attempt(1)
    assert gc.c9_verdict(gc.c9_read(arm)) == "REFUSED"


def test_the_verdict_reds_when_silencing_changes_nothing_or_the_control_also_fails():
    base = {"state": "READ", "control": "matched"}
    assert gc.c9_verdict({**base, "all_silenced": [True, True]}) == "RED"
    row = {**base, "all_silenced": [True, False], "matched_sources_silenced": [True, False]}
    assert gc.c9_verdict(row) == "RED"
    assert gc.c9_verdict({**row, "matched_sources_silenced": [True, True]}) == "PASS"
