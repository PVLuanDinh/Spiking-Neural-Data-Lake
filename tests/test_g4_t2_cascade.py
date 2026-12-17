"""G4 T2's positive control on the grown cascade (PC-X, DESIGN-PCX-1214.md): fixture checks only.

Seeds here are G4 dev seeds (10584-10591), never the registered 10410-10417.
"""

import pytest

from snn_data_lake.growth import grown_cascade as gcas
from snn_data_lake.instruments import g4_t2_cascade as x
from snn_data_lake.instruments.g4_part_d import REFUSED, SEPARATES, SeedRefused

DEV = x.DEV_SEEDS


def _arm(seed=DEV[0]):
    from snn_data_lake.instruments import growth_campaign as gc
    from snn_data_lake.readout import taught_problems as tp

    learner = tp.canonical_incumbent(seed)
    learner.stack = None
    return gc.ArmLearner(learner, tp.PROBLEMS["c1d"], seed, allowed_block=(10400, 10600))


def test_planted_record_is_marked_and_carries_one_positive_um_per_step():
    rec = x.planted_record()
    assert rec["planted"] is True and rec["source"] == "part_b" and rec["frame"] == "tangential"
    assert x.um_per_step(rec) == 300.0
    for bad in (None, 0.0, -2.0, float("inf"), float("nan"), 300):
        with pytest.raises(ValueError):
            x.um_per_step(dict(rec, um_per_step=bad))


def test_the_measured_placement_set_stays_empty():
    # PC-X never registers its planted positions as measured (A+B 2026-12-05 23:20Z)
    assert gcas.MEASURED_PLACEMENT_SOURCES == frozenset()


def test_fit_linked_masked_holds_every_masked_line_at_zero_and_unmasked_is_unchanged():
    link = gcas.Link(0, 1, 1.0, 0, 10.0, 300.0)
    items = [
        ((1, 2, 3), (1.0, 0.0), (0.3, 0.7), {0: 2}),
        ((3, 2, 1), (0.0, 1.0), (0.6, 0.4), {0: None}),
    ]
    w0 = (0.5, -0.2, 0.1)
    plain = gcas.fit_linked(w0, (link,), 1.0, 12, 8.0, items, 0.05, 5, 7)
    assert gcas.fit_linked(w0, (link,), 1.0, 12, 8.0, items, 0.05, 5, 7, masked=()) == plain
    w, lw = gcas.fit_linked(w0, (link,), 1.0, 12, 8.0, items, 0.05, 5, 7, masked=range(3))
    assert w == (0.0, 0.0, 0.0) and lw[0] >= 0.0
    w, _ = gcas.fit_linked(w0, (link,), 1.0, 12, 8.0, items, 0.05, 5, 7, masked=(1,))
    assert w[1] == 0.0


def test_sources_give_the_witness_pair_then_expressible_decoys_in_stream_order():
    arm = _arm()
    s = x.Sources(arm, "WITNESS")
    a, b, c = s.get(0), s.get(1), s.get(5)
    assert (a.unit_id, b.unit_id, c.unit_id) == (0, 1, 5)
    t = x.Sources(arm, "WITNESS")
    assert t.get(5) == c  # same seed, same stream: the decoy at an id never depends on draw order
    assert x.Sources(arm, "INCAPABLE").get(0) != a


def test_a_grown_unit_is_link_only_checked_and_planted_outputs_are_ineligible():
    arm = _arm()
    rec = x.planted_record()
    world = x.planted_world(rec, seed=arm.seed)
    labels = world["units"]
    s = x.Sources(arm, "WITNESS")
    planted = [s.get(i) for i in (0, 1, 2)]
    grown_label = dict(labels[3], unit_id=len(labels))
    by_label = {lab["unit_id"]: lab for lab in labels}
    u = x.grow_unit(arm, grown_label, planted, by_label, [0, 1, 2], rec)
    assert all(v == 0.0 for v in u.w_in) and u.depth == 1 and u.pre
    assert all(lk.delay == 0 and lk.um_per_step == 300.0 and lk.weight > 0 for lk in u.pre)
    x._install(arm, planted, [u], len(labels))
    mask = arm.learner._g9_context["out_eligible"]
    assert [row[0] for row in mask] == [False, False, False, True]


def _rows(d, red=True, port=8):
    out = []
    for i, s in enumerate(DEV):
        p_ok = i < port
        out += [
            {"seed": s, "cell": "PORT", "u": 3, "censored": not p_ok, "future_solved": p_ok},
            {"seed": s, "cell": "CORRECT", "u": 5, "censored": False},
            {"seed": s, "cell": "POS-SHUFFLED", "u": 5 + d + (i % 2), "censored": False},
            {"seed": s, "cell": "INCAPABLE", "u": 65, "censored": red},
            {"seed": s, "cell": "INCAPABLE-SHUFFLED", "u": 65, "censored": True},
        ]
    return out


