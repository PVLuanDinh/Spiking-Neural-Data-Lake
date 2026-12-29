"""G10 alpha UNIT-TO-ANSWER PATH, piece 1 (DESIGN specs/022-unified-brain-arc/evidence/
g10-alpha-unit-answer-path-DESIGN-1206.md r1 + section 9; A+B confirmed 22:57Z; red intents
committed at e388c884 before these reds ran): the unit's out on Q's posed read, the role rule
(largest out by m_out; tie or no positive out = no credit), the role-aware polytope. The out
DEPOSIT is piece 2 (intents a69e447f; A+B 23:03Z ruling + 23:12Z folds): an out-only target
deposit on the taught label, label-feedback d, then S1's arm, by the one deposit body, at the
canonical band. Fixtures only; no live path, no claim."""

import inspect
import json
import math
from dataclasses import replace

import pytest
from test_g9_posed_actor import _episode
from test_g10_alpha_route import Q, _masks, _older_posed, _q_factory, _three
from test_r2_replay_hydration import _private_brain
from test_return_port_trace import _port

from snn_data_lake.readout import interaction_learning, posed_problem
from snn_data_lake.readout.posed_problem import (
    COMPOSITE_ANSWER,
    COMPOSITE_MARGIN,
    PosedRefused,
    composite_polytope_margin,
    composite_polytope_misses,
    grown_drives,
    out_role,
    posed_source,
)

M_OUT = 0.05  # a fixture value for these reds only; the row's intents pin the real one


def _marked(brain, rule="1a", **kw):
    f = _q_factory(brain, **kw)
    return {**f, "answer": COMPOSITE_ANSWER, "m_out": M_OUT, "out_rule": rule}


def _plant_out(actor, out):
    actor.units = tuple(replace(u, out=tuple(out)) for u in actor.units)


def _labels(brain):
    return list(brain.brain._ixn.responses)


def _vec(labels, **values):
    return [float(values.get(k, 0.0)) for k in labels]


def _three_marked(brain, rule="1a", **kw):
    from test_g9_posed_actor import _bind

    _, _, a = _bind(brain, problem_id="ii.xor", first=0, origin="constructed")
    _, _, b = _bind(brain, problem_id="ii.twin", first=10, origin="constructed")
    brain.bind_part_d_reader(_marked(brain, rule, **kw))
    assert brain._r2_fault is None
    q = brain._g9_actors[Q]
    assert q.factory["credit"] == posed_problem.COMPOSITE_CREDIT  # the door's marker
    return a, b, q


def _goal_credit(q, *, fires=True):
    """Q's own credit dict on a GOAL-taught turn, the GOAL pair delivered (fires at 0.8)."""
    from snn_data_lake.readout import inseparable_problem as ip

    ep = _episode()
    value = {"op": "teach", "turns": [[t.text, t.role, "GOAL"] for t in ep]}
    w = 0.8 if fires else 0.0
    afferents = {40: [(2.0, w), (2.0, w)]}
    return q._unit_credit(value, ip.ranks(ep[-1].text), q.reader.learner.tau, afferents)


# ---- R-SEAM-ONE-IMPL ----
def test_r_seam_one_impl_one_expression_for_the_chat_read_and_the_posed_out_term():
    chat = inspect.getsource(posed_problem.chat_grown_drives)
    posed = inspect.getsource(interaction_learning.SpikingInteractionLearner._argmax_label)
    assert "grown_drives(units, code" in chat and "segment_psp" not in chat
    assert "grown_drives(units, ranks" in posed
    assert "segment_psp" not in inspect.getsource(interaction_learning)


