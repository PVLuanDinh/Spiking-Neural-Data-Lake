"""G6 / T114 part (e): the staged-bout runner, participation census, fabrication guard (C16, C17,
C19, the carriers declared for R2's C20).

Pre-registration: specs/022-unified-brain-arc/evidence/g6-sleep-durable-memory.md (2.7, 2.11, P3b).
The brain-backed case builds one short scratch brain under throwaway_home (never the live lake).
"""

import json

import pytest

from snn_data_lake.engine import staged_sleep_bout as ssb

STAGES = [
    ("nrem", {"presentations": 8, "structural_candidates": None}),
    ("rem", {"presentations": 4, "structural_candidates": None}),
]


def test_self_check_runs():
    ssb.main()


def test_c16_the_guard_refuses_any_flag_on_a_synthetic_item():
    for kw in ({"observed": True}, {"label": "A"}, {"reward": 1.0}):
        with pytest.raises(ssb.FabricationRefused):
            ssb.guard(ssb.Item([0.1], synthetic=True, **kw))
    ssb.guard(ssb.Item([0.1], synthetic=True))


def test_bad_stage_names_and_budgets_refuse():
    with pytest.raises(ValueError):
        ssb.run_bout(ssb._Brain(), [("deep", {"presentations": 1})], rng_seed=0)
    with pytest.raises(ValueError):
        ssb.run_bout(ssb._Brain(), [("nrem", {"presentations": -1})], rng_seed=0)


def test_c19_flat_matches_and_order_is_a_parameter():
    staged = ssb.run_bout(ssb._Brain(), STAGES, rng_seed=3)
    flat = ssb.run_bout(ssb._Brain(), ssb.flat_of(STAGES), rng_seed=3)
    shuffled = ssb.run_bout(ssb._Brain(), list(reversed(STAGES)), rng_seed=3)
    assert ssb.check_compute(staged, flat)
    assert (
        shuffled.stages[0].name == "rem" and shuffled.stages[0].presentations == 0
    )  # nothing replayed yet


def test_carriers_are_one_per_presentation_and_redo_exact():
    a = ssb.run_bout(ssb._Brain(), STAGES, rng_seed=11)
    b = ssb.run_bout(ssb._Brain(), STAGES, rng_seed=11)
    assert len(a.carriers) == a.total_presentations()
    assert [c["bout_rng_draws"] for c in a.carriers] == [c["bout_rng_draws"] for c in b.carriers]
    assert a.carriers[-1]["pause_reason"] == "budget"


def test_a_real_brain_bout_changes_the_learner_and_never_ticks():
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.instruments.sleep_pruner_census import _teach
    from snn_data_lake.substrate.home import require_isolated_home, throwaway_home

    with throwaway_home():
        require_isolated_home()
        b = make_brain(seed=12401)
        _teach(b)
        step = b._step
        rep = ssb.run_bout(b, STAGES, rng_seed=12401)
        assert b._step == step
    nrem, rem = rep.stages
    assert nrem.presentations == 8 and nrem.deposits > 0 and "legacy:ixn" in nrem.populations
    assert rem.synthetic == rem.presentations == 4 and rem.deposits == 0
    assert not ssb.participation_red(rep, {"born:none"})
    assert ssb.participation_red(
        rep, {"legacy:ixn"}
    )  # C17: only the 'solved' population moved -> red


def test_only_teach_and_unsplit_entries_are_replay_eligible():
    """Codex panel MAJOR: only 'heldout' was excluded; validation and future leaked into replay."""
    keys = [
        None,
        {},
        {"split": "teach"},
        {"split": "validation"},
        {"split": "future"},
        {"split": "future_d"},
        {"split": "heldout"},
        {"split": "novel_split"},
    ]
    ixn = type("I", (), {})()
    ixn._replay = [([0.0], "A", k) for k in keys]
    got = [k for _, _, k in ssb._eligible_ring(ixn)]
    assert got == [None, {}, {"split": "teach"}]


def test_a_nonzero_structural_budget_is_refused_until_a_consumer_exists():
    """Codex panel MAJOR (P3): the field was accepted and never used."""
    for bad in (1, 5):
        with pytest.raises(ValueError):
            ssb.run_bout(
                ssb._Brain(),
                [("nrem", {"presentations": 1, "structural_candidates": bad})],
                rng_seed=0,
            )
    for ok in (None, 0):
        ssb.run_bout(
            ssb._Brain(), [("nrem", {"presentations": 1, "structural_candidates": ok})], rng_seed=0
        )