def test_reading_separates_only_with_the_port_the_contrast_and_the_red():
    assert x.reading(_rows(30))["reading"] == SEPARATES
    assert x.reading(_rows(30, red=False))["reading"] == REFUSED
    assert x.reading(_rows(-30))["reading"] == REFUSED
    assert x.reading(_rows(30, port=7))["reading"] == SEPARATES
    assert x.reading(_rows(30, port=6))["reading"] == REFUSED
    few = [
        dict(r, censored=True, u=65) if r["cell"] == "CORRECT" and r["seed"] in DEV[:5] else r
        for r in _rows(30)
    ]
    assert x.reading(few)["reading"] == REFUSED  # 3/8 uncensored CORRECT: uninformative
    assert x.reading(_rows(30)[:-1])["reading"] == "INCOMPLETE"
    assert x.reading(_rows(30) + _rows(30)[:1])["reading"] == "INCOMPLETE"  # duplicate row
    refused = _rows(30)
    refused[1] = dict(refused[1], state="REFUSED")
    assert x.reading(refused)["reading"] == REFUSED


def test_zero_d_on_every_seed_never_separates():
    rows = [dict(r, u=5) if r["cell"] == "POS-SHUFFLED" else r for r in _rows(0)]
    assert x.reading(rows)["reading"] == REFUSED


def test_registered_seeds_need_the_go_t2_seeds_never_and_a_reading_needs_eight_seeds():
    with pytest.raises(SeedRefused):
        x.campaign(x.POSITIVE_CONTROL_SEEDS)
    with pytest.raises(SeedRefused):
        x.campaign(DEV[:3])
    for s in (10400, 10407):
        with pytest.raises(SeedRefused):
            x.check_seed(s, go=True)
    for s in (10410, 10418, 10499):
        with pytest.raises(SeedRefused):
            x.run_cell(s, "CORRECT", x.planted_record(), budget=1, epochs=1)
        x.check_seed(s, go=True)
    x.check_seed(DEV[0], go=False)


def test_fit_linked_refuses_a_mask_outside_the_input_lines():
    link = gcas.Link(0, 1, 1.0, 0, 10.0, 300.0)
    items = [((1, 2), (1.0,), (0.5,), {0: 1})]
    with pytest.raises(ValueError):
        gcas.fit_linked((0.1, 0.2), (link,), 1.0, 12, 8.0, items, 0.05, 1, 7, masked=(5,))


def test_one_admission_runs_end_to_end_and_port_forces_a_witness():
    r = x.run_cell(DEV[0], "CORRECT", x.planted_record(), budget=1, epochs=1)
    assert r["cell"] == "CORRECT" and r["u"] in (1, 2) and len(r["links"]) == 1
    p = x.run_cell(DEV[0], "PORT", x.planted_record(), budget=2, epochs=1)
    assert p["state"] != "REFUSED" and len(p["links"]) >= 1 and p["sources"][0] == [0]
    assert p["reach_any"] == 1


def test_self_check():
    assert x.main([]) == 0


def test_r4_grown_units_keep_planted_sources_only():
    assert x.K == 2 and x.LINK_RULE == "keep1" and x.GROWN_SOURCES is False
    r = x.run_cell(DEV[1], "CORRECT", x.planted_record(), budget=3, epochs=1)
    assert r["link_rule"] == "keep1" and all(n == 1 for n in r["links"])
    assert r["multi_link_units"] == 0 and "tie_broken_units" in r
    assert all(src < r["n_sheet"] for ids in r["sources"] for src in ids)  # planted units only


def _links(*specs):
    return [gcas.Link(src, 1, 1.5, d, 0.0, 300.0) for src, d in specs]


def test_keep_linked_keeps_the_label_separating_link_and_drops_the_decoys():
    y = [(1.0, 0.0), (0.0, 1.0)] * 4
    # 7 fires on label 0 only (the witness); 8 always; 9 on half of each label (no information)
    items = [
        (yy, {7: 1 if yy[0] else None, 8: 2, 9: 3 if n % 4 < 2 else None}) for n, yy in enumerate(y)
    ]
    assert gcas.keep_linked(_links((8, 0), (7, 0), (9, 0)), 12, items) == (0.0, 1.5, 0.0)


def test_keep_linked_r4_keeps_every_tie():
    y = [(1.0, 0.0), (0.0, 1.0)] * 2
    items = [(yy, {1: 0 if yy[0] else None, 2: 0 if yy[1] else None, 3: 0}) for yy in y]
    assert gcas.keep_linked(_links((1, 0), (2, 0), (3, 0)), 12, items) == (1.5, 1.5, 0.0)
    flat = [
        (yy, {3: 0, 4: None}) for yy in y
    ]  # no link carries information: all tie at 0.0, all kept
    assert gcas.keep_linked(_links((3, 0), (4, 0)), 12, flat) == (1.5, 1.5)