def test_r_seam_one_impl_the_posed_term_is_grown_drives_on_the_events_ranks_and_afferents():
    from snn_data_lake.readout import inseparable_problem as ip

    with _private_brain() as (brain, _):
        _, _, q = _three_marked(brain, w_target=0.8)
        labels = _labels(brain)
        _plant_out(q, _vec(labels, GOAL=3.0, GREET=1.0))
        learner = q.reader.learner
        code = [0.0] * learner.n_in
        ranks = ip.ranks(_episode()[-1].text)
        aff = {40: [(2.0, 0.8), (2.0, 0.8)]}
        base = [learner._drive(n, code) for n in learner.neurons]
        seen = {}
        real_max = max

        def spy(it, key):
            seen["drives"] = [key(k) for k in it]
            return real_max(range(len(seen["drives"])), key=lambda k: seen["drives"][k])

        learner.__dict__["_g9_posed_out"] = (q.units, ranks, q.factory["t_post_g"], aff)
        try:
            interaction_learning.max = spy
            learner._argmax_label(code)
        finally:
            del interaction_learning.max
            learner.__dict__.pop("_g9_posed_out")
        grown = grown_drives(q.units, ranks, learner.tau, q.factory["t_post_g"], aff, len(labels))
        assert grown[labels.index("GOAL")] > 0.0
        assert seen["drives"] == [a + g for a, g in zip(base, grown, strict=True)]


# ---- the role rule ----
def test_r_should_largest_greet_ahead_of_goal_means_should_not_fire_on_a_goal_teach():
    with _private_brain() as (brain, _):
        _, _, q = _three_marked(brain)
        labels = _labels(brain)
        _plant_out(q, _vec(labels, GREET=0.30, GOAL=0.20))
        assert out_role(q.units[0].out, M_OUT) == labels.index("GREET")
        assert _goal_credit(q)["units"][40][0] is False
        _plant_out(q, _vec(labels, GOAL=0.30, GREET=0.20))
        assert _goal_credit(q)["units"][40][0] is True


@pytest.mark.parametrize("out", [{"GOAL": 0.30, "GREET": 0.28}, {}], ids=["tie", "zero"])
def test_r_tie_and_bootstrap_no_role_gives_no_credit_and_keyed_rows_stay(out):
    """R-TIE-NO-CREDIT / R-BOOTSTRAP-NO-CREDIT: outs within m_out, or no positive out -> role
    None -> `_credited` leaves the keyed rows where they were, even for a firing unit."""
    with _private_brain() as (brain, _):
        _, _, q = _three_marked(brain)
        _plant_out(q, _vec(_labels(brain), **out))
        assert out_role(q.units[0].out, M_OUT) is None
        assert _goal_credit(q)["units"][40][0] is None
    port, unit = _port()
    before = list(port.weights)
    port.apply(
        event_id="e0",
        units=(unit,),
        packet=("OWN", 15.0),
        target_latencies={0: 3},
        start=0.0,
        end=30.0,
        reward=1.0,
        learn=True,
        eligible=(True, True),
        delivered=[["A", 2]],
        per_event=True,
        unit_credit={"rows": (0, 1), "units": {0: (None, 1.3, 3, 1.0)}, "m": 0.031, "band": None},
    )
    assert port.weights == before


def test_without_the_marker_row_b_keeps_its_planted_rule():
    with _private_brain() as (brain, _):
        _, _, q = _three(brain)
        labels = _labels(brain)
        _plant_out(q, _vec(labels, GREET=0.30, GOAL=0.20))
        assert _goal_credit(q)["units"][40][0] is True  # out[GOAL] > 0, as built in row (b)


# ---- the posed read ----
def test_r_out_read_the_units_vote_reaches_the_out_v1_read_and_leaves_nothing_behind():
    def read(marked, vote=None):
        with _private_brain() as (brain, _):
            a, b, q = (_three_marked if marked else _three)(brain, w_target=0.8)
            if vote is not None:
                _plant_out(q, _vec(_labels(brain), **{vote: 1e6}))
            from test_g10_alpha_route import _read_episode

            a.read_held = b.read_held = lambda turns, **kw: "GOAL"  # planted: GG delivered, fires
            answer = brain.read_part_d_episode(
                Q, _read_episode(), part_turns=[_read_episode()] * 2, **_masks(q)
            )
            assert "_g9_posed_out" not in q.reader.learner.__dict__
            assert "_g9_posed_out" not in json.dumps(q.state_dict(), default=repr)
            return answer, _labels(brain)

    plain, labels = read(False)
    vote = next(x for x in labels if x != plain)
    assert read(False, vote)[0] == plain  # without the marker out is not on the posed read
    assert read(True, vote)[0] == vote


