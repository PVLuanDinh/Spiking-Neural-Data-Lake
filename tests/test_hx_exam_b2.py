"""G10 held-out exam rung X1, B2 (design g10-heldout-exam-DESIGN-1215.md sec 11-13).

The scorer side of `hx.draw` in sealed_exam (rule drawn by the scorer, wire extension,
five-arm held-out read, diagnostics), the counted assignment and the compose examinee
adapter, with C-5 (wire form) and C-6 (adapter source)."""

import io
import json
import os
import pathlib
import sys
import threading

import pytest

from snn_data_lake.instruments import g5_part_d2 as d2
from snn_data_lake.instruments import hx_exam as hx
from snn_data_lake.instruments import sealed_exam as se
from snn_data_lake.readout import taught_problems as tp

ADAPTER = pathlib.Path(se.__file__).with_name("hx_examinee.py")


def _sit(tmp_path, argv, seed, cap=15 * 8, tag="t"):
    store, home, transcript = tmp_path / "exam", tmp_path / "home", []
    job = {"tag": tag, "problem": tp.HX_ID, "seed": seed, "split": "validation", "cap": cap}
    se.administer(store, home, job, argv, transcript=transcript)
    row = [r for r in se.read_scores(store) if r["kind"] == "closed"][-1]
    return row, transcript


def test_a_learner_free_composer_passes_and_every_control_fails(tmp_path):
    row, transcript = _sit(tmp_path, se._fixture("cellhx"), 8001)
    read = hx.read_row(row)
    assert row["rule"] == hx.dev_rule(8001) and row["rule_source"] == "dev"
    assert read["intact_passed"] and read["tshuf_screen"] and read["tshuf_follows"]
    assert not any(read["controls_pass_held_out"].values())
    assert row["examinee_reported"] == {"cells": 4}
    # the rule never reaches the wire; the parts ride on every Q turn
    assert not any(row["rule"] in line for line in transcript)
    turns = [json.loads(line) for line in transcript if '"text"' in line]
    assert all(len(m["parts"]) == 2 for m in turns)
    assert {m.get("arm") for m in turns} == {None, "NEUTER", "RESET", "CONST"}


def test_c1_on_the_wire_a_rote_memoriser_is_stable_and_fails_held_out(tmp_path):
    row, _ = _sit(tmp_path, se._fixture("rotehx"), 8001)
    assert row["stable"] and not row["confirmed"] and not row["solved"] and row["censored"]


def _serve_in_process(tmp_path, seed, rule, answer):
    """One sitting with the scorer and a scripted examinee in this process (threads over
    pipes), the rule forced -> the lines the examinee was sent."""
    a_r, a_w = os.pipe()  # scorer -> examinee
    b_r, b_w = os.pipe()  # examinee -> scorer
    to_exam, from_scorer = open(a_w, "w"), open(a_r)
    to_scorer, from_exam = open(b_w, "w"), open(b_r)
    sent = []

    class Tee(io.TextIOBase):
        def write(self, s):
            sent.append(s)
            return to_exam.write(s)

        def flush(self):
            if not to_exam.closed:
                to_exam.flush()

    job = {"tag": rule, "problem": tp.HX_ID, "seed": seed, "split": "validation", "cap": 80}
    to_scorer.write(json.dumps(job) + "\n")
    to_scorer.flush()

    def scorer():
        try:
            se.serve(tmp_path / rule / "exam", tmp_path / rule / "home", from_exam, Tee())
        finally:
            to_exam.close()

    real = hx.rule_for
    hx.rule_for = lambda s, replaces=None, block=None: (rule, "dev")
    try:
        t = threading.Thread(target=scorer)
        t.start()
        se.take(from_scorer, to_scorer, lambda turns, **kw: answer, lambda turns, **kw: None)
        to_scorer.close()
        t.join()
    finally:
        hx.rule_for = real
        from_scorer.close()
        from_exam.close()
    return [json.loads(line) for line in "".join(sent).splitlines()]


def test_c5_wire_form_the_examinee_side_differs_only_in_teach_labels(tmp_path):
    a = _serve_in_process(tmp_path, 8001, "OR", tp.GREET)
    b = _serve_in_process(tmp_path, 8001, "NOR", tp.GREET)
    strip = [[{k: v for k, v in m.items() if k != "label"} for m in x] for x in (a, b)]
    assert strip[0] == strip[1]
    labels = [[m.get("label") for m in x] for x in (a, b)]
    assert labels[0] != labels[1]