def test_run_bout_leaves_no_deposit_wrapper_in_the_learner_dict():
    """R3 finding: a bound method left in the learner __dict__ breaks the checkpoint
    save. A learner with no instance-level `_deposit` must have none after the bout."""
    b = ssb._Brain()
    assert "_deposit" not in vars(b.brain._ixn)
    ssb.run_bout(b, STAGES, rng_seed=3)
    assert "_deposit" not in vars(b.brain._ixn)


def test_run_bout_restores_an_instance_level_deposit_it_found():
    b = ssb._Brain()
    own = b.brain._ixn._deposit
    b.brain._ixn._deposit = own
    ssb.run_bout(b, STAGES, rng_seed=3)
    assert vars(b.brain._ixn)["_deposit"] is own


def _real_learner_brain():
    """A REAL `SpikingInteractionLearner` behind the runner's `brain.brain._ixn` handle, taught
    through the real teaching path so the replay ring is filled the way the live path fills it."""
    from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner

    class _LB:
        pass

    ixn = SpikingInteractionLearner(("A", "B"), 4, seed=7)
    for code, label in (([1.0, 0, 0, 0], "A"), ([0, 1.0, 0, 0], "B")):
        ixn.interact(list(code), label)
    brain = type("B", (), {})()
    brain.brain = _LB()
    brain.brain._ixn = ixn
    brain._plasticity = None
    brain._step = 0
    return brain, ixn


def test_the_real_g0c_checkpoint_save_is_not_refused_after_a_bout():
    """R3's challenge on G6-2 (#334, option a): 'no bound method left' is not 'the encoder accepts
    the learner'. The K5 defect IS a refused checkpoint save -- G0(c)'s `_encode_state` refuses a
    bound `_deposit` left in the learner's `__dict__` -- so this runs the REAL save over a REAL
    learner after a real bout and restores the record into a fresh one."""
    brain, ixn = _real_learner_brain()
    rep = ssb.run_bout(brain, STAGES, rng_seed=3)
    assert rep.stages[0].deposits > 0, "a bout that taught nothing proves nothing about the save"
    blob = ixn.state_dict()  # raises ValueError while a bound `_deposit` is left in `__dict__`
    fresh = type(ixn)(ixn.responses, ixn.n_in, seed=999)
    fresh.load_state_dict(blob)
    assert [n.w for n in fresh.neurons] == [n.w for n in ixn.neurons]
    # 2026-10-13 owner1037-1039/2106: R2 checkpoints exclude the lake-derived ring.
    # This standalone learner has no journal; exact object continuation uses the common snapshot.
    assert fresh._replay == []
    fresh._restore_snapshot(ixn._snapshot())
    assert [c for c, _, _ in fresh._replay] == [c for c, _, _ in ixn._replay]


def test_a_leftover_bound_deposit_still_makes_the_real_save_refuse():
    # the constructed red for the test above: the defect R3 named, reproduced on the real encoder
    from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner

    _, ixn = _real_learner_brain()
    ixn._deposit = ixn._deposit  # the defect the had_own restore-or-delete repairs
    with pytest.raises(ValueError, match="unsupported checkpoint value"):
        ixn.state_dict()
    assert isinstance(ixn, SpikingInteractionLearner)


# ---- exploratory drive controls (G6-RESEARCH-1221-WEIGHING, 2026-12-21) ----
NOISE = [
    ("nrem", {"presentations": 4, "structural_candidates": None}),
    ("noise", {"presentations": 5, "structural_candidates": None}),
    ("noise_uniform", {"presentations": 3, "structural_candidates": None}),
]


def test_drive_stages_are_synthetic_forward_only_and_redo_exact(monkeypatch):
    seen = []
    real = ssb.guard
    monkeypatch.setattr(ssb, "guard", lambda item: seen.append(item) or real(item))
    a = ssb.run_bout(ssb._Brain(), NOISE, rng_seed=5)
    b = ssb.run_bout(ssb._Brain(), NOISE, rng_seed=5)
    assert a.to_dict() == b.to_dict()
    _, noise, uni = a.stages
    assert (noise.synthetic, noise.deposits, uni.synthetic, uni.deposits) == (5, 0, 3, 0)
    ring = [
        c for c, _, k in ssb._Brain().brain._ixn._replay if not k
    ]  # the eligible (teach) entries
    drawn = [i.code for i in seen if i.synthetic]
    for code in drawn[:5]:  # rate-matched: element j is some eligible entry's element j
        assert all(code[j] in {r[j] for r in ring} for j in range(len(code)))
    assert all(0.0 <= x < 1.0 for code in drawn[5:8] for x in code)  # run a only
    assert all(i.label is None and not i.observed for i in seen if i.synthetic)


