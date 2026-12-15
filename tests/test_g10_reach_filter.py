"""SHARED-ADMIT REACH FILTER reds (design g10-shared-admit-REACH-FILTER-DESIGN-1207.md r1, A+B
CONFIRMED FOR BUILD 09:30Z; build order sec 9.5 step 2). The filter skips a solved actor's staged
step-3 read only when every admitted unit is silent, under the warm bound, on every text the actor's
reads present (`reach`); it is off until `Brain.enable_reach_filter()` (R-GATE, the 3.12 assertion
and R-PIN all hold), fails closed, and audits every REACH_FILTER_K-th filtered admit (canary).

Disclosed plants: `_live_true` (held items hold; as test_g10_shared_admit) and, where named, the
loud check or a solved stamp on a composite (the solve mark refuses a composite with an unsolved
part, so R-A2's state is planted on the filter's direct call)."""

import hashlib
import json
import random
import sys
from pathlib import Path

import pytest
from test_g10_shared_admit import (
    _live_true,
    _old_posed_problem,
    _plant,
    _pop,
    _unit,
    _value_and_ticket,
    _wide,
)
from test_multi_problem_port_2b import _port_brain, _sources
from test_multi_problem_port_2di import _two

from snn_data_lake.engine import brain as brain_mod
from snn_data_lake.readout import posed_problem
from snn_data_lake.readout.posed_problem import PosedRefused, units_from_rows

ROOT = Path(__file__).resolve().parents[1]


def _new(value, brain):
    from snn_data_lake.readout import _IXN_INTENTS

    held = {u.unit_id for u in brain._g9_population.units}
    return [u for u in units_from_rows(value["units"], len(_IXN_INTENTS)) if u.unit_id not in held]


def _skips(brain, value):
    solved = sorted(p for p, a in brain._g9_actors.items() if a.reader.solved is not None)
    return brain._g9_reach_skips(brain._g9_actors, value, solved)


def _on(brain):
    assert brain.enable_reach_filter() is None
    return brain


# ---- R-A: a planted reachable actor is never skipped ------------------------------------------


def test_r_a0_a_quiet_unit_skips_the_solved_actor():
    with _port_brain() as (brain, _):
        _two(brain)
        value, _ = _value_and_ticket(brain, "ii.twin", _unit(12))
        assert _skips(brain, value) == ["ii.xor"]


def test_r_a1_a_unit_loud_cold_on_a_solved_text_is_read():
    with _port_brain() as (brain, _):
        _two(brain)
        value, _ = _value_and_ticket(brain, "ii.twin", _unit(12, loud=True))
        assert _skips(brain, value) == []


def test_r_a2_a_composite_is_read_when_the_unit_is_loud_on_a_part_text_only(monkeypatch):
    from test_g10_alpha_route import PARTS, Q
    from test_g10_composite_port import _bind_q, _quiet_parts
    from test_multi_problem_port_2di import _bind_b

    from snn_data_lake.readout.taught_problems import PROBLEMS

    def texts(pid):
        (epoch,) = PROBLEMS[pid].teach_epochs(0, 1)
        return {t.text for ep in epoch for t in ep}

    with _port_brain() as (brain, _):
        _quiet_parts(brain)
        brain._g9_apply_source({"op": "solved", "problem_id": "ii.xor"})
        q = _bind_q(brain)
        _bind_b(brain, first=50, problem_id="i.S0C0")
        reach = brain._g9_reach_texts(brain._g9_actors, Q)
        assert reach >= texts(Q) | texts(PARTS[0]) | texts(PARTS[1])
        part_only = texts("ii.twin") - texts(Q)  # part texts Q's own epoch never presents
        assert part_only
        # PLANTED: Q carries a solved stamp for this direct call; the loud check fires only on a
        # text of the unsolved part ii.twin that is not one of Q's own texts
        monkeypatch.setattr(q.reader, "solved", q.reader.solved or ("planted",))
        value, _ = _value_and_ticket(brain, "i.S0C0", _unit(60))
        monkeypatch.setattr(brain_mod, "_reach_loud", lambda units, ts, bound, tau: False)
        assert Q in _skips(brain, value)  # control: silent everywhere -> Q skipped
        monkeypatch.setattr(
            brain_mod, "_reach_loud", lambda units, ts, bound, tau: bool(set(ts) & part_only)
        )
        assert Q not in _skips(brain, value)  # loud on a part text only -> Q READ


