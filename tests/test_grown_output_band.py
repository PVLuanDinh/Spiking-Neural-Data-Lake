"""Grown output band (DESIGN grown-output-band-DESIGN-1206.md r1 under specs/022 evidence,
A+B settled at 0bb839c2): the ratchet clip on grown units' label outputs, the per-population
`out_band` switch, and G3's report-only `band_margin`. Fixtures only (seed 9900, C16's control
seed); nothing here builds a live Brain on a lake or turns the bound on anywhere live."""

import itertools

import pytest

from snn_data_lake.growth import capacity_certificate as cc
from snn_data_lake.growth.grown_code import clip_to_sign, label_band
from snn_data_lake.instruments import growth_campaign as gc
from snn_data_lake.readout import taught_problems as tp
from snn_data_lake.readout.interaction_learning import text_features

SEED = 9900
GRID_W = [-72.0, -5.0, -4.0, -3.9, -1.0, -0.0, 0.0, 0.5, 3.9, 4.0, 4.1, 17.0, 72.0]
GRID_D = [-80.0, -10.0, -4.0, -0.3, 0.0, 0.3, 2.0, 4.0, 10.0, 80.0]


def test_r_band_ratchet_property_over_a_grid():
    """R-BAND-RATCHET (2.1, section 5): exhaustive over (w_old, delta, sign, w_max). Sign kept;
    |w_new| <= max(w_max, |w_old|); the move is never larger than today's rule's move."""
    for w_old, delta, sign, w_max in itertools.product(GRID_W, GRID_D, (1, -1), (0.5, 4.0, 46.0)):
        if sign * w_old < 0:  # a stored output always carries its unit's sign (Dale, C17)
            continue
        today = clip_to_sign([w_old + delta], sign)[0]
        new = clip_to_sign([w_old + delta], sign, band=w_max, prior=[w_old])[0]
        assert sign * new >= 0, (w_old, delta, sign, w_max)
        assert abs(new) <= max(w_max, abs(w_old)) + 0.0, (w_old, delta, sign, w_max)
        assert abs(new - w_old) <= abs(today - w_old), (w_old, delta, sign, w_max)
        if abs(today) <= w_max:  # inside the band the bound is today's rule exactly
            assert new == today


def test_r_band_ratchet_none_is_todays_rule_and_a_bad_prior_is_refused():
    w = [0.0, 3.0, 50.0, -1.0]
    assert clip_to_sign(w, 1) == [0.0, 3.0, 50.0, 0.0]
    assert clip_to_sign(w, 1, band=None, prior=None) == clip_to_sign(w, 1)
    assert clip_to_sign([50.0], 1, band=4.0, prior=[72.0]) == [50.0]  # above band: may shrink
    assert clip_to_sign([80.0], 1, band=4.0, prior=[72.0]) == [72.0]  # ...never grows
    assert clip_to_sign([9.0], 1, band=4.0, prior=[1.0]) == [4.0]
    with pytest.raises(ValueError, match="prior output"):
        clip_to_sign([1.0], 1, band=4.0, prior=[float("nan")])
    with pytest.raises(ValueError):
        clip_to_sign([1.0, 2.0], 1, band=4.0, prior=[0.0])  # one prior per synapse


def _arm():
    return gc.ArmLearner(tp.canonical_incumbent(SEED), tp.PROBLEMS["c1d"], SEED)


def test_r_band_one_constant_the_accessor_equals_stack_basis_w_max():
    """R-BAND-ONE-CONSTANT (first half): label_band == stack_basis's log["w_max"]."""
    learner = _arm().learner
    learner.interact(text_features("hello there", learner.n_in), learner.responses[0])
    basis, log = cc.stack_basis(learner)
    assert basis is not None, log
    assert label_band(learner) == log["w_max"] is not None
    assert label_band(learner) == learner.stack._cons._w_max


def test_r_band_no_band_without_a_stack_or_consolidation():
    """R-BAND-NO-BAND (accessor half): no stack, or a stack with no consolidation -> None."""
    learner = _arm().learner
    learner.stack._cons = None
    assert label_band(learner) is None
    learner.stack = None
    assert label_band(learner) is None


def _deposit_run(band, *, stack_off=False):
    """Five rounds of real teaching on C16's control arm with a planted grown context: unit 0 at
    3.9 (inside the band), unit 1 at 72.0 (over it, written before the bound existed). The deposit
    goes through the REAL route: interact -> _deposit -> chat_grown_deposit."""
    from snn_data_lake.growth.grown_code import GrownUnit
    from snn_data_lake.readout.posed_problem import unit_rows

    arm = _arm()
    learner = arm.learner
    if stack_off:
        learner.stack = None
    units = (
        GrownUnit(0, (0.1,) * 52, 0.5, 12, 1, (3.9,) * 9),
        GrownUnit(1, (0.1,) * 52, 0.5, 12, 1, (72.0,) * 9),
    )
    ctx = {
        "problem_id": "c1d",
        "units": unit_rows(units),
        "afferents": [[0, []], [1, []]],
        "t_post_g": 15.0,
        "out_eligible": [[True] * 9, [True] * 9],
    }
    if band:
        ctx["out_band"] = True
    learner._g9_context = ctx
    seen = []
    for _ in range(5):
        for text, label in zip(arm.texts, arm.labels, strict=True):
            learner.interact(text_features(text, learner.n_in), label)
            seen.append([list(u["out"]) for u in learner._g9_context["units"]])
    return seen


def test_r_band_ratchet_on_the_real_deposit_path():
    """ON: unit 0 never leaves [0, 4.0]; unit 1 (72.0) never grows. Control: OFF, the same fixture
    takes unit 0 above 4.0 and unit 1 above 72.0, so the fixture exercises the bound."""
    on, off = _deposit_run(True), _deposit_run(False)
    assert all(0.0 <= w <= 4.0 for step in on for w in step[0])
    assert all(0.0 <= w <= 72.0 for step in on for w in step[1])
    assert max(w for step in off for w in step[0]) > 4.0
    assert max(w for step in off for w in step[1]) > 72.0
    for before, after in zip(on, on[1:], strict=False):  # the ratchet: a synapse's cap never rises
        assert all(abs(b) <= max(4.0, abs(a)) for a, b in zip(before[1], after[1], strict=True))