def test_c5_red_a_rule_on_the_wire_is_caught(tmp_path, monkeypatch):
    real = se.serve

    def leaky(store, home, inp, out):
        class Out(io.TextIOBase):
            def write(self, s):
                return out.write(s.replace('"phase"', f'"r": "{hx.rule_for(0)[0]}", "phase"'))

            def flush(self):
                out.flush()

        return real(store, home, inp, Out())

    monkeypatch.setattr(se, "serve", leaky)
    a = _serve_in_process(tmp_path, 8001, "OR", tp.GREET)
    b = _serve_in_process(tmp_path, 8001, "NOR", tp.GREET)
    strip = [[{k: v for k, v in m.items() if k != "label"} for m in x] for x in (a, b)]
    assert strip[0] != strip[1]


def test_c6_the_adapter_source_is_clean_and_a_planted_leak_fires():
    src = ADAPTER.read_text(encoding="utf-8")
    assert hx.check_c6(src)["ok"], hx.check_c6(src)
    assert not hx.check_c6(src + "\nd2.compose_dev(seed, rule=x)\n")["ok"]


def test_the_counted_assignment_is_stratified_and_a_reserve_inherits():
    read, reserve = tuple(range(9000, 9012)), tuple(range(9012, 9024))
    table = hx.assign(read)
    assert sorted(table.values()) == sorted(hx.COUNTED * 2)
    assert hx.assign(read) == table == hx.assign(read[::-1])  # the block, not its listing order
    for s in read:
        assert hx.rule_for(s, block=(read, reserve)) == (table[s], "counted")
    assert hx.rule_for(9012, 9003, block=(read, reserve)) == (table[9003], "reserve")
    assert hx.rule_for(8000, block=(read, reserve)) == (hx.dev_rule(8000), "dev")
    for bad in ((9012, None), (9001, 9002), (8000, 9001), (9012, 8000)):
        with pytest.raises(ValueError):
            hx.rule_for(*bad, block=(read, reserve))
    with pytest.raises(ValueError):
        hx.assign(read[:-1])
    with pytest.raises(ValueError, match="disjoint"):
        hx.rule_for(9000, block=(read, (9000, *reserve[1:])))


def test_a_read_seed_is_replaced_once(tmp_path, monkeypatch):
    monkeypatch.setattr(hx, "BLOCK", (tuple(range(9000, 9012)), tuple(range(9012, 9024))))
    store, home = tmp_path / "exam", tmp_path / "home"
    store.mkdir()
    rows = {"tag": "x", "problem": tp.HX_ID, "seed": 9012, "split": "validation"}
    se._append(store, dict(rows, kind="opened", cap=80, replaces=9003))
    job = dict(rows, seed=9013, cap=80, replaces=9003)
    with pytest.raises(se.Unsealed, match="already replaced"):
        se.serve(store, home, io.StringIO(json.dumps(job) + "\n"), io.StringIO())


def _serve_job(tmp_path, job, rows=()):
    store = tmp_path / "exam"
    store.mkdir(exist_ok=True)
    for r in rows:
        se._append(store, r)
    se.serve(store, tmp_path / "home", io.StringIO(json.dumps(job) + "\n"), io.StringIO())


def test_a_reserve_replaces_only_a_screened_out_or_abandoned_read_seed(tmp_path, monkeypatch):
    monkeypatch.setattr(hx, "BLOCK", (tuple(range(9000, 9012)), tuple(range(9012, 9024))))
    job = {"tag": "x", "problem": tp.HX_ID, "seed": 9012, "split": "validation", "cap": 80}
    with pytest.raises(se.Unsealed, match="replaces only a screened-out or abandoned"):
        _serve_job(tmp_path, dict(job, replaces=9003))  # 9003 screens in and was never sat
    with pytest.raises(se.Unsealed, match="another replaces="):
        _serve_job(
            tmp_path,
            dict(job, replaces=9004),
            [dict(job, tag="y", kind="opened", replaces=9003)],
        )


