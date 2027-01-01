"""G5 Part D D2 step 1 (g5-d2-DESIGN-DRAFT-1214.md): return-path arms and PD-P2 planted reds."""

import json

import pytest

from snn_data_lake.instruments import g5_part_d2 as d2


def test_self_check_passes():
    assert d2.self_check() == 0


def test_late_lands_every_arrival_where_the_psp_is_zero_inside_the_window():
    from snn_data_lake.growth.grown_code import _psp

    ctx = {
        "units": [{"unit_id": 7, "window": 4}],
        "afferents": [[7, [[-3.0, 0.4], [-1.0, 0.2]]]],
    }
    sh = d2.late_delivery(ctx)
    for t_arr, _w in sh["afferents"][0][1]:
        assert all(_psp(t - t_arr, 8.0) == 0.0 for t in range(1, 5))
    assert [w for _, w in sh["afferents"][0][1]] == [0.4, 0.2]  # weights and count unchanged


def test_the_planted_block_and_unknown_seeds_are_refused():
    with pytest.raises(d2.D2Refused, match="lead"):
        d2.admit(d2.PD_P2_SEEDS)
    with pytest.raises(d2.D2Refused, match="only fixture"):
        d2.admit((11430,), lead_go=True)
    with pytest.raises(d2.D2Refused, match="WHOLE"):  # a part of the planted block is refused
        d2.admit(d2.PD_P2_SEEDS[:4], lead_go=True)
    assert d2.admit(d2.PD_P2_SEEDS, lead_go=True) == "planted"
    assert d2.admit(d2.FIXTURE_SEEDS) == "fixture"


@pytest.mark.pool
def test_pd_p2_chat_channel_is_inert_after_p11b():
    """Dated 2026-12-15 (PR 89 33711a2d = main bd479a81 P11b): an input that names no problem
    is answered by G0's learned route alone, so a planted return no longer reaches the chat
    answer. PD-P2's MET stands at its own head 6b722b36 (seeds 11464-11471 spent); the chat
    channel is NOT APPLICABLE from here on."""
    rec = d2.planted_seed(d2.FIXTURE_SEEDS[1])
    assert rec["return_learned"] and rec["before_teach"] == rec["baseline"]
    a = rec["answers"]
    assert a["INTACT"] == a["NEUTER"] == a["ZERO"] == a["LATE"] == rec["baseline"]
    assert not rec["met"] and d2.read_pd_p2([rec])["PD-P2"] is False


def _births():
    from snn_data_lake.gates.unit_label_gate import LABEL_FIELDS

    def row(uid, pid):
        r = {f: None for f in LABEL_FIELDS}
        r.update(unit_id=uid, problem_id=pid)
        return r

    return [row(0, "ii.xor"), row(1, "ii.xor"), row(2, "ii.twin")]


def test_strict_targets_refuse_another_problems_unit_a_subset_and_a_non_integer(monkeypatch):
    # review fold (code lens M): the set-equality guard is the only one against a target admitted
    # for another problem, so it gets its own red; require_labeled_targets is stubbed to isolate it
    from snn_data_lake.gates import unit_label_gate

    monkeypatch.setattr(unit_label_gate, "require_labeled_targets", lambda *a, **k: None)
    births = _births()
    assert d2.strict_targets(births, "ii.xor", [0, 1, 1, 0], lambda p: True) == [0, 1, 1, 0]
    for bad in ([0, 2], [0], [0, True], [0, 1.5]):
        with pytest.raises(d2.D2Refused):
            d2.strict_targets(births, "ii.xor", bad, lambda p: True)
    with pytest.raises(d2.D2Refused, match="no unit is labelled"):
        d2.strict_targets(births, "c1d", [0], lambda p: True)


def _rec(**over):
    rec = {
        "return_learned": True,
        "baseline": "b",
        "target": "t",
        "before_teach": "b",
        "answers": {"INTACT": "t", "NEUTER": "b", "ZERO": "b", "LATE": "b"},
    }
    rec.update(over)
    return rec


@pytest.mark.parametrize(
    "over, reason",
    [
        ({"return_learned": False}, "return did not learn"),
        ({"before_teach": "t"}, "before teaching"),
        ({"answers": {"INTACT": "b", "NEUTER": "b", "ZERO": "b", "LATE": "b"}}, "INTACT"),
        ({"answers": {"INTACT": "t", "NEUTER": "t", "ZERO": "b", "LATE": "b"}}, "NEUTER"),
        ({"answers": {"INTACT": "t", "NEUTER": "b", "ZERO": "t", "LATE": "b"}}, "ZERO"),
        ({"answers": {"INTACT": "t", "NEUTER": "b", "ZERO": "b", "LATE": "t"}}, "LATE"),
    ],
)
def test_met_rule_fails_on_each_clause_with_its_reason(over, reason):
    # review fold (code M2): each clause of the frozen MET rule has its own red
    assert d2.met_rule(_rec()) == (True, None)
    met, why = d2.met_rule(_rec(**over))
    assert met is False and reason in why


def test_a_crashing_seed_is_recorded_and_the_block_keeps_its_records(tmp_path, monkeypatch):
    # review folds (code H1/H2/M1): a crash is a NOT MET record, every seed is logged as it ends,
    # and an existing out file refuses before any seed runs
    calls = []

    def fake(seed):
        calls.append(seed)
        if seed == d2.FIXTURE_SEEDS[1]:
            raise RuntimeError("boom")
        return {"seed": seed, "met": True, "reason": None}

    monkeypatch.setattr(d2, "planted_seed", fake)
    out = tmp_path / "r.json"
    a, b = d2.FIXTURE_SEEDS[0], d2.FIXTURE_SEEDS[2]
    assert d2.main(["--planted", str(a), str(b), "--out", str(out)]) == 0
    import json

    payload = json.loads(out.read_text())
    assert [r["seed"] for r in payload["records"]] == [a, a + 1, b]
    assert payload["records"][1]["met"] is False and "boom" in payload["records"][1]["reason"]
    lines = [json.loads(x) for x in (tmp_path / "r.json.seeds.jsonl").read_text().splitlines()]
    assert lines[0]["header"] and lines[0]["git_head"] == payload["git_head"]
    assert [r["seed"] for r in lines[1:]] == [a, a + 1, b]
    assert payload["git_head"] and "live_lake_before_sha256" in payload
    n = len(calls)
    assert d2.main(["--planted", str(a), str(b), "--out", str(out)]) == 2  # exists: refused
    assert len(calls) == n  # nothing ran


def test_the_planted_block_needs_its_go_and_board_references(tmp_path, monkeypatch):
    monkeypatch.setattr(d2, "planted_seed", lambda s: pytest.fail("no seed may run"))
    lo, hi = str(d2.PD_P2_SEEDS[0]), str(d2.PD_P2_SEEDS[-1])
    out = str(tmp_path / "p.json")
    assert d2.main(["--planted", lo, hi, "--out", out, "--lead-go"]) == 2
    assert not (tmp_path / "p.json").exists()


def test_a_lake_change_keeps_the_records_and_refuses_the_read(tmp_path, monkeypatch):
    from snn_data_lake.substrate import home

    monkeypatch.setattr(d2, "planted_seed", lambda s: {"seed": s, "met": True, "reason": None})
    monkeypatch.setattr(home, "live_lake_untouched", lambda live, before: (False, ["x.bin"]))
    out = tmp_path / "r.json"
    s = str(d2.FIXTURE_SEEDS[0])
    assert d2.main(["--planted", s, s, "--out", str(out)]) == 3
    import json

    payload = json.loads(out.read_text())
    assert payload["live_lake_untouched"] is False and payload["live_lake_changed"] == ["x.bin"]
    assert len(payload["records"]) == 1


def test_a_failed_out_reservation_leaves_no_file_behind(tmp_path, monkeypatch):
    monkeypatch.setattr(d2, "planted_seed", lambda s: pytest.fail("no seed may run"))
    out = tmp_path / "r.json"
    out.write_text("")
    s = str(d2.FIXTURE_SEEDS[0])
    assert d2.main(["--planted", s, s, "--out", str(out)]) == 2
    assert not (tmp_path / "r.json.seeds.jsonl").exists()