def test_r_a3_silent_cold_but_loud_under_the_warm_bound_is_read():
    with _port_brain() as (brain, _):
        _two(brain)
        value, _ = _value_and_ticket(brain, "ii.twin", _unit(12))
        for row in value["attachments"]:
            if row["target"] == 12:
                row["weight"] = 0.2  # the warm bound refuses the quiet unit at this weight
        assert not brain._g9_actors["ii.xor"].fires_on_taught(_new(value, brain))
        assert _skips(brain, value) == []


def test_r_a4_an_actor_kind_the_filter_does_not_list_is_read(monkeypatch):
    with _port_brain() as (brain, _):
        _two(brain)
        a = brain._g9_actors["ii.xor"]
        monkeypatch.setattr(a, "factory", {**a.factory, "planted_kind": True})
        value, _ = _value_and_ticket(brain, "ii.twin", _unit(12))
        assert _skips(brain, value) == []


# ---- R-B: a skipped actor keeps a byte-identical staged read (both widths) -------------------


def _audit(brain, value):
    """The full step-3 comparison for every actor the filter skips: held items and held_out.v1,
    live vs staged, byte for byte."""
    from snn_data_lake.readout.taught_problems import PROBLEMS

    skipped = _skips(brain, value)
    born = brain._g9_birth_records()
    staged, _ = brain._g9_population_admit(brain._g9_actors, value, born)
    for p in skipped:
        live = brain._g9_actors[p]
        (epoch,) = PROBLEMS[p].teach_epochs(live.factory["seed"], 1)
        eps = [[[t.text, t.role, None] for t in ep] for ep in epoch]
        assert [live.read_held(e) for e in eps] == [staged[p].read_held(e) for e in eps]
        assert brain.held_output_record(p) == brain.held_output_record(p, staged)
    return skipped


def _quiet_draw(rng, uid):
    from snn_data_lake.growth.grown_code import GrownUnit

    # quiet draws across the range up to the upper edge used by the port fixture's loud unit / 10
    w = 0.0094 if rng.random() < 0.1 else rng.uniform(0.0, 0.009)
    return GrownUnit(uid, tuple(w * rng.random() for _ in range(52)), 0.5, 12, 1, (0.0,) * 9)


@pytest.mark.parametrize(("width", "draws"), [(256, 64), (2048, 64)])  # 2,048 at 64: B 09:53Z (3)
def test_r_b_every_skipped_actor_reads_byte_identical_staged(monkeypatch, width, draws):
    if width != 256:
        _wide(monkeypatch, width)
    rng = random.Random(f"reach.r_b.{width}")
    with _port_brain() as (brain, _):
        _two(brain)
        skipped_any = 0
        for k in range(draws):
            value, _ = _value_and_ticket(brain, "ii.twin", _quiet_draw(rng, 12 + k))
            # each draw is judged alone on the same population (no admit is applied), so only
            # its own birth row joins the segment's
            ids = {10, 11, 12 + k}
            value["birth_rows"] = [r for r in value["birth_rows"] if r["unit_id"] in ids]
            skipped_any += bool(_audit(brain, value))
        assert skipped_any >= draws // 2  # the sweep really exercises skips


# ---- reach boundary (A 11:26Z): one ulp inside and one ulp outside reach --------------------


def _peak(brain, value, unit):
    """The largest left side `_reach_loud` computes for `unit` on ii.xor's reach: drive + warm bound,
    with the same float operations in the same order."""
    from snn_data_lake.growth.grown_code import _drive
    from snn_data_lake.readout import inseparable_problem as ip

    tau = brain._g9_actors["ii.xor"].reader.learner.tau
    bound = posed_problem.afferent_bound([unit], value["attachments"], tau)[unit.unit_id]
    texts = brain._g9_reach_texts(brain._g9_actors, "ii.xor")
    return max(
        _drive(unit, ip.ranks(text), tau, t) + bound
        for text in sorted(texts)
        for t in range(1, unit.window + 1)
    )