def test_noise_starves_on_an_empty_ring_and_uniform_does_not():
    b = ssb._Brain()
    b.brain._ixn._replay = []
    rep = ssb.run_bout(b, NOISE[1:], rng_seed=0)
    assert (rep.stages[0].presentations, rep.stages[0].starved) == (0, 5)
    rep = ssb.run_bout(b, NOISE[2:], rng_seed=0)
    assert rep.stages[0].synthetic == 3  # the naive-brain control's drive needs no ring


def test_red_a_labelled_drive_item_is_refused_by_the_guard(monkeypatch):
    class Labelled(ssb.Item):
        def __init__(self, code, **kw):
            super().__init__(code, **{**kw, "label": "A"})

    monkeypatch.setattr(ssb, "Item", Labelled)
    rep = ssb.run_bout(ssb._Brain(), NOISE[2:], rng_seed=0)
    assert (rep.stages[0].refused, rep.stages[0].synthetic) == (3, 0)


def test_the_persistent_plan_carries_the_drive_stages_canonically():
    payload = ssb.bout_payload(NOISE, 9)
    assert ssb.decode_bout(payload) == (NOISE, 9)


REM_V2 = [
    ("nrem", {"presentations": 4, "structural_candidates": None}),
    ("rem_v2", {"presentations": 3, "structural_candidates": None}),
]


@pytest.fixture
def before_retirement(monkeypatch):
    """The state before rem_v2's dated retirement line (2026-12-21): a SCOPED test-only override of
    NEW_PLANS_REFUSED (reviewers A+B: a monkeypatch only, never a src parameter or env var)."""
    monkeypatch.setattr(ssb, "NEW_PLANS_REFUSED", frozenset())


def test_one_way_door_a_v1_only_build_refuses_a_drive_or_v2_plan(monkeypatch, before_retirement):
    """Reviewer B: a build predating the new names cannot redo a lake holding them."""
    drive = ssb.bout_payload(NOISE, 9)
    v2 = ssb.bout_payload(REM_V2, 9)
    monkeypatch.setattr(ssb, "STAGE_NAMES", ("nrem", "rem", "flat"))
    monkeypatch.setattr(ssb, "PROFILES", ("staged-bout.v1",))
    for payload in (drive, v2):
        with pytest.raises(ValueError, match="refused"):
            ssb.decode_bout(payload)


def test_v1_payload_and_record_are_byte_identical():
    assert ssb.bout_payload(STAGES, 3) == (
        '{"profile":"staged-bout.v1","seed":3,"stages":[["nrem",8,null],["rem",4,null]]}'
    )
    assert all(
        "relaxed" not in s
        for s in ssb.run_bout(ssb._Brain(), STAGES, rng_seed=3).to_dict()["stages"]
    )


def test_v2_plan_is_profile_v2_and_never_mixes_with_drive_stages(before_retirement):
    payload = ssb.bout_payload(REM_V2, 4)
    assert json.loads(payload)["profile"] == "staged-bout.v2"
    assert ssb.decode_bout(payload) == (REM_V2, 4)
    assert ssb.plan_profile(n for n, _ in NOISE) == "staged-bout.v1"  # drive stages pinned to v1
    with pytest.raises(ValueError, match="v1-pinned"):
        ssb.bout_payload(REM_V2 + NOISE[1:], 4)
    forged = payload.replace("staged-bout.v2", "staged-bout.v1")
    with pytest.raises(ValueError, match="noncanonical"):
        ssb.decode_bout(forged)


def test_rem_v2_relaxes_every_row_once_per_presentation():
    rep = ssb.run_bout(ssb._Brain(), REM_V2, rng_seed=2).stages[1]
    rows = len(ssb._Brain().brain._ixn.neurons)
    assert rep.synthetic == rep.presentations == 3
    assert rep.relaxed == {r: 3 for r in range(rows)}
    assert rep.consolidate_calls == 3 * rows and rep.deposits == 0


_GUARD = ssb.guard


def _weights_with_codes(stages, codes, monkeypatch):
    it = iter(codes)
    real = _GUARD

    def swap(item):
        if item.synthetic:
            item.code = list(next(it))
        return real(item)

    monkeypatch.setattr(ssb, "guard", swap)
    b = ssb._Brain()
    ssb.run_bout(b, stages, rng_seed=2)
    return [list(n.w) for n in b.brain._ixn.neurons]