@pytest.mark.pool
def test_a_seed_that_raises_inside_its_brain_is_a_not_met_record(monkeypatch):
    def boom(brain, seed):
        raise RuntimeError("planted step broke")

    monkeypatch.setattr(d2, "_planted", boom)
    rec = d2.planted_seed(d2.FIXTURE_SEEDS[0])
    assert rec["met"] is False and rec["error"] is True
    assert rec["reason"] == "RuntimeError: planted step broke"


def _ctx():
    # two teach events: event A (t=-1) left unit 0 a strong arrival, event B (t=-40) left unit 1 one
    # (both units arrive in both events; only weights differ: material by content)
    return {
        "units": [{"unit_id": 0, "window": 4}, {"unit_id": 1, "window": 4}],
        "afferents": [[0, [[-40.0, 0.0], [-1.0, 1.0]]], [1, [[-40.0, 1.0], [-1.0, 0.0]]]],
    }


def test_time_shuffle_moves_packets_between_event_slots_and_keeps_each_units_weights():
    out, receipt = d2.time_shuffle(_ctx())
    assert out["afferents"] == [[0, [[-40.0, 1.0], [-1.0, 0.0]]], [1, [[-40.0, 0.0], [-1.0, 1.0]]]]
    assert receipt == {"slots": 2, "shift": 1, "changed": 2, "f_material": 1.0}
    assert _ctx()["afferents"][0][1] == [[-40.0, 0.0], [-1.0, 1.0]]  # input untouched


def test_presence_only_changes_and_mixed_delays_do_not_make_a_shuffle():
    # r3 folds: a unit present in one slot only (born later) is not content; two delays refuse
    staged = {"units": [], "afferents": [[0, [[-40.0, 0.2], [-1.0, 0.2]]], [1, [[-1.0, 0.2]]]]}
    with pytest.raises(d2.D2Refused, match="immaterial"):
        d2.time_shuffle(staged)
    with pytest.raises(d2.D2Refused, match="delays"):
        d2.time_shuffle(_ctx(), delays=[0, 0, 2])
    assert d2.time_shuffle(_ctx(), delays=[0, 0])[1]["changed"] == 2


def test_an_immaterial_or_single_event_shuffle_refuses():
    same = {
        "units": [{"unit_id": 0, "window": 4}],
        "afferents": [[0, [[-500.0, 0.3], [-250.0, 0.3], [-1.0, 0.3]]]],  # the planted seed's shape
    }
    with pytest.raises(d2.D2Refused, match="immaterial"):
        d2.time_shuffle(same)
    with pytest.raises(d2.D2Refused, match="at least two"):
        d2.time_shuffle({"units": [], "afferents": [[0, [[-1.0, 0.3]]]]})


def test_tshuf_is_not_a_disguised_neuter_on_the_grown_code_latency():
    # design sec 5 item 1's constructed case: INTACT fires unit 0 only, TSHUF unit 1 only, NEUTER
    # fires neither, so TSHUF differs from both (the Brain-level planted case is block 11488-11495)
    from snn_data_lake.growth.grown_code import GrownUnit, latency

    units = [GrownUnit(u, (0.0,) * 52, 0.5, 4, 1, (0.0,)) for u in (0, 1)]
    ranks, tau = (0,) * 52, 8.0

    def fired(ctx):
        aff = {uid: [tuple(p) for p in pairs] for uid, pairs in ctx["afferents"]} if ctx else {}
        return {u.unit_id: latency(u, ranks, tau, afferents=aff) is not None for u in units}

    intact, (shuf, _), neuter = _ctx(), d2.time_shuffle(_ctx()), None
    assert fired(intact) == {0: True, 1: False}
    assert fired(shuf) == {0: False, 1: True}
    assert fired(neuter) == {0: False, 1: False}


def test_counted_d2_is_blocked_on_g3s_registered_problems_and_seed_block():
    why = d2.counted_d2_blockers("i.S0C1", tuple(range(11430, 11456)))
    assert len(why) == 2 and "CANONICAL_PROBLEMS" in why[0] and "SEED_BLOCK" in why[1]
    assert d2.counted_d2_blockers("ii.xor", d2.GROW_DEV_SEEDS) == []
    with pytest.raises(d2.D2Refused, match="CANONICAL_PROBLEMS"):
        d2.grow_dev(9900, "i.S0C1")


@pytest.mark.pool
def test_grow_dev_grows_through_g3s_taught_path_and_reads_the_arms():
    rec = d2.grow_dev(d2.GROW_DEV_SEEDS[0])
    assert "refused" not in rec and rec["units"] == rec["births"] == rec["targets"] > 0
    assert set(rec["answers"]) == {"INTACT", "NEUTER", "ZERO", "LATE"}
    # dev seed 9900: every return weight is still 0.2; slots differ only in which units were born
    assert rec["tshuf"]["answer"] is None and "immaterial" in rec["tshuf"]["refused"]


def test_counted_d2_on_c1d_is_clear_of_g3s_gates_and_families_and_s0c1_stays_refused():
    # G3 ruling 2026-12-15 (option (b) with c1d), conditions 3: no G3 test is edited
    from snn_data_lake.growth import candidate_lifecycle, feed_readout
    from snn_data_lake.instruments import growth_campaign as gc

    block = d2.D2_DEV + d2.D2_CONF + d2.D2_RESERVE
    assert block == tuple(range(9520, 9544)) and len(set(block)) == 24
    assert d2.counted_d2_blockers(d2.D2_PROBLEM, block) == []
    families = {
        n: tuple(getattr(gc, n))
        for n in dir(gc)
        if n.endswith("SEEDS") and isinstance(getattr(gc, n), tuple)
    }
    families["candidate_lifecycle.DEV_SEEDS"] = candidate_lifecycle.DEV_SEEDS
    families["feed_readout.SCREEN_SEEDS"] = feed_readout.SCREEN_SEEDS
    assert len(families) > 5
    for name, seeds in families.items():
        assert not set(seeds) & set(block), name
    assert not set(d2.GROW_DEV_SEEDS) & set(block)
    assert d2.counted_d2_blockers("i.S0C1", block)  # i.S0C1 stays refused by G3's adapter


def test_effect_materiality_reads_the_drive_change_against_each_units_threshold():
    # r4 (A+B 2026-12-15): with tau, materiality is the drive effect, not the slot share
    ctx = _ctx()
    for u in ctx["units"]:
        u.update(threshold=0.5, active=True)
    out, receipt = d2.time_shuffle(ctx, tau=8.0)
    assert receipt["units_material"] == 2 and receipt["max_rel_effect"] > 1.0
    old = {  # only OLD slots differ (the newest is the same): no effect inside the window
        "units": [{"unit_id": 0, "window": 4, "threshold": 0.5, "active": True}],
        "afferents": [[0, [[-900.0, 0.0], [-600.0, 0.3], [-300.0, 1.0], [-1.0, 0.3]]]],
    }
    with pytest.raises(d2.D2Refused, match="drive changes"):
        d2.time_shuffle(old, tau=8.0)
    tiny = {  # a 1e-15 difference on a 5e-18 threshold unit is under the absolute floor
        "units": [{"unit_id": 0, "window": 4, "threshold": 5e-18, "active": True}],
        "afferents": [[0, [[-2.0, 1e-15], [-1.0, 0.0]]]],
    }
    with pytest.raises(d2.D2Refused, match="drive changes"):
        d2.time_shuffle(tiny, tau=8.0)


# ---- composite D2 driver (design 7a r1) ----


def test_shuffled_delivery_shifts_which_answer_is_delivered_by_half():
    ans = [["A", "a"], ["B", "b"], ["C", "c"], ["D", "d"]]
    assert d2.shuffled_delivery(ans) == [["C", "c"], ["D", "d"], ["A", "a"], ["B", "b"]]
    assert d2.shuffled_delivery([["A", "a"]]) == [["A", "a"]]  # one event: nothing to permute


class _Port:
    def __init__(self, rows, weights):
        self.rows, self.weights = rows, weights


class _Unit:
    def __init__(self, uid, threshold=0.5, window=12, active=True):
        self.unit_id, self.threshold, self.window, self.active = uid, threshold, window, active