@pytest.mark.parametrize("width", [256, 2048])
def test_reach_boundary_one_ulp_inside_is_skipped_soundly_one_ulp_outside_is_read(
    monkeypatch, width
):
    """A 11:26Z, before the live enabling ask. A unit with a real drive on ii.xor's reach (weights
    0.01, not a quiet draw) gets its threshold set from its own peak M = max(drive + bound) over
    reach(ii.xor), computed with `_reach_loud`'s expression. INSIDE: threshold = nextafter(M, +inf),
    one ulp above the peak, so the unit cannot cross: ii.xor is skipped, and the skip is SOUND (the
    full step-3 audit: held items and held_out.v1 byte-identical live vs staged). OUTSIDE: threshold
    = M, so the peak meets it: ii.xor is read, because a unit's crossing rule is `>=`
    (`grown_code.latency`: drive >= threshold), the same comparison the silence bound uses
    (`PosedActor.may_fire_on_taught` and `_reach_loud`: drive + bound >= threshold); B 11:32Z."""
    import dataclasses
    import math

    from snn_data_lake.growth.grown_code import GrownUnit

    if width != 256:
        _wide(monkeypatch, width)
    with _port_brain() as (brain, _):
        _two(brain)
        probe = GrownUnit(12, (0.01,) * 52, 1.0, 12, 1, (0.0,) * 9)
        value, _ = _value_and_ticket(brain, "ii.twin", probe)
        peak = _peak(brain, value, probe)
        bound = _peak(brain, value, dataclasses.replace(probe, w_in=(0.0,) * 52))
        assert bound > 0.0 and peak - bound > 0.0  # a real drive and a real warm bound, not zeros

        inside = dataclasses.replace(probe, unit_id=13, threshold=math.nextafter(peak, math.inf))
        value, _ = _value_and_ticket(brain, "ii.twin", inside)
        value["birth_rows"] = [r for r in value["birth_rows"] if r["unit_id"] in (10, 11, 13)]
        assert _peak(brain, value, inside) == peak < inside.threshold
        assert _skips(brain, value) == ["ii.xor"]
        assert _audit(brain, value) == ["ii.xor"]  # skipped soundly

        outside = dataclasses.replace(probe, unit_id=14, threshold=peak)
        value, _ = _value_and_ticket(brain, "ii.twin", outside)
        value["birth_rows"] = [r for r in value["birth_rows"] if r["unit_id"] in (10, 11, 14)]
        assert _peak(brain, value, outside) == peak == outside.threshold
        assert _skips(brain, value) == []  # read


# ---- R-C: coverage; the reads present only reach(A); a planted channel fails the audit -------


def test_r_c_step_3_reads_present_only_texts_in_reach(monkeypatch):
    from snn_data_lake.readout import inseparable_problem as ip

    with _port_brain() as (brain, _):
        _two(brain)
        reach = brain._g9_reach_texts(brain._g9_actors, "ii.xor")
        seen, real = set(), ip.ranks

        def spy(text, *a, **k):
            seen.add(text)
            return real(text, *a, **k)

        monkeypatch.setattr(ip, "ranks", spy)
        _live_true(monkeypatch)
        value, ticket = _value_and_ticket(brain, "ii.twin", _unit(12))
        seen.clear()
        brain._g9_shared_admit_judge(value, brain._g9_birth_records())
        assert seen and seen <= reach


# ---- R-D: fail closed --------------------------------------------------------------------------


def test_r_d_an_exception_inside_the_filter_reads_every_solved_actor(monkeypatch):
    with _port_brain() as (brain, _):
        _two(brain)
        _on(brain)

        def boom(*a, **k):
            raise RuntimeError("planted filter fault")

        monkeypatch.setattr(type(brain), "_g9_reach_skips", boom)
        _live_true(monkeypatch)
        value, ticket = _value_and_ticket(brain, "ii.twin", _unit(12))
        brain._g9_apply_source(value, ticket=ticket)
        trial = _sources()[-1]["trial"]
        assert trial["judged"] == ["ii.xor"] and trial["skipped"] == []
        assert brain._g9_shared_admit_counts["reach_fail_closed_session_only"] == 1


# ---- R-E: identity with the filter off; the row names what was not read -----------------------