def test_r_band_no_band_stack_off_on_behaves_as_off():
    """R-BAND-NO-BAND (deposit half): with no stack (no band), ON equals OFF byte for byte."""
    assert _deposit_run(True, stack_off=True) == _deposit_run(False, stack_off=True)


def test_r_band_off_context_key_exists_only_when_on_and_is_typed():
    from snn_data_lake.growth.grown_code import GrownUnit
    from snn_data_lake.readout.posed_problem import PosedRefused, chat_grown_drives, unit_rows

    learner = _arm().learner

    ctx = {
        "problem_id": "c1d",
        "units": unit_rows((GrownUnit(0, (0.1,) * 52, 0.5, 12, 1, (0.0,) * 9),)),
        "afferents": [[0, []]],
        "t_post_g": 15.0,
        "out_eligible": [[True] * 9],
        "out_band": False,  # OFF is the ABSENT key, never a False value
    }
    learner._g9_context = ctx
    with pytest.raises(PosedRefused, match="typed Brain chat52"):
        chat_grown_drives(learner, learner.encode(text_features("hello", 52)))


def _banded(brain, monkeypatch):
    """Binds on this Brain carry `out_band: True` in the factory (the bound ON for that actor)."""
    real = brain.bind_part_d_reader
    monkeypatch.setattr(brain, "bind_part_d_reader", lambda f: real({**f, "out_band": True}))