class _Actor:
    def __init__(self, w):
        rows = [{"source": f"{p}:{lab}", "target": 7} for p in d2.Q_PARTS for lab in ("X", "Y")] + [
            {"source": "X", "target": 7}
        ]
        self.port = _Port(rows, list(w) + [9.0])
        self.units = [_Unit(7)]


def test_delivery_effect_reads_the_psp_scaled_keyed_change_per_unit_not_the_slot_share():
    import math

    a = _Actor([0.3, 0.0, 0.3, 0.3])  # xor:X 0.3, xor:Y 0.0, twin:X 0.3, twin:Y 0.3
    intact = [["X", "X"], ["Y", "X"]]
    eff = d2.delivery_effect(a, intact, d2.shuffled_delivery(intact), 8.0)
    # peak one step after the pinned offset 2: 0.3 * psp(1)
    assert abs(eff["max_drive_change"] - 0.3 * math.exp(-1 / 8)) < 1e-12
    assert eff["slot_share"] == 1.0 and eff["material"] and eff["units_material"] == 1
    a.units[0].threshold = 6.0  # its own bar 0.6 > 0.265: not material
    assert not d2.delivery_effect(a, intact, d2.shuffled_delivery(intact), 8.0)["material"]
    a.units[0].threshold, a.units[0].active = 0.5, False  # an inactive unit is skipped
    assert not d2.delivery_effect(a, intact, d2.shuffled_delivery(intact), 8.0)["material"]
    a.units[0].active = True
    same = [["X", "X"], ["X", "X"]]  # constant part answers: nothing moves
    eff = d2.delivery_effect(a, same, d2.shuffled_delivery(same), 8.0)
    assert eff["max_drive_change"] == 0.0 and not eff["material"] and eff["slot_share"] == 0.0
    flat = _Actor([0.3, 0.3, 0.3, 0.3])  # every pair changes, but equal weights: no effect
    eff = d2.delivery_effect(flat, intact, d2.shuffled_delivery(intact), 8.0)
    assert eff["slot_share"] == 1.0 and not eff["material"]


class _HeldActor(_Actor):
    """read_held answers the summed keyed weight it reads; snapshot/rollback copy the weights."""

    def snapshot(self):
        return list(self.port.weights)

    def rollback(self, snap):
        self.port.weights[:] = snap

    def read_held(self, turns, parts):
        return repr(round(sum(self.port.weights[k] for k, _s, _t in d2._keyed(self)), 6))


def test_q_reattempt_reads_the_override_on_a_copy_and_restores():
    a = _HeldActor([0.3, 0.0, 0.3, 0.3])
    answers = [["X", "X"]] * 200
    _acc, intact = d2.q_reattempt(None, a, 9901, answers)
    _acc, neuter = d2.q_reattempt(None, a, 9901, answers, weights=0.0)
    _acc, reset = d2.q_reattempt(None, a, 9901, answers, weights=0.3)
    assert set(intact) == {"0.9"} and set(neuter) == {"0.0"} and set(reset) == {"1.2"}
    assert a.port.weights == [0.3, 0.0, 0.3, 0.3, 9.0]  # restored after every arm


def test_part_answers_pair_q_event_j_with_each_parts_future_episode_j():
    from snn_data_lake.readout.taught_problems import PROBLEMS

    class _Part:
        def read_held(self, turns):
            assert all(t[2] is None for t in turns)  # label-free
            return turns[0][0]

    class _Brain:
        _g9_actors = {p: _Part() for p in d2.Q_PARTS}

    got = d2._part_answers(_Brain(), 9901, 5)
    futures = [list(PROBLEMS[p].episodes(9901, "future")) for p in d2.Q_PARTS]
    assert got == [[f[j % len(f)][0].text for f in futures] for j in range(5)]
    assert len({tuple(g) for g in got}) > 1  # the pairing is visible: episodes differ


def test_q_gate_names_every_failed_clause():
    ok = {
        "part_answers_distinct": {"ii.xor": 2, "ii.twin": 3},
        "part_release": {"ii.xor": {"passed": True}, "ii.twin": {"passed": True}},
        "max_dw": 0.05,
        "max_out": 0.1,
        "tshuf_effect": {"material": True},
        "answers": {"INTACT": ["A"], "NEUTER": ["B"], "RESET": ["C"], "TSHUF": ["A"]},
    }
    assert d2.q_gate(ok) == (True, [])
    bad = {
        "part_answers_distinct": {"ii.xor": 1, "ii.twin": 4},  # one constant part is enough to fail
        "part_release": {"ii.xor": {"passed": True}, "ii.twin": {"passed": False}},
        "max_dw": d2.GATE_FLOOR,  # at the floor is not past it
        "max_out": 0.0,
        "tshuf_effect": {"material": False},
        "answers": {"INTACT": ["A"], "NEUTER": ["A"], "RESET": ["A"], "TSHUF": ["A"]},
    }
    assert d2.q_gate(bad) == (
        False,
        [
            "parts_informative",
            "parts_release",
            "weights_moved",
            "out_positive",
            "tshuf_material",
            "intact_ne_neuter",
            "intact_ne_reset",
        ],
    )


def test_composite_dev_refuses_a_seed_g3s_adapter_refuses():
    with pytest.raises(d2.D2Refused, match="SEED_BLOCK"):
        d2.composite_dev(11430)


@pytest.mark.pool
def test_composite_dev_runs_on_born_q_and_restores_the_taught_weights():
    rec = d2.composite_dev(9901)
    assert "refused" not in rec, rec.get("refused")
    assert set(rec["parts"]) == set(d2.Q_PARTS) and all(
        p["units"] > 0 for p in rec["parts"].values()
    )
    assert rec["q_birth_origins"] == ["born"]
    assert rec["restored"]  # NEUTER / RESET read on a rolled-back copy
    assert set(rec["answers"]) == set(d2.Q_ARMS) and set(rec["accuracy"]) == set(d2.Q_ARMS)
    assert rec["max_dw"] > d2.GATE_FLOOR  # the cross-actor return is taught
    assert rec["arm_weights"] == {"INTACT": None, "NEUTER": 0.0, "RESET": d2.Q_W0, "TSHUF": None}
    assert set(rec["part_answers_distinct"]) == set(d2.Q_PARTS)
    assert isinstance(rec["gate"], bool)


# ---- posed-channel positive control (design 7d) ----


def _pc_rec(**ans):
    delivered = ["A", "B", "A", "C"]
    base = {
        "INTACT": list(delivered),
        "NEUTER": ["Z"] * 4,
        "TSHUF": [x[0] for x in d2.shuffled_delivery([[x] for x in delivered])],
    }
    return {"delivered": delivered, "answers": {**base, **ans}}


def test_pc_met_rule_names_every_failed_clause():
    assert d2.pc_met_rule(_pc_rec()) == (True, [])
    assert d2.pc_met_rule(_pc_rec(INTACT=["A", "B", "A", "Z"]))[1] == ["intact_follows_delivery"]
    assert d2.pc_met_rule(_pc_rec(NEUTER=["A", "B", "A", "C"]))[1] == ["neuter_ne_intact"]
    assert d2.pc_met_rule(_pc_rec(TSHUF=["A", "B", "A", "C"]))[1] == [
        "tshuf_follows_delivery",
        "tshuf_ne_intact",
    ]


def test_pc_admits_only_fixtures_or_the_whole_registered_block_with_a_go():
    assert d2.PC_SEEDS == tuple(range(11526, 11534))
    assert d2.admit(d2.FIXTURE_SEEDS, False, d2.PC_SEEDS, "posed-control") == "fixture"
    with pytest.raises(d2.D2Refused, match="needs the lead"):
        d2.admit(d2.PC_SEEDS, False, d2.PC_SEEDS, "posed-control")
    with pytest.raises(d2.D2Refused, match="WHOLE posed-control block 11526-11533"):
        d2.admit(d2.PC_SEEDS[:3], True, d2.PC_SEEDS, "posed-control")
    with pytest.raises(d2.D2Refused):  # the PD-P2 block is not this mode's block
        d2.admit(d2.PD_P2_SEEDS, True, d2.PC_SEEDS, "posed-control")
    assert d2.admit(d2.PC_SEEDS, True, d2.PC_SEEDS, "posed-control") == "posed-control"