# ---- the factory door ----
@pytest.mark.parametrize(
    "bad", ["no_m_out", "zero", "no_credit", "not_composite", "no_rule", "bad_rule", "no_band"]
)
def test_r_out_factory_refusals(bad):
    with _private_brain() as (brain, _):
        f = {**_marked(brain), "credit": posed_problem.COMPOSITE_CREDIT, "out_w_max": 4.0}
        if bad == "no_m_out":
            del f["m_out"]
        elif bad == "zero":
            f["m_out"] = 0.0
        elif bad == "no_credit":
            del f["credit"]
        elif bad == "not_composite":
            del f["composite"]
        elif bad == "no_rule":
            del f["out_rule"]
        elif bad == "bad_rule":
            f["out_rule"] = "1-0"
        else:
            del f["out_w_max"]
        with pytest.raises(PosedRefused):
            posed_source({"op": "bind", "problem_id": Q, "factory": f})


def test_r_out_door_the_previous_build_refuses_the_factory_keys():
    old = _older_posed("0f4803f0")
    with _private_brain() as (brain, _):
        f = {**_marked(brain), "credit": posed_problem.COMPOSITE_CREDIT, "trace": "per_event"}
        f["out_w_max"] = 4.0
        assert posed_source({"op": "bind", "problem_id": Q, "factory": f})
        with pytest.raises(old.PosedRefused, match="factory fields"):
            old.posed_source({"op": "bind", "problem_id": Q, "factory": f})


# ---- the role-aware polytope ----
def test_r_role_polytope_both_roles_feasible_both_starts_outside_defaults_unchanged():
    and_point, not_and_point = [0.80, 0.80, 0.0, 0.0], [0.40, 0.40, 0.80, 0.80]
    assert composite_polytope_misses(and_point, exact=True) == []
    assert composite_polytope_misses(not_and_point, role="NOT_AND", exact=True) == []
    assert composite_polytope_margin(not_and_point, role="NOT_AND", exact=True) == pytest.approx(
        1.2 * math.exp(-1 / 8) - 1.0
    )
    assert composite_polytope_margin(not_and_point, role="NOT_AND", exact=True) >= COMPOSITE_MARGIN
    for start in ([0.80] * 4, [0.40] * 4):
        for role in ("AND", "NOT_AND"):
            assert composite_polytope_misses(start, role=role, exact=True)
    # defaults = INTENTS r2 (nine shifts, AND, tol 0): the r1 slice edges read as before
    assert composite_polytope_misses([0.66, 0.66, 0.0, 0.0]) == []
    assert composite_polytope_misses([0.65, 0.65, 0.0, 0.0])
    with pytest.raises(ValueError):
        composite_polytope_misses(and_point, role="OR")


# ======== piece 2: the out deposit ========
def _goal_turns():
    from snn_data_lake.readout.taught_problems import Turn

    ep = _episode()
    last = len(ep) - 1
    return tuple(Turn(t.text, t.role, "GOAL" if i == last else None) for i, t in enumerate(ep))


def _answer(monkeypatch, q, fn):
    """PLANTED pre-teach answer of Q's reader only (class-level, keyed on the learner's identity,
    so nothing lands in a carrier)."""
    learner, cls = q.reader.learner, type(q.reader.learner)
    real = cls.respond
    monkeypatch.setattr(
        cls, "respond", lambda self, features: fn() if self is learner else real(self, features)
    )


def _gg(a, b):
    a.read_held = b.read_held = lambda turns, **kw: "GOAL"  # planted: GG delivered, the unit fires


def _teach_gg(brain, q):
    from test_g10_alpha_route import _read_episode

    return brain.learn_part_d_episode(
        Q, _goal_turns(), part_turns=[_read_episode()] * 2, **_masks(q)
    )


def _core_delta(q, li, reward):
    """The one deposit body's own step for a planted firing unit at 0 out (expected values)."""
    from snn_data_lake.readout import inseparable_problem as ip

    unit = replace(q.units[0], out=(0.0,) * len(q.units[0].out))
    aff = {40: [(2.0, 0.8), (2.0, 0.8)]}
    (u,) = posed_problem.grown_out_deposit(
        [unit],
        li,
        ip.ranks(_episode()[-1].text),
        q.reader.learner.tau,
        q.factory["t_post_g"],
        aff,
        q.factory["out_eligible"],
        q.reader.learner.neurons[li],
        reward,
        None,
    )
    return u.out[li]


