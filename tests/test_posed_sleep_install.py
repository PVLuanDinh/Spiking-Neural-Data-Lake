"""POSED SLEEP INSTALL (step 3; DESIGN specs/022-unified-brain-arc/evidence/
posed-sleep-install-DESIGN-1207.md r0 + B's folds sec 9 + A's sec 10; Luan approved the build
2026-12-07 21:46Z, relayed). Reds written before the code (own commit). Fixtures only; dormant
(CONSOLIDATE_LIVE); no live path, no claim.

API pinned here (the build follows it):
- `Brain.consolidate_posed(problem_id, *, night)`: the sleep-time install of one posed reader.
  Returns the journaled `consolidate` source row; None when the night's budget is spent (counted);
  otherwise raises PosedRefused BY NAME and writes nothing.
- `posed_problem.consolidate_certificate(actor, episodes)` -> (diagnosis, record): the fresh
  certificate through `capacity_certificate.diagnose_posed` and the 1-ulp
  `posed_problem.cone_sensitivity` reads.
- The `consolidate` row: op, problem_id, consolidate_v, night, rows, certificate, guards,
  overwritten.
- `posed_port_report()` carries `solved_installed`, `solved_learned` and `consolidate` counts."""

import copy
import gc
import hashlib
import json

import pytest
from test_g9_posed_actor import _bind
from test_multi_problem_port_2b import _sources
from test_posed_reader_pa1 import _d1, _extra, _masks
from test_r2_replay_hydration import _close_for_restart, _private_brain

from snn_data_lake.growth import capacity_certificate as cc
from snn_data_lake.readout import posed_problem
from snn_data_lake.readout.posed_problem import PosedRefused

OLD = "711e9143"  # the build before this row
TWIN, XOR = "ii.twin", "ii.xor"
CAP = 8


def _eps(pid, seed=0):
    from snn_data_lake.readout.taught_problems import PROBLEMS

    return list(next(iter(PROBLEMS[pid].teach_epochs(seed, 1))))


def _bind_capped(brain, pid=TWIN, *, key=True, cap=CAP, first=0):
    """A label_margin_v1 reader with the band and a small teach cap (fixture), taught to its cap."""
    real = brain.bind_part_d_reader

    def marked(f):
        e = _extra(f, rule=posed_problem.READER_TEACH_RULE, key=key)
        e["teach_cap"] = cap
        return real({**f, **e})

    brain.bind_part_d_reader = marked
    try:
        _bind(brain, problem_id=pid, origin="constructed", arm="RSTDP_D", first=first)
    finally:
        del brain.bind_part_d_reader
    eps = _eps(pid)
    for k in range(cap):
        brain.learn_part_d_episode(pid, eps[k % len(eps)], **_masks(brain._g9_actors[pid]))
    a = brain._g9_actors[pid]
    assert a.teaches == cap and a.reader.solved is None
    return a


def _w(a):
    return [list(n.w) for n in a.reader.learner.neurons]


def _ahead(brain, pid):
    """(right, ahead by D1 over ALL labels, n) on the held read (held_out.v1 record)."""
    a = brain._g9_actors[pid]
    labels = list(a.reader.labels)
    right = ahead = 0
    recs = brain.held_output_record(pid)["items"]
    for ep, (ans, drives) in zip(_eps(pid, a.factory["seed"]), recs, strict=True):
        d = [float.fromhex(v) if type(v) is str else float(v) for v in drives]
        i = labels.index(ep[-1].label)
        right += ans == ep[-1].label
        ahead += ans == ep[-1].label and d[i] - max(v for k, v in enumerate(d) if k != i) >= _d1()
    return right, ahead, len(recs)


def _plant_diag(monkeypatch, kind, *, weights=None, margin=1.0, threshold=None):
    def fake(learner, *a, **k):
        log = {"margin": margin, "threshold": _d1() if threshold is None else threshold}
        if kind == "SEPARABLE_IN_CONE":  # a licensing decision, as capacity_certificate reports it
            log.update(
                sensitivity_verdict="licenses",
                sensitivity_reads_run=14,
                sensitivity_split={"SEPARABLE_IN_CONE": 14},
            )
        sep = None
        if weights is not None:
            w = weights(learner)
            sep = cc.Separator(w, [learner.responses[0]])
            log["max_abs_w"] = max(abs(v) for row in w for v in row)
        return cc.Diagnosis(kind, 0, separator=sep, log=log)

    monkeypatch.setattr(cc, "diagnose_posed", fake)