def test_main_runs_one_mode_and_reads_the_posed_control(tmp_path, monkeypatch):
    monkeypatch.setattr(d2, "posed_control_seed", lambda s: {"seed": s, "met": True, "failed": []})
    monkeypatch.setattr(d2, "planted_seed", lambda s: pytest.fail("the wrong mode ran"))
    out = str(tmp_path / "pc.json")
    a, b = d2.FIXTURE_SEEDS[0], d2.FIXTURE_SEEDS[1]
    assert d2.main(["--posed-control", str(a), str(b), "--out", out]) == 0
    import json

    back = json.loads(open(out, encoding="utf-8").read())
    assert back["kind"] == "fixture" and [r["seed"] for r in back["records"]] == [a, b]
    assert d2.read_pc(back["records"])["POSED-CONTROL"] is True
    assert d2.main(["--posed-control", "1", "2", "--planted", "1", "2", "--out", out + "x"]) == 2


@pytest.mark.pool
def test_posed_control_is_met_on_a_fixture_seed():
    rec = d2.posed_control_seed(d2.FIXTURE_SEEDS[2])  # 261102: failed at PC_OUT 1.0 (design 7e)
    assert rec["met"], rec["failed"]
    assert rec["accuracy"]["INTACT"] == 1.0 and rec["accuracy"]["NEUTER"] < 1.0


def test_read_pc_needs_every_seed_met():
    rows = [{"seed": 1, "met": True, "failed": []}, {"seed": 2, "met": False, "failed": ["x"]}]
    got = d2.read_pc(rows)
    assert got["POSED-CONTROL"] is False and got["failed"] == {2: ["x"]}
    with pytest.raises(d2.D2Refused):
        d2.read_pc([])


def test_main_posed_control_mode_spends_only_its_own_block_and_prints_its_own_read(
    tmp_path, monkeypatch, capsys
):
    import json

    monkeypatch.setattr(d2, "posed_control_seed", lambda s: pytest.fail("no seed may run"))
    lo, hi = str(d2.PD_P2_SEEDS[0]), str(d2.PD_P2_SEEDS[-1])
    out = str(tmp_path / "x.json")
    assert d2.main(["--posed-control", lo, hi, "--out", out, "--lead-go"]) == 2
    assert d2.main(["--posed-control", "5", "4", "--out", out]) == 2  # empty range
    assert d2.main(["--out", "--posed-control", "--planted", "1", "2"]) == 2  # flag not first
    monkeypatch.setattr(
        d2, "posed_control_seed", lambda s: {"seed": s, "met": s % 2 == 0, "failed": []}
    )
    a, b = d2.FIXTURE_SEEDS[0], d2.FIXTURE_SEEDS[1]
    capsys.readouterr()
    assert d2.main(["--posed-control", str(a), str(b), "--out", out]) == 0
    printed = json.loads(capsys.readouterr().out.strip().splitlines()[-1])
    assert printed["POSED-CONTROL"] is False and "PD-P2" not in printed
    assert json.loads(open(out, encoding="utf-8").read())["mode"] == "posed-control"


# ---- T131's stricter release check (r1, 2026-12-15) ----


def test_part_release_needs_every_clause_and_fails_closed():
    labels = ["A", "B"] * 8  # 16 events, chance 0.5
    good = list(labels)
    good[0] = "B"  # 15/16 right, 2 distinct
    r = d2.part_release(good, labels, [0.2] * 16, 0.5)
    assert r["passed"] and r["chance"] == 0.5
    assert not d2.part_release(good[:15], labels[:15], [0.2] * 15, 0.5)["n_events"]
    assert not d2.part_release(["A"] * 16, labels, [0.2] * 16, 0.5)["distinct"]
    eleven = list(labels)
    for k in range(5):
        eleven[k] = "B" if labels[k] == "A" else "A"  # 11/16 < 12/16
    assert not d2.part_release(eleven, labels, [0.2] * 16, 0.5)["accuracy"]
    twelve = list(labels)
    for k in range(4):
        twelve[k] = "B" if labels[k] == "A" else "A"  # exactly 12/16 passes
    assert d2.part_release(twelve, labels, [0.2] * 16, 0.5)["accuracy"]
    assert not d2.part_release(good, labels, [0.2] * 16, 0.626)["shuffled_control"]
    assert d2.part_release(good, labels, [0.2] * 16, 0.625)["shuffled_control"]
    assert not d2.part_release(good, labels, [0.2] * 16, None)["passed"]  # control not measured
    assert not d2.part_release(good, labels, [0.04] * 16, 0.5)["margin"]
    assert not d2.part_release(good, labels, [], 0.5)["passed"]  # margins not measured


def test_shuffle_schedule_labels_permutes_labels_only_and_is_seeded():
    from snn_data_lake.readout.taught_problems import PROBLEMS

    sched = tuple(
        tuple(tuple(tuple(e) for e in ep) for ep in [epoch])[0]
        for epoch in PROBLEMS["ii.xor"].teach_epochs(9901, 2)
    )
    a = d2.shuffle_schedule_labels(sched, 9901)
    flat = lambda s: [t for epoch in s for ep in epoch for t in ep]  # noqa: E731
    assert [(t[0], t[1]) for t in flat(a)] == [(t[0], t[1]) for t in flat(sched)]
    lab = lambda s: [t[2] for t in flat(s) if t[2] is not None]  # noqa: E731
    assert sorted(lab(a)) == sorted(lab(sched)) and lab(a) != lab(sched)
    assert a == d2.shuffle_schedule_labels(sched, 9901)


@pytest.mark.pool
def test_composite_dev_records_the_release_check_per_part():
    rec = d2.composite_dev(9901)
    assert set(rec["part_release"]) == set(d2.Q_PARTS)
    for r in rec["part_release"].values():
        assert r["shuffled_acc"] is not None and r["median_margin"] is not None
        assert set(r) >= {
            "n_events",
            "distinct",
            "accuracy",
            "shuffled_control",
            "margin",
            "passed",
        }


def test_part_release_chance_comes_from_the_true_labels_not_the_answers():
    labels = ["A", "B"] * 8
    answers = ["A", "B"] * 6 + ["C", "C", "C", "C"]  # 12/16 right, three distinct answers
    r = d2.part_release(answers, labels, [0.2] * 16, 0.5)
    assert r["chance"] == 0.5 and r["accuracy"] and r["passed"]


def test_q_gate_fails_closed_on_a_missing_part_release():
    rec = {
        "part_answers_distinct": {"ii.xor": 2, "ii.twin": 2},
        "part_release": {},
        "max_dw": 0.05,
        "max_out": 0.1,
        "tshuf_effect": {"material": True},
        "answers": {"INTACT": ["A"], "NEUTER": ["B"], "RESET": ["C"], "TSHUF": ["A"]},
    }
    assert d2.q_gate(rec) == (False, ["parts_release"])
    del rec["part_release"]
    assert d2.q_gate(rec) == (False, ["parts_release"])


def test_shuffled_twin_is_grown_from_the_shuffled_schedule(monkeypatch):
    seen = {}

    def fake_pose(brain, problem_id, seed, **kw):
        seen.update(kw)
        raise RuntimeError("stop after the pose call")

    monkeypatch.setattr(d2, "_pose_part", fake_pose)
    with pytest.raises(RuntimeError, match="stop after"):
        d2.shuffled_twin_accuracy(9901, "ii.xor", units=7, epochs=2)
    assert seen == {
        "units": 7,
        "epochs": 2,
        "shuffle_labels": True,
        "reader_code": None,
        "attempts": 8,
    }


def test_a_vrls_twin_gets_one_attempt_and_a_part_binds_without_a_teach_rule(monkeypatch):
    """A twin wrong after its one attempt is read as it stands; another ledger error is raised."""
    from snn_data_lake.growth.growth_loop import LedgerError

    kept, real = {}, d2._pose_part

    def pose(brain, problem_id, seed, **kw):
        try:
            return real(brain, problem_id, seed, **kw)
        finally:
            actor = brain._g9_actors[problem_id]
            kept.update(actor.factory, taught=sum(actor.reader.learner._vrls["taught"]))

    monkeypatch.setattr(d2, "_pose_part", pose)
    acc, outside = d2.shuffled_twin_accuracy(9532, "ii.twin", epochs=8, reader_code=d2.VRLS_CODE)
    assert acc < 1.0 and outside == 0.0  # a wrong twin: a second attempt was due
    assert kept["taught"] == 32  # 8 epochs of 4 texts, once
    assert kept["arm"] == "RSTDP_D" and not {"reader_teach", "reader_band"} & set(kept)

    def other(*a, **k):
        raise LedgerError("another reason")

    monkeypatch.setattr(d2, "_pose_part", other)
    with pytest.raises(LedgerError, match="another reason"):
        d2.shuffled_twin_accuracy(9532, "ii.twin", reader_code=d2.VRLS_CODE)