def test_r_out_core_one_impl_one_deposit_body_and_no_other_out_writer():
    chat = inspect.getsource(posed_problem.chat_grown_deposit)
    dep = inspect.getsource(posed_problem.PosedActor._out_deposit)
    assert "grown_out_deposit(" in chat and "grown_out_deposit(" in dep
    assert "clip_to_sign" not in chat and "clip_to_sign" not in dep
    assert "out_arm_d(" in dep
    actor = posed_problem.PosedActor
    for fn in (actor._effect, actor._pose, actor._effect_read_teach, actor._out_deposit):
        assert "out=" not in inspect.getsource(fn)  # the event path never builds out itself
    # the one other assignment is restore loading the carrier's learned table (not a learner)
    assert inspect.getsource(actor).count("out=") == 1
    assert "out=tuple(row)" in inspect.getsource(actor.restore)


@pytest.mark.parametrize("planted", ["GREET", "GOAL"])
def test_r_out_target_deposit_plain_arm(planted, monkeypatch):
    """Taught GOAL: +1 on out[GOAL]; when the pre-teach answer is GREET, -1 on out[GREET] too."""
    with _private_brain() as (brain, _):
        a, b, q = _three_marked(brain, "plain", w_target=0.8)
        labels = _labels(brain)
        _plant_out(q, _vec(labels, GREET=1.0))
        g, r = labels.index("GOAL"), labels.index("GREET")
        _answer(monkeypatch, q, lambda: planted)
        _gg(a, b)
        _teach_gg(brain, q)
        out = q.units[0].out
        assert out[g] == pytest.approx(_core_delta(q, g, 1.0)) and out[g] > 0.0
        step = -_core_delta(q, g, 1.0)  # the -1 step's size equals the +1 step's (same e)
        assert out[r] == (pytest.approx(1.0 + step) if planted == "GREET" else 1.0)


def test_r_arm_1a_a_right_answer_deposits_nothing_on_the_target(monkeypatch):
    with _private_brain() as (brain, _):
        a, b, q = _three_marked(brain, "1a", w_target=0.8)
        before = q.units[0].out
        planted = ["GOAL"]
        _answer(monkeypatch, q, lambda: planted[0])
        _gg(a, b)
        _teach_gg(brain, q)
        assert q.units[0].out == before and q.out_stats == {}
        planted[0] = "GREET"
        _teach_gg(brain, q)
        assert q.units[0].out[_labels(brain).index("GOAL")] > 0.0


def test_r_arm_equals_s1_golden_table_and_reference_hash_no_git_needed():
    """Fold 1 (A+B 23:12Z): fail closed. The committed golden table (generated once from
    46094d50's Rule.d) is matched with no git; the reference source hash is pinned; the git show
    check is an extra that runs only where the object exists (the record says where it ran)."""
    import hashlib
    import subprocess
    from pathlib import Path

    path = Path(__file__).parent / "fixtures" / "s1_rule_d_golden_46094d50.json"
    gold = json.loads(path.read_text())
    assert gold["rule_d_source_sha256"] == (
        "159be61dc99484d934b8d172be7ac2fe8b7ea1a2bed045bfdb2760ee98c98858"
    )
    for arm in ("1a", "1b", "plain"):
        stats = {}
        got = [
            posed_problem.out_arm_d(arm, li=li, d=d, target=t, answer=ans, stats=stats)
            for li, d, t, ans in gold["grid"]
        ]
        assert got == gold["outputs"][arm]
    root = Path(__file__).resolve().parents[1]
    ref = subprocess.run(
        ["git", "show", "46094d50:src/snn_data_lake/instruments/g10_selection_s1.py"],
        cwd=root,
        capture_output=True,
        text=True,
    )
    if ref.returncode == 0:  # the extra: the reference itself still hashes as recorded
        start = ref.stdout.index("    def d(self")
        end = ref.stdout.index("\n\n\n", start)
        src = ref.stdout[start:end] + "\n"
        assert hashlib.sha256(src.encode()).hexdigest() == gold["rule_d_source_sha256"]