def test_a_screened_out_read_seed_is_refused_and_its_tshuf_not_read(tmp_path, monkeypatch):
    monkeypatch.setattr(hx, "BLOCK", (tuple(range(9000, 9012)), tuple(range(9012, 9024))))
    monkeypatch.setattr(hx, "tshuf_screen", lambda seed, rule: False)
    job = {"tag": "x", "problem": tp.HX_ID, "seed": 9003, "split": "validation", "cap": 80}
    with pytest.raises(se.Unsealed, match="screened out"):
        _serve_job(tmp_path, job)
    arms = {a: {"solved": True, "by_pair": {}} for a in hx.ARMS}
    read = hx.read_row({"rule": "OR", "seed": 9003, "solved": True, "arms": arms})
    assert read["controls_pass_held_out"]["TSHUF"] is None and read["tshuf_follows"] is None
    assert read["controls_pass_held_out"]["NEUTER"] is True


def test_scorer_constants_match_g5s():
    assert hx.TSHUF_SHIFT == d2.CQ_SHIFT
    for rule in (*hx.RULES, *hx.SEEN_RULES):
        name, fn = hx.rule_fn(rule)
        for pair in tp.CQ_PAIRS:
            x, t = (tp.PROBLEMS[p].labelling(*it) for p, it in zip(tp.CQ_PARTS, pair, strict=True))
            assert name == rule and fn(x, t) == hx.rule_label(rule, pair)


def test_the_existing_sealed_exam_self_check_still_passes():
    assert se.main([]) in (0, None)


@pytest.mark.slow
def test_a_planted_compose_brain_sits_end_to_end(tmp_path, monkeypatch):
    monkeypatch.setenv("SNDL_LIVE_HOME_GUARD", "1")
    argv = [sys.executable, "-m", "snn_data_lake.instruments.hx_examinee", "9901"]
    row, _ = _sit(tmp_path, argv, 9901, cap=240)
    read = hx.read_row(row)
    assert read["intact_passed"] and not any(read["controls_pass_held_out"].values())
    assert read["tshuf_follows"]
    rep = row["examinee_reported"]
    assert rep["restored"] is True and rep["parts_exact"] == "planted (by construction)"
    assert rep["role"] == "NOT_AND" and rep["teaches"] == row["taught"]
    # B3b (sec 12 B-4): CONST reads the stub parts' own cold answers: one constant delivery, fails
    assert rep["const_form"] == "stub parts' own cold read (B3b)"
    # measured on 9901
    assert rep["const_delivered"] == [[tp.GOAL, tp.GOAL]], rep["const_delivered"]
    assert rep["const_release"] == "exempt (stub)"
    assert read["controls_pass_held_out"]["CONST"] is False
    assert read["controls_pass_held_out"]["NEUTER"] is False
    # wire / in-process parity: the sitting's INTACT equals G5's in-process planted run (same rule)
    # pair by pair. Both are PLANTED; the real-parts INTACT == PLANTED red (sec 6 A5) is owed after
    # release / B4.
    fn = hx.RULES[row["rule"]]
    b = {tp.GOAL: True, tp.GREET: False}
    rec = d2.compose_dev(
        9901,
        tp.HX_ID,
        planted=True,
        rule=(row["rule"], lambda x, t: tp.GOAL if fn(b[x], b[t]) else tp.GREET),
    )
    assert rec["demo_stable"] and list(rec["answers"]["INTACT"]) == list(rec["labels"])
    sat = row["arms"]["INTACT"]["by_pair"]
    got = zip(rec["pairs"], rec["answers"]["INTACT"], strict=True)
    mine = {repr((tuple(x), tuple(t))): a for (x, t), a in got}
    assert sat == mine
    print("teaches: sitting", row["taught"], "in-process", d2.CQ_TEACHES)


def test_const_reads_the_stub_parts_own_unplanted_cold_read(tmp_path, monkeypatch):
    from snn_data_lake.instruments import hx_examinee as hxe
    from snn_data_lake.readout.posed_problem import PosedActor
    from snn_data_lake.substrate import home

    monkeypatch.setenv("SNDL_LIVE_HOME_GUARD", "1")
    with home.throwaway_home():
        a = hxe.Adapter(9901)
        try:
            for p in tp.CQ_PARTS:
                assert a._stub_read[p].__func__ is PosedActor.read_held
                # the plant overrides the instance
                assert "read_held" in a.brain._g9_actors[p].__dict__
        finally:
            a.close()