def test_a_vrls_part_reads_its_lead_among_taught_labels_only():
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.substrate import home

    with home.throwaway_home():
        brain = make_brain(seed=9901, persist=True)
        try:
            d2._pose_part(brain, "ii.twin", 9901, epochs=1, reader_code=d2.VRLS_CODE)
            answers, labels, margins = d2._part_held(brain, 9901, "ii.twin")
            taught = brain._g9_actors["ii.twin"].reader.learner._vrls["taught"]
        finally:
            brain.close()
    assert answers == labels and len(answers) == 16
    assert sum(c > 0 for c in taught) == 2 < len(taught)
    # the wrong label scores below 0 here, so against an untaught 0 the lead would come out smaller
    assert min(margins) > 0.5
    signed = d2._part_held.last_signed_margins
    assert len(signed) == 16 and all(a < b for a, b in zip(signed, margins, strict=True))


def test_posed_control_block_is_refused_at_any_head_but_the_pin(tmp_path, monkeypatch):
    import hashlib

    here = hashlib.sha256(open(d2.__file__, "rb").read().replace(b"\r\n", b"\n")).hexdigest()
    assert here != d2.D2_PC_PIN  # this file is past b41d7088
    monkeypatch.setattr(d2, "posed_control_seed", lambda s: pytest.fail("no seed may run"))
    monkeypatch.setattr(d2, "_git_state", lambda: ("x" * 40, True))
    out = str(tmp_path / "pc.json")
    argv = ["--posed-control", "11526", "11533", "--out", out, "--lead-go"]
    assert d2.main(argv + ["--go-ref", "g", "--board-ref", "b"]) == 2


def test_part_release_reports_shuffled_per_seed_but_pools_it_over_the_block():
    labels = ["A", "B"] * 8
    r = d2.part_release(list(labels), labels, [0.2] * 16, 0.75)
    assert not r["shuffled_control"] and r["passed"]  # reported, not barred per seed
    rec = lambda a: {  # noqa: E731
        "part_release": {
            p: {"shuffled_acc": a, "n": 16, "shuffled_outside_share": 0.0} for p in d2.Q_PARTS
        }
    }
    assert d2.pooled_shuffled([rec(0.5)] * 8)["passed"]
    assert not d2.pooled_shuffled([rec(0.625)] * 8)["passed"]  # strictly below
    assert not d2.pooled_shuffled([rec(0.5)] * 7)["passed"]  # a missing cell fails
    assert not d2.pooled_shuffled([rec(0.5)] * 7 + [rec(None)])["passed"]
    mixed = [rec(0.75)] + [rec(0.5)] * 7  # one high seed passes in the pool: 0.53125
    assert d2.pooled_shuffled(mixed)["pooled"] == 0.53125 and d2.pooled_shuffled(mixed)["passed"]


def test_t131_shuffle_form_draws_last_turn_labels_per_episode_and_is_seeded():
    import random

    from snn_data_lake.readout.taught_problems import PROBLEMS

    sched = tuple(tuple(tuple(e) for e in ep) for ep in PROBLEMS["ii.xor"].teach_epochs(9901, 2))
    a = d2.shuffle_schedule_labels_t131(sched, 9901)
    rs = random.Random(9901 + 7001)
    for ea, eb in zip(a, sched, strict=True):
        for pa, pb in zip(ea, eb, strict=True):
            assert pa[:-1] == pb[:-1]  # every turn but the last unchanged
            assert (pa[-1][0], pa[-1][1]) == (pb[-1][0], pb[-1][1])
            assert pa[-1][2] == rs.choice(["GREET", "GOAL"])
    assert a == d2.shuffle_schedule_labels_t131(sched, 9901)


def test_pooled_shuffled_bars_unequal_cells_and_outside_answers():
    def rec(a, n=16, out=0.0):
        cell = {"shuffled_acc": a, "n": n, "shuffled_outside_share": out}
        return {"part_release": {p: dict(cell) for p in d2.Q_PARTS}}

    assert d2.pooled_shuffled([rec(0.5)] * 8)["passed"]
    assert not d2.pooled_shuffled([rec(0.5, n=17)] + [rec(0.5)] * 7)["passed"]
    assert not d2.pooled_shuffled([rec(0.0, out=1.0)] + [rec(0.5)] * 7)["passed"]


def test_q_gate_never_counts_an_identity_shift_as_material():
    rec = {
        "answers": {"INTACT": ["A"], "NEUTER": ["B"], "RESET": ["B"]},
        "part_answers_distinct": dict.fromkeys(d2.Q_PARTS, 2),
        "part_release": {p: {"passed": True} for p in d2.Q_PARTS},
        "max_dw": 1.0,
        "max_out": 1.0,
        "tshuf_effect": {"material": True, "slot_share": 0.0},
    }
    assert "tshuf_material" in d2.q_gate(rec)[1]
    rec["tshuf_effect"]["slot_share"] = 0.5
    assert d2.q_gate(rec)[0]


@pytest.mark.pool
def test_composite_dev_opens_the_composite_before_the_first_part_and_voids_a_mismatch(monkeypatch):
    from snn_data_lake.growth.growth_loop import LedgerError

    monkeypatch.setattr(d2, "shuffled_twin_accuracy", lambda *a, **k: (0.5, 0.0))
    seen = {}

    def spy(brain, p, seed, **kw):
        seen["row"] = brain.grower.ledger.composite("c1d")
        raise d2.D2Refused("stop")

    monkeypatch.setattr(d2, "_pose_part", spy)
    rec = d2.composite_dev(9901, reader_code=d2.D2_READER)
    assert rec["refused"] == "stop" and seen["row"]["members"] == [*d2.Q_PARTS, "c1d"]
    rows = rec["composite_budget"]["member_rows"]
    assert {r["budget"] for r in rows.values()} == {rec["composite_budget"]["first"]}

    def mismatch(brain, seed):
        raise LedgerError("COMPOSITE_BUDGET_MISMATCH: planted")

    monkeypatch.setattr(d2, "_open_composite", mismatch)
    assert "COMPOSITE_BUDGET_MISMATCH" in d2.composite_dev(9901, reader_code=d2.D2_READER)["void"]


def _cq_rec():
    G, R = "GOAL", "GREET"
    delivered = [
        (G, G),
        (G, G),
        (G, G),
        (G, G),
        (G, R),
        (G, R),
        (R, G),
        (R, G),
    ]  # 4 GG + 2 GR + 2 RG
    labels = [d2.cq_and(*d) for d in delivered]
    shifted = [d2.cq_and(*d) for d in d2.cq_tshuf_delivery(delivered)]
    return {
        "labels": labels,
        "delivered": delivered,
        "answers": {"INTACT": labels, "NEUTER": [R] * 8, "RESET": [G] * 8, "TSHUF": shifted},
        "role": "NOT_AND",
        "dw": dict.fromkeys(d2.Q_PARTS, -0.2),
        "credit_step": 0.05,
        "parts_exact": True,
        "preconditions": dict.fromkeys((*d2.CQ_Q_INDEPENDENT, *d2.CQ_Q_DEPENDENT), True),
    }


