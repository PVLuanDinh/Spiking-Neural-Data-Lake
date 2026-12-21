"""P9e two-stage A/B reading (PREREG-P9E-DRAFT.md d1): the bars reproduce the frozen numbers they
quote, each red fires on its planted case and its clean twin stays clean."""

import pytest

from snn_data_lake.instruments import p9e_ab as p


def test_every_planted_check_holds():
    bad = [(n, w, g) for n, w, g in p.planted_checks() if w != g]
    assert not bad


def test_tail_bar_reproduces_part_b_count_12_of_400():
    assert p.read_rung(p.fixture_rows(tails=12))["tail_ub"] <= 0.05
    assert p.read_rung(p.fixture_rows(tails=13))["tail_ub"] > 0.05


def test_mean_bar_reproduces_the_ladder_upper_bound():
    # ladder 256 rung (T131-LADDER-RESULT-1206.md): mean 0.026, SD 0.042, 244 seeds -> upper
    # bound +0.031; the record prints rounded inputs, so the recomputed bound agrees to 0.001
    m, sd, n = 0.026, 0.042, 244
    ub = m + p.t_quantile(0.95, n - 1) * sd / n**0.5
    assert ub == pytest.approx(0.031, abs=0.001)


def test_binding_stops_at_the_first_rung_that_does_not_pass():
    rungs = {256: {"status": "PASS"}, 2048: {"status": "NOT_READ"}, 16384: {"status": "PASS"}}
    assert p.binding(rungs) == 256
    assert p.binding({256: {"status": "FAIL"}}) is None


def test_report_only_rung_never_moves_binding():
    arms = p.fixture_arms()
    arms["S1-E"]["rungs"][65536] = p.fixture_rows(tails=100)
    r = p.read_stage1(arms, p.PART_B)
    assert (
        r["arms"]["S1-E"]["binding"] == 16384
        and r["arms"]["S1-E"]["rungs"][65536]["status"] == "FAIL"
    )


def test_neither_passes_at_256_adopts_no_reader():
    bad = p.fixture_rows(tails=50)
    r = p.read_stage1(p.fixture_arms(e_rows=bad, m_rows=bad), p.PART_B)
    assert r["outcome"] == "NO_READER_ADOPTED" and "adopted" not in r


def test_adoption_line_names_reader_and_pin_and_discloses_familywise_error():
    a = p.read_stage1(p.fixture_arms(), p.PART_B)["adopted"]
    assert (a["reader"], a["pin"], a["familywise_error_at_most"]) == (
        "label_margin_v1",
        "m-pin",
        0.10,
    )


def test_stage2_refuses_until_its_owed_numbers_are_set():
    with pytest.raises(p.P9eRefused, match="OWED"):
        p.read_stage2(p.STAGE1_SIGNED, p.fixture_run(), floor=None, contrast_count=2)


def test_r7_refuses_while_p13d_is_not_built():
    run = p.fixture_run()
    run["p13d_label_built"] = False
    with pytest.raises(p.P9eRefused, match="P9-R7"):
        p.read_stage2(p.STAGE1_SIGNED, run, floor=1.0, contrast_count=2)


def test_r4_budget_mismatch_voids_the_form():
    run = p.fixture_run()
    run["problems"]["c1d"]["forms"]["GF-R"]["RANDOM"]["grid"] = [1, 2, 8]
    r = p.read_stage2(p.STAGE1_SIGNED, run, floor=1.0, contrast_count=2)
    assert r["problems"]["c1d"]["outcome"] == "VOID" and "P9-R4" in r["notes"]["c1d/GF-R"]


def test_sham_differing_from_incumbent_voids_the_form():
    run = p.fixture_run()
    run["problems"]["c1d"]["forms"]["GF-R"]["SHAM"]["R"][0] = 19.0
    r = p.read_stage2(p.STAGE1_SIGNED, run, floor=1.0, contrast_count=2)
    assert r["problems"]["c1d"]["outcome"] == "VOID"  # VOID is not a null


def test_escaped_loss_is_harm_never_adopted():
    run = p.fixture_run()
    run["problems"]["c1d"]["forms"]["GF-R"]["F"]["escaped_loss"] = 1
    r = p.read_stage2(p.STAGE1_SIGNED, run, floor=1.0, contrast_count=2)
    assert r["problems"]["c1d"]["forms"]["GF-R"]["reading"] == "HARM"
    assert r["problems"]["c1d"]["outcome"] == "NO_FORM_ADOPTED"
    assert r["problems"]["c1d"]["retest_10x_owed"]


def test_missing_g11_record_on_any_arm_refuses_stage_2():
    run = p.fixture_run()
    run["problems"]["c1d"]["forms"]["GF-R"]["PRESIZED_FROZEN"]["g11"] = None
    with pytest.raises(p.P9eRefused, match="P9-R9"):
        p.read_stage2(p.STAGE1_SIGNED, run, floor=1.0, contrast_count=2)


def test_presized_tie_needs_a_powered_d_pre():
    run = p.fixture_run()
    f = run["problems"]["c1d"]["forms"]["GF-R"]
    f["PRESIZED_SELECTED"]["R"] = dict(f["F"]["R"])  # presized as good: D_pre fails, D_rand passes
    r = p.read_stage2(p.STAGE1_SIGNED, run, floor=1.0, contrast_count=2)
    assert r["problems"]["c1d"]["forms"]["GF-R"]["reading"] == "INCONCLUSIVE"  # no mde: no tie
    f["F"]["mde"] = {"D_pre": 0.5, "D_rand": 0.5}
    r = p.read_stage2(p.STAGE1_SIGNED, run, floor=1.0, contrast_count=2)
    assert r["problems"]["c1d"]["forms"]["GF-R"]["reading"] == "PRESIZED_TIES"
    assert r["problems"]["c1d"]["outcome"] == "PRESIZED_INCUMBENT"
    assert r["problems"]["c1d"]["retest_10x_owed"]


