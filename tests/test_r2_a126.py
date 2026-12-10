"""R2 amendment A12.6 (2026-12-09, specs/022-unified-brain-arc/evidence/r2-amendment-A12-DRAFT-
2026-12-08.md): the K1g_PERM positive control (one seeded whole-label permutation, redrawn until the
prior model has headroom on the slice the refit holds out) in place of K1g_POS for blocks tagged
"A12.6", each rule with its own red. The engine fixtures are real `NeurogenesisSelfImprove` buffers
(CPU, a few refits); the record-level fixtures are synthetic arms as in test_r2_a12.py."""

import collections
import copy
import itertools
import json
import random
import types

import pytest
import torch
from test_r2_a12 import _per_seed, _saturated_arms
from test_r2_instr_fix import P3_BLOCK, _k1g_arms, _k1g_rec

from snn_data_lake.growth.neurogenesis_engine import NeurogenesisSelfImprove
from snn_data_lake.growth.ng_snn import marginal_holdout, refit_holdout
from snn_data_lake.instruments import replay_hydration as rh

CENTRES = (0.15, 0.5, 0.85)
N = 40


def _engine(ys, seed=0):
    """An engine holding the buffer (x = a class-clustered percept, y = `ys`), refit once at tick 20
    so it carries a prior model; the next tick-to-refit is the one a K1g arm reads."""
    rnd = random.Random(seed)
    xs = [[CENTRES[c] + rnd.uniform(-0.03, 0.03) for _ in range(6)] for c in ys]
    eng = NeurogenesisSelfImprove(refit_every=20, seed=7, device="cpu")
    eng._buf_x, eng._buf_y, eng._categories = xs, list(ys), set(ys)
    assert "error" not in rh._next_refit(eng)
    return eng