def test_cq_and_rule_met_and_each_failure():
    """MET r3 (7m fold): judged against the PLANTED NOT_AND role, |net dw| >= 2 credit steps."""
    assert d2.cq_seed_met(_cq_rec()) == ("MET", [])
    r = _cq_rec()
    r["answers"]["TSHUF"] = list(r["labels"])  # a count/prior Q does not follow the shift
    assert d2.cq_seed_met(r)[0] == "NOT MET" and "tshuf_follows_shift" in d2.cq_seed_met(r)[1]
    r = _cq_rec()
    r["dw"]["ii.twin"] = 0.1  # the AND sign is not the planted role's
    assert d2.cq_seed_met(r) == ("NOT MET", ["sign_by_role"])
    r = _cq_rec()
    r["dw"]["ii.twin"] = -0.099  # short of 2 credit steps
    assert d2.cq_seed_met(r) == ("NOT MET", ["sign_by_role"])
    r = _cq_rec()
    r["credit_step"] = None
    assert d2.cq_seed_met(r) == ("NOT MET", ["sign_by_role"])
    r = _cq_rec()
    r["role"] = "AND"  # the planted role was lost: Q's failure, never NOT READ
    assert d2.cq_seed_met(r) == ("NOT MET", ["role_is_planted"])


def test_cq_and_rule_not_read_only_for_causes_free_of_q():
    """Plan HIGH 1: Q's own preconditions and a lost role are NOT MET; NOT READ is Q-independent."""
    for k in d2.CQ_Q_DEPENDENT:
        r = _cq_rec()
        r["preconditions"][k] = False
        assert d2.cq_seed_met(r) == ("NOT MET", [k])
    r = _cq_rec()
    r["role"] = None
    assert d2.cq_seed_met(r)[0] == "NOT MET"
    for k in d2.CQ_Q_INDEPENDENT:
        r = _cq_rec()
        r["preconditions"][k] = False
        assert d2.cq_seed_met(r)[0] == "NOT READ"
    for key, val in (("parts_exact", False), ("preconditions", {})):
        r = _cq_rec()
        r[key] = val
        assert d2.cq_seed_met(r)[0] == "NOT READ"
    r = _cq_rec()
    r["delivered"] = [("GOAL", "GOAL")] * 8  # every shift leaves the labels unchanged
    r["labels"] = ["GOAL"] * 8
    assert d2.cq_seed_met(r)[0] == "NOT READ"
    with pytest.raises(d2.D2Refused):
        d2.cq_tshuf_delivery([])


def test_cq_screen_table_is_the_committed_one():
    """Plan HIGH 2: the learner-free label screen over both blocks equals CQ_SCREENED (committed
    pre-data)."""
    blocks = (*d2.D2_CONF, *d2.D2_RESERVE, *d2.CQ_PC_SEEDS)
    assert {s for s in blocks if not d2.cq_tshuf_screen(s)} == set(d2.CQ_SCREENED)
    assert sum(s not in d2.CQ_SCREENED for s in d2.CQ_PC_SEEDS) >= d2.CQ_READ_N


def test_cq_tshuf_shifts_distinct_pairs_by_four():
    assert d2.cq_tshuf_delivery(list(range(8))) == [4, 5, 6, 7, 0, 1, 2, 3]


def test_cq_null_signatures_judge_the_planted_role():
    r = {
        **_cq_rec(),
        "credit_step": 0.05,
        "role": None,
    }  # the null's final role is irrelevant (r3.5)
    r["dw"] = dict.fromkeys(d2.Q_PARTS, -0.10)  # NOT_AND sign, exactly 2 steps on both parts
    assert d2.cq_null_signatures(r) == ["and_pattern", "role_sign"]
    r["dw"] = {"ii.xor": -0.10, "ii.twin": -0.099}  # one part short of 2 steps
    assert d2.cq_null_signatures(r) == ["and_pattern"]
    r["dw"] = dict.fromkeys(d2.Q_PARTS, 0.2)  # AND sign: not the planted role's
    r["answers"]["INTACT"] = ["GOAL", "GREET"] * 4
    assert d2.cq_null_signatures(r) == []
    with pytest.raises(d2.D2Refused):
        d2.cq_null_signatures({**r, "credit_step": None})


def test_born_out_plants_greet_only_and_refuses_a_non_positive_value():
    labels = ["GOAL", "GREET", "EXPLORE"]
    assert d2._born_out(labels, None, 4.0) == (0.0, 0.0, 0.0)
    assert d2._born_out(labels, 0.2, 4.0) == (0.0, 0.2, 0.0)
    assert d2._born_out(labels, 4.0, 4.0) == (0.0, 4.0, 0.0)  # the band edge is inside
    for bad in (0.0, -0.1, 1, 4.0001):  # D 2026-12-21: above out_w_max refuses (counted birth)
        with pytest.raises(d2.D2Refused):
            d2._born_out(labels, bad, 4.0)


@pytest.mark.pool
def test_bind_q_sets_the_born_out_before_the_bind(monkeypatch):
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.substrate import home

    seen = {}
    with home.throwaway_home():
        home.require_isolated_home()
        brain = make_brain(seed=9901, persist=True)
        try:
            real = type(brain).bind_part_d_reader

            def spy(self, factory):
                seen["out"] = factory["units"][0]["out"]
                seen["teach"] = factory.get("reader_teach")
                seen["out_step"] = factory.get("out_step", "absent")
                return real(self, factory)

            monkeypatch.setattr(type(brain), "bind_part_d_reader", spy)
            d2._open_composite(brain, 9901, "cq.and")
            labels = list(brain.brain._ixn.responses)
            q = d2._bind_q(
                brain, 9901, problem_id="cq.and", born_out=0.2, reader_teach="label_1a", out_step=2
            )
            assert seen["out"][labels.index("GREET")] == 0.2 and sum(seen["out"]) == 0.2
            assert seen["teach"] == "label_1a"
            assert seen["out_step"] == 2.0 and type(seen["out_step"]) is float
            assert q.units[0].out[labels.index("GREET")] == 0.2
        finally:
            brain.close()


def test_compose_dev_defaults_are_g10_red3_pick():
    """G10 red 3 pick (lenses A+B): Q_TEACHES 240, out step x2, born 0.3, w0 0.35, label_1a,
    m_out 0.05."""
    import inspect

    p = inspect.signature(d2.compose_dev).parameters
    assert p["teaches"].default == 240 and p["w0"].default == 0.35
    assert p["out_step"].default == 2.0 and p["born_out"].default == 0.3
    assert p["q_reader_teach"].default == "label_1a" and d2.Q_M_OUT == 0.05
    # the parts, as signed on 2026-12-29: vrls160, 8,192 lessons (ticks4 and 32 before it)
    assert p["reader_code"].default == "event.v3/vrls160" and p["epochs"].default == 2048
    assert "out step tuned (x2)" in d2.cq_label(2.0) and "(absent (x1))" in d2.cq_label(None)


def test_bind_q_out_step_equals_the_red3_driver_on_exposed_9991(monkeypatch):
    """G10 lenses' condition (1): `_bind_q(out_step=2.0, born_out=0.3, reader_teach="label_1a",
    w0=0.35)` gives the driver's bind_out_step and the same record on PRE point T240-x2-b0.3 at 9991
    (exposed). The driver (tests/cq_red3.py, copy of PR 99 01081bb4b) injects the key at
    bind_part_d_reader; seam "own" turns that off, so only our kwarg can set it."""
    import functools
    import os
    import sys

    sys.path.insert(0, os.path.dirname(__file__))
    import cq_red3 as r3

    pt = {"teaches": 240, "out_step": 2.0, "born": 0.3, "w0": 0.35}
    a = r3.run(9991, "cq.and", pt)
    monkeypatch.setattr(d2, "_bind_q", functools.partial(d2._bind_q, out_step=2.0))
    b = r3.run(9991, "cq.and", pt, seam="own")
    drop = {"out_step_seam", "head"}
    assert a["bind_out_step"] == b["bind_out_step"] == 2.0
    assert {k: v for k, v in a.items() if k not in drop} == {
        k: v for k, v in b.items() if k not in drop
    }


SHA = "a" * 64


def _blk_rec(seed, verdict="MET", *, sig=(), leak=False, exercised=True, shuf=0.5):
    cell = {"shuffled_acc": shuf, "n": d2.RELEASE_N, "shuffled_outside_share": 0.0}
    release = {p: dict(cell) for p in d2.Q_PARTS}
    return {
        "seed": seed,
        "code_sha256": SHA,
        "and": {
            "verdict": verdict,
            "verdict_reasons": [] if verdict == "MET" else ["x"],
            "part_release": release,
        },
        "null": {
            "parts_exact": True,
            "accuracy": {"INTACT": 0.75 if leak else 0.5},
            "leak": leak,
            "credit_step": 0.05,
            "null_signatures": list(sig),
            "teach_trace": {
                "fired_epochs01": 1 if exercised else 0,
                "events_epochs01": dict.fromkeys(d2.Q_PARTS, 2),
            },
            "part_release": release,
        },
    }