def _unchanged(brain, pid, w, n):
    assert _w(brain._g9_actors[pid]) == w and len(_sources()) == n
    assert "installed" not in brain._g9_actors[pid].factory


# ---- 1. fires: unsolved, at its cap, SEPARABLE_IN_CONE in band, margin >= T -------------------
def test_1_an_unsolved_capped_reader_with_a_separable_certificate_is_installed_and_reads_ahead():
    with _private_brain() as (brain, _):
        _bind_capped(brain)
        row = brain.consolidate_posed(TWIN, night=1)
        a = brain._g9_actors[TWIN]
        assert row["op"] == "consolidate" and row["consolidate_v"] == posed_problem.CONSOLIDATE_V
        assert _sources()[-1] == row
        assert _w(a) == row["rows"]
        assert max(abs(v) for r in row["rows"] for v in r) <= 4.0
        assert row["certificate"]["kind"] == "SEPARABLE_IN_CONE"
        assert row["certificate"]["margin"] >= row["certificate"]["threshold"]
        cert = row["certificate"]  # A 22:10Z: the certificate's own 14 signed reads licensed it
        assert cert["sensitivity_verdict"] == "licenses" and cert["sensitivity_reads_run"] == 14
        assert cert["sensitivity_split"] == {"SEPARABLE_IN_CONE": 14}
        right, ahead, n = _ahead(brain, TWIN)
        assert right == ahead == n
        assert a.factory["installed"]["provenance"] == posed_problem.INSTALLED_PROVENANCE
        assert a.reader.solved is None  # the normal solve op follows; the install is not a solve


# ---- 2 + 12. never fires (each by name; nothing written) ----------------------------------------
@pytest.mark.parametrize("kind", ["CAPACITY_IN_BAND", "CAPACITY_AT_RESOLUTION", "CAPACITY_IN_CONE"])
def test_12_a_capacity_certificate_never_installs_and_goes_to_growth(monkeypatch, kind):
    with _private_brain() as (brain, _):
        a = _bind_capped(brain)
        w, n = _w(a), len(_sources())
        _plant_diag(monkeypatch, kind)
        with pytest.raises(PosedRefused, match="CONSOLIDATE_CAPACITY_TO_GROWTH"):
            brain.consolidate_posed(TWIN, night=1)
        _unchanged(brain, TWIN, w, n)
        assert brain.posed_port_report()["consolidate"]["consolidate_to_growth"] == {TWIN: 1}


def test_12_real_ii_xor_reads_capacity_in_band_and_goes_to_growth():
    """Build fix (disclosed): with PR 58's exact core merged, ii.xor on this fixture reads
    CAPACITY_IN_BAND (it read UNRESOLVED under the float LP when the reds were written): a real
    red 12.
    """
    with _private_brain() as (brain, _):
        a = _bind_capped(brain, XOR)
        w, n = _w(a), len(_sources())
        with pytest.raises(PosedRefused, match="CONSOLIDATE_CAPACITY_TO_GROWTH: CAPACITY_IN_BAND"):
            brain.consolidate_posed(XOR, night=1)
        _unchanged(brain, XOR, w, n)


def test_2_an_unresolved_certificate_never_installs(monkeypatch):
    with _private_brain() as (brain, _):
        a = _bind_capped(brain)
        w, n = _w(a), len(_sources())
        _plant_diag(monkeypatch, "UNRESOLVED")
        with pytest.raises(PosedRefused, match="CONSOLIDATE_KIND: UNRESOLVED"):
            brain.consolidate_posed(TWIN, night=1)
        _unchanged(brain, TWIN, w, n)