def test_r_arm_1b_restore_mid_stream_then_continue_matches_a_continuous_run(monkeypatch):
    """Fold 2: out_stats is LEARNED state (carrier, held digest), recomputed in order."""
    seq = ["GREET", "GOAL", "GREET", "GREET"]

    def run(split):
        with _private_brain() as (brain, _):
            a, b, q = _three_marked(brain, "1b", w_target=0.8)
            _gg(a, b)
            now = [seq[0]]
            learners = {id(q.reader.learner)}
            cls = type(q.reader.learner)
            real = cls.respond
            monkeypatch.setattr(
                cls,
                "respond",
                lambda self, f: now[0] if id(self) in learners else real(self, f),
            )
            for k in range(len(seq)):
                if k == split:
                    saved = q.state_dict()
                    digest = q.held_digest()
                    q2 = posed_problem.PosedActor.restore(
                        saved, brain._g9_birth_records(), brain._reservoir_of
                    )
                    assert q2.out_stats == q.out_stats and q2.held_digest() == digest
                    brain._g9_actors[Q] = q2
                    brain._g9_guard({Q: q2})  # what every install of a restored actor owes
                    learners.add(id(q2.reader.learner))
                    q = q2
                now[0] = seq[k]
                _teach_gg(brain, q)
            return json.dumps(
                [q.out_stats, unit_rows_of(q), q.held_digest()], sort_keys=True, default=repr
            )

    def unit_rows_of(q):
        return posed_problem.unit_rows(q.units)

    continuous = run(None)
    assert run(2) == continuous
    assert '"GOAL"' in continuous or '"GREET"' in continuous  # 1b carried sums exist


def test_r_out_stats_is_in_the_held_digest_and_the_carrier():
    with _private_brain() as (brain, _):
        _, _, q = _three_marked(brain, "1b")
        d0, st = q.held_digest(), q.state_dict()
        assert st["out_stats"] == {}
        q.out_stats = {"GOAL": [1.0, 1]}
        assert q.held_digest() != d0 and q.state_dict()["out_stats"] == {"GOAL": [1.0, 1]}
        bad = {**q.state_dict(), "out_stats": {"GOAL": [1.0, 0]}}
        with pytest.raises(PosedRefused, match="out_stats"):
            posed_problem.PosedActor.restore(bad, brain._g9_birth_records(), brain._reservoir_of)
    with _private_brain() as (brain, _):  # a non-out_v1 composite carrier keeps its field set
        _, _, q = _three(brain)
        assert "out_stats" not in q.state_dict()


def test_r_reader_unchanged_the_deposit_writes_out_only(monkeypatch):
    def run(stub):
        with _private_brain() as (brain, _):
            a, b, q = _three_marked(brain, "plain", w_target=0.8)
            _answer(monkeypatch, q, lambda: "GREET")
            if stub:
                q._out_deposit = lambda *args, **kw: None
            _gg(a, b)
            _teach_gg(brain, q)
            return [list(n.w) for n in q.reader.learner.neurons], q.units[0].out

    with_dep, without = run(False), run(True)
    assert with_dep[0] == without[0] and with_dep[1] != without[1]


def test_r_pre_teach_answer_is_the_posed_read_with_the_out_term():
    from test_g10_alpha_route import _read_episode

    with _private_brain() as (brain, _):
        a, b, q = _three_marked(brain, "plain", w_target=0.8)
        labels = _labels(brain)
        _gg(a, b)
        vote = "EXPLORE"
        _plant_out(q, _vec(labels, **{vote: 3.9}))
        cold = brain.read_part_d_episode(
            Q, _read_episode(), part_turns=[_read_episode()] * 2, **_masks(q)
        )
        seen = []
        real = q._out_deposit

        def spy(answer, *args, **kw):
            seen.append(answer)
            return real(answer, *args, **kw)

        q._out_deposit = spy
        _teach_gg(brain, q)
        assert seen == [cold]