def test_r_e_filter_on_installs_the_same_bytes_and_names_the_skipped(monkeypatch):
    out = []
    for on in (False, True):
        with _port_brain() as (brain, _):
            _two(brain)
            if on:
                _on(brain)
            with monkeypatch.context() as m:
                _live_true(m)
                value, ticket = _value_and_ticket(brain, "ii.twin", _unit(12))
                brain._g9_apply_source(value, ticket=ticket)
            carriers = json.dumps(brain._g9_carrier_map(brain._g9_actors), sort_keys=True)
            out.append((_pop(brain), carriers, _sources()[-1]))
    (pop0, car0, row0), (pop1, car1, row1) = out
    assert pop0 == pop1 and car0 == car1
    assert "skipped" not in row0["trial"] and row0["trial"]["judged"] == ["ii.xor"]
    assert row1["trial"]["judged"] == [] and row1["trial"]["skipped"] == ["ii.xor"]
    assert {k: v for k, v in row0.items() if k != "trial"} == {
        k: v for k, v in row1.items() if k != "trial"
    }


def test_r_e_an_older_build_refuses_the_skipped_field():
    with _port_brain() as (brain, _):
        _two(brain)
        _on(brain)
        value, ticket = _value_and_ticket(brain, "ii.twin", _unit(12))
        with pytest.MonkeyPatch.context() as m:
            _live_true(m)
            brain._g9_apply_source(value, ticket=ticket)
        src = _sources()[-1]
        assert "skipped" in src["trial"] and posed_problem.posed_source(src)
        old = _old_posed_problem()  # dca7473f: no shared admit at all
        with pytest.raises(old.PosedRefused):
            old.posed_source(src)
        prior = _old_at("d9ed86ea")  # the shared-admit build: trial without `skipped`
        with pytest.raises(prior.PosedRefused, match="shared admission fields"):
            prior.posed_source(src)