def test_a_licensed_by_the_six_psp_ulp_reads_but_refused_by_the_fourteen_never_installs(
    monkeypatch,
):
    """A 22:10Z: the 14 signed reads decide, through capacity_certificate's own decision. Here only
    the T+ read at 1e-9 relative crosses sides; every PSP ulp read (the six of 387ed85c) stays
    SEPARABLE_IN_CONE. The decision is UNRESOLVED-SENSITIVE, so nothing installs."""
    with _private_brain() as (brain, _):
        a = _bind_capped(brain)
        w, n = _w(a), len(_sources())
        real, seen = cc.cone_core, []

        def flip(**kw):
            r = real(**kw)
            if kw.get("t_shift") is not None:
                seen.append((kw["t_shift"], r["kind"]))
                if kw["t_shift"] == (1, "rel1e-9"):
                    return {**r, "kind": "CAPACITY_IN_BAND"}
            return r

        monkeypatch.setattr(cc, "cone_core", flip)
        with pytest.raises(PosedRefused, match="CONSOLIDATE_SENSITIVE"):
            brain.consolidate_posed(TWIN, night=1)
        _unchanged(brain, TWIN, w, n)
        psp_ulp = [k for (ts, k) in seen if ts == (0, "ulp")]  # base + psp+/- at one ulp
        assert psp_ulp and set(psp_ulp) == {"SEPARABLE_IN_CONE"}


def test_2_a_margin_below_t_never_installs(monkeypatch):
    with _private_brain() as (brain, _):
        a = _bind_capped(brain)
        w, n = _w(a), len(_sources())
        _plant_diag(monkeypatch, "SEPARABLE_IN_CONE", weights=_w_of, margin=0.5 * _d1())
        with pytest.raises(PosedRefused, match="CONSOLIDATE_MARGIN"):
            brain.consolidate_posed(TWIN, night=1)
        _unchanged(brain, TWIN, w, n)


def _w_of(learner):
    return [list(n.w) for n in learner.neurons]


def test_10_an_over_band_separator_is_refused_by_name_never_clipped(monkeypatch):
    with _private_brain() as (brain, _):
        a = _bind_capped(brain)
        w, n = _w(a), len(_sources())

        def over(learner):
            rows = _w_of(learner)
            rows[0][0] = 4.5
            return rows

        _plant_diag(monkeypatch, "SEPARABLE_IN_CONE", weights=over)
        with pytest.raises(PosedRefused, match="INSTALL_OUT_OF_BAND"):
            brain.consolidate_posed(TWIN, night=1)
        _unchanged(brain, TWIN, w, n)


def test_2_a_solved_reader_never_installs():
    with _private_brain() as (brain, _):
        _bind_capped(brain)
        brain._g9_apply_source({"op": "solved", "problem_id": TWIN})
        with pytest.raises(PosedRefused, match="CONSOLIDATE_SOLVED"):
            brain.consolidate_posed(TWIN, night=1)


def test_2_a_reader_below_its_cap_never_installs():
    with _private_brain() as (brain, _):
        real = brain.bind_part_d_reader

        def marked(f):
            e = _extra(f, rule=posed_problem.READER_TEACH_RULE)
            e["teach_cap"] = CAP
            return real({**f, **e})

        brain.bind_part_d_reader = marked
        try:
            _bind(brain, problem_id=TWIN, origin="constructed", arm="RSTDP_D")
        finally:
            del brain.bind_part_d_reader
        with pytest.raises(PosedRefused, match="CONSOLIDATE_BELOW_CAP"):
            brain.consolidate_posed(TWIN, night=1)


def test_2_a_reader_without_a_teach_cap_never_installs():
    with _private_brain() as (brain, _):
        _bind(brain, problem_id=TWIN, origin="constructed", arm="RSTDP_D")
        with pytest.raises(PosedRefused, match="CONSOLIDATE_BELOW_CAP"):
            brain.consolidate_posed(TWIN, night=1)


def test_2_a_composite_never_installs():
    from test_g10_alpha_route import PARTS, _q_factory

    with _private_brain() as (brain, _):
        _bind(brain, problem_id=PARTS[0], first=0, origin="constructed")
        _bind(brain, problem_id=PARTS[1], first=10, origin="constructed")
        brain.bind_part_d_reader(_q_factory(brain))
        with pytest.raises(PosedRefused, match="CONSOLIDATE_COMPOSITE"):
            brain.consolidate_posed("c1d", night=1)


# ---- 11. confirm before stamp: the installed read must be 8/8 ahead, else refused + rolled back --
def test_11_an_install_whose_held_read_is_not_ahead_is_refused_and_rolled_back(monkeypatch):
    with _private_brain() as (brain, _):
        a = _bind_capped(brain)
        w, n = _w(a), len(_sources())
        before = copy.deepcopy(a.state_dict())  # build fix: snapshot() holds the pool object
        zeros = lambda learner: [[0.0] * learner.n_in for _ in learner.neurons]  # noqa: E731
        _plant_diag(monkeypatch, "SEPARABLE_IN_CONE", weights=zeros)
        with pytest.raises(PosedRefused, match="INSTALL_NOT_CONFIRMED"):
            brain.consolidate_posed(TWIN, night=1)
        _unchanged(brain, TWIN, w, n)
        assert brain._g9_actors[TWIN].state_dict() == before