def test_r_out_band_the_canonical_w_max_mismatch_refused_and_the_ratchet_holds(monkeypatch):
    from snn_data_lake.growth.grown_code import label_band
    from snn_data_lake.readout.taught_problems import canonical_incumbent

    with _private_brain() as (brain, _):
        a, b, q = _three_marked(brain, "plain", w_target=0.8)
        assert q.factory["out_w_max"] == label_band(canonical_incumbent(q.factory["seed"]))
        g = _labels(brain).index("GOAL")
        _plant_out(q, _vec(_labels(brain), GOAL=q.factory["out_w_max"] + 1.0))  # over band
        _answer(monkeypatch, q, lambda: "GREET")
        _gg(a, b)
        _teach_gg(brain, q)
        assert q.units[0].out[g] == q.factory["out_w_max"] + 1.0  # ratchet: no step above prior
        q.factory["out_w_max"] = 3.0  # planted mismatch
        with pytest.raises(PosedRefused, match="OUT_BAND_MISMATCH"):
            _teach_gg(brain, q)


def test_r_out_door_2_the_piece_1_build_refuses_the_piece_2_keys():
    old = _older_posed("7a951ce3")
    with _private_brain() as (brain, _):
        f = {**_marked(brain), "credit": posed_problem.COMPOSITE_CREDIT, "trace": "per_event"}
        f["out_w_max"] = 4.0
        with pytest.raises(old.PosedRefused, match="factory fields"):
            old.posed_source({"op": "bind", "problem_id": Q, "factory": f})


def test_r_plain_is_refused_on_the_live_home(monkeypatch):
    with _private_brain() as (brain, _):
        from test_g9_posed_actor import _bind

        _bind(brain, problem_id="ii.xor", first=0, origin="constructed")
        _bind(brain, problem_id="ii.twin", first=10, origin="constructed")
        monkeypatch.setattr(brain, "_g9_on_live_home", lambda: True)
        # POSED-READER RULE row (2026-12-07, Q5): a live-home bind must carry the one reader rule,
        # so both binds carry it; the plain refusal is still the one under test
        from snn_data_lake.instruments import g5_part_d_cells as cells

        d1 = posed_problem.reader_d1(cells._learner(["A", "B"], cells.PD_H, 0))
        plain = _marked(brain, "plain")
        cap = posed_problem.teach_cap_for(plain["problem_id"], plain["seed"])
        rule = {"reader_teach": "label_margin_v1", "m_r": d1, "teach_cap": cap}
        # POSED-READER BAND row (2026-12-07): a live-home bind must also carry the reader band
        band = posed_problem.canonical_out_w_max(len(plain["labels"]), plain["seed"])
        rule["reader_band"] = {"form": posed_problem.READER_BAND_FORM, "w_max": band}
        with pytest.raises(PosedRefused, match="OUT_RULE_PLAIN_DEV_ONLY"):
            brain.bind_part_d_reader({**_marked(brain, "plain"), **rule})
        # item 3 (A+B 11:01Z): the rule is dormant, so the live home refuses the marked bind as well
        with pytest.raises(PosedRefused, match="READER_RULE_DORMANT"):
            brain.bind_part_d_reader({**_marked(brain, "1a"), **rule})
        monkeypatch.setattr(brain, "_g9_on_live_home", lambda: False)
        brain.bind_part_d_reader({**_marked(brain, "1a"), **rule})
        assert brain._g9_actors[Q].factory["out_rule"] == "1a"