def test_keep_linked_counts_an_arrival_past_the_window_as_none():
    y = [(1.0, 0.0), (0.0, 1.0)] * 2
    items = [(yy, {1: 5 if yy[0] else None, 2: 5 if yy[0] else None}) for yy in y]
    # the same source spikes, but link 2's delay pushes every arrival to 5 + 7 = 12, not < window 12
    assert gcas.keep_linked(_links((1, 0), (2, 7)), 12, items) == (1.5, 0.0)


def test_r4_keep_rule_keeps_only_the_witness_on_a_forced_port_unit(monkeypatch):
    monkeypatch.setattr(x, "LINK_RULE", "keep1")
    p = x.run_cell(DEV[0], "PORT", x.planted_record(), k=4, budget=1, epochs=1)
    assert p["witness_draws"][0] == [0] and p["sources"][0] == [0]  # 3 kernel-drawn decoys dropped
    assert p["witness_kept"][0] == [0] and p["reach_any"] == 1 and p["link_rule"] == "keep1"
    monkeypatch.setattr(x, "LINK_RULE", "nope")
    with pytest.raises(ValueError, match="unknown link rule"):
        x.run_cell(DEV[0], "PORT", x.planted_record(), k=4, budget=1, epochs=1)


def test_keep_linked_never_keeps_an_inhibitory_link_and_refuses_bad_input():
    y = [(1.0, 0.0), (0.0, 1.0)] * 2
    items = [(yy, {1: 0 if yy[0] else None, 2: 0 if yy[1] else None, 3: 0}) for yy in y]
    inh = gcas.Link(1, -1, -1.5, 0, 0.0, 300.0)  # separates the labels perfectly, but inhibitory
    assert gcas.keep_linked([inh, *_links((3, 0))], 12, items) == (0.0, 1.5)
    assert gcas.keep_linked([inh], 12, items) == (0.0,)  # no excitatory link: all zeros
    with pytest.raises(ValueError, match="at least one link"):
        gcas.keep_linked([], 12, items)
    with pytest.raises(ValueError, match="one-hot"):
        gcas.keep_linked(_links((3, 0)), 12, [((0.5, 0.5), {3: 0})])


def test_keep_holds_reads_only_keep_port_rows():
    row = {"cell": "PORT", "link_rule": "keep", "sources": [[0], [1]], "links": [1, 1]}
    assert x.keep_holds([row]) == {"holds": True, "units": 2, "one_link": None}
    assert (
        x.keep_holds([{**row, "sources": [[0, 5]]}])["holds"] is False
    )  # a decoy beside the witness
    assert x.keep_holds([{**row, "sources": []}])["holds"] is False  # no unit: never vacuous
    none = {"holds": None, "units": 0, "one_link": None}
    assert x.keep_holds([{**row, "link_rule": "frozen"}]) == none
    one = {**row, "link_rule": "keep1"}
    assert x.keep_holds([one])["one_link"] is True
    assert x.keep_holds([{**one, "links": [1, 2]}])["one_link"] is False  # keep1's own red


def _tie_items():
    y = [(1.0, 0.0), (0.0, 1.0)] * 2
    return [
        (yy, {s: 0 if yy[0] else None for s in (4, 5, 6, 7)}) for yy in y
    ]  # four equal witnesses


def test_r5_tie_break_keeps_one_seeded_pick_independent_of_order():
    links = _links((4, 0), (5, 0), (6, 0), (7, 0))
    picks = {}
    for seed in range(40):
        lw = gcas.keep_linked(links, 12, _tie_items(), tie_seed=f"g4t2/tie:{seed}:9")
        assert sum(v != 0.0 for v in lw) == 1
        rev = gcas.keep_linked(links[::-1], 12, _tie_items(), tie_seed=f"g4t2/tie:{seed}:9")
        assert lw == rev[::-1]  # the pick does not depend on the order the links come in
        picks[seed] = links[[v != 0.0 for v in lw].index(True)].source
    assert len(set(picks.values())) > 1 and any(p != 4 for p in picks.values())  # not lowest-id
    again = gcas.keep_linked(links, 12, _tie_items(), tie_seed="g4t2/tie:0:9")
    assert links[[v != 0.0 for v in again].index(True)].source == picks[0]  # same seed, same pick


def test_r5_tie_break_skips_inhibitory_and_keeps_one_when_nothing_informs():
    inh = gcas.Link(9, -1, -1.5, 0, 0.0, 300.0)
    lw = gcas.keep_linked([inh, *_links((4, 0), (5, 0))], 12, _tie_items(), tie_seed="t")
    assert lw[0] == 0.0 and sum(v != 0.0 for v in lw) == 1
    flat = [(yy, {3: 0, 4: None}) for yy, _ in _tie_items()]
    assert (
        sum(v != 0.0 for v in gcas.keep_linked(_links((3, 0), (4, 0)), 12, flat, tie_seed="t")) == 1
    )
    assert gcas.keep_linked(_links((3, 0), (4, 0)), 12, flat) == (1.5, 1.5)  # r4: every tie kept