# ---- 3 + 4. the staged guards ----------------------------------------------------------------
def test_3_a_planted_change_to_another_actors_held_output_refuses(monkeypatch):
    with _private_brain() as (brain, _):
        _bind(brain, problem_id=XOR, origin="constructed", first=20)
        a = _bind_capped(brain)
        w, n = _w(a), len(_sources())
        real = type(brain).held_output_record

        def moved(self, pid, actors=None):  # planted: xor's record moves once TWIN is installed
            rec = real(self, pid, actors)
            if pid == XOR and actors is not None and _w(actors[TWIN]) != w:
                rec = {**rec, "digest": "planted"}
            return rec

        monkeypatch.setattr(type(brain), "held_output_record", moved)
        with pytest.raises(PosedRefused, match="CONSOLIDATE_GUARD_OTHERS"):
            brain.consolidate_posed(TWIN, night=1)
        _unchanged(brain, TWIN, w, n)


def test_4_a_planted_composite_probe_change_refuses(monkeypatch):
    from test_g10_alpha_route import _q_factory

    with _private_brain() as (brain, _):
        _bind(brain, problem_id=XOR, first=0, origin="constructed")
        a = _bind_capped(brain, key=False, first=10)
        brain.bind_part_d_reader(_q_factory(brain))
        w, n = _w(a), len(_sources())

        def probe(self, pid, copies):  # planted: the probe moves once TWIN is installed
            return ["GOAL"] if TWIN in copies and _w(copies[TWIN]) != w else ["GREET"]

        monkeypatch.setattr(type(brain), "_g9_composite_probe", probe)
        with pytest.raises(PosedRefused, match="CONSOLIDATE_GUARD_PROBE"):
            brain.consolidate_posed(TWIN, night=1)
        _unchanged(brain, TWIN, w, n)


def test_b_the_guards_never_write_the_live_actor(monkeypatch):
    """B 22:11Z MEDIUM: the guards are judged on a staged copy; every read the guards make sees the
    live reader at its pre-install weights, until the row is written."""
    with _private_brain() as (brain, _):
        a = _bind_capped(brain)
        w = _w(a)
        real, live = type(brain).held_output_record, []

        def spy(self, pid, actors=None):
            live.append(_w(self._g9_actors[TWIN]))
            return real(self, pid, actors)

        monkeypatch.setattr(type(brain), "held_output_record", spy)
        row = brain.consolidate_posed(TWIN, night=1)
        assert live and all(x == w for x in live)
        assert _w(brain._g9_actors[TWIN]) == row["rows"] != w


def test_b_a_staged_copy_that_reads_differently_before_any_change_refuses(monkeypatch):
    """Dev-gate finding (2026-12-07): the guard is sound only if the staged copy, unchanged, reads
    as the live actors do. A planted difference on the staged registry alone refuses by name."""
    with _private_brain() as (brain, _):
        _bind(brain, problem_id=XOR, origin="constructed", first=20)
        a = _bind_capped(brain)
        w, n = _w(a), len(_sources())
        real = type(brain).held_output_record

        def staged_differs(self, pid, actors=None):
            rec = real(self, pid, actors)
            return rec if actors is None or pid != XOR else {**rec, "digest": "copy artefact"}

        monkeypatch.setattr(type(brain), "held_output_record", staged_differs)
        with pytest.raises(PosedRefused, match="CONSOLIDATE_GUARD_UNSOUND"):
            brain.consolidate_posed(TWIN, night=1)
        _unchanged(brain, TWIN, w, n)