def _periodic_multi_class():
    """The 15115/15119 shape: three classes in the held-out slice, a prior scoring 1.0 on it, and
    labels with period N // 2, so the old half-rotation returns the very same labels."""
    rnd = random.Random(3)
    unit = [rnd.randrange(3) for _ in range(N // 2)]
    return _engine(unit + unit)


def _single_class_heldout(seed):
    """The 15111 shape: two one-row classes, so the held-out slice is class 0 alone (prior 1.0)."""
    rnd = random.Random(seed)
    ys = [0] * N
    one, two = rnd.sample(range(N), 2)
    ys[one], ys[two] = 1, 2
    return _engine(ys, seed)


def _heldout_classes(eng):
    n = len(eng._buf_y)
    return {eng._buf_y[i] for i in marginal_holdout(eng._buf_y, refit_holdout(n))[1]}


def _arm(eng, how):
    """The twin's next refit (how=None), K1g_POS's half-rotation, or K1g_PERM's `_k1g_perm`."""
    eng = copy.deepcopy(eng)
    rec = None
    if how == "rotate":
        half = len(eng._buf_y) // 2
        eng._buf_y = eng._buf_y[half:] + eng._buf_y[:half]
    elif how == "perm":
        rec = rh._k1g_perm(eng, 15111)
    return rh._next_refit(eng), rec


def _moved(a, b):
    return any(a[k] != b[k] for k in ("W", "beta"))


def _prior_scores_1(eng):
    held = rh._refit_slice(eng, eng._buf_y)
    return rh._prior_heldout_score(eng, eng._buf_y) == 1.0 and held is not None


# ---- the planted saturated fixtures: the old control is vacuous, K1g_PERM moves ------------------


def test_a_saturated_prior_on_a_multi_class_heldout_slice_the_half_rotation_is_the_identity():
    eng = _periodic_multi_class()
    assert _prior_scores_1(eng) and len(_heldout_classes(eng)) > 1
    twin, _ = _arm(eng, None)
    old, _ = _arm(eng, "rotate")
    new, rec = _arm(eng, "perm")
    assert not _moved(old, twin), (
        "the old half-rotation leaves W and beta equal (the vacuous control)"
    )
    assert rec["invalid"] is None and _moved(new, twin), "K1g_PERM moves them"


@pytest.mark.parametrize("seed", [0, 1, 3])
def test_a_single_class_heldout_slice_from_one_row_minorities_is_holdout_degenerate(seed):
    """A12.6 addendum (2026-12-10): seeds 0, 1 and 3 were the fixtures whose prior HAD a permutation
    with headroom under A12.6 as built (38 + 1 + 1: one class with 2 or more rows). The joint
    rule names them HOLDOUT_DEGENERATE from the class counts, before any draw: zero draws, the
    buffer untouched, whatever a permutation would have scored (a named data reason, not a third
    strengthening)."""
    eng = _single_class_heldout(seed)
    assert _prior_scores_1(eng) and _heldout_classes(eng) == {0}
    y0 = list(eng._buf_y)
    rec = rh._k1g_perm(eng, 15111)
    assert rec["invalid"] == rh.K1G_PERM_HOLDOUT_DEGENERATE == "K1G_PERM_HOLDOUT_DEGENERATE"
    assert rec["draws"] == 0 and eng._buf_y == y0 and "perm" not in rec


def test_an_unperturbed_refit_equals_the_twin_so_only_the_permutation_moves_it():
    """The on/off red: the headroom search without applying the permutation leaves W, beta equal."""
    eng = _periodic_multi_class()
    twin, _ = _arm(eng, None)
    off = copy.deepcopy(eng)
    rec = rh._k1g_perm(off, 15111)
    assert rec["invalid"] is None and off._buf_y != eng._buf_y
    off._buf_y = list(eng._buf_y)  # search ran, permutation not applied
    assert not _moved(rh._next_refit(off), twin)


def test_red1_the_15061_shape_34_plus_1_is_holdout_degenerate_never_no_headroom():
    """A12.6 addendum red 1. A prior that answers the majority class on every row (an x that says
    nothing of the label), one minority row early in the buffer: every permutation's held-out slice
    is majority rows (marginal_holdout gives the one-row class quota 0). The recorded 15061 and
    15111 are this shape (34 + 1, 11 held-out rows, 35 of 35 placements single-class): named
    HOLDOUT_DEGENERATE before any draw, where A12.6 as built drew 64 times and read NO_HEADROOM."""
    rnd = random.Random(0)
    ys = [1] * 35
    ys[4] = 2
    eng = NeurogenesisSelfImprove(refit_every=20, seed=7, device="cpu")
    eng._buf_x = [[rnd.random() for _ in range(64)] for _ in ys]
    eng._buf_y, eng._categories = list(ys), set(ys)
    assert "error" not in rh._next_refit(eng) and _heldout_classes(eng) == {1}
    assert _prior_scores_1(eng)
    rec = rh._k1g_perm(eng, 15061)
    assert rec["invalid"] == rh.K1G_PERM_HOLDOUT_DEGENERATE and rec["draws"] == 0
    assert eng._buf_y == ys, "an INVALID seed leaves the buffer untouched"


def test_the_record_level_fixture_old_control_vacuous_new_control_reads_valid():
    """A saturated twin whose K1g_POS refit equals it (old control), and a K1g_PERM that moved."""
    old = _saturated_arms()
    old["K1g_POS"] = _k1g_rec("K1g_POS")  # equal to the twin: vacuous
    assert rh.c7_seed(old)["positive_control"] is False
    arms = _a126_arms(saturated=True)
    c = rh.c7_seed(arms, "A12.6")
    assert c["saturated"] is True and c["positive_control"] is True
    assert c["positive_control_invalid"] is None and c["ok"] is True, c


# ---- headroom by construction -------------------------------------------------------------------


def test_the_redraw_finds_headroom_and_a_mutant_that_skips_it_does_not(monkeypatch):
    """Condition (b) is what the redraw pins: a first permutation that leaves the prior perfect on
    its slice is redrawn until the prior scores below 1.0; the mutant (no headroom check) keeps the
    first.
    DISCLOSED (A12.6 addendum): the real-prior fixtures this red used (38 + 1 + 1) are now
    HOLDOUT_DEGENERATE, and a 60-seed sweep of non-degenerate 36 + 2 + 2 buffers on the toy engine
    found no fixture needing a redraw, so the first score is forced to 1.0 here
    and every later one is the real prior's."""
    cand = _periodic_multi_class()
    real_score, calls = rh._prior_heldout_score, []

    def first_perfect(neuro, buf_y):
        calls.append(1)
        return 1.0 if len(calls) == 1 else real_score(neuro, buf_y)

    monkeypatch.setattr(rh, "_prior_heldout_score", first_perfect)
    eng = copy.deepcopy(cand)
    rec = rh._k1g_perm(eng, 15111)
    assert rec["invalid"] is None and rec["draws"] >= 2 and rec["prior_score"] < 1.0
    twin, _ = _arm(cand, None)
    assert _moved(rh._next_refit(eng), twin)
    monkeypatch.setattr(rh, "_prior_heldout_score", lambda neuro, buf_y: None)  # no headroom check
    assert rh._k1g_perm(copy.deepcopy(cand), 15111)["draws"] == 1, "the mutant keeps the first"


def test_the_prior_is_scored_by_the_refits_own_function_on_the_refits_own_slice():
    """Pinned against the engine: a closed growth gate scores the retained model on the slice and by
    the rule `_refit` uses, and records it in the trajectory; the helper reads the same number."""
    eng = _periodic_multi_class()
    expected = rh._prior_heldout_score(eng, eng._buf_y)
    eng._growth_gate = lambda trajectory: False
    eng._refit()
    assert eng.trajectory[-1][2] == pytest.approx(expected) and expected == 1.0


def test_scoring_the_prior_moves_nothing_of_the_model():
    eng = _periodic_multi_class()
    model = eng._model
    before = (
        model.W.clone(),
        model.beta.clone(),
        model.last_abstentions_,
        model.last_unanswerable_,
    )
    rh._prior_heldout_score(eng, list(reversed(eng._buf_y)))
    after = (model.W, model.beta, model.last_abstentions_, model.last_unanswerable_)
    assert torch.equal(before[0], after[0]) and torch.equal(before[1], after[1])
    assert before[2:] == after[2:]


def test_no_prior_model_means_headroom_by_construction():
    eng = _periodic_multi_class()
    eng._model = None
    rec = rh._k1g_perm(eng, 1)
    assert rec["invalid"] is None and rec["draws"] == 1 and rec["prior_score"] is None


# ---- the named INVALID reasons ------------------------------------------------------------------


def test_a_one_class_buffer_is_invalid_by_name_never_a_fire_or_a_miss():
    eng = _periodic_multi_class()
    eng._buf_y = [1] * len(eng._buf_y)
    eng._categories = {1}
    rec = rh._k1g_perm(eng, 15111)
    assert rec["invalid"] == rh.K1G_PERM_ONE_CLASS == "K1G_PERM_ONE_CLASS"
    assert rec["draws"] == 0 and eng._buf_y == [1] * N, "nothing was permuted"
    arms = _a126_arms()
    arms["K1g_PERM"] = {
        "role": "K1g_PERM",
        "before": _k1g_rec("K1g_PERM")["before"],
        "perm": rec,
    }  # no refit was read, so no model
    c = rh.c7_seed(arms, "A12.6")
    assert c["positive_control"] is False and c["positive_control_invalid"] == rh.K1G_PERM_ONE_CLASS
    assert "K1g_PERM" not in c["incomplete"] and c["ok"] is False


def test_no_headroom_in_64_draws_is_invalid_by_name(monkeypatch):
    eng = _periodic_multi_class()
    monkeypatch.setattr(rh, "_prior_heldout_score", lambda neuro, buf_y: 1.0)
    y0 = list(eng._buf_y)
    rec = rh._k1g_perm(eng, 15111)
    assert rec["invalid"] == rh.K1G_PERM_NO_HEADROOM == "K1G_PERM_NO_HEADROOM"
    assert rec["draws"] == rh.K1G_PERM_DRAWS == 64 and eng._buf_y == y0


def test_a_permutation_that_ends_the_refit_early_is_never_headroom(monkeypatch):
    eng = _periodic_multi_class()
    monkeypatch.setattr(rh, "_refit_slice", lambda neuro, buf_y: None)
    assert rh._k1g_perm(eng, 3)["invalid"] == rh.K1G_PERM_NO_HEADROOM


def test_the_saturation_test_no_longer_makes_a_k1g_perm_seed_invalid_but_is_reported():
    c = rh.c7_seed(_a126_arms(saturated=True), "A12.6")
    assert c["saturated"] is True and c["positive_control_invalid"] is None
    flagged = rh.c7_seed(_saturated_arms(), "recorded")  # A12.5 reads it as before
    assert flagged["positive_control_invalid"] == rh.K1G_POS_SATURATED
    assert "saturated" not in flagged, "a recorded record is byte-identical to what it was"
    assert "heldout_single_class" in c, "the held-out flag stays a report-only field"


# ---- A12.6 addendum (2026-12-10): K1G_PERM_HOLDOUT_DEGENERATE, joint A+B wording -------------


def _counts(*ms):
    return [c for c, m in enumerate(ms) for _ in range(m)]


def _no_prior(y):
    """A buffer with no prior model: a draw that reaches the scoring is headroom by construction."""
    return types.SimpleNamespace(
        _buf_x=[[float(i)] for i in range(len(y))], _buf_y=list(y), _model=None
    )


def _red2(y):
    """Red 2's check: `y` is NOT degenerate and goes through the normal draw."""
    ns = _no_prior(y)
    rec = rh._k1g_perm(ns, 15111)
    assert rec["invalid"] is None and rec["draws"] >= 1 and ns._buf_y != list(y), rec
    return rec


@pytest.mark.parametrize("ms", [(30, 3, 1, 1), (30, 4, 1), (31, 2, 2), (2, 2, 31)])
def test_red2_at_least_two_classes_with_two_rows_is_not_degenerate_and_draws(ms):
    y = _counts(*ms)
    assert not rh._holdout_degenerate(y)
    held = rh._refit_slice(_no_prior(y), y)
    assert held is not None and len(set(held[1].tolist())) >= 2, (
        "the engine's slice holds two classes"
    )
    _red2(y)


def test_red3_a_one_class_buffer_stays_one_class_ahead_of_degenerate():
    y = _counts(35)
    assert rh._holdout_degenerate(y), "a one-class buffer is degenerate too: the ORDER names it"
    rec = rh._k1g_perm(_no_prior(y), 15111)
    assert rec["invalid"] == rh.K1G_PERM_ONE_CLASS and rec["draws"] == 0


def test_red4_the_over_broad_rule_fails_red2(monkeypatch):
    """Mutant "any class with fewer than 2 rows" calls 30 + 3 + 1 + 1 degenerate: red 2 fails."""
    monkeypatch.setattr(
        rh, "_holdout_degenerate", lambda y: min(collections.Counter(y).values()) < 2
    )
    with pytest.raises(AssertionError):
        _red2(_counts(30, 3, 1, 1))
    monkeypatch.undo()
    _red2(_counts(30, 3, 1, 1))  # the joint rule passes the same check


def test_red5_no_headroom_is_never_assigned_to_a_degenerate_buffer(monkeypatch):
    """Even where no draw could ever find headroom (every score 1.0), a degenerate buffer reads
    HOLDOUT_DEGENERATE with zero draws; NO_HEADROOM appears only on non-degenerate buffers. Swept
    over every class-count vector of 2 to 4 classes summing to 12 or 35. Reviewer A's note: every
    non-degenerate vector (30 + 4 + 1 among them, asserted below) runs the real `_refit_slice` and
    the redraw loop end to end to the 64-draw cap, reading NO_HEADROOM by name, buffer untouched."""
    monkeypatch.setattr(rh, "_prior_heldout_score", lambda neuro, buf_y: 1.0)
    seen = collections.Counter()
    for n in (12, 35):
        for k in (2, 3, 4):
            for cut in itertools.combinations(range(1, n), k - 1):
                ms = [b - a for a, b in zip((0, *cut), (*cut, n), strict=True)]
                y = _counts(*ms)
                ns = _no_prior(y)
                rec = rh._k1g_perm(ns, 7)
                degenerate = sum(m >= 2 for m in ms) < 2
                seen[rec["invalid"]] += 1
                if degenerate:
                    assert rec["invalid"] == rh.K1G_PERM_HOLDOUT_DEGENERATE and rec["draws"] == 0
                else:
                    assert rec["invalid"] == rh.K1G_PERM_NO_HEADROOM, (ms, rec)
                    assert rec["draws"] == rh.K1G_PERM_DRAWS and ns._buf_y == y, (ms, rec)
                    seen[tuple(ms)] += 1
    assert seen[rh.K1G_PERM_HOLDOUT_DEGENERATE] and seen[rh.K1G_PERM_NO_HEADROOM]
    assert seen[(30, 4, 1)] == 1, "the 30 + 4 + 1 fixture reached NO_HEADROOM at the cap"


# ---- determinism --------------------------------------------------------------------------------


def test_the_same_seed_gives_a_byte_identical_permutation_and_draw_count():
    eng = _periodic_multi_class()
    a, b = copy.deepcopy(eng), copy.deepcopy(eng)
    ra, rb = rh._k1g_perm(a, 15111), rh._k1g_perm(b, 15111)
    assert json.dumps(ra, sort_keys=True) == json.dumps(rb, sort_keys=True)
    assert a._buf_y == b._buf_y and ra["draws"] == rb["draws"]
    c = copy.deepcopy(eng)
    rh._k1g_perm(c, 15112)
    assert c._buf_y != a._buf_y, "the stream is keyed by the seed"


def test_k1g_perm_consumes_no_draw_of_any_other_stream():
    eng = _periodic_multi_class()
    py_state, torch_state = random.getstate(), torch.get_rng_state()
    rh._k1g_perm(eng, 15111)
    assert random.getstate() == py_state, "the global `random` stream gave up a draw"
    assert torch.equal(torch.get_rng_state(), torch_state), "the torch stream gave up a draw"


# ---- the block registry: A12.6 reads K1g_PERM, spent records keep K1g_POS ------------------------


def _a126_arms(saturated=False):
    arms = _saturated_arms() if saturated else _k1g_arms()
    for arm in arms.values():  # every arm still equals the (saturated) twin
        if isinstance(arm.get("model"), dict) and not arm["role"].endswith("K1gP"):
            arm["model"]["traj"] = arms["twin_K1g"]["model"]["traj"]
    arms.pop("K1g_POS")
    arms["K1g_PERM"] = _k1g_rec("K1g_PERM")
    arms["K1g_PERM"]["model"]["W"] = [[0.3]]  # the permuted labels' refit differs
    arms["K1g_PERM"]["perm"] = {"draws": 2, "prior_score": 0.5, "invalid": None, "classes": 2}
    return arms


@pytest.fixture
def a126_block(monkeypatch):
    """A fresh P3 block registered under "A12.6": the one-line registry change a block makes."""
    seeds = tuple(range(15200, 15210))
    monkeypatch.setitem(
        rh.BLOCKS["P3"],
        "15200-15209",
        {"seeds": seeds[:8], "reserves": seeds[8:], "semantics": "A12.6"},
    )
    monkeypatch.setitem(rh.READABLE_SEEDS, "P3", rh.READABLE_SEEDS["P3"] + seeds)
    monkeypatch.setenv("R2_CONFIRMATORY_GO", "P3")
    return seeds


def _a126_per(seeds, invalid=(), n=None):
    per = {}
    for i, s in enumerate(seeds[:n]):
        arms = _a126_arms()
        if i in invalid:
            arms["K1g_PERM"] = {
                "role": "K1g_PERM",
                "before": _k1g_rec("K1g_PERM")["before"],
                "perm": {"draws": 64, "prior_score": None, "invalid": rh.K1G_PERM_NO_HEADROOM},
            }
        per[s] = _per_seed(c7=rh.c7_seed(arms, "A12.6"))
    return per


def test_an_a126_block_reads_under_the_reserve_rule_with_the_k1g_perm_invalid_reasons(a126_block):
    seeds = list(a126_block)
    per = _a126_per(seeds, n=8)
    assert rh.reserves_needed(per, seeds[:8]) == 0
    v = rh.verdict(per, seeds[:8])
    assert v["verdict"] == "PASS" and v["R2-c7"] == "PASS", v
    per = _a126_per(seeds, invalid=(2,), n=8)  # one INVALID seed pulls one reserve
    assert rh.reserves_needed(per, seeds[:8]) == 1
    with pytest.raises(ValueError, match="needs reserve: 1 more"):
        rh.verdict(per, seeds[:8])
    per = _a126_per(seeds, invalid=(2,), n=9)
    v = rh.verdict(per, seeds[:9])
    assert v["verdict"] == "PASS" and not v["invalid_seeds"], v
    assert v["positive_control_precondition"]["invalid_seeds"] == [seeds[2]]
    per = _a126_per(seeds, invalid=(0, 1, 2), n=10)  # three INVALID: UNREAD, the floor is unchanged
    assert rh.reserves_needed(per, seeds) == rh.MAX_RESERVES + 1
    assert rh.verdict(per, seeds)["verdict"] == "UNREAD"


def test_an_a126_block_refuses_a_k1g_pos_record_and_names_it(a126_block):
    seeds = list(a126_block)[:8]
    per = _a126_per(seeds)
    per[seeds[3]] = _per_seed(c7=rh.c7_seed(_k1g_arms()))  # a K1g_POS record
    with pytest.raises(ValueError, match="K1g_POS"):
        rh.verdict(per, seeds)
    per[seeds[3]] = _per_seed()  # a record from before A12.6 carries no role: K1g_POS's
    with pytest.raises(ValueError, match="K1g_POS"):
        rh.verdict(per, seeds)


def test_spent_records_keep_k1g_pos_under_their_recorded_semantics(monkeypatch):
    monkeypatch.setenv("R2_CONFIRMATORY_GO", "P3")
    per = {s: _per_seed(c7=rh.c7_seed(_k1g_arms())) for s in P3_BLOCK}
    assert all("positive_control_role" not in c["c7"] for c in per.values())
    assert rh.verdict(per, list(P3_BLOCK))["verdict"] == "PASS"
    legacy = {s: _per_seed() for s in P3_BLOCK}  # recorded before the role field existed
    assert rh.verdict(legacy, list(P3_BLOCK))["part"] == "P3"
    seeds = list(range(15110, 15118))  # the spent A12.5 block still reads K1g_POS
    assert rh._block_entry("P3", seeds)[1]["semantics"] == "A12.5"
    per = {s: _per_seed(c7=rh.c7_seed(_k1g_arms())) for s in seeds}
    assert rh.verdict(per, seeds)["verdict"] == "PASS"
    perm = {s: _per_seed(c7=rh.c7_seed(_a126_arms(), "A12.6")) for s in seeds}
    with pytest.raises(ValueError, match="K1g_PERM"):
        rh.verdict(perm, seeds)  # a recorded or A12.5 block never reads K1g_PERM


def test_only_the_fresh_p3_block_is_registered_under_a126_and_it_is_a_p3_tag_only(monkeypatch):
    registered = [
        (part, lab)
        for part, b in rh.BLOCKS.items()
        for lab, e in b.items()
        if e["semantics"] == "A12.6"
    ]
    assert registered == [("P3", "15120-15129")] and "A12.6" in rh.SEMANTICS
    monkeypatch.setitem(
        rh.BLOCKS["P2"], "x", {"seeds": (99001,), "reserves": (), "semantics": "A12.6"}
    )
    with pytest.raises(ValueError, match="P3's"):
        rh._block_entry("P2", [99001])


def test_run_seed_picks_k1g_perm_only_for_an_a126_block():
    roles = {r for r, _ in rh.P3_ROLES_A126}
    assert "K1g_PERM" in roles and "K1g_POS" not in roles
    assert {r for r, _ in rh.P3_ROLES} == (roles - {"K1g_PERM"}) | {"K1g_POS"}
    assert dict(rh.P3_ROLES_A126)["K1g_PERM"] == "pre_K1g0"


def test_the_default_path_reads_the_seeds_block_from_the_registry(a126_block):
    """seed_comparisons takes no semantics: it finds the block of the seed its own arms carry, so
    the campaign driver (which calls it with two arguments) scores an A12.6 block by K1g_PERM."""
    from test_replay_hydration_instrument import _arms

    arms = _a126_arms()
    for rec in arms.values():
        rec["seed"] = a126_block[0]
    c = rh.seed_comparisons({**_arms(), **arms})["c7"]
    assert c["positive_control_role"] == "K1g_PERM" and c["positive_control"] is True
    spent = _k1g_arms()  # seed 15000 is in no P3 block: K1g_POS, and no new keys
    assert "positive_control_role" not in rh.seed_comparisons({**_arms(), **spent})["c7"]
    per = {s: _per_seed(c7=rh.c7_seed(_a126_arms(), "A12.6")) for s in a126_block[:8]}
    assert rh.reserves_needed(per, list(a126_block[:8])) == 0
    per[a126_block[1]] = _per_seed(c7=rh.c7_seed(_k1g_arms()))  # reserves_needed refuses it too
    with pytest.raises(ValueError, match="K1g_POS"):
        rh.reserves_needed(per, list(a126_block[:8]))


def test_holdout_degenerate_is_a_named_invalid_under_a126_floor_and_reserves_unchanged(a126_block):
    """Verdict side: HOLDOUT_DEGENERATE is a named INVALID reason; one pulls one reserve, three read
    UNREAD (8 valid seeds, 2 reserves); the per-block degenerate share is a report-only field."""
    seeds = list(a126_block)

    def per(degenerate, n):
        out = _a126_per(seeds, n=n)
        for i in degenerate:
            arms = _a126_arms()
            arms["K1g_PERM"] = {
                "role": "K1g_PERM",
                "before": _k1g_rec("K1g_PERM")["before"],
                "perm": rh._k1g_perm(_no_prior(_counts(34, 1)), seeds[i]),
            }
            c = rh.c7_seed(arms, "A12.6")
            assert c["positive_control_invalid"] == rh.K1G_PERM_HOLDOUT_DEGENERATE
            assert "K1g_PERM" not in c["incomplete"] and c["positive_control"] is False
            out[seeds[i]] = _per_seed(c7=c)
        return out

    v = rh.verdict(per((), 8), seeds[:8])
    assert v["verdict"] == "PASS"
    assert v["positive_control_precondition"]["degenerate_share"] == "0 of 8"
    assert rh.reserves_needed(per((2,), 8), seeds[:8]) == 1
    v = rh.verdict(per((2,), 9), seeds[:9])
    assert v["verdict"] == "PASS" and not v["invalid_seeds"], v
    assert v["positive_control_precondition"]["degenerate_share"] == "1 of 9"
    assert v["positive_control_precondition"]["invalid_seeds"] == [seeds[2]]
    p = per((0, 1, 2), 10)
    assert rh.reserves_needed(p, seeds) == rh.MAX_RESERVES + 1
    v = rh.verdict(p, seeds)
    assert (
        v["verdict"] == "UNREAD"
        and v["positive_control_precondition"]["degenerate_share"] == "3 of 10"
    )


def test_a_recorded_block_reports_no_degenerate_share(monkeypatch):
    monkeypatch.setenv("R2_CONFIRMATORY_GO", "P3")
    per = {s: _per_seed(c7=rh.c7_seed(_k1g_arms())) for s in P3_BLOCK}
    pre = rh.verdict(per, list(P3_BLOCK))["positive_control_precondition"]
    assert "degenerate_share" not in pre, "a recorded or A12.5 reading is unchanged"


# ---- 2026-12-10: the fresh P3 block 15120-15129 (A12.6 freeze confirmed by A and B) ------------


@pytest.mark.parametrize("go", ["P2", "P3"])
def test_the_rerun_blocks_15100_15119_are_refused_to_execute_and_still_readable(monkeypatch, go):
    monkeypatch.setenv("R2_CONFIRMATORY_GO", go)
    block = tuple(range(15100, 15110)) if go == "P2" else tuple(range(15110, 15120))
    assert set(block) <= set(rh.SPENT_SEEDS)
    for seed in (block[0], block[-1]):
        with pytest.raises(ValueError, match=rf"\[{seed}\] are SPENT"):
            rh.check_seeds([seed])
    assert rh.check_seeds(block, reading=True) == go, "the recorded rerun data stays readable"
    assert rh._block_entry(go, block[:8])[1]["semantics"] == "A12.5"


def test_the_fresh_p3_block_resolves_to_a126_with_the_k1g_perm_role(monkeypatch, tmp_path):
    monkeypatch.setenv("R2_CONFIRMATORY_GO", "P3")
    seeds = tuple(range(15120, 15130))
    assert rh.PART_SEEDS["P3"] == seeds and not set(seeds) & set(rh.SPENT_SEEDS)
    assert rh.check_seeds(seeds) == "P3", "the fresh block executes"
    label, entry = rh._block_entry("P3", seeds[:8])
    assert label == "15120-15129" and entry["semantics"] == "A12.6"
    assert entry["seeds"] == seeds[:8] and entry["reserves"] == (15128, 15129)
    assert rh._reserve_block("P3", list(seeds))
    assert rh._p3_semantics([15120]) == "A12.6"
    launched = []

    def child(args, **kwargs):
        launched.append(args[3])
        return rh.subprocess.CompletedProcess(args, 0, stdout="", stderr="")

    monkeypatch.setattr(rh.subprocess, "run", child)
    rh.run_seed(15120, tmp_path)
    assert launched == [r for r, _ in rh.P3_ROLES_A126] and "K1g_PERM" in launched
    per = {s: _per_seed(c7=rh.c7_seed(_a126_arms(), "A12.6")) for s in seeds[:8]}
    assert rh.verdict(per, list(seeds[:8]))["verdict"] == "PASS"
    pos = {s: _per_seed(c7=rh.c7_seed(_k1g_arms())) for s in seeds[:8]}
    with pytest.raises(ValueError, match="K1g_POS"):
        rh.verdict(pos, list(seeds[:8]))


def test_the_campaign_driver_runs_the_fresh_block_unchanged(monkeypatch, tmp_path):
    """The driver needs no change for A12.6: it runs the 8 block seeds, then the reserve a
    HOLDOUT_DEGENERATE seed pulls, and reads once (run_seed and verdict take the registry's tag)."""
    from test_r2_a12 import _load

    driver = _load("r2_resumable_campaign")
    monkeypatch.setenv("R2_CONFIRMATORY_GO", "P3")
    seeds = list(range(15120, 15130))
    ran, read = [], []

    def fake_per(out, run, base_src):
        out = {}
        for s in run:
            arms = _a126_arms()
            if s == 15122:
                arms["K1g_PERM"] = {
                    "role": "K1g_PERM",
                    "before": _k1g_rec("K1g_PERM")["before"],
                    "perm": rh._k1g_perm(_no_prior(_counts(34, 1)), s),
                }
            out[s] = _per_seed(c7=rh.c7_seed(arms, "A12.6"))
        return out

    monkeypatch.setattr(driver, "run_jobs", lambda o, s, h, b, resume_check=True: ran.append(s))
    monkeypatch.setattr(driver, "per_seed_of", fake_per)
    monkeypatch.setattr(driver, "read", lambda o, s, b, label: read.append((list(s), label)))
    driver.campaign(tmp_path, seeds, ["r2"], None, "counted P3 A12.6, win32")
    assert ran == [seeds[:8], seeds[:9]]
    assert read == [(seeds[:9], "counted P3 A12.6, win32")]
    v = rh.verdict(fake_per(None, seeds[:9], None), seeds[:9])
    assert (
        v["verdict"] == "PASS"
        and v["positive_control_precondition"]["degenerate_share"] == "1 of 9"
    )