def test_read_cq_counted_block_rules():
    """7m r1: 8 READ seeds in run order (reserve fills NOT READ; screened never run), pooled (c),
    all MET; LEAK on any run seed or a broken null on a read seed = VOID; answer-specific only if
    MET and all 8 nulls are exercised (G10 r3.4) with neither signature and their own pool passes;
    one code sha."""
    recs = [_blk_rec(s) for s in d2.D2_CONF if s not in d2.CQ_SCREENED] + [_blk_rec(9536)]
    r = d2.read_cq_counted(recs)
    assert r["PD-R4"] == "MET" and r["answer_specific"] and r["pooled_shuffled"]["passed"]
    recs2 = [_blk_rec(9528, "NOT READ"), *recs[1:], _blk_rec(9537), _blk_rec(9538, "NOT MET")]
    r2 = d2.read_cq_counted(recs2)
    assert r2["read_seeds"] == [*[x["seed"] for x in recs[1:]], 9537] and r2["PD-R4"] == "MET"
    assert 9528 in r2["not_read"] and 9538 not in r2["per_seed"]
    assert d2.read_cq_counted(recs[:7])["PD-R4"] == "NOT READ"
    assert d2.read_cq_counted([*recs[:7], _blk_rec(9536, "NOT MET")])["PD-R4"] == "NOT MET"
    assert d2.read_cq_counted([*recs[:7], _blk_rec(9536, leak=True)])["PD-R4"] == "VOID"
    leak_off = [_blk_rec(9528, "NOT READ", leak=True), *recs[1:], _blk_rec(9537)]
    assert d2.read_cq_counted(leak_off)["PD-R4"] == "VOID"  # a leak on a NOT READ seed still voids
    inexact = _blk_rec(9536, leak=True)
    inexact["null"]["parts_exact"] = False  # delivery != truth: reported, never LEAK
    assert d2.read_cq_counted([*recs[:7], inexact])["PD-R4"] == "MET"
    broke = _blk_rec(9536)
    broke["null"] = {"seed": 9536, "problem_id": "cq.null", "error": "KeyError: x"}
    assert d2.read_cq_counted([*recs[:7], broke])["PD-R4"] == "VOID"
    assert d2.read_cq_counted([_blk_rec(s, shuf=0.7) for s in range(9528, 9536)])["PD-R4"] == (
        "NOT READ"
    )
    sig = d2.read_cq_counted([*recs[:7], _blk_rec(9536, sig=("role_sign",))])
    assert sig["PD-R4"] == "MET" and not sig["answer_specific"]
    unex = d2.read_cq_counted([*recs[:7], _blk_rec(9536, exercised=False)])
    assert unex["PD-R4"] == "MET" and not unex["answer_specific"]
    nosig = _blk_rec(9536)
    nosig["null"]["null_signatures"] = None
    assert not d2.read_cq_counted([*recs[:7], nosig])["answer_specific"]
    err = d2.read_cq_counted(
        [{"seed": 9528, "code_sha256": SHA, "reason": "boom", "error": True}, *recs[1:]]
    )
    assert err["not_read"] == {9528: "boom"} and err["PD-R4"] == "NOT READ"
    mixed = [*recs[:7], dict(_blk_rec(9536), code_sha256="b" * 64)]
    with pytest.raises(d2.D2Refused, match="more than one code sha"):
        d2.read_cq_counted(mixed)
    with pytest.raises(d2.D2Refused):
        d2.read_cq_counted(recs, "c" * 64)
    assert d2.read_cq_counted([{"seed": 9534, "screened": True}, *recs])["screened"] == [9534]


def _cqpc_rec(seed, verdict="MET", sha=SHA):
    if seed in d2.CQ_SCREENED:
        return {"seed": seed, "screened": True}
    return {
        "seed": seed,
        "verdict": verdict,
        "planted": True,
        "problem_id": "cq.and",
        "code_sha256": sha,
    }


def test_read_cq_pc_has_no_majority_rule():
    good = [_cqpc_rec(s) for s in d2.CQ_PC_SEEDS]
    r0 = d2.read_cq_pc(good)
    assert r0["CQ-CONTROL"] and r0["screened"] == sorted(d2.CQ_SCREENED & set(d2.CQ_PC_SEEDS))
    bad = [
        *good[:-1],
        dict(_cqpc_rec(d2.CQ_PC_SEEDS[-1], "NOT MET"), verdict_reasons=["intact_is_truth"]),
    ]
    r = d2.read_cq_pc(bad)
    assert not r["CQ-CONTROL"] and r["reasons"] == {d2.CQ_PC_SEEDS[-1]: ["intact_is_truth"]}
    assert not d2.read_cq_pc(good[:-1])["CQ-CONTROL"]  # fewer than 8 run
    assert not d2.read_cq_pc([*good[:-1], dict(_cqpc_rec(d2.CQ_PC_SEEDS[-1]), planted=False)])[
        "CQ-CONTROL"
    ]
    with pytest.raises(d2.D2Refused):
        d2.read_cq_pc(good, "c" * 64)


def test_cq_gate_needs_the_pinned_sha_and_a_met_control(tmp_path):
    here = d2._file_sha()
    with pytest.raises(d2.D2Refused, match="expect-sha"):
        d2._cq_gate("cq-pc", "0" * 64, None)
    assert d2._cq_gate("cq-pc", here, None) is None
    with pytest.raises(d2.D2Refused, match="pc-records"):
        d2._cq_gate("cq-counted", here, None)
    pc = {
        "mode": "cq-pc",
        "kind": "cq-pc",
        "code_sha256": here,
        "seeds": list(d2.CQ_PC_SEEDS),
        "live_lake_untouched": True,
        "git_clean": True,
        "git_head": "h" * 40,
        "go_ref": "g",
        "board_ref": "b",
        "records": [_cqpc_rec(s, sha=here) for s in d2.CQ_PC_SEEDS],
    }
    f = tmp_path / "pc.json"
    f.write_text(json.dumps(pc))
    assert len(d2._cq_gate("cq-counted", here, str(f))) == 64
    for change in (
        {"code_sha256": "1" * 64},
        {"seeds": list(d2.CQ_PC_SEEDS[:7])},
        {"live_lake_untouched": False},
        {"git_clean": False},
        {"go_ref": None},
        {"records": [_cqpc_rec(s, sha=here) for s in d2.CQ_PC_SEEDS[:-1]]},
        {"records": [*pc["records"][:-1], _cqpc_rec(d2.CQ_PC_SEEDS[-1], "NOT MET", here)]},
        {"records": [*pc["records"][:-1], _cqpc_rec(d2.CQ_PC_SEEDS[-1], sha="1" * 64)]},
    ):
        f.write_text(json.dumps(dict(pc, **change)))
        with pytest.raises(d2.D2Refused):
            d2._cq_gate("cq-counted", here, str(f))


def test_cq_counted_stops_spending_the_reserve_at_eight_read(monkeypatch, tmp_path):
    """7m: the run walks 9528-9543 in order, skips the screened seeds (never run, reported), and
    stops once 8 seeds are READ; refusals block it; the payload names the spent seeds."""
    ran = []

    def fake(seed):
        ran.append(seed)
        return _blk_rec(seed, "NOT READ" if seed in (9529, 9531) else "MET")

    monkeypatch.setattr(d2, "cq_counted_seed", fake)
    monkeypatch.setattr(d2, "_cq_gate", lambda *a: "p" * 64)
    monkeypatch.setattr(d2, "_git_state", lambda: ("h" * 40, True))
    out = str(tmp_path / "c.json")
    argv = [
        "--cq-counted",
        "9528",
        "9543",
        "--out",
        out,
        "--lead-go",
        "--go-ref",
        "g",
        "--board-ref",
        "b",
    ]
    from snn_data_lake.substrate import home

    monkeypatch.setattr(home, "_default_live_home", lambda: str(tmp_path / "live"))
    assert d2.main(argv) == 0
    assert ran == [9528, 9529, 9530, 9531, 9532, 9533, 9535, 9536, 9537, 9538]
    payload = json.loads(open(out, encoding="utf-8").read())
    assert payload["spent_seeds"] == ran and payload["pc_records_sha256"] == "p" * 64
    assert {"seed": 9534, "screened": True} in payload["records"]
    assert d2.main(["--cq-counted", "9528", "9535", "--out", out + "2", "--lead-go"]) == 2
    assert d2.main(["--cq-pc", "9544", "9554", "--out", out + "3"]) == 2  # no lead's go