def test_a_an_install_that_moves_a_dependent_composite_is_refused_by_the_others_guard():
    """A 00:05Z (1): dependents read through the STAGED P. A composite over (ii.xor, ii.twin). The
    install on ii.twin is real (twin's held answers go GOAL GOAL GOAL GOAL -> GOAL GREET GREET
    GOAL). The composite's own held read is PLANTED as a join of its delivered part answers (the
    fixture composite's unit reads nothing, as in the part-change reds), so its held_out moves only
    if `held_output_record(c, staged)` delivers staged twin's answers. GUARD_OTHERS refuses."""
    from test_g10_alpha_route import Q, _q_factory

    with _private_brain() as (brain, _):
        _bind(brain, problem_id=XOR, first=0, origin="constructed")
        a = _bind_capped(brain, key=False, first=10)
        brain.bind_part_d_reader(_q_factory(brain))
        q = brain._g9_actors[Q]
        real = q.read_held

        def joined(turns, parts=None, **kw):
            real(turns, parts=parts, **kw)  # the capture seam still records drives
            return "+".join(parts)

        q.read_held = joined
        before = brain.held_output_record(Q)
        w, n = _w(a), len(_sources())
        with pytest.raises(PosedRefused, match="CONSOLIDATE_GUARD_OTHERS"):
            brain.consolidate_posed(TWIN, night=1)
        _unchanged(brain, TWIN, w, n)
        assert brain.held_output_record(Q) == before


def test_b_codec_copies_of_unplanted_really_taught_and_solved_actors_read_byte_equal():
    """B 00:05Z HIGH (i): on a port Brain, codec copies (the guard's `_g9_copy_slice`) of a really
    taught and solved ii.xor, a solved ii.twin and a solved composite read held_out byte-equal to
    the live actors, staged one at a time and all together. Nothing planted."""
    from test_g10_composite_port import Q, _bind_q, _quiet_parts
    from test_multi_problem_port_2b import _port_brain
    from test_multi_problem_port_2di import _teach

    with _port_brain() as (brain, _):
        a, _b = _quiet_parts(brain)
        _teach(brain, a)
        _bind_q(brain, w_target=0.9)
        for pid in (XOR, TWIN, Q):
            brain._g9_apply_source({"op": "solved", "problem_id": pid})
        assert "composite_solved" in brain._g9_actors[Q].factory
        live = {p: brain.held_output_record(p)["digest"] for p in brain._g9_actors}
        copies, _ = brain._g9_copy_slice(brain._g9_slice_pids(Q))
        assert set(copies) == {XOR, TWIN, Q}
        staged_all = {**brain._g9_actors, **copies}
        assert {p: brain.held_output_record(p, staged_all)["digest"] for p in live} == live
        for one in copies:
            staged = {**brain._g9_actors, one: copies[one]}
            assert {p: brain.held_output_record(p, staged)["digest"] for p in live} == live


# ---- 5 + F1. journal, replay never re-solves, crash safety ----------------------------------
def _restart(brain):
    from snn_data_lake.engine.brain import make_brain

    brain._r2_close("constructed_crash", RuntimeError("before checkpoint"))
    _close_for_restart(brain)
    return make_brain(seed=0, persist=True)


def _never_solve(monkeypatch):
    def boom(*a, **k):
        raise AssertionError("replay re-solved the certificate")

    monkeypatch.setattr(cc, "diagnose_posed", boom)


def test_5_replay_applies_the_recorded_rows_byte_equal_and_never_re_solves(monkeypatch):
    with _private_brain() as (brain, _):
        _bind_capped(brain)
        assert brain._flush_interaction_learner()  # the checkpoint is BEFORE the install
        row = brain.consolidate_posed(TWIN, night=1)
        _never_solve(monkeypatch)
        again = _restart(brain)
        try:
            assert again._r2_fault is None
            assert _w(again._g9_actors[TWIN]) == row["rows"]
            assert again._g9_actors[TWIN].factory["installed"]["night"] == 1
        finally:
            again.close()
            del again
            gc.collect()


def test_5_a_checkpoint_after_the_install_restores_the_installed_reader():
    """Dev-gate finding (2026-12-07): the carrier's factory holds `installed`, and every restore
    re-checks the bind factory; a checkpoint written after an install must restore."""
    with _private_brain() as (brain, _):
        _bind_capped(brain)
        row = brain.consolidate_posed(TWIN, night=1)
        assert brain._flush_interaction_learner()  # the checkpoint is AFTER the install
        again = _restart(brain)
        try:
            assert again._r2_fault is None and again._g9_refused == {}
            a = again._g9_actors[TWIN]
            assert _w(a) == row["rows"] and a.factory["installed"]["night"] == 1
            copies, _ = again._g9_copy_slice((TWIN,))  # the trial fork's codec copy round-trips
            assert copies[TWIN].factory["installed"] == a.factory["installed"]
        finally:
            again.close()
            del again
            gc.collect()