def _old_at(rev):
    import subprocess
    import types

    src = subprocess.run(
        ["git", "show", f"{rev}:src/snn_data_lake/readout/posed_problem.py"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    mod = types.ModuleType("old_posed_problem_at")
    mod.__dict__["__name__"] = "snn_data_lake.readout.old_posed_problem_at"
    mod.__dict__["__package__"] = "snn_data_lake.readout"
    exec(compile(src, "old_posed_problem_at.py", "exec"), mod.__dict__)
    return mod


# ---- R-PIN, R-GATE, version: the filter turns on only where all three hold -------------------


def test_r_pin_the_held_read_path_is_pinned():
    assert brain_mod.reach_path_digest() == brain_mod.REACH_PATH_PIN


def test_r_pin_a_changed_path_function_keeps_the_filter_off(monkeypatch):
    from snn_data_lake.growth import grown_code

    def segment_psp(units, ranks, tau, t_post_g, *, afferents=None):  # a planted edit
        return [0.0 for _ in units]

    monkeypatch.setattr(grown_code, "segment_psp", segment_psp)
    with _port_brain() as (brain, _):
        assert "REACH_PATH_PIN" in brain.enable_reach_filter()
        assert brain.__dict__.get("_g9_reach") is None


def test_r_gate_names_the_restated_afferent_bound_red_and_without_it_the_filter_stays_off(
    monkeypatch,
):
    path, name = brain_mod.REACH_FILTER_GATE.split("::")
    assert f"def {name}(" in (ROOT / path).read_text()
    monkeypatch.setattr(brain_mod, "REACH_FILTER_GATE", None)
    with _port_brain() as (brain, _):
        assert "REACH_FILTER_GATE" in brain.enable_reach_filter()


def test_version_below_3_12_keeps_the_filter_off(monkeypatch):
    monkeypatch.setattr(brain_mod, "_reach_python_ok", lambda: False)
    with _port_brain() as (brain, _):
        assert "3.12" in brain.enable_reach_filter()
    assert sys.version_info >= (3, 12) and brain_mod._reach_python_ok.__name__ == "<lambda>"


def test_the_filter_is_off_by_default():
    with _port_brain() as (brain, _):
        _two(brain)
        assert brain.__dict__.get("_g9_reach") is None


# ---- canary (MEDIUM 2) -------------------------------------------------------------------------


def test_canary_mismatch_refuses_faults_turns_off_keeps_k_and_reads_retention(monkeypatch, capsys):
    """Every K-th filtered admit reads the skipped actors too. A PLANTED staged loss on a skipped
    actor (a channel the proof does not see) at the canary admit: the admit is refused, the filter
    turns off, the FAULT is named, K is unchanged, and the full retention read runs at once and
    reports a PLANTED earlier loss against the enable-time baseline."""
    with _port_brain() as (brain, _):
        _two(brain)
        live_xor = brain._g9_actors["ii.xor"]
        _on(brain)  # before any plant on the pinned path (a plant there keeps it off: R-PIN)
        _live_true(monkeypatch)
        k = brain_mod.REACH_FILTER_K
        reach = brain._g9_reach
        reach["skipping"] = k - 1  # the next skipping admit is the canary
        # PLANTED: the staged copy of ii.xor loses item 0 (the live one holds every item)
        _plant(monkeypatch, lambda actor, i: actor is live_xor or i > 0)
        # PLANTED earlier loss: the baseline holds a record the live actor no longer matches
        reach["baseline"]["ii.xor"] = {**reach["baseline"]["ii.xor"], "digest": "0" * 64}
        n = len(_sources())
        value, ticket = _value_and_ticket(brain, "ii.twin", _unit(12))
        with pytest.raises(PosedRefused, match="REACH_FILTER_UNSOUND: ii.xor"):
            brain._g9_apply_source(value, ticket=ticket)
        # no admit row; the only row written is the durable loss mark (A+B 09:53Z/09:58Z)
        assert not ticket.consumed and [s["op"] for s in _sources()[n:]] == [
            posed_problem.REACH_LOSS_OP
        ]
        assert reach["off"].startswith("REACH_FILTER_UNSOUND") and brain_mod.REACH_FILTER_K == k
        c = brain._g9_shared_admit_counts
        assert c["reach_unsound_session_only"] == 1 and c["reach_canary_session_only"] == 1
        err = capsys.readouterr().err
        assert "REACH_FILTER_UNSOUND" in err and "retention loss found: ii.xor" in err
        # off for the rest of the session: the next admit reads every solved actor
        monkeypatch.setattr(brain_mod, "_reach_loud", lambda *a: False)
        _live_true(monkeypatch)
        brain._g9_apply_source(value, ticket=ticket)
        assert _sources()[-1]["trial"]["judged"] == ["ii.xor"]


def test_canary_count_is_reported_beside_filtered_admits(monkeypatch):
    with _port_brain() as (brain, _):
        _two(brain)
        _on(brain)
        _live_true(monkeypatch)
        value, ticket = _value_and_ticket(brain, "ii.twin", _unit(12))
        brain._g9_apply_source(value, ticket=ticket)
        c = brain._g9_shared_admit_counts
        assert c["reach_skipped_session_only"] == {"ii.xor": 1}
        assert c.get("reach_canary_session_only", 0) == 0
        assert brain.reach_filter_report() == {
            "on": True,
            "off": None,
            "k": brain_mod.REACH_FILTER_K,
            "admits": 1,
            "skipping": 1,
            "canary": 0,
            "unsound": 0,
            "fail_closed": 0,
            "retention_loss": 0,
            "retention_loss_rows": 0,
        }


def test_pin_value_is_a_sha256():
    assert len(brain_mod.REACH_PATH_PIN) == len(hashlib.sha256().hexdigest())


# ---- A+B 09:53Z folds --------------------------------------------------------------------------


def test_canary_cadence_counts_only_admits_that_skip(monkeypatch):
    """A LOW: alternate skipping and non-skipping admits (a factory key the filter does not list
    makes an admit read ii.xor). Counting every admit, the skipping admits all land on odd counts
    and never meet a multiple of K; counting only skipping admits, the K-th one is the canary."""
    monkeypatch.setattr(brain_mod, "REACH_FILTER_K", 4)
    with _port_brain() as (brain, _):
        _two(brain)
        _on(brain)
        _live_true(monkeypatch)
        known = brain_mod.REACH_KNOWN_KEYS
        assert "trace" in brain._g9_actors["ii.xor"].factory
        for k in range(8):
            # odd admits: the filter does not list one of ii.xor's keys, so it reads ii.xor
            monkeypatch.setattr(
                brain_mod, "REACH_KNOWN_KEYS", known if k % 2 == 0 else known - {"trace"}
            )
            value, ticket = _value_and_ticket(brain, "ii.twin", _unit(12 + k))
            brain._g9_apply_source(value, ticket=ticket)
        report = brain.reach_filter_report()
        assert report["admits"] == 8 and report["skipping"] == 4 and report["canary"] == 1


def test_a_retention_loss_under_skipped_admits_writes_a_durable_row_named_at_the_next_boot(
    monkeypatch, capsys
):
    """A MEDIUM: a loss that earlier, committed, skipped admits caused (PLANTED: ii.xor's held
    drives move once unit 12 is in its population) is found at the canary admit against the
    actor's last full read. The canary admit refuses (FAULT), writes a durable row naming the
    actor, the items and the skipped admits since that actor's last full read, the report counts
    it, and the next boot names it."""
    from test_g10_shared_admit import _restart

    with _port_brain() as (brain, _):
        _two(brain)
        assert brain._flush_interaction_learner()
        _on(brain)
        with monkeypatch.context() as m:
            _live_true(m)
            value, ticket = _value_and_ticket(brain, "ii.twin", _unit(12))
            brain._g9_apply_source(value, ticket=ticket)
            assert _sources()[-1]["trial"]["skipped"] == ["ii.xor"]
            real = posed_problem.PosedActor.held_output

            def drifted(self, episodes, parts_list=None):  # PLANTED loss the proof did not see
                items = real(self, episodes, parts_list)
                ids = [u.unit_id for u in self.units]
                if self.factory["problem_id"] != "ii.xor" or 12 not in ids:
                    return items
                ans, drives = items[0]
                moved = (float.fromhex(drives[0]) + 1e-9).hex()
                return [[ans, [moved, *drives[1:]]], *items[1:]]

            m.setattr(posed_problem.PosedActor, "held_output", drifted)
            # the next skipping admit is the canary
            brain._g9_reach["skipping"] = brain_mod.REACH_FILTER_K - 1
            value, ticket = _value_and_ticket(brain, "ii.twin", _unit(13))
            with pytest.raises(PosedRefused, match="REACH_FILTER_UNSOUND: ii.xor"):
                brain._g9_apply_source(value, ticket=ticket)
            rows = brain._g9_reach_loss_rows()
            assert len(rows) == 1
            row = rows[0]
            assert row["problem_id"] == "ii.xor" and row["items"] == "drives"
            assert [a["units"] for a in row["admits_since_last_full_read"]] == [[12]]
            assert brain.reach_filter_report()["retention_loss"] == 1
            assert "retention loss found: ii.xor" in capsys.readouterr().err
        again = _restart(brain)
        try:
            err = capsys.readouterr().err
            assert "REACH_RETENTION_LOSS on the lake: ii.xor" in err
            assert again.reach_filter_report() == {"on": False, "retention_loss_rows": 1}
        finally:
            again.close()


# ---- A+B 09:58Z: durability at the fault, and the one-way door ---------------------------------


def _loss_fault(brain, monkeypatch, after):
    """Enable, one skipped admit (unit 12), then a PLANTED drift on ii.xor and the canary admit
    (unit 13), which FAULTs and writes the loss mark. `after(brain)` runs at once after the fault,
    with the plants still on and nothing closed or flushed."""
    _on(brain)
    with monkeypatch.context() as m:
        _live_true(m)
        value, ticket = _value_and_ticket(brain, "ii.twin", _unit(12))
        brain._g9_apply_source(value, ticket=ticket)
        real = posed_problem.PosedActor.held_output

        def drifted(self, episodes, parts_list=None):
            items = real(self, episodes, parts_list)
            ids = [u.unit_id for u in self.units]
            if self.factory["problem_id"] != "ii.xor" or 12 not in ids:
                return items
            ans, drives = items[0]
            moved = (float.fromhex(drives[0]) + 1e-9).hex()
            return [[ans, [moved, *drives[1:]]], *items[1:]]

        m.setattr(posed_problem.PosedActor, "held_output", drifted)
        brain._g9_reach["skipping"] = brain_mod.REACH_FILTER_K - 1
        value, ticket = _value_and_ticket(brain, "ii.twin", _unit(13))
        with pytest.raises(PosedRefused, match="REACH_FILTER_UNSOUND"):
            brain._g9_apply_source(value, ticket=ticket)
        return after(brain)


def test_the_loss_mark_is_durable_at_the_fault_kill_style(monkeypatch, tmp_path):
    """09:58Z (1): the home's bytes are copied the instant the fault returns, as a crash would leave
    them (no close, no flush, no context exit); a brain booted on that copy names the mark."""
    import shutil

    from snn_data_lake.engine.brain import make_brain

    with _port_brain() as (brain, private):
        _two(brain)
        crash = tmp_path / "crash_home"
        _loss_fault(brain, monkeypatch, lambda b: shutil.copytree(private, crash))
    with monkeypatch.context() as m:
        m.setenv("NORD_HOME", str(crash))
        booted = make_brain(seed=0, persist=True, multi_problem_port=True)
        try:
            rows = booted._g9_reach_loss_rows()
            assert [r["problem_id"] for r in rows] == ["ii.xor"]
            assert rows[0]["admits_since_last_full_read"][0]["units"] == [12]
            assert booted.reach_filter_report()["retention_loss_rows"] == 1
        finally:
            booted.close()


def test_an_older_build_refuses_the_loss_mark_never_skips_it(monkeypatch):
    """09:58Z (2): the mark is a posed journal row; replay checks every posed row through
    posed_source (`_g9_replay_event`: "noncanonical persisted posed source"), and the build before
    the mark (d45d9cc3) refuses its op, so an older boot refuses the lake rather than hide it."""
    with _port_brain() as (brain, _):
        _two(brain)
        _loss_fault(brain, monkeypatch, lambda b: None)
        mark = [s for s in _sources() if s["op"] == posed_problem.REACH_LOSS_OP]
        assert len(mark) == 1 and posed_problem.posed_source(mark[0])
        prior = _old_at("d45d9cc3")
        with pytest.raises(prior.PosedRefused, match="unknown typed posed operation"):
            prior.posed_source(mark[0])
        with pytest.raises(PosedRefused, match="written by its FAULT only"):
            brain._g9_apply_source(mark[0])


# ---- A 22:45Z: no filter on a scoped (a2) population until R-B covers one ----------------------


def test_enable_refuses_while_any_scoped_unit_exists(monkeypatch):
    """A 22:45Z fold (B the same). R-B has no scoped-population variant yet, so
    `enable_reach_filter` refuses by name while the population holds any a2 (scoped) unit; the
    refusal drops once R-B scoped passes (owed)."""
    from test_unit_source_scoped_admit import COL, _scoped_value

    with _port_brain() as (brain, _):
        _two(brain)
        with monkeypatch.context() as m:  # the held plant ends before enable (R-PIN reads sources)
            _live_true(m)
            value, ticket = _scoped_value(brain, "ii.twin", _unit(12, loud=True), COL)
            brain._g9_apply_source(value, ticket=ticket)
        assert brain._g9_population.scopes == {12: ("ii.twin",)}
        why = brain.enable_reach_filter()
        assert why.startswith("REACH_FILTER_SCOPED") and "[12]" in why
        assert brain.reach_filter_report()["on"] is False


def test_a_filter_on_before_the_first_scoped_admit_skips_nothing_from_then_on(monkeypatch):
    """A 22:45Z fold, the other door: a filter enabled on an unscoped population skips nothing for
    a scoped admit (every solved actor is read; counted), nor for any admit after it while the
    population holds a scoped unit."""
    from test_unit_source_scoped_admit import COL, _scoped_value

    with _port_brain() as (brain, _):
        _two(brain)
        _on(brain)
        value, ticket = _scoped_value(brain, "ii.twin", _unit(12), COL)
        assert _skips(brain, value) == []
        counts = brain.__dict__["_g9_shared_admit_counts"]
        assert counts["reach_scoped_read_all_session_only"] == 1
        with monkeypatch.context() as m:
            _live_true(m)
            brain._g9_apply_source(value, ticket=ticket)
        assert brain._g9_population.scopes == {12: ("ii.twin",)}
        quiet, _ = _value_and_ticket(brain, "ii.twin", _unit(13))
        quiet["birth_rows"] = [r for r in quiet["birth_rows"] if r["unit_id"] in (10, 11, 12, 13)]
        assert not any("scope" in r for r in quiet["birth_rows"] if r["unit_id"] == 13)
        assert _skips(brain, quiet) == []  # an unscoped admit onto a scoped population
        assert counts["reach_scoped_read_all_session_only"] == 3  # the direct call, the apply, this
