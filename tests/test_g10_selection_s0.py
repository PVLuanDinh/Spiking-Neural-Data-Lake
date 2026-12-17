"""G10 selection S0 logging replay (criteria r1, PR 28 6cebe3e0): the recording observes and
changes nothing, the covariance split adds up, and a changed stored row trips the identity red.
Fixture seed 9900 only."""

import functools

from snn_data_lake.instruments import g10_selection_s0 as s0


@functools.cache
def _pid():
    from snn_data_lake.instruments import capacity_family as cf

    return cf.all_ids("cap4", 0)[0]


def _run():
    from snn_data_lake.instruments import g10_shared_weights as sw

    return sw.arm_run(9900, _pid(), "TARGETED", epochs=4)


def test_the_split_adds_up_to_the_summed_product():
    log = s0.Log()
    for d, e in ((1.0, 0.5), (1.0, 0.25), (-1.0, 0.5)):
        log.deposit(7, 1, d, 3, e, 0.06 * d * e, "applied", 0.1)
    u = log.record()["units"][0]
    assert abs(u["mean_term"] + u["cov_term"] - u["sum_de"]) < 1e-12
    assert abs(u["mean_term"] - (1.0 * 1.25 / 3)) < 1e-12


def test_recording_changes_nothing_and_restores_the_originals():
    from snn_data_lake.readout import interaction_learning as il
    from snn_data_lake.readout import posed_problem as pp

    before = (pp.chat_grown_deposit, il.SpikingInteractionLearner.interact)
    plain = _run()
    log = s0.Log()
    with s0.recording(log):
        logged = _run()
    assert s0._canon(plain) == s0._canon(logged)
    assert (pp.chat_grown_deposit, il.SpikingInteractionLearner.interact) == before
    rec = log.record()
    assert rec["trials"] and all(len(t) == 3 for t in rec["trials"])
    assert (
        sum(rec["masks"].values()) > 0 and rec["units"]
    )  # deposit calls counted; unit-deposits logged
    assert sum(u["n"] for u in rec["units"]) >= sum(rec["masks"].values())
    assert sum(u["mismatch"] for u in rec["units"]) == 0  # every outcome observed and accounted
    observed = sum(
        u["applied"] + u["clipped"] + u["band_clipped"] + u["skipped"] for u in rec["units"]
    )
    assert observed == sum(u["n"] for u in rec["units"])


def test_classify_names_each_observed_outcome():
    assert s0.classify(0.01, -0.03, 0.0, 1) == "clipped"
    assert s0.classify(-0.01, 0.03, 0.0, -1) == "clipped"
    assert s0.classify(0.5, 0.1, 0.5, 1) == "skipped"
    assert s0.classify(0.5, 0.1, 0.6, 1) == "applied"
    assert s0.classify(0.5, 0.1, 0.7, 1) == "mismatch"


def test_a_changed_stored_row_trips_the_identity_red(monkeypatch):
    from snn_data_lake.instruments import g10_why_not_learned as wnl

    monkeypatch.setattr(wnl, "nb_run", lambda seed, pid: {"seed": seed, "id": pid, "x": 1})
    identical, _ = s0.replay_one({"seed": 1, "id": "p", "x": 1})
    assert identical
    identical, _ = s0.replay_one({"seed": 1, "id": "p", "x": 2})
    assert not identical


def test_the_item_table_is_filled_on_the_posed_path():
    """A+B 21:49Z: the item table was empty on all 64 S0 rows (the posed path passes a feature
    vector, and the hook keyed items only on str stimuli). Items are keyed on the trial's item
    index (first appearance in the run); the table must be non-empty and every logged deposit
    must land on an item."""
    log = s0.Log()
    with s0.recording(log):
        _run()
    rec = log.record()
    assert rec["items"], "item table empty"
    assert all(isinstance(i["item"], int) for i in rec["items"])
    assert sum(i["n"] for i in rec["items"]) == sum(u["n"] for u in rec["units"])
    assert len({i["item"] for i in rec["items"]}) <= 4


def test_classify_names_the_band_ratchet_clip():
    assert (
        s0.classify(3.9, 0.3, 4.0, 1, cap=4.0) == "band_clipped"
    )  # counted apart from the sign clip
    assert s0.classify(5.0, 0.3, 5.0, 1, cap=4.0) == "band_clipped"  # above the band: never grows
    assert s0.classify(3.9, 0.3, 4.0, 1) == "mismatch"  # no band: the same outcome is unexplained