@pytest.mark.parametrize("mark", posed_problem.POST_BIND_MARKS)
def test_b_a_bind_row_carrying_a_post_bind_mark_is_refused(mark):
    """B 23:19Z LOW: the marks arrive only through their own rows; a live or replayed bind row
    carrying one is refused by posed_source (the bind check reads the plain factory field set)."""
    with _private_brain() as (brain, _):
        a = _bind_capped(brain)
        factory = {**a.factory, mark: {"planted": True}}
        with pytest.raises(PosedRefused, match="factory fields"):
            posed_problem.posed_source({"op": "bind", "problem_id": TWIN, "factory": factory})
        with pytest.raises(PosedRefused, match="factory fields"):
            brain._g9_apply_source({"op": "bind", "problem_id": "ii.xor", "factory": factory})


def test_5_an_older_build_refuses_the_consolidate_row():
    from test_posed_reader_rule import _older

    with _private_brain() as (brain, _):
        _bind_capped(brain)
        row = brain.consolidate_posed(TWIN, night=1)
        old = _older(OLD, "src/snn_data_lake/readout/posed_problem.py")
        with pytest.raises(old.PosedRefused, match="unknown typed posed operation"):
            old.posed_source(row)


def test_f1_a_crash_before_the_append_leaves_nothing(monkeypatch):
    with _private_brain() as (brain, _):
        a = _bind_capped(brain)
        w, n = _w(a), len(_sources())

        def boom(*a, **k):
            raise RuntimeError("constructed crash before the append")

        monkeypatch.setattr(type(brain), "_append_learner_event", boom)
        with pytest.raises(RuntimeError, match="before the append"):
            brain.consolidate_posed(TWIN, night=1)
        _unchanged(brain, TWIN, w, n)


def test_f1_a_crash_after_the_row_installs_whole_on_restart_byte_equal_to_an_unkilled_twin(
    monkeypatch,
):
    with _private_brain() as (twin_brain, _):
        _bind_capped(twin_brain)
        want = twin_brain.consolidate_posed(TWIN, night=1)["rows"]
    with _private_brain() as (brain, _):
        _bind_capped(brain)
        assert brain._flush_interaction_learner()
        with monkeypatch.context() as m:

            def boom(self, value, *, event_id):
                raise RuntimeError("constructed crash after the row")

            m.setattr(posed_problem.PosedActor, "_consolidate", boom)
            with pytest.raises(RuntimeError, match="after the row"):
                brain.consolidate_posed(TWIN, night=1)
        assert brain._r2_fault is not None
        assert [s["op"] for s in _sources()].count("consolidate") == 1
        again = _restart(brain)
        try:
            assert again._r2_fault is None and _w(again._g9_actors[TWIN]) == want
        finally:
            again.close()
            del again
            gc.collect()


# ---- 6 + F3. stale; the overwritten weights and the replay position ---------------------------
def _digest(rows):
    blob = json.dumps([[float(v).hex() for v in r] for r in rows], separators=(",", ":"))
    return hashlib.sha256(blob.encode()).hexdigest()


def test_f3_the_row_records_the_overwritten_weights_digest_and_the_replay_position():
    with _private_brain() as (brain, _):
        a = _bind_capped(brain)
        w, last = _w(a), a.last_event_id
        row = brain.consolidate_posed(TWIN, night=1)
        assert row["overwritten"] == {"digest": _digest(w), "replay_position": last}
        assert posed_problem.reader_weights_digest(a.reader.learner.neurons) != _digest(w)


def test_6_a_weight_digest_mismatch_refuses_by_name():
    with _private_brain() as (brain, _):
        a = _bind_capped(brain)
        row = brain.consolidate_posed(TWIN, night=1)
    with _private_brain() as (brain, _):
        a = _bind_capped(brain)
        a.reader.learner.neurons[0].w[0] += 1e-12  # the state the row was certified on moved
        with pytest.raises(PosedRefused, match="CONSOLIDATE_STALE"):
            a.validate_effect(row)


