"""G10 held-out exam rung X1, B4 (design g10-heldout-exam-DESIGN-1215.md sec 5, 12 B-5; build notes
NOTE 4): pre/post cold part reads in G3's R-PART-CHANGE form, wired into the hx sitting. Before
Q's teach and after the held-out reads the scorer reads each part label-free on its OWN
validation split (the part's labels stay scorer-side); a part solved before and unsolved after
makes the task FAIL whatever the held-out read says, and is reported as a P4b red. Reds' intents,
committed before the build. In-process sittings (threads over pipes), learner-free composers, dev
seeds only (no counted seed, no brain)."""

import io
import json
import os
import threading

from snn_data_lake.instruments import hx_exam as hx
from snn_data_lake.instruments import sealed_exam as se
from snn_data_lake.readout import inseparable_problem as im
from snn_data_lake.readout import taught_problems as tp

SEED = 8001  # a dev seed of B2's tests (hx_exam.dev_rule); never counted


def _composer(perturb=None):
    """B2's learner-free cellhx composer, in process: planted parts answer their own labels by text,
    Q learns cell -> label from the demos. `perturb` = a part whose answers flip once Q's held-
    out reads have begun (the planted perturbation between the pre and post part reads)."""
    texts = {im.TEXTS[x]: x for x in im.UV}
    own = {"ii.xor": im.label_xor, "ii.twin": im.label_twin}
    table, state = {}, {"held": False}

    def part_answer(part, text):
        right = own[part](*texts[text])
        if part == perturb and state["held"]:
            return tp.GOAL if right == tp.GREET else tp.GREET
        return right

    def cell(parts):
        (x,), (t,) = ([texts[text] for text, _r in p] for p in parts)
        return (im.label_xor(*x), im.label_twin(*t))

    def teach(turns, parts=None):
        if parts and turns[-1].label is not None:
            table[cell(parts)] = turns[-1].label

    def route(turns, parts=None, arm=None, part=None):
        if part is not None:
            return part_answer(part, turns[-1].text)
        if arm is not None:
            state["held"] = True  # the arms' reads come only after the INTACT held-out read
        if not parts or arm in ("NEUTER", "CONST", "RESET"):
            return tp.GREET
        return table.get(cell(parts), tp.GREET)

    return route, teach


def _sit(tmp_path, route, teach, seed=SEED, cap=15 * 8):
    a_r, a_w = os.pipe()
    b_r, b_w = os.pipe()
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

    job = {"tag": "b4", "problem": tp.HX_ID, "seed": seed, "split": "validation", "cap": cap}
    to_scorer.write(json.dumps(job) + "\n")
    to_scorer.flush()

    def scorer():
        try:
            se.serve(tmp_path / "exam", tmp_path / "home", from_exam, Tee())
        finally:
            to_exam.close()

    t = threading.Thread(target=scorer)
    t.start()
    try:
        se.take(from_scorer, to_scorer, route, teach)
    finally:
        to_scorer.close()
        t.join()
        from_scorer.close()
        from_exam.close()
    row = [r for r in se.read_scores(tmp_path / "exam") if r["kind"] == "closed"][-1]
    return row, [json.loads(line) for line in "".join(sent).splitlines()]


def test_b4_an_unperturbed_composer_reads_both_parts_solved_before_and_after_and_passes(tmp_path):
    row, wire = _sit(tmp_path, *_composer())
    assert row["part_reads"] == {
        "pre": {"ii.xor": True, "ii.twin": True},
        "post": {"ii.xor": True, "ii.twin": True},
    }
    assert row["p4b_red"] == [] and row["solved"] is True
    assert hx.read_row(row)["intact_passed"] and hx.read_row(row)["p4b_red"] == []
    part_turns = [m for m in wire if "part" in m]
    # each part's own validation split, twice (pre and post), label-free, no Q parts on them
    n = sum(tp.PROBLEMS[p].presentations(SEED, "validation") for p in tp.CQ_PARTS)
    assert len(part_turns) == 2 * n
    assert all("label" not in m and "parts" not in m and "arm" not in m for m in part_turns)
    texts = [m["text"] for m in wire if "text" in m]
    first_q = next(i for i, m in enumerate(wire) if "parts" in m)
    assert all("part" in m for m in wire[:first_q] if "text" in m)  # pre reads precede Q's teach
    assert texts  # sanity