def _older_build(sha="d07ff07b"):
    """The posed module as it stood BEFORE the band (PR 23 d07ff07b): a real older-build reader."""
    import importlib.util
    import subprocess
    import sys
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    src = subprocess.run(
        ["git", "show", f"{sha}:src/snn_data_lake/readout/posed_problem.py"],
        cwd=root,
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    spec = importlib.util.spec_from_loader("_posed_before_band", loader=None)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    exec(compile(src, "posed_problem@" + sha, "exec"), mod.__dict__)
    return mod


def test_r_band_door_an_older_build_refuses_bound_on_carriers_and_reads_bound_off_ones(
    monkeypatch,
):
    """R-BAND-DOOR (B HIGH 2): today's code before the band refuses a bound-ON factory (bind row,
    actor carrier) and a bound-ON population carrier; bound-OFF carriers it still reads."""
    from test_g9_posed_actor import _bind
    from test_r2_replay_hydration import _private_brain

    old = _older_build()
    with _private_brain() as (brain, _):
        _banded(brain, monkeypatch)
        _, factory, actor = _bind(brain)
        assert actor.population.out_band is True and actor.factory["out_band"] is True
        on_pop = actor.population.state()
        assert on_pop["schema"] == "g9.posed.population.v2" and on_pop["out_band"] is True
        # DATED (2026-12-06, eligibility row r1): the trace marker is stripped so this red pins the
        # band door alone (the trace door has its own red, R-TRACE-DOOR)
        bare = {k: v for k, v in actor.factory.items() if k != "trace"}
        with pytest.raises(old.PosedRefused, match="factory fields"):
            old.posed_source({"op": "bind", "problem_id": "ii.xor", "factory": bare})
        with pytest.raises(old.PosedRefused, match="complete population carrier"):
            old.GrownPopulation.from_state(on_pop)
    with _private_brain() as (brain, _):
        _, factory, actor = _bind(brain)
        assert "out_band" not in actor.factory and actor.population.out_band is False
        off_pop = actor.population.state()
        assert off_pop["schema"] == "g9.posed.population.v1" and "out_band" not in off_pop
        bare = {k: v for k, v in actor.factory.items() if k != "trace"}
        old.posed_source({"op": "bind", "problem_id": "ii.xor", "factory": bare})
        assert old.GrownPopulation.from_state(off_pop).state() == off_pop


def test_r_band_door_out_band_is_fixed_once_the_population_holds_units(monkeypatch):
    """Immutability: no route changes `out_band` after bind (bind precedes the first deposit);
    a restore-in-place onto the other value is refused too. A False value in a factory or a
    population carrier is refused (OFF is the absent key)."""
    from test_g9_posed_actor import _bind
    from test_r2_replay_hydration import _private_brain

    from snn_data_lake.readout.posed_problem import GrownPopulation, PosedRefused, posed_source

    with _private_brain() as (brain, _):
        _banded(brain, monkeypatch)
        _, _, actor = _bind(brain)
        pop = actor.population
        with pytest.raises(PosedRefused, match="out_band is fixed"):
            pop.out_band = False
        pop.out_band = True  # the same value is not a change
        off = pop.state()
        off.pop("out_band")
        off["schema"] = "g9.posed.population.v1"
        with pytest.raises(PosedRefused, match="out_band is fixed per population"):
            pop.restore_in_place(off)
        bad = {**actor.factory, "out_band": False}
        with pytest.raises(PosedRefused, match="out_band: present only as True"):
            posed_source({"op": "bind", "problem_id": "ii.xor", "factory": bad})
        planted = {**pop.state(), "out_band": False}
        with pytest.raises(PosedRefused, match="complete population carrier"):
            GrownPopulation.from_state(planted)


def test_r_band_no_retro_over_band_outputs_restore_byte_equal_and_read_unchanged(monkeypatch):
    """R-BAND-NO-RETRO: a bound-ON actor whose units hold outputs at 72.0 restores byte-equal (no
    band check on restore), and its chat drives are unchanged until a deposit lands."""
    import copy

    from test_g9_posed_actor import _bind
    from test_r2_replay_hydration import _private_brain

    from snn_data_lake.growth.grown_code import GrownUnit
    from snn_data_lake.readout import inseparable_problem as ip
    from snn_data_lake.readout.posed_problem import (
        GrownPopulation,
        PosedActor,
        actor_context,
        chat_grown_drives,
    )

    population = tuple(
        GrownUnit(i, (0.1,) * 52, 0.5, 12, -1 if i == 1 else 1, (72.0 * (-1 if i == 1 else 1),) * 9)
        for i in range(2)
    )
    with _private_brain() as (brain, _):
        _banded(brain, monkeypatch)
        _, _, actor = _bind(brain, population=population)
        saved = actor.state_dict()
        restored = PosedActor.restore(
            copy.deepcopy(saved), brain._g9_birth_records(), brain._reservoir_of
        )
        assert restored.state_dict() == saved
        assert restored.population.out_band is True
        pop = GrownPopulation.from_state(copy.deepcopy(actor.population.state()))
        assert pop.state() == actor.population.state()
        assert [abs(w) for u in restored.units for w in u.out] == [72.0] * 18
        ixn = brain.brain._ixn
        code = ip.ranks("hello there")
        ixn._g9_context = actor_context(actor)
        before = chat_grown_drives(ixn, code)
        ixn._g9_context = actor_context(restored)
        assert ixn._g9_context["out_band"] is True
        assert chat_grown_drives(ixn, code) == before


@pytest.mark.parametrize("first_on", [True, False])
def test_r_band_population_a_join_between_mismatched_values_is_refused_before_any_write(
    monkeypatch, first_on
):
    """R-BAND-POPULATION (B HIGH 1), both directions: the second bind's out_band differs from the
    population's, so the join is refused and the population carrier is byte-unchanged."""
    import json

    from test_g9_posed_actor import _bind, _teach
    from test_multi_problem_port_2b import _port_brain
    from test_multi_problem_port_2di import _bind_b

    with _port_brain() as (brain, _):
        real = brain.bind_part_d_reader
        if first_on:
            _banded(brain, monkeypatch)
        _, _, a = _bind(brain, n=3)
        _teach(brain, a)
        brain._g9_apply_source({"op": "solved", "problem_id": "ii.xor"})
        monkeypatch.setattr(
            brain,
            "bind_part_d_reader",
            real if first_on else (lambda f: real({**f, "out_band": True})),
        )
        before = json.dumps(a.population.state(), sort_keys=True, default=repr)
        with pytest.raises(Exception, match="one out_band per population"):
            _bind_b(brain)
        assert json.dumps(a.population.state(), sort_keys=True, default=repr) == before
        assert sorted(brain._g9_actors) == ["ii.xor"]


def test_r_band_population_a_shared_bound_on_population_bounds_every_actors_deposit(monkeypatch):
    """Both actors bound ON: one population, schema v2 carrier, every actor's context carries the
    switch, and deposits through the firing actor's (unmasked) context stay inside the ratchet.
    (On the port the published chat mask is all off, so no chat deposit lands today; this pins the
    bound for when one does. Dated line, B 2026-12-06: the first chat-mask-on use of a shared
    population re-runs this red on the real port.)"""
    import copy

    from test_multi_problem_port_2b import _port_brain
    from test_multi_problem_port_2di import _two

    from snn_data_lake.readout import inseparable_problem as ip
    from snn_data_lake.readout.posed_problem import actor_context, chat_grown_deposit

    with _port_brain() as (brain, _):
        _banded(brain, monkeypatch)
        _, a, b = _two(brain)
        assert a.population is b.population and a.population.out_band is True
        assert brain._g9_population.state()["schema"] == "g9.posed.population.v2"
        ixn = brain.brain._ixn
        code = ip.ranks("hello there")
        assert actor_context(b)["out_band"] is True  # b's units are silent here (join rule)
        ctx = actor_context(a)
        assert ctx["out_band"] is True
        ixn._g9_context = copy.deepcopy(ctx)
        for _ in range(200):
            for li in range(len(ixn.responses)):
                chat_grown_deposit(ixn, li, code, 1.0)
        assert all(abs(w) <= 4.0 for u in ixn._g9_context["units"] for w in u["out"])
        ixn._g9_context = copy.deepcopy(ctx)  # control: OFF, the same deposits leave the band
        del ixn._g9_context["out_band"]
        for _ in range(200):
            for li in range(len(ixn.responses)):
                chat_grown_deposit(ixn, li, code, 1.0)
        assert max(abs(w) for u in ixn._g9_context["units"] for w in u["out"]) > 4.0
        ixn._g9_context = None


#: R-BAND-SITES (DESIGN section 5, B MEDIUM 3 / A C3): every source site that constructs a grown
#: unit's `out=` or replaces it, keyed "module:innermost function", is BOUNDED or EXEMPT with its
#: reason. A site in neither list reds.
BAND_BOUNDED = {
    # 2026-12-06 (unit-to-answer path piece 2): the deposit BODY moved from chat_grown_deposit into
    # grown_out_deposit, which the chat deposit and an out_v1 actor's posed deposit both call
    "readout.posed_problem:grown_out_deposit": "the only post-admission deposit (ratchet clip)",
}
BAND_EXEMPT = {
    "growth.grown_code:apply_unit_row": "journal op 'out' replays RECORDED values (2.4)",
    "readout.posed_problem:units_from_rows": "restore loads RECORDED values (2.4)",
    "readout.posed_problem:restore": "out_v1 restore loads RECORDED out_table (2.4)",
    # merge of PR 45 (grown cascade): reconcile_batches now builds through unit_from_birth_row
    "growth.grown_cascade:unit_from_birth_row": "rebuilds units from RECORDED birth rows",
    "growth.grown_cascade:_unlinked": "evaluator copy without links; out copied unchanged",
    "growth.grown_cascade:fit_linked": "scratch probe unit for latency (out empty), never admitted",
    "growth.grown_cascade:_cost_population": "red 8 cost fixture population (out all zero)",
    "growth.grown_cascade:main": "module self-test",
    "instruments.g4_t2_cascade:_checked": "T2 link-only unit construction at birth (out all zero)",
    # combined engine landing 2026-12-21 (PR 116's G6 instruments)
    "instruments.g6_mask_binding:_birth_rows": (
        "copies planted units' RECORDED out into GrownUnits for G3 admission labels; never admitted"
    ),
    "instruments.g6_posed_binding:_planted_registry": (
        "self-check fixture population at birth (out all zero) on a throwaway home"
    ),
    "growth.column_batch:as_column": "Dale sign at column build (birth; out all zero)",
    "growth.grower:admit_percept": "percept unit construction at birth (out empty)",
    "growth.growth_loop:trace_train": "label-free probe unit (out empty), never admitted",
    "growth.growth_loop:source": "unit construction at birth (out all zero)",
    "instruments.growth_campaign:source": "arm-path unit construction at birth (out all zero)",
    "instruments.growth_campaign:c16_embed": "C16 control unit construction (out all zero)",
    # 2026-12-17 (PR 102, amendment (l) C16g instrument): every cell's units are built with out all
    # zero (INCAPABLE re-plants w_in only; MASKED silences); outputs are then learned under the band
    "instruments.growth_campaign:c16g_units": "C16g cell unit construction (out all zero)",
    "growth.capacity_certificate:accepted": "LP weights on a DETACHED copy (acceptance)",
    "growth.batch_reconciler:main": "module self-test",
    "growth.column_batch:main": "module self-test",
    "growth.grown_code:main": "module self-test",
    "growth.grown_feed:main": "module self-test",
    "readout.posed_problem:main": "module self-test",
    # G5 Part D D2 (2026-12-21, PR 134): instrument-only, private throwaway Brain
    "instruments.g5_part_d2:_planted": "PD-P2 planted return-path population (constructed)",
    "instruments.g5_part_d2:_bind_planted_q": "D2-PC planted Q, one-hot out by construction",
    "instruments.g5_part_d2:_bind_q": (
        "birth: out zero or born_out <= out_w_max on GREET (G10 r3.1)"
    ),
    "instruments.g5_part_d2:_bind_stub_part": "silent constructed stub part (exam CONST arm)",
    # merge into PR 44 (2026-12-06): G10 testbed instrument-only sites (no live caller)
    "instruments.capacity_family:witness": "construction proof on a scratch copy (planted)",
    "instruments.training_core_check:made_up_forward": (
        "made-up units for the forward check (out 0.0), never admitted, never deposited on"
    ),
    "instruments.g10_shared_weights:pc_units": "PC unit construction at birth (out all zero)",
    "instruments.composition_family:item_units": "rung C item witness at birth (out all zero)",
    "instruments.g10_shared_weights:install_pc": "testbed positive control, planted outputs",
    "instruments.g10_shared_weights:witness_full": "why-look A2 witness on a scratch copy",
    # G3 growth fix 2026-12-23 (PR 169, reviewer C)
    "growth.growth_loop:column_unit": "column unit construction at birth (out all zero)",
    "growth.growth_loop:unit": "memory unit construction at birth (out all zero)",
    "instruments.growth_confirm:planted_units": "the ceiling arm's units at birth (out all zero)",
    "instruments.g10_shared_weights:pr2_clip": "scales outputs by lam <= 1: never grows |out|",
    "training.many_brains:columns": "the engine's own search units at birth (out all zero)",
}


def _out_sites(sources):
    """{site key: [line, ...]} for every `replace(..., out=...)`, `GrownUnit(...)` and
    `<row>["out"] = ...` in `sources` ({module: text}), keyed by the innermost function."""
    import ast

    sites = {}

    def visit(node, module, func):
        for child in ast.iter_child_nodes(node):
            inner = (
                child.name if isinstance(child, ast.FunctionDef | ast.AsyncFunctionDef) else func
            )
            hit = False
            if isinstance(child, ast.Call):
                f = child.func
                name = f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", None)
                hit = (name == "replace" and any(k.arg == "out" for k in child.keywords)) or (
                    name == "GrownUnit"
                )
            elif isinstance(child, ast.Assign):
                hit = any(
                    isinstance(t, ast.Subscript)
                    and isinstance(t.slice, ast.Constant)
                    and t.slice.value == "out"
                    for t in child.targets
                )
            if hit:
                sites.setdefault(f"{module}:{func}", []).append(child.lineno)
            visit(child, module, inner)

    for module, text in sources.items():
        visit(ast.parse(text), module, "<module>")
    return sites


def _package_sources():
    from pathlib import Path

    import snn_data_lake

    root = Path(snn_data_lake.__file__).parent
    return {
        ".".join(p.relative_to(root).with_suffix("").parts): p.read_text(encoding="utf-8")
        for p in sorted(root.rglob("*.py"))
    }


def test_r_band_sites_every_out_write_site_is_bounded_or_exempt_with_a_reason():
    sites = _out_sites(_package_sources())
    listed = BAND_BOUNDED | BAND_EXEMPT
    assert not set(BAND_BOUNDED) & set(BAND_EXEMPT)
    assert sorted(set(sites) - set(listed)) == [], "unlisted grown out= site(s)"
    assert sorted(set(listed) - set(sites)) == [], "stale listed site(s)"
    assert all(reason for reason in listed.values())


def test_r_band_sites_a_planted_new_write_site_reds():
    planted = {
        "growth.planted": (
            "from dataclasses import replace\n"
            "def sneak(u):\n"
            "    return replace(u, out=(9.0,))\n"
            "def birth(row):\n"
            "    row['out'] = [1.0]\n"
        )
    }
    assert set(_out_sites(planted)) == {"growth.planted:sneak", "growth.planted:birth"}


def test_r_band_one_constant_no_band_literal_on_the_deposit_path():
    """R-BAND-ONE-CONSTANT (second half): the deposit reads the band only through label_band; no
    number literal other than today's 0/0.0 sits in chat_grown_deposit or the ratchet."""
    import ast
    import inspect

    from snn_data_lake.growth import grown_code
    from snn_data_lake.readout import posed_problem

    for fn in (posed_problem.chat_grown_deposit, grown_code.clip_to_sign, grown_code.label_band):
        consts = {
            n.value
            for n in ast.walk(ast.parse(inspect.getsource(fn).lstrip()))
            if isinstance(n, ast.Constant) and type(n.value) in (int, float)
        }
        assert consts <= {0}, (fn.__name__, consts)
    assert "label_band(ixn)" in inspect.getsource(posed_problem.chat_grown_deposit)


def test_the_band_p3_line_has_not_outlived_its_expiry():
    """P3 dormancy exemption (DESIGN 2.3): reason "awaiting Luan's yes for a live learning path",
    owner G3, dated 2026-12-06, expiry 2027-01-31 (A+B 2026-12-23): wired (Luan's own yes) or
    retired by then."""
    import datetime

    assert datetime.date.today() <= datetime.date(2027, 1, 31), (
        "the out_band P3 line is past 2027-01-31: wire it (Luan's yes) or retire it"
    )


# ---- row (b): band_margin (DESIGN section 3) ----


def _bm_arm(*, held=True, bias=None, stack=True):
    """C16's c1d witness (seed 9900) on the stack-ON learner. held: every label neuron held (the
    label cone is fixed at zero, so the read is about the grown outputs). bias: unit 0's GREET
    output planted at that value and made ineligible (a fixed output the others must overcome)."""
    import dataclasses

    arm = _arm()
    learner = arm.learner
    if not stack:
        learner.stack = None
    u0, u1 = gc.c16_units(arm, "WITNESS", "c1d")
    if bias is not None:
        out = [0.0] * len(learner.responses)
        out[learner.responses.index("GREET")] = bias
        u0 = dataclasses.replace(u0, out=tuple(out))
    arm._install([u0, u1])
    if held:
        learner._g9_neuron_mask = [False] * len(learner.neurons)
    if bias is not None:
        learner._g9_context["out_eligible"][0][learner.responses.index("GREET")] = False
    return arm


def _bm_diagnose(arm, module=cc, **kw):
    from snn_data_lake.readout.posed_problem import _chat_context

    aff = _chat_context(arm.learner)[2]
    return module.diagnose(
        arm.learner,
        arm.texts,
        arm.labels,
        units=arm.segment,
        afferents=aff,
        taught=(arm.texts, arm.labels),
        **kw,
    )


def _older_certificate(sha="d07ff07b"):
    import importlib.util
    import subprocess
    import sys
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    src = subprocess.run(
        ["git", "show", f"{sha}:src/snn_data_lake/growth/capacity_certificate.py"],
        cwd=root,
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    spec = importlib.util.spec_from_loader("_certificate_before_band", loader=None)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    exec(compile(src, "capacity_certificate@" + sha, "exec"), mod.__dict__)
    return mod


# [held] and [bias20] RETIRED 2026-12-06 (design 9.4): their purpose was byte identity with the
# pre-band build d07ff07b, which reads a neuron-mask hold with the cascade b free; row (ii)
# (4c23eca5) changes held reads after it on purpose, so that identity is not defined there.
FIXTURES = {
    "witness": {"held": False},
    "stack_off": {"stack": False},
    "bias20_unheld": {"bias": 20.0, "held": False},  # fold (i) (c), kept after row (ii)
}


@pytest.mark.parametrize("name", sorted(FIXTURES))
def test_r_bm_off_identical_flag_off_equals_the_build_before_and_flag_on_moves_no_result(name):
    """R-BM-OFF-IDENTICAL: flag off, the diagnosis (kind, log, separator) equals the certificate
    as it stood before the band (d07ff07b) byte for byte; flag on, the same plus log["band_margin"]
    only (the certificate's own LP and result are untouched: a separate call)."""
    import json

    def blob(d):
        sep = None if d.separator is None else (d.separator.weights, d.separator.reads)
        return json.dumps([d.kind, d.log, sep], sort_keys=True, default=repr)

    old = _bm_diagnose(_bm_arm(**FIXTURES[name]), module=_older_certificate())
    off = _bm_diagnose(_bm_arm(**FIXTURES[name]))
    on = _bm_diagnose(_bm_arm(**FIXTURES[name]), band_margin=True)
    assert "band_margin" not in off.log
    assert blob(off) == blob(old)
    assert "band_margin" in on.log
    on.log.pop("band_margin")
    assert blob(on) == blob(off)


def test_r_bm_inband_unheld_a_separator_inside_the_band_reads_positive_separable_and_usable():
    """Fold (i) (c), B: R-BM-INBAND with free label neurons (no hold): positive, separable,
    usable, no label, inside w_max 4.0."""
    from snn_data_lake.growth.grown_code import label_band

    arm = _bm_arm(held=False)
    bm = _bm_diagnose(arm, band_margin=True).log["band_margin"]
    assert bm["w_max"] == label_band(arm.learner) == 4.0 and bm["stack_w_max_equal"]
    assert bm["margin"] > 0 and bm["separable"] is True and bm["usable"] is True
    assert bm["normalised"] == bm["margin"] / (bm["w_max"] * bm["scale"])
    assert bm["over_band_current"] == bm["over_band_fixed"] == 0 and bm.get("label") is None


def test_r_bm_bounded_unheld_a_fixed_output_of_20_still_reads_a_negative_band_margin():
    """Fold (i) (c), B: R-BM-BOUNDED with free label neurons: the capped certificate reads
    SEPARABLE with box contact; band_margin negative, separable False, not usable (fixed output
    above w_max fires on an item)."""
    d = _bm_diagnose(_bm_arm(bias=20.0, held=False), band_margin=True)
    assert d.kind == "SEPARABLE" and d.log["box_contact"] is True
    bm = d.log["band_margin"]
    assert bm["margin"] < 0 and bm["normalised"] < 0 and bm["separable"] is False
    assert bm["over_band_fixed"] == 1 and bm["usable"] is False
    assert bm["label"] == "band_margin not usable: fixed outputs above w_max fire on an item"


def test_r_bm_box_contact_on_c1d_with_labels_free_is_not_binding_so_the_read_is_usable():
    """A+B fold 1 (09:01Z): the unheld witness touches the 1e4 cone box; one re-solve at 10 x the
    box gives the same margin within LP tolerance, so the contact is a non-binding vertex and the
    read is usable. margin_labels_held was deleted 2026-12-06 (A+B; row (ii), 4c23eca5)."""
    bm = _bm_diagnose(_bm_arm(held=False), band_margin=True).log["band_margin"]
    assert bm["box_contact_c"] is True and bm["box_contact_c_binding"] is False
    assert abs(bm["box10_move"]) <= cc.READER["tol"]
    assert bm["box10_move"] == bm["margin_box10"] - bm["margin"]
    assert bm["usable"] is True and "label" not in bm and bm["margin"] > 0
    assert "margin_labels_held" not in bm


def test_r_bm_a_planted_binding_box_contact_reads_not_usable(monkeypatch):
    """Planted: the cone box shrunk to 1e-2 (fixture only), so the contact BINDS: the 10 x re-solve
    moves the margin by more than LP tolerance -> "not usable: box binding", both margins logged."""
    monkeypatch.setitem(cc.READER, "box", 1e-2)
    bm = _bm_diagnose(_bm_arm(held=False), band_margin=True).log["band_margin"]
    assert bm["box_contact_c"] is True and bm["box_contact_c_binding"] is True
    assert bm["margin_box10"] - bm["margin"] > cc.READER["tol"]
    assert bm["usable"] is False and bm["label"] == "band_margin not usable: box binding"


def _two_fixed_greet(arm, value):
    """Units 0 and 2 (unit 2 = unit 0's copy, same firing) each hold a FIXED GREET output of
    `value`; unit 0's other outputs stay eligible. GOAL items need a GOAL output above 2 x value."""
    import dataclasses

    learner = arm.learner
    g = learner.responses.index("GREET")
    u0, u1 = gc.c16_units(arm, "WITNESS", "c1d")
    out = [0.0] * len(learner.responses)
    out[g] = value
    u2 = dataclasses.replace(u0, unit_id=u1.unit_id + 1, out=tuple(out))
    arm._install([dataclasses.replace(u0, out=tuple(out)), u1, u2])
    learner._g9_neuron_mask = [False] * len(learner.neurons)
    learner._g9_context["out_eligible"][0][g] = False
    learner._g9_context["out_eligible"][2] = [False] * len(learner.responses)
    return arm


def test_r_bm_no_band_stack_off_or_no_consolidation_reads_no_band_and_no_margin():
    """R-BM-NO-BAND: stack OFF -> "NO BAND"; a stack with no consolidation -> "NO BAND"; a failed
    stack premise -> the premise as the reason. No margin in any of them."""
    d = _bm_diagnose(_bm_arm(stack=False), band_margin=True)
    assert d.log["band_margin"] == {"why": "NO BAND"}
    arm = _bm_arm()
    arm.learner.stack._cons = None
    assert _bm_diagnose(arm, band_margin=True).log["band_margin"] == {"why": "NO BAND"}
    arm = _bm_arm()
    arm.learner.stack._short.floor = 0.0
    d = _bm_diagnose(arm, band_margin=True)
    assert d.log["band_margin"] == {"why": d.log["why"]} and "sign premise" in d.log["why"]


# ---- row (ii) (A+B 2026-12-06 19:52Z): a held neuron is held AT ITS CURRENT WEIGHT ----


def test_r_ii_basis_row_zero_is_the_current_weight_and_a_held_neuron_pins_to_it():
    """The pin w_k = 1 x basis[k][0] + 0 x the other rows + 0 x the cone is the current weight only
    if basis row 0 IS the current weight vector: byte-equal, every label neuron of the stacked
    fixture. The held bounds are b_k0 = 1, every other b_kj = 0. (This fixture's basis has one row
    per neuron, so here the old b in [0, 1] could only scale w; the zero rows are checked on the
    bounds alone.)"""
    learner = _bm_arm(held=False).learner
    basis, slog = cc.stack_basis(learner)
    assert slog.get("why") is None and slog["consolidation"] is True
    for k, neuron in enumerate(learner.neurons):
        assert basis[k][0].tolist() == list(neuron.w)
        assert cc._basis_bounds(basis[k], True) == [(1.0, 1.0)] + [(0.0, 0.0)] * (len(basis[k]) - 1)
        assert cc._basis_bounds(basis[k], False) == [(0.0, 1.0)] * len(basis[k])


def test_r_ii_held_neuron_separator_weight_equals_its_current_weight_and_old_bounds_move_it():
    """Stacked c1d fixture, one label neuron held at a time: the box separator's row for it equals
    the neuron's current weights exactly. The build before row (ii) (40f83977, c held, b free)
    moves every one of the nine through the cascade, so this red bites."""
    old = _older_certificate("40f83977")
    for k in range(9):
        arm = _bm_arm(held=False)
        learner = arm.learner
        learner._g9_neuron_mask = [j != k for j in range(len(learner.neurons))]
        now = _bm_diagnose(arm)
        assert now.kind == "SEPARABLE"
        assert now.separator.weights[k] == list(learner.neurons[k].w)
        before = _bm_diagnose(arm, module=old)
        assert before.kind == "SEPARABLE"
        assert before.separator.weights[k] != list(learner.neurons[k].w)


# ---- 9.4 re-plant (2026-12-06): labels held at a known row; hand LP over grown outputs only ----

H_D = 0.1  # design 9.5: d x min p over the 8 silent GREET items clears READER's margin floor


def _held_lead(d, *, fixed_greet=(), over=None):
    """Fixture H(d) (design 9.4): c1d witness, stack ON, every label neuron held at row r = 1.0
    except GREET at (1 + d) r (no cascade: one basis row). fixed_greet: per unit index, a FIXED
    GREET output (unit 2 = a copy of unit 0 with every output fixed). over: unit 0's outputs all set
    to this value (variable)."""
    import dataclasses

    arm = _arm()
    learner = arm.learner
    g = learner.responses.index("GREET")
    u0, u1 = gc.c16_units(arm, "WITNESS", "c1d")
    units = [u0, u1]
    fixed = dict(fixed_greet)
    if 2 in fixed:
        units.append(dataclasses.replace(u0, unit_id=u1.unit_id + 1))
    for i, v in fixed.items():
        out = [0.0] * len(learner.responses)
        out[g] = v
        units[i] = dataclasses.replace(units[i], out=tuple(out))
    if over is not None:
        units[0] = dataclasses.replace(units[0], out=(float(over),) * len(learner.responses))
    arm._install(units)
    for k, neuron in enumerate(learner.neurons):
        neuron.w = [1.0 + d if k == g else 1.0] * learner.n_in
    assert all(cas is None for cas in learner.stack._cons._cas)
    learner._g9_neuron_mask = [False] * len(learner.neurons)
    for i in fixed:
        learner._g9_context["out_eligible"][i][g] = False
    if 2 in fixed:
        learner._g9_context["out_eligible"][2] = [False] * len(learner.responses)
    return arm


def _hand_lp(arm, out_hi, margin_bounds):
    """Independent check (design 9.4): held labels are FIXED, so the only variables are the grown
    outputs (Dale's sign +, eligible ones in [0, out_hi], the rest at their current value) and the
    margin. Returns the maximal margin (None if infeasible)."""
    from scipy.optimize import linprog

    from snn_data_lake.growth.grown_code import segment_psp
    from snn_data_lake.readout.posed_problem import _chat_context

    learner = arm.learner
    ctx, units, aff = _chat_context(learner)
    units = sorted(units, key=lambda u: u.unit_id)
    n_lab = len(learner.responses)
    ys = [learner.responses.index(lab) for lab in arm.labels]
    drive = []
    for text in arm.texts:
        code = learner.encode(cc.text_features(text, learner.n_in))
        p = [learner._psp(learner.t_post - r) for r in code]
        drive.append([sum(pi * wi for pi, wi in zip(p, n.w, strict=True)) for n in learner.neurons])
    phi = [
        segment_psp(units, r, learner.tau, ctx["t_post_g"], afferents=aff)
        for r in cc.item_ranks(learner, arm.texts)
    ]
    nv = len(units) * n_lab + 1
    bounds = []
    for u, unit in enumerate(units):
        for k in range(n_lab):
            cur = float(unit.out[k])
            bounds.append((0.0, out_hi) if ctx["out_eligible"][u][k] else (cur, cur))
    bounds.append(margin_bounds)
    a_ub, b_ub = [], []
    for x, y in enumerate(ys):
        for k in range(n_lab):
            if k == y:
                continue
            row = [0.0] * nv  # m - sum_u phi (o_uy - o_uk) <= drive_y - drive_k
            for u in range(len(units)):
                row[u * n_lab + y] -= phi[x][u]
                row[u * n_lab + k] += phi[x][u]
            row[-1] = 1.0
            a_ub.append(row)
            b_ub.append(drive[x][y] - drive[x][k])
    cost = [0.0] * (nv - 1) + [-1.0]
    res = linprog(cost, A_ub=a_ub, b_ub=b_ub, bounds=bounds, method="highs")
    return None if res.status != 0 else float(res.x[-1])


def _band(arm):
    d = _bm_diagnose(arm, band_margin=True)
    return d, d.log["band_margin"]


def _red_inband():
    """R-BM-INBAND (re-planted, 9.4): H(d), no fixed outputs: box SEPARABLE; the band margin is
    positive, separable, usable, unlabelled, and equals the hand LP."""
    from snn_data_lake.growth.grown_code import label_band

    arm = _held_lead(H_D)
    d, bm = _band(arm)
    assert d.kind == "SEPARABLE"
    assert bm["w_max"] == label_band(arm.learner) == 4.0 and bm["stack_w_max_equal"]
    assert bm["margin"] > 0 and bm["separable"] is True and bm["usable"] is True
    assert bm["normalised"] == bm["margin"] / (bm["w_max"] * bm["scale"])
    assert bm["over_band_current"] == bm["over_band_fixed"] == 0
    assert "label" not in bm and bm["note"] == cc.BAND_MARGIN_NOTE and bm["max_out_current"] == 0.0
    assert abs(bm["margin"] - _hand_lp(arm, 4.0, (None, None))) <= 1e-9


def _red_bounded():
    """R-BM-BOUNDED (re-planted, 9.4): unit 0's GREET fixed at 20: box SEPARABLE (GOAL output up
    to 1e4 overcomes it); band margin negative (GOAL output <= 4 cannot), equal to the hand LP;
    the fixed output fires above w_max, so not usable."""
    arm = _held_lead(H_D, fixed_greet=((0, 20.0),))
    d, bm = _band(arm)
    assert d.kind == "SEPARABLE"
    assert abs(d.log["margin"] - _hand_lp(arm, cc.READER["box"], (0.0, 1.0))) <= 1e-9
    assert bm["margin"] < 0 and bm["normalised"] < 0 and bm["separable"] is False
    assert abs(bm["margin"] - _hand_lp(arm, 4.0, (None, None))) <= 1e-9
    assert bm["over_band_fixed"] == 1 and bm["usable"] is False
    assert bm["label"] == "band_margin not usable: fixed outputs above w_max fire on an item"


def _red_over():
    """R-BM-OVER (re-planted, 9.4): unit 0's outputs all 9 (variable, over the band): allowed and
    labelled; the band margin equals R-BM-INBAND's hand LP (current values do not enter it)."""
    arm = _held_lead(H_D, over=9.0)
    d, bm = _band(arm)
    assert bm["over_band_current"] == 9 and bm["max_out_current"] == 9.0
    assert bm["usable"] is True and bm["label"] == cc.BAND_OVER_LEARNER
    assert type(bm["max_out_reached"]) is float and bm["max_out_reached"] <= cc.READER["box"]
    assert abs(bm["margin"] - _hand_lp(_held_lead(H_D), 4.0, (None, None))) <= 1e-9


def _red_in_band_variant():
    """R-BM-BOUNDED in-band variant (re-planted, 9.4): units 0 and 2 hold GREET fixed at 4.0 (in
    band): box SEPARABLE; band margin < -1e-6, separable False, usable, equal to the hand LP."""
    arm = _held_lead(H_D, fixed_greet=((0, 4.0), (2, 4.0)))
    d, bm = _band(arm)
    assert d.kind == "SEPARABLE"
    assert bm["over_band_fixed"] == 0 and bm["max_out_current"] == 4.0
    assert bm["margin"] < -1e-6 and bm["normalised"] < 0 and bm["separable"] is False
    assert bm["usable"] is True
    assert abs(bm["margin"] - _hand_lp(arm, 4.0, (None, None))) <= 1e-9


def _red_zero():
    """Zero-margin red (re-planted, 9.4): H(0), every label row equal: the 8 silent GREET items tie
    every label, all-zero outputs reach 0, so the margin is exactly +0.0 (A: -0.0 reads 0.0)."""
    import math

    bm = _band(_held_lead(0.0))[1]
    assert bm["margin"] == 0.0 and math.copysign(1.0, bm["margin"]) == 1.0
    assert math.copysign(1.0, bm["normalised"]) == 1.0 and bm["separable"] is False


REPLANTED = {
    "inband": _red_inband,
    "bounded": _red_bounded,
    "over": _red_over,
    "in_band_variant": _red_in_band_variant,
    "zero": _red_zero,
}


@pytest.mark.parametrize("name", sorted(REPLANTED))
def test_r_bm_replanted_red_fires_as_written(name):
    REPLANTED[name]()


@pytest.mark.parametrize("name", sorted(REPLANTED))
def test_r_bm_replanted_red_fails_under_the_planted_b_free_mutant(name, monkeypatch):
    """Design 9.4: each re-planted red must fail when a held neuron's cascade b is free again (the
    pre-4c23eca5 meaning)."""
    monkeypatch.setattr(cc, "_basis_bounds", lambda rows, held: [(0.0, 1.0)] * len(rows))
    with pytest.raises(AssertionError):
        REPLANTED[name]()


# ---- row (ii) on a MULTI-ROW cascade (A+B 19:59Z item 3) ----


def _multi_row_arm(held_k=None):
    """The stacked c1d witness after six real teaching turns (`learn_turn`, the first six taught
    items): the stack's consolidation builds 6-level cascades for the neurons those turns moved, so
    their basis has 6 rows. held_k: that one label neuron held."""
    arm = _bm_arm(held=False)
    learner = arm.learner
    for text, label in list(zip(arm.texts, arm.labels, strict=True))[:6]:
        learner.learn_turn(text, label, feedback=label)
    if held_k is not None:
        learner._g9_neuron_mask = [j != held_k for j in range(len(learner.neurons))]
    return arm


def _multi_rows(learner):
    basis, slog = cc.stack_basis(learner)
    assert slog.get("why") is None
    multi = [k for k, b in enumerate(basis) if len(b) > 1]
    moved = [k for k in multi if (basis[k][1:] != basis[k][0]).any()]
    return basis, multi, moved


def test_r_ii_multi_row_basis_row_zero_is_the_current_weight_on_the_real_teaching_path():
    """Red 1 on a real multi-row cascade: at least two neurons have 6 basis rows whose deeper rows
    differ from row 0, and row 0 is byte-equal to the neuron's current weights on every neuron."""
    learner = _multi_row_arm().learner
    basis, multi, moved = _multi_rows(learner)
    assert len(moved) >= 2 and all(len(basis[k]) == 6 for k in multi)
    for k, neuron in enumerate(learner.neurons):
        assert basis[k][0].tolist() == list(neuron.w)


def _free_b0_b1(rows, held):
    """Planted mutant: a held neuron's b_k0 AND b_k1 free in [0, 1]."""
    if held:
        return [(0.0, 1.0), (0.0, 1.0)] + [(0.0, 0.0)] * (len(rows) - 2)
    return [(0.0, 1.0)] * len(rows)


def _free_b1_only(rows, held):
    """b_k1 free with b_k0 still pinned at 1: sum_j b_kj <= 1 forces b_k1 = 0, so nothing moves."""
    if held:
        return [(1.0, 1.0), (0.0, 1.0)] + [(0.0, 0.0)] * (len(rows) - 2)
    return [(0.0, 1.0)] * len(rows)


def test_r_ii_multi_row_held_neuron_separator_weight_equals_its_current_weight(monkeypatch):
    """Red 2 on the multi-row cascade: each multi-row neuron held in turn, the box separator's row
    equals its current weights exactly. Mutant (b_k0 and b_k1 free) moves every one of them. b_k1
    free alone (b_k0 = 1) moves none: the sum <= 1 row already forces the deeper b to zero."""
    multi = _multi_rows(_multi_row_arm().learner)[1]
    for k in multi:
        arm = _multi_row_arm(k)
        d = _bm_diagnose(arm)
        assert d.kind == "SEPARABLE" and d.separator.weights[k] == list(arm.learner.neurons[k].w)
    monkeypatch.setattr(cc, "_basis_bounds", _free_b0_b1)
    for k in multi:
        arm = _multi_row_arm(k)
        d = _bm_diagnose(arm)
        assert d.kind == "SEPARABLE" and d.separator.weights[k] != list(arm.learner.neurons[k].w)
    monkeypatch.setattr(cc, "_basis_bounds", _free_b1_only)
    for k in multi:
        arm = _multi_row_arm(k)
        assert _bm_diagnose(arm).separator.weights[k] == list(arm.learner.neurons[k].w)