# ---- 7. budget ----------------------------------------------------------------------------
def test_7_over_budget_stays_unsolved_and_is_counted():
    with _private_brain() as (brain, _):
        _bind_capped(brain, XOR, first=20)
        a = _bind_capped(brain)
        with pytest.raises(PosedRefused, match="CONSOLIDATE_CAPACITY_TO_GROWTH"):
            brain.consolidate_posed(XOR, night=1)  # the night's one certificate is spent
        w, n = _w(a), len(_sources())
        assert brain.consolidate_posed(TWIN, night=1) is None
        _unchanged(brain, TWIN, w, n)
        assert brain.posed_port_report()["consolidate"]["consolidate_over_budget"] == {TWIN: 1}
        assert brain.consolidate_posed(TWIN, night=2)["op"] == "consolidate"


def test_7_the_nights_budget_survives_a_restart():
    """B 22:11Z LOW: the budget counts the night's journaled installs; a restart keeps it."""
    with _private_brain() as (brain, _):
        _bind_capped(brain, XOR, first=20)
        _bind_capped(brain)
        assert brain._flush_interaction_learner()
        brain.consolidate_posed(TWIN, night=1)
        again = _restart(brain)
        try:
            assert again._g9_actors[TWIN].factory["installed"]["night"] == 1
            assert again.consolidate_posed(XOR, night=1) is None  # spent by the journaled install
            assert again.posed_port_report()["consolidate"]["consolidate_over_budget"] == {XOR: 1}
        finally:
            again.close()
            del again
            gc.collect()


# ---- 8 + F2 (A's form). label: SOLVED-INSTALLED apart from SOLVED-LEARNED -------------------
def test_8_the_solve_row_and_the_report_keep_installed_apart_from_learned():
    with _private_brain() as (brain, _):
        _bind(brain, problem_id=XOR, origin="constructed", first=20)
        _bind_capped(brain)
        brain.consolidate_posed(TWIN, night=1)
        brain._g9_apply_source({"op": "solved", "problem_id": TWIN})
        brain._g9_apply_source({"op": "solved", "problem_id": XOR})
        solves = {s["problem_id"]: s for s in _sources() if s["op"] == "solved"}
        assert solves[TWIN]["provenance"] == posed_problem.INSTALLED_PROVENANCE
        assert "provenance" not in solves[XOR]
        rep = brain.posed_port_report()
        assert rep["solved_installed"] == [TWIN] and rep["solved_learned"] == [XOR]


def test_8_an_installed_reader_takes_no_teach():
    with _private_brain() as (brain, _):
        _bind_capped(brain)
        brain.consolidate_posed(TWIN, night=1)
        a = brain._g9_actors[TWIN]
        with pytest.raises(PosedRefused, match="POSED_TEACH_CAP"):
            brain.learn_part_d_episode(TWIN, _eps(TWIN)[0], **_masks(a))


def test_8_a_second_install_on_the_same_reader_is_refused():
    with _private_brain() as (brain, _):
        _bind_capped(brain)
        brain.consolidate_posed(TWIN, night=1)
        with pytest.raises(PosedRefused, match="CONSOLIDATE_INSTALLED"):
            brain.consolidate_posed(TWIN, night=2)


# ---- 9. dormant -------------------------------------------------------------------------------
def test_9_the_live_home_refuses(monkeypatch):
    with _private_brain() as (brain, _):
        _bind_capped(brain)
        row = None
        with monkeypatch.context() as m:
            m.setattr(type(brain), "_g9_on_live_home", lambda self: True)
            with pytest.raises(PosedRefused, match="CONSOLIDATE_LIVE"):
                brain.consolidate_posed(TWIN, night=1)
        row = brain.consolidate_posed(TWIN, night=1)  # a throwaway home installs
        assert row["op"] == "consolidate"


def test_9_the_door_refuses_a_hand_made_consolidate_row_on_the_live_home(monkeypatch):
    with _private_brain() as (brain, _):
        _bind_capped(brain)
        row = brain.consolidate_posed(TWIN, night=1)
    with _private_brain() as (brain, _):
        _bind_capped(brain)
        monkeypatch.setattr(type(brain), "_g9_on_live_home", lambda self: True)
        with pytest.raises(PosedRefused, match="CONSOLIDATE_LIVE"):
            brain._g9_apply_source(row)


def test_9_a_hand_made_row_outside_consolidate_posed_is_refused():
    with _private_brain() as (brain, _):
        _bind_capped(brain)
        row = brain.consolidate_posed(TWIN, night=1)
    with _private_brain() as (brain, _):
        _bind_capped(brain)
        with pytest.raises(PosedRefused, match="CONSOLIDATE_ONE_TRANSACTION"):
            brain._g9_apply_source(row)