def test_cq_counted_seed_keeps_the_and_half_when_the_null_raises(monkeypatch):
    """Code HIGH 2: a cq.null crash never hides the cq.and verdict; the reader then VOIDs the
    block."""

    def fake(seed, pid, **kw):
        if pid == "cq.null":
            raise KeyError("boom")
        return {"seed": seed, "verdict": "NOT MET"}

    monkeypatch.setattr(d2, "compose_dev", fake)
    rec = d2.cq_counted_seed(9528)
    assert rec["and"]["verdict"] == "NOT MET" and "KeyError" in rec["null"]["error"]
    assert rec["code_sha256"] == d2._file_sha()


def test_cq_pc_plants_the_parts_and_reads_met_on_a_fixture_seed():
    """D2-PC' construction on exposed 9901: planted part answers, Q at the pin -> MET."""
    rec = d2.cq_pc_seed(9901)
    assert rec["planted"] and rec["part_release"] == {} and rec["parts_exact"]
    assert rec["verdict"] == "MET", rec.get("verdict_reasons")
    assert rec["code_sha256"] == d2._file_sha() and rec["teach_trace"]["teaches_traced"] == 240


def test_cq_blocks_lie_inside_g3_seed_block_and_outside_ones_refuse_first():
    """CQ.11: Q is born through G3's admission (seeds 9000-9999 only); a cq block outside refuses
    before any seed runs. Both registered cq blocks lie inside."""
    from snn_data_lake.growth import growth_loop as gl

    lo, hi = gl.SEED_BLOCK
    assert all(lo <= s < hi for s in (*d2.CQ_PC_SEEDS, *d2.D2_CONF, *d2.D2_RESERVE))
    with pytest.raises(d2.D2Refused, match="SEED_BLOCK"):
        d2._cq_in_g3_block(range(50468, 50480))
    d2._cq_in_g3_block(d2.CQ_FIXTURE)


def test_g2_control_labels_equal_the_driver_maps():
    """7r fold: G2's cq.projx/projt/nand (PR 104, line 2.20) label every teach and future pair of
    the control block and the fixtures exactly as CQ_MAPS does on the parts' true labels."""
    from snn_data_lake.readout import taught_problems as tp

    for pid in d2.CQ_CTL_ARMS:
        prob = tp.PROBLEMS[pid]
        for s in (*d2.CQ_CTL_SEEDS, *d2.CQ_FIXTURE):
            for it in set(prob.items(s, "teach")) | set(prob.items(s, "future")):
                truth = ("GOAL" if ch == "G" else "GREET" for ch in tp.cq_cell(it))
                assert prob.label(s, it) == d2.CQ_MAPS[pid](*truth), (pid, s, it)


@pytest.mark.parametrize("arm", ["cq.and", "cq.projx", "cq.projt", "cq.nand"])
def test_cq_ctl_arm_is_reachable_at_the_pin_on_a_fixture_seed(arm):
    """7p reachability red: each arm, LEARNED at the 7l pin with planted parts on exposed 9901,
    is MET under its own map and signature, and keeps the planted role."""
    rec = d2.compose_dev(9901, arm, planted=True)
    assert rec["verdict"] == "MET", (rec.get("verdict_reasons"), rec.get("dw"), rec.get("refused"))
    assert rec["role"] == "NOT_AND"


def test_cq_signatures_and_maps():
    step = 0.05
    assert d2.cq_signature_ok({"ii.xor": -0.15, "ii.twin": -0.15}, step, d2.CQ_SIGNATURES["cq.and"])
    assert d2.cq_signature_ok(
        {"ii.xor": -0.15, "ii.twin": 0.05}, step, d2.CQ_SIGNATURES["cq.projx"]
    )
    assert not d2.cq_signature_ok(
        {"ii.xor": -0.15, "ii.twin": -0.1}, step, d2.CQ_SIGNATURES["cq.projx"]
    )
    assert d2.cq_signature_ok({"ii.xor": 0.2, "ii.twin": 0.2}, step, d2.CQ_SIGNATURES["cq.nand"])
    assert not d2.cq_signature_ok(
        {"ii.xor": 0.2, "ii.twin": 0.2}, None, d2.CQ_SIGNATURES["cq.nand"]
    )
    G, R = "GOAL", "GREET"
    assert [d2.CQ_MAPS["cq.nand"](*c) for c in ((G, G), (G, R), (R, G))] == [R, G, G]
    assert [d2.CQ_MAPS["cq.projx"](*c) for c in ((G, G), (G, R), (R, G))] == [G, G, R]


def test_cq_ctl_screen_table_is_the_committed_one():
    bad = {s for s in d2.CQ_CTL_SEEDS if not all(d2.cq_tshuf_screen(s, a) for a in d2.CQ_CTL_ARMS)}
    assert bad == set(d2.CQ_CTL_SCREENED)
    assert len(d2.CQ_CTL_SEEDS) - len(bad) >= d2.CQ_READ_N
    # the generalised screen is unchanged for cq.and on the spent counted block
    assert {s for s in (*d2.D2_CONF, *d2.D2_RESERVE) if not d2.cq_tshuf_screen(s)} == set(
        d2.CQ_SCREENED
    )


def _ctl_arm(arm, verdict="MET", acc_labels=None):
    G, R = "GOAL", "GREET"
    labels = [d2.CQ_MAPS[arm](*c) for c in [(G, G)] * 4 + [(G, R)] * 2 + [(R, G)] * 2]
    cell = {"shuffled_acc": 0.5, "n": d2.RELEASE_N, "shuffled_outside_share": 0.0}
    return {
        "verdict": verdict,
        "verdict_reasons": [] if verdict == "MET" else ["x"],
        "labels": labels,
        "answers": {"INTACT": list(acc_labels or labels)},
        "part_release": {p: dict(cell) for p in d2.Q_PARTS},
    }


def test_read_cq_ctl_rules():
    recs = [
        {"seed": s, "code_sha256": SHA, **{a: _ctl_arm(a) for a in d2.CQ_CTL_ARMS}}
        for s in range(9556, 9564)
    ]
    r = d2.read_cq_ctl(recs)
    assert r["CONTROL"] == "MET" and len(r["read_seeds"]) == 8
    # own 1.0; cross: and vs projx 0.75, projt 0.75, nand 0.0 -> mean 0.5
    assert r["selectivity"][9556]["cq.and"] == pytest.approx(0.5)
    bad = [*recs[:7], {**recs[7], "cq.nand": _ctl_arm("cq.nand", "NOT MET")}]
    assert d2.read_cq_ctl(bad)["CONTROL"] == "NOT MET"
    nr = [{**recs[0], "cq.projt": _ctl_arm("cq.projt", "NOT READ")}, *recs[1:]]
    assert d2.read_cq_ctl(nr)["CONTROL"] == "NOT READ" and 9556 in d2.read_cq_ctl(nr)["not_read"]
    err = [*recs[:7], {**recs[7], "cq.projx": {"error": "KeyError: x"}}]
    assert d2.read_cq_ctl(err)["CONTROL"] == "VOID"
    # a crash beside a NOT READ arm on the same seed still VOIDs, with its reason kept
    hid = [
        {**recs[0], "cq.projt": _ctl_arm("cq.projt", "NOT READ"), "cq.nand": {"error": "Boom"}},
        *recs[1:],
    ]
    r3 = d2.read_cq_ctl(hid)
    assert r3["CONTROL"] == "VOID" and r3["not_read"][9556]["cq.nand"] == "Boom"
    missing = [*recs[:7], {k: v for k, v in recs[7].items() if k != "cq.and"}]
    assert d2.read_cq_ctl(missing)["CONTROL"] == "VOID"