def test_rem_v2_is_a_scheduled_rest_different_codes_leave_equal_weights(monkeypatch):
    a_codes, b_codes = [[1, 0, 0, 0]] * 3, [[0, 1, 0, 0]] * 3
    assert _weights_with_codes(REM_V2, a_codes, monkeypatch) == _weights_with_codes(
        REM_V2, b_codes, monkeypatch
    )
    v1 = [
        ("nrem", REM_V2[0][1]),
        ("rem", REM_V2[1][1]),
    ]  # contrast: v1's relaxed row follows the code
    assert _weights_with_codes(v1, a_codes, monkeypatch) != _weights_with_codes(
        v1, b_codes, monkeypatch
    )


def test_red_a_labelled_v2_item_is_refused_before_any_relax(monkeypatch):
    class Labelled(ssb.Item):
        def __init__(self, code, **kw):
            super().__init__(code, **{**kw, "label": "A"})

    monkeypatch.setattr(ssb, "Item", Labelled)
    rep = ssb.run_bout(ssb._Brain(), REM_V2, rng_seed=2).stages[1]
    assert (rep.refused, rep.synthetic, rep.relaxed, rep.consolidate_calls) == (3, 0, {}, 0)


def test_batched_relax_equals_single_steps_on_the_real_stack():
    """Reviewer B (scale, LOW): k relax steps at once equal k single steps bit for bit on the real
    cascade, so a batched every-row night is the same night."""
    import copy
    import random

    from snn_data_lake.plasticity.plasticity_rule_stack import PlasticityRuleStack

    stack = PlasticityRuleStack(n_neurons=3, seed=0)
    rng = random.Random(1)
    for _ in range(40):
        for i in range(3):
            w = [rng.uniform(-1, 1) for _ in range(6)]
            stack.stabilize(i, w, [rng.random() for _ in range(6)])
    batched, single = copy.deepcopy(stack), copy.deepcopy(stack)
    for r in range(3):
        once = batched.relax(r, 7)
        for _ in range(7):
            step = single.relax(r, 1)
        assert once == step and once is not None


#: the prereg driver, the one other src caller allowed (built after the freeze), pinned by path
PREREG_DRIVER = "instruments/g6_rem_v2_prereg.py"


def _names_v2(text):
    """A v2 stage named as a string literal, or the V2_STAGES identifier (reviewer B); a module
    whose NAME merely contains the stage name (the driver's registry rows) is not a selection."""
    import re

    return "V2_STAGES" in text or any(
        re.search(rf"[\"']{re.escape(n)}[\"']", text) for n in ssb.V2_STAGES
    )


def test_static_red_nothing_in_src_selects_rem_v2():
    """Reviewers A+B (2026-12-21): rem_v2 is only the replay-on prereg's arm; no src module but the
    runner and the prereg driver may name a v2 stage (not adopted: new plans refused)."""
    from pathlib import Path

    src = Path(ssb.__file__).resolve().parents[1]
    allowed = {"engine/staged_sleep_bout.py", PREREG_DRIVER}
    hits = sorted(
        p.relative_to(src).as_posix()
        for p in src.rglob("*.py")
        if p.relative_to(src).as_posix() not in allowed and _names_v2(p.read_text(encoding="utf-8"))
    )
    assert ssb.V2_STAGES and hits == []


def _held_redo(plan, seed):
    ixn = ssb._Learner()
    ixn.stack = ssb._Stack(ixn)
    ixn._replay = ssb._Brain().brain._ixn._replay
    rep = ssb.learner_bout(ixn, *ssb.decode_bout(ssb.bout_payload(plan, seed, _held=True)))
    return rep.to_dict(), [list(n.w) for n in ixn.neurons]


@pytest.mark.parametrize("name", ["rem_v2", "noise", "noise_uniform"])
def test_lifecycle_a_retired_stage_refuses_new_plans_but_a_held_plan_still_redoes(
    name, monkeypatch
):
    """Reviewers A+B: not adopted -> new plans refused; a plan a lake holds still decodes and
    redoes to the same result as before the stage was refused."""
    plan = [("nrem", {"presentations": 4, "structural_candidates": None})] + [
        (name, {"presentations": 2, "structural_candidates": None})
    ]
    monkeypatch.setattr(ssb, "NEW_PLANS_REFUSED", frozenset())
    held = ssb.bout_payload(plan, 5)
    before = _held_redo(plan, 5)
    monkeypatch.setattr(ssb, "NEW_PLANS_REFUSED", frozenset({name}))
    with pytest.raises(ValueError, match="retired for new plans"):
        ssb.bout_payload(plan, 5)
    assert ssb.decode_bout(held) == (plan, 5)
    assert _held_redo(plan, 5) == before