def test_b4_red_a_part_perturbed_between_the_reads_fails_the_task_and_is_a_p4b_red(tmp_path):
    """Acceptance (NOTE 4): a planted fixture whose part is perturbed between the reads trips the
    red; the held-out read itself is unchanged (INTACT answers right), the task still FAILS."""
    row, _ = _sit(tmp_path, *_composer(perturb="ii.twin"))
    assert row["part_reads"]["pre"] == {"ii.xor": True, "ii.twin": True}
    assert row["part_reads"]["post"] == {"ii.xor": True, "ii.twin": False}
    assert row["p4b_red"] == ["ii.twin"]
    assert row["confirmed"] is True and row["stable"] is True  # the held-out read alone would pass
    assert row["solved"] is False
    read = hx.read_row(row)
    assert read["intact_passed"] is False and read["p4b_red"] == ["ii.twin"]


def _wrong_xor():
    route, teach = _composer()

    def wrong_xor(turns, parts=None, arm=None, part=None):
        if part == "ii.xor":
            return "x"
        return route(turns, parts=parts, arm=arm, part=part)

    return wrong_xor, teach


def test_b4_a_part_unsolved_before_q_ends_the_sitting_not_read_before_any_teach(tmp_path):
    """Sec 5 amendment (PR 106 852d39c27): a precondition failure, not a task result: no Q teach, no
    held-out read, NOT READ (never a pass, never a FAIL); at X1 (planted) an apparatus red."""
    row, wire = _sit(tmp_path, *_wrong_xor())
    assert row["part_reads"] == {"pre": {"ii.xor": False, "ii.twin": True}}
    assert row["not_read"] == "parts_pre_unsolved" and row["parts_pre_unsolved"] == ["ii.xor"]
    assert row["taught"] == 0 and "arms" not in row and "p4b_red" not in row
    assert not any(m.get("phase") == "teach" for m in wire) and not any("arm" in m for m in wire)
    assert not any("parts" in m for m in wire)  # no Q turn at all
    read = hx.read_row(row)
    assert read["not_read"] == "parts_pre_unsolved" and read["intact_passed"] is None
    assert read["parts_pre_unsolved"] == ["ii.xor"] and read["apparatus_red"] is True
    assert row["censored"] is None  # NOT READ is never a censored FAIL
    claim = hx.read_row(dict(row, examinee_reported={"release": "grown"}))
    assert claim["apparatus_red"] is True  # the examinee's report never lifts the red (B-1)


def test_b4_a_reserve_replaces_a_parts_pre_unsolved_seed_and_never_a_fully_read_one(
    tmp_path, monkeypatch
):
    import pytest

    monkeypatch.setattr(hx, "BLOCK", (tuple(range(9000, 9012)), tuple(range(9012, 9024))))
    store = tmp_path / "exam"
    store.mkdir()
    base = {"problem": tp.HX_ID, "split": "validation", "cap": 120, "rule_source": "counted"}
    for seed, extra in ((9003, {"not_read": "parts_pre_unsolved"}), (9004, {"solved": False})):
        se._append(store, dict(base, tag="a", seed=seed, kind="opened"))
        se._append(store, dict(base, tag="a", seed=seed, kind="closed", **extra))
    seen = []
    monkeypatch.setattr(se, "_append", lambda st, row: seen.append(row))  # stop after the check
    job = dict(base, tag="a", seed=9012, replaces=9003)
    try:
        se.serve(store, tmp_path / "home", io.StringIO(json.dumps(job) + "\n"), io.StringIO())
    except (
        Exception
    ) as exc:  # past the reserve check the scorer goes on to sit: any later stop is fine
        assert not isinstance(exc, se.Unsealed), exc
    assert seen and seen[0]["rule_source"] == "reserve" and seen[0]["replaces"] == 9003
    job = dict(base, tag="a", seed=9013, replaces=9004)
    with pytest.raises(se.Unsealed, match="parts-pre-unsolved"):
        se.serve(store, tmp_path / "home", io.StringIO(json.dumps(job) + "\n"), io.StringIO())


def _read(seed, rule, not_read=None, red=False, source="counted", replaces=None, tag="a"):
    return {
        "seed": seed,
        "rule": rule,
        "rule_source": source,
        "replaces": replaces,
        "tag": tag,
        "not_read": not_read,
        "apparatus_red": red,
    }


BLOCK = (tuple(range(9000, 9012)), tuple(range(9012, 9024)))


def _block_reads():
    return [_read(s, r) for s, r in hx.assign(BLOCK[0]).items()]