def test_unshared_seeds_refuse_rather_than_crash():
    run = p.fixture_run()
    rnd = run["problems"]["c1d"]["forms"]["GF-R"]["RANDOM"]
    rnd["R"] = {str(k): v for k, v in rnd["R"].items()}  # JSON-style string seed keys
    with pytest.raises(p.P9eRefused, match="P9-R4"):
        p.read_stage2(p.STAGE1_SIGNED, run, floor=1.0, contrast_count=2)


def test_naive_timestamp_refuses():
    with pytest.raises(p.P9eRefused, match="P9-R10"):
        p.read_stage1(p.fixture_arms(), dict(p.PART_B, opened_at="2026-12-22T02:00:00"))


def test_g11_finding_the_incumbent_lacks_holds_adoption():
    run = p.fixture_run()
    run["problems"]["c1d"]["forms"]["GF-R"]["F"]["g11"] = ["SUPERLINEAR"]
    r = p.read_stage2(p.STAGE1_SIGNED, run, floor=1.0, contrast_count=2)
    assert r["problems"]["c1d"]["outcome"] == "HELD"


def test_holm_count_is_frozen_and_unread_contrasts_keep_their_place():
    assert p.holm({"a": 0.02}, 1) == {"a"}
    assert p.holm({"a": 0.02}, 3) == set()  # 0.02 > 0.05 / 3
    with pytest.raises(p.P9eRefused, match="P9-J4"):
        p.holm({"a": 0.01, "b": 0.01}, 1)


def test_two_credited_forms_read_between_form_pairs():
    run = p.fixture_run()
    forms = run["problems"]["c1d"]["forms"]
    forms["GF-W"] = {k: dict(v, R=dict(v["R"])) for k, v in forms["GF-R"].items()}
    forms["GF-W"]["F"]["R"] = {
        s: r - 3.0 + (s % 3) * 0.1 for s, r in forms["GF-R"]["F"]["R"].items()
    }
    # 2 forms x 2 controls + 1 between-form pair = 5
    r = p.read_stage2(p.STAGE1_SIGNED, run, floor=1.0, contrast_count=5)
    assert (
        r["problems"]["c1d"]["outcome"] == "ADOPTED" and r["problems"]["c1d"]["adopted"] == "GF-W"
    )
    assert r["p2_debt_open"] == ["GF-C"]


def test_r2_scan_finds_an_engine_construction(tmp_path):
    eng = tmp_path / "src/snn_data_lake/engine"
    eng.mkdir(parents=True)
    (eng / "a.py").write_text("x = EventCodeLearner(3)\n# EventCodeLearner(4)\n", encoding="utf-8")
    assert p.scan_reader_lines(tmp_path) == ["src/snn_data_lake/engine/a.py:1"]


def test_main_self_check_passes(capsys):
    assert p.main([]) == 0
    assert "p9e_ab self-check" in capsys.readouterr().out


def test_between_form_pair_is_one_two_sided_entry():
    e = p.holm_entries(
        {("c", "GF-R", "D_pre"): 0.01, ("c", "GF-R", "GF-W"): 0.02, ("c", "GF-W", "GF-R"): 0.9}
    )
    assert e == {("c", "GF-R", "D_pre"): 0.01, ("c", "GF-R", "GF-W"): 0.04}


def test_r4_and_sham_notes_both_kept_and_control_loss_noted():
    run = p.fixture_run()
    f = run["problems"]["c1d"]["forms"]["GF-R"]
    f["RANDOM"]["grid"] = [1, 2, 8]
    f["SHAM"]["R"][0] = 19.0
    note = p.read_stage2(p.STAGE1_SIGNED, run, floor=1.0, contrast_count=2)["notes"]["c1d/GF-R"]
    assert "P9-R4" in note and "SHAM" in note
    run = p.fixture_run()
    run["problems"]["c1d"]["forms"]["GF-R"]["RANDOM"]["escaped_loss"] = 1
    r = p.read_stage2(p.STAGE1_SIGNED, run, floor=1.0, contrast_count=2)
    assert "RANDOM" in r["notes"]["c1d/GF-R"]


def test_ladder_mean_bar_replaces_the_block_for_es1_only():
    arms = p.fixture_arms(e_rows=p.fixture_rows(plain=0.06), m_rows=p.fixture_rows(plain=0.06))
    arms["S1-E"]["ladder_mean_pass"] = dict.fromkeys(p.JUDGED_RUNGS + (65536,), True)
    arms["S1-M"]["ladder_mean_pass"] = dict.fromkeys(p.JUDGED_RUNGS, True)
    r = p.read_stage1(arms, p.PART_B)
    assert r["arms"]["S1-E"]["binding"] == 16384 and r["arms"]["S1-M"]["binding"] is None


def test_missing_g11_key_refuses_and_problem_with_no_form_is_not_read():
    run = p.fixture_run()
    del run["problems"]["c1d"]["forms"]["GF-R"]["RANDOM"]["g11"]
    with pytest.raises(p.P9eRefused, match="P9-R9"):
        p.read_stage2(p.STAGE1_SIGNED, run, floor=1.0, contrast_count=2)
    run = p.fixture_run()
    run["problems"]["c1d"]["forms"]["GF-R"] = None
    r = p.read_stage2(p.STAGE1_SIGNED, run, floor=1.0, contrast_count=2)
    assert r["problems"]["c1d"]["outcome"] == "NOT_READ"