#: a rem_v2 plan as a lake would hold it, written BEFORE the retirement line (a literal built
#: under the pre-line state): the held plan the real constant must keep decoding and redoing
HELD_V2 = '{"profile":"staged-bout.v2","seed":5,"stages":[["nrem",4,null],["rem_v2",3,null]]}'


def test_retirement_line_real_constant_refuses_a_new_rem_v2_plan_and_keeps_held_redo(monkeypatch):
    """2026-12-21 (A+B): on the REAL constant a new rem_v2 plan is refused (the driver too), while
    a held v2 plan decodes and redoes byte-equal to its pre-line redo."""
    assert "rem_v2" in ssb.NEW_PLANS_REFUSED
    with pytest.raises(ValueError, match="retired for new plans"):
        ssb.bout_payload(REM_V2, 5)
    assert ssb.decode_bout(HELD_V2) == (REM_V2[:1] + [REM_V2[1]], 5)
    after = _held_redo(REM_V2, 5)
    monkeypatch.setattr(ssb, "NEW_PLANS_REFUSED", frozenset())
    assert ssb.bout_payload(REM_V2, 5) == HELD_V2 and _held_redo(REM_V2, 5) == after


def test_static_red_only_decode_bout_passes_held_and_nothing_rebinds_the_retirement_set():
    """A+B: in src, `_held=True` appears only in decode_bout; NEW_PLANS_REFUSED is bound once."""
    import ast
    from pathlib import Path

    src = Path(ssb.__file__).resolve().parents[1]
    held_sites, binds = [], []
    for p in src.rglob("*.py"):
        text = p.read_text(encoding="utf-8")
        if "_held" not in text and "NEW_PLANS_REFUSED" not in text:
            continue
        tree = ast.parse(text)
        in_fn = set()
        for fn in ast.walk(tree):
            if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
                for node in ast.walk(fn):
                    if isinstance(node, ast.keyword) and node.arg == "_held":
                        held_sites.append((p.name, fn.name))
                        in_fn.add(id(node))
        for node in ast.walk(tree):  # reviewer C L1: module-level keywords count too
            if isinstance(node, ast.keyword) and node.arg == "_held" and id(node) not in in_fn:
                held_sites.append((p.name, "<module>"))
        for node in ast.walk(tree):
            targets = (
                node.targets
                if isinstance(node, ast.Assign)
                else [node.target]
                if isinstance(node, (ast.AugAssign, ast.AnnAssign))
                else []
            )
            for t in targets:
                name = getattr(t, "id", None) or getattr(t, "attr", None)
                if name == "NEW_PLANS_REFUSED":
                    binds.append(p.name)
            if (  # reviewer C L1: setattr(..., "NEW_PLANS_REFUSED", ...) rebinds too
                isinstance(node, ast.Call)
                and getattr(node.func, "id", None) == "setattr"
                and any(
                    isinstance(a, ast.Constant) and a.value == "NEW_PLANS_REFUSED"
                    for a in node.args
                )
            ):
                binds.append(p.name)
    assert held_sites == [("staged_sleep_bout.py", "decode_bout")]
    assert binds == ["staged_sleep_bout.py"]


def test_static_red_only_the_runner_and_f5x_name_a_drive_stage():
    """Reviewer D: drive stages are exploratory (throwaway homes only; a one-way door for older
    builds). In src, a module that reaches the runner (imports staged_sleep_bout or calls
    _r2_run_bout) may write a stage tuple headed by a drive-stage name only if it is the runner or
    R3's F5X family; a "noise_uniform" stage tuple may appear nowhere else at all."""
    import ast
    from pathlib import Path

    src = Path(ssb.__file__).resolve().parents[1]
    allowed = {"engine/staged_sleep_bout.py", "instruments/sleep_plasticity_ab.py"}
    hits = []
    for p in src.rglob("*.py"):
        rel = p.relative_to(src).as_posix()
        text = p.read_text(encoding="utf-8")
        if rel in allowed:
            continue
        reaches = "staged_sleep_bout" in text or "_r2_run_bout" in text
        names = {  # a stage is written as a tuple/list headed by its name: ("noise", {...})
            n.elts[0].value
            for n in ast.walk(ast.parse(text))
            if isinstance(n, (ast.Tuple, ast.List))
            and n.elts
            and isinstance(n.elts[0], ast.Constant)
            and n.elts[0].value in ssb.DRIVE_STAGES
        }
        if "noise_uniform" in names or (reaches and names) or "DRIVE_STAGES" in text:
            hits.append(rel)
    assert sorted(hits) == []