def test_b4_the_tally_counts_not_read_per_rule_and_reason_and_caps_the_rung(monkeypatch):
    import pytest

    monkeypatch.setattr(hx, "tshuf_screen", lambda seed, rule: True)
    t = hx.tally(_block_reads(), BLOCK)
    assert t["short_rules"] == [] and not t["rung_not_read"] and not t["halt"]
    # a read seed NOT READ on its parts, and its reserve also fails pre: the rule has 1 read seed
    reads = _block_reads()
    rule = reads[0]["rule"]
    reads[0] = _read(reads[0]["seed"], rule, "parts_pre_unsolved")
    reads.append(
        _read(9012, rule, "parts_pre_unsolved", source="reserve", replaces=reads[0]["seed"])
    )
    t = hx.tally(reads, BLOCK)
    assert t["per_rule"][rule] == {"read": 1, "not_read": {"parts_pre_unsolved": 2}}
    assert t["short_rules"] == [rule] and t["rung_not_read"] and not t["halt"]
    # an abandoned read seed whose reserve reads: the rule keeps 2
    reads = _block_reads()
    reads[0] = _read(reads[0]["seed"], rule, "abandoned")
    reads.append(_read(9012, rule, source="reserve", replaces=reads[0]["seed"]))
    t = hx.tally(reads, BLOCK)
    assert t["per_rule"][rule]["not_read"] == {"abandoned": 1} and not t["rung_not_read"]
    # the apparatus red HALTs the rung (the design returns to the lenses)
    reads[1] = _read(reads[1]["seed"], reads[1]["rule"], "parts_pre_unsolved", red=True)
    reads.append(_read(9013, reads[1]["rule"], source="reserve", replaces=reads[1]["seed"]))
    t = hx.tally(reads, BLOCK)
    assert t["apparatus_red"] == [reads[1]["seed"]] and t["halt"] and t["rung_not_read"]
    with pytest.raises(ValueError, match="counted and reserve"):
        hx.tally([_read(8001, rule, source="dev")], BLOCK)
    monkeypatch.setattr(hx, "BLOCK", None)
    with pytest.raises(ValueError, match="pinned block"):
        hx.tally(_block_reads())


def test_b4_the_tally_refuses_mixed_tags_repeats_and_a_reserve_for_a_read_seed(monkeypatch):
    import pytest

    monkeypatch.setattr(hx, "tshuf_screen", lambda seed, rule: True)
    reads = _block_reads()
    with pytest.raises(ValueError, match="one tag"):
        hx.tally([*reads[:-1], dict(reads[-1], tag="b")], BLOCK)
    with pytest.raises(ValueError, match="twice"):
        hx.tally([*reads, reads[0]], BLOCK)
    bad = _read(9012, reads[0]["rule"], source="reserve", replaces=reads[0]["seed"])
    with pytest.raises(ValueError, match="which was read"):
        hx.tally([*reads, bad], BLOCK)


def test_b4_screened_out_read_seeds_of_the_block_are_counted_not_read(monkeypatch):
    table = hx.assign(BLOCK[0])
    out = sorted(table)[0]
    monkeypatch.setattr(hx, "tshuf_screen", lambda seed, rule: seed != out)
    reads = [r for r in _block_reads() if r["seed"] != out]  # serve never opened it
    t = hx.tally(reads, BLOCK)
    assert t["per_rule"][table[out]] == {"read": 1, "not_read": {"tshuf_screen": 1}}
    assert t["short_rules"] == [table[out]]


def test_b4_the_tshuf_screen_never_makes_a_dev_seed_not_read(monkeypatch):
    monkeypatch.setattr(hx, "tshuf_screen", lambda seed, rule: False)
    arms = {a: {"solved": False, "by_pair": {}} for a in hx.ARMS}
    row = {"seed": 8001, "rule": "OR", "solved": True, "arms": arms, "tag": "a"}
    read = hx.read_row(row)
    assert read["not_read"] is None and read["intact_passed"] is True
    assert read["tshuf_follows"] is None


def test_b4_the_adapter_reads_a_part_cold_through_its_own_actor():
    """The compose examinee answers a part read from that part's actor (read_held: learning off,
    rolled back), never from Q; C-6 still holds over its source."""
    import inspect

    from snn_data_lake.instruments import hx_examinee as ex

    src = inspect.getsource(ex.Adapter.route)
    assert "part=None" in src and "_g9_actors[part].read_held(" in src
    assert hx.check_c6(inspect.getsource(ex))["ok"]


def test_b4_a_sitting_that_ends_during_the_post_read_is_abandoned_and_not_judged(tmp_path):
    """Lens B4-4: p4b_red is None (NOT JUDGED), the sitting is unsolved; never rolled up as []."""
    import pytest

    route, teach = _composer()
    seen = {"held": False}

    def hangs_up(turns, parts=None, arm=None, part=None):
        seen["held"] |= arm is not None
        if part is not None and seen["held"]:
            raise ConnectionError("examinee hung up in the post read")
        return route(turns, parts=parts, arm=arm, part=part)

    with pytest.raises(ConnectionError):
        _sit(tmp_path, hangs_up, teach)
    row = [r for r in se.read_scores(tmp_path / "exam") if r["kind"] == "closed"][-1]
    assert row["abandoned"] and row["solved"] is False and "post" not in row["part_reads"]
    assert hx.read_row(row)["p4b_red"] is None