def test_r_out_os_restart_a_fresh_process_rebuilds_out_and_out_stats_byte_for_byte():
    """Fold 2: a fresh process boots from the journal (replay re-executes the teaches in order) and
    holds Q's out table, out_stats and carrier byte-equal (no plant in the parent's Q read, so the
    child's replay sees the same answers; the parts' answers ride the journaled `delivered`)."""
    import hashlib
    import os
    import subprocess
    import sys
    import time

    from test_r2_replay_hydration import _close_for_restart

    with _private_brain() as (brain, private):
        a, b, q = _three_marked(brain, "1b", w_target=0.8)
        _gg(a, b)
        for _ in range(3):
            _teach_gg(brain, q)
        st = q.state_dict()
        want = hashlib.sha256(json.dumps(st, sort_keys=True, default=repr).encode()).hexdigest()
        assert st["out_stats"] and any(v > 0.0 for v in st["out_table"][0])
        assert brain._flush_interaction_learner()
        _close_for_restart(brain)
        child = r"""
import gc, hashlib, json
from snn_data_lake.engine.brain import make_brain
b = make_brain(seed=0, persist=True)
try:
    st = b._g9_actors["c1d"].state_dict()
    out = {
        "fault": b._r2_fault,
        "q": hashlib.sha256(json.dumps(st, sort_keys=True, default=repr).encode()).hexdigest(),
        "stats": st["out_stats"],
        "table": st["out_table"],
    }
    print("OUT RESTART " + json.dumps(out, sort_keys=True), flush=True)
finally:
    b.close(); del b; gc.collect()
"""
        remaining = (int(os.environ["SNDL_R2_CHILD_DEADLINE_NS"]) - time.time_ns()) / 1e9
        assert remaining > 0
        res = subprocess.run(
            [sys.executable, "-B", "-X", "gil=0", "-X", "utf8", "-c", child],
            capture_output=True,
            timeout=remaining,
            env={**os.environ, "NORD_HOME": str(private)},
        )
        assert res.returncode == 0, res.stderr.decode()[-2000:]
        line = next(x for x in res.stdout.decode().splitlines() if x.startswith("OUT RESTART "))
        got = json.loads(line[len("OUT RESTART ") :])
        assert got["fault"] is None
        assert got["stats"] == st["out_stats"] and got["table"] == st["out_table"]
        assert got["q"] == want


# ---- folds (A+B 23:26Z) ----
def test_r_publish_composite_refused_the_chat_context_is_cleared_after_a_composite_event():
    """Dated 2026-12-15 (P11b merge, origin/main bd479a81a): the posed door publishes no context to
    unnamed chat after any event, so "a plain part publishes" is read through the named chat-side
    read `Brain._g9_actor_context` (the one home of the composite -> None rule), and the composite
    is checked there and at the door. Every refusal below is unchanged."""
    from types import SimpleNamespace

    from test_g10_alpha_route import _read_episode

    with _private_brain() as (brain, _):
        a, b, q = _three_marked(brain, "1a", w_target=0.8)
        _gg(a, b)
        brain.read_part_d_episode("ii.xor", _read_episode(), **_masks(a))
        assert brain.brain._ixn._g9_context is None  # P11b: the door publishes nothing
        named = brain._g9_actor_context(a, posed_problem.actor_context)
        assert named["problem_id"] == "ii.xor"  # a plain part has a named-read context
        brain.brain._ixn._g9_context = named  # installed by hand, as a named read does
        brain.read_part_d_episode(Q, _read_episode(), part_turns=[_read_episode()] * 2, **_masks(q))
        # holds after ANY posed event under P11b, so it does not test the composite rule;
        # the next line pins that rule (lens B re-check fold)
        assert brain.brain._ixn._g9_context is None
        assert brain._g9_actor_context(q, posed_problem.actor_context) is None  # never published
        with pytest.raises(PosedRefused, match="PUBLISH_COMPOSITE_REFUSED"):
            posed_problem.actor_context(q)
        stub = SimpleNamespace(_g9_context={"problem_id": Q})  # planted: a context naming Q
        with pytest.raises(PosedRefused, match="PUBLISH_COMPOSITE_REFUSED"):
            posed_problem.sync_actor_context(stub, brain._g9_actors)


def test_r_out_table_the_posed_read_and_the_role_read_the_actors_out_never_the_factory(monkeypatch):
    """(A) Plant the factory's bind-time units with a GREET vote and the actor's learned out with a
    GOAL vote: the out_v1 read and row (b)'s role both follow the learned out."""
    from test_g10_alpha_route import _read_episode

    with _private_brain() as (brain, _):
        a, b, q = _three_marked(brain, "1a", w_target=0.8)
        labels = _labels(brain)
        rows = q.factory["units"]
        rows[0] = {**rows[0], "out": _vec(labels, GREET=1e6)}  # planted bind-time vote
        _plant_out(q, _vec(labels, GOAL=1e6))  # the learned out (the carrier's out_table)
        assert q.state_dict()["out_table"][0][labels.index("GOAL")] == 1e6
        _gg(a, b)
        got = brain.read_part_d_episode(
            Q, _read_episode(), part_turns=[_read_episode()] * 2, **_masks(q)
        )
        assert got == "GOAL"
        assert _goal_credit(q)["units"][40][0] is True
