"""specs/022 T111 (G3): the growth CHALLENGER arms CLONE and CLONE_PERM.

g3-growth-challengers-DESIGN-1221.md D2. Fixture reds and construction checks only: the exposed dev
seed 9000 on the ii.xor fixture, TRAIN's epochs cut to 2. No registered family is read and no arm
outcome is read. Both challengers are unregistered; one test registers them by monkeypatch, for
itself only, to check the spend-row record.
"""

import copy
import hashlib
import platform
import random
import sys

import pytest

from snn_data_lake.growth.candidate_lifecycle import contribution
from snn_data_lake.growth.grown_cascade import Link
from snn_data_lake.growth.grown_code import GrownUnit, segment_psp
from snn_data_lake.growth.growth_loop import BudgetValues, Ledger, make_admission, trace_train
from snn_data_lake.growth.placement import DENSITY_FIXTURE_PER_MM2
from snn_data_lake.instruments import growth_campaign as gc
from snn_data_lake.readout import taught_problems as tp

SEED = 9000
TRAIN = {**gc.TRAIN, "epochs": 2}  # fixture: fewer training epochs than V5's 20, for speed
N_IN, N_LABELS = 52, 9

#: sha256 of the DEFAULT source's two draws (3 slots, then 2; k = 2) on this fixture, taken on the
#: PRE-BUILD code (d4829a963, before any challenger line), with an empty segment and again with
#: `_planted()`. Float bytes are platform-keyed (port-golden rule): an unpinned platform skips,
#: disclosed, and the platform-free red below runs everywhere. The win32 pin is owed from the
#: owner's machine.
PRE_BUILD_DIGEST = {
    ("linux", "x86_64"): "466bae71413c0af9a0d00b697e21f51f623018d1ad71c9d0f87231642c3218e2",
}


def _arm(segment=()):
    arm = gc.ArmLearner(
        tp.canonical_incumbent(SEED), tp.PROBLEMS["ii.xor"], SEED, t_post_g=gc.T_POST_G
    )
    arm._install(segment)
    return arm


def _line(uid, line, *, sign=1, **kw):
    """A unit driven through one input line only (weight 5.0), its output synapses at zero."""
    w = tuple(5.0 if k == line else 0.0 for k in range(N_IN))
    return GrownUnit(uid, w, 1.0, 12, sign, (0.0,) * N_LABELS, **kw)


def _dead(uid):
    return GrownUnit(uid, (0.0,) * N_IN, 1.0, 12, 1, (0.0,) * N_LABELS)


def _planted():
    """E parents 90 (line 28), 94 (90's twin: a tie) and 91 (line 41); I parent 96. Never
    parents: 92 (dead, score 0), 93 (silenced) and 95 (linked). Every output synapse is zero,
    so the residual is the empty segment's."""
    link = Link(source=90, sign=1, weight=0.5, delay=0, distance_um=0.0, um_per_step=1.0)
    return (
        _line(90, 28),
        _line(91, 41),
        _dead(92),
        _line(93, 51, active=False),
        _line(94, 28),
        _line(95, 31, pre=(link,), depth=1, chain=2),
        _line(96, 51, sign=-1),
    )


def _score(arm, unit):
    """The candidates' own scorer: Eq. 6 on the validation residual of the CURRENT drives."""
    val = arm.validation_rows()
    residual = [[y - p for y, p in zip(r[1], r[2], strict=True)] for r in val]
    return contribution(
        [segment_psp((unit,), r[0], TRAIN["tau"], gc.T_POST_G)[0] for r in val], residual
    )


def _rebuild(arm, start, uids, sign):
    """One slot's kept candidate, rebuilt from `start` with V7's streams and the Eq. 6 pick."""
    t, items = TRAIN, arm.trace_items()
    best = None
    for uid in uids:
        row = trace_train(
            list(start),
            t["threshold"],
            t["window"],
            t["tau"],
            items,
            t["eta"],
            t["epochs"],
            seed=gc._unit_stream("candidate", SEED, uid),
        )
        unit = GrownUnit(uid, row, t["threshold"], t["window"], sign, (0.0,) * N_LABELS)
        score = _score(arm, unit)
        if best is None or score > best[0]:
            best = (score, unit)
    return best[1]


def _digest(draws):
    rows = [
        [(u.unit_id, u.w_in, u.threshold, u.window, u.sign, u.out, u.active, u.pre) for u in units]
        + [evals]
        for units, evals in draws
    ]
    return hashlib.sha256(repr(rows).encode()).hexdigest()


def _default_draws(segment):
    source = gc.targeted_source(_arm(segment), train=TRAIN, k=2)
    return [source(3), source(2)]


def _admission():
    return make_admission(
        site=(0.5 / 14, 1.5 / 4),
        centre_um=(0.0, 0.0),
        density_per_mm2=DENSITY_FIXTURE_PER_MM2,
        seed=SEED,
    )  # fixture values, as growth_loop's own self-check uses


def _ledger(tmp_path):
    return Ledger(tmp_path / "lake.bin", BudgetValues(first=tp.FIRST_BUDGET, beta=None))


# ---- reds 1-2: the default source is unchanged -------------------------------------------------
@pytest.mark.skipif(
    (sys.platform, platform.machine()) not in PRE_BUILD_DIGEST,
    reason="no pre-build digest pinned for this platform (float bytes are platform-keyed)",
)
def test_the_default_source_is_byte_identical_to_the_pre_build_code():
    pin = PRE_BUILD_DIGEST[(sys.platform, platform.machine())]
    assert _digest(_default_draws(())) == pin
    assert _digest(_default_draws(_planted())) == pin


def test_the_default_source_never_starts_from_an_existing_unit():
    """Platform-free: eligible parents in the segment change nothing in the default draws."""
    assert _default_draws(_planted()) == _default_draws(())


# ---- reds 3-5: the names, the registry and the refusals ----------------------------------------
@pytest.mark.parametrize("name", ["CLONE", "CLONE_PERM"])
def test_challengers_are_not_arms_and_the_frozen_runners_refuse_them(tmp_path, name):
    assert name not in gc.ARMS
    with pytest.raises(ValueError):
        gc.run_arm(name, _arm(), _ledger(tmp_path))
    root = tmp_path / "campaign"
    root.mkdir()
    with pytest.raises(ValueError):
        gc.arm_home(root, "dev", SEED, name)
    assert list(root.iterdir()) == []


def test_the_registry_is_empty_and_the_p3_row_is_dated():
    assert gc.CHALLENGERS == {"CLONE": "best", "CLONE_PERM": "perm"}
    assert gc.CHALLENGER_RECORDS == {"CLONE": None, "CLONE_PERM": None}
    assert not set(gc.CHALLENGERS) & set(gc.ARMS)
    assert gc.CHALLENGER_P3_EXPIRES == "2027-03-31"


def test_run_challenger_refuses_unknown_and_unregistered_names_before_any_write(tmp_path):
    ledger = _ledger(tmp_path)
    for name, refusal in (
        ("TARGETED", ValueError),
        ("COL", ValueError),
        ("CLONE", PermissionError),
        ("CLONE_PERM", PermissionError),
    ):
        arm = _arm()
        with pytest.raises(refusal):
            gc.run_challenger(name, arm, ledger, admission=_admission(), epochs=2, train=TRAIN, k=1)
        assert arm.segment == () and arm.epochs_taught == 0
    assert ledger.rows() == []


@pytest.mark.parametrize(
    "bad",
    [
        {"clone": "random"},
        {"clone": "best", "shuffle": True},
        {"clone": "perm", "masked": (0,)},
        {"clone": "best", "negatives": ((0,) * N_IN,)},
    ],
)
def test_clone_refuses_an_unknown_start_and_every_unregistered_combination(bad):
    with pytest.raises(ValueError):
        gc.targeted_source(_arm(), train=TRAIN, k=1, **bad)


# ---- reds 6-9: the clone rule ------------------------------------------------------------------
def test_the_planted_segments_scores_are_the_fixtures_premise():
    """Not a challenger read: the planted parents' Eq. 6 order red 6 relies on (90 ties 94)."""
    arm = _arm(_planted())
    score = {u.unit_id: _score(arm, u) for u in arm.segment if not u.pre}
    assert score[90] == score[94] > score[91] > 0.0
    assert score[96] > 0.0 and score[92] == 0.0 and score[93] == 0.0


def test_clone_starts_each_slot_from_its_signs_ranked_parent_and_selects_as_targeted():
    arm = _arm(_planted())
    source = gc.targeted_source(arm, train=TRAIN, k=2, clone="best")
    units, evals = source(5)
    # E slots cycle over the E parents ranked by score, ties to the lowest id; the I slot takes
    # the I parent
    assert source.parents == [[90, 94, 91, 90, 96]]
    parent = {u.unit_id: u for u in arm.segment}
    for i, (unit, pid) in enumerate(zip(units, source.parents[0], strict=True)):
        assert unit == _rebuild(arm, parent[pid].w_in, (2 * i, 2 * i + 1), gc._sign(i, 5))
    n_val = len(arm.validation_rows())
    # five units scored: 90, 91, 92, 94 and 96 (the silenced and the linked unit are not)
    assert evals == 5 * 2 * (len(arm.texts) * TRAIN["epochs"] + n_val) + 5 * n_val


def test_perm_starts_from_the_same_parent_permuted_by_the_parents_own_stream():
    arm = _arm(_planted())
    source = gc.targeted_source(arm, train=TRAIN, k=2, clone="perm")
    units, _ = source(5)
    assert source.parents == [[90, 94, 91, 90, 96]]
    parent = {u.unit_id: u for u in arm.segment}
    for i, (unit, pid) in enumerate(zip(units, source.parents[0], strict=True)):
        row = list(parent[pid].w_in)
        random.Random(gc._unit_stream("clone-perm", SEED, pid)).shuffle(row)
        assert sorted(row) == sorted(parent[pid].w_in) and row != list(parent[pid].w_in)
        assert unit == _rebuild(arm, row, (2 * i, 2 * i + 1), gc._sign(i, 5))


@pytest.mark.parametrize("start", ["best", "perm"])
def test_with_no_eligible_parent_the_clone_draws_the_default_units(start):
    """D2.4: an empty segment (every first batch) and a segment with no eligible parent start
    every slot flat; only the scored unit's evaluations differ."""
    for segment, scored in (((), 0), ((_dead(92), _line(93, 51, active=False)), 1)):
        units, evals = gc.targeted_source(_arm(segment), train=TRAIN, k=2)(3)
        arm = _arm(segment)
        source = gc.targeted_source(arm, train=TRAIN, k=2, clone=start)
        assert source(3) == (units, evals + scored * len(arm.validation_rows()))
        assert source.parents == [[None, None, None]]


@pytest.mark.parametrize("start", ["best", "perm"])
def test_parents_are_read_and_never_written(start):
    arm = _arm(_planted())
    digest, port = gc.TrialFork.digest(arm.learner), copy.deepcopy(arm.learner._g9_context)
    source = gc.targeted_source(arm, train=TRAIN, k=1, clone=start)
    source(3)
    source(2)
    assert arm.segment == _planted() and len(source.parents) == 2
    assert gc.TrialFork.digest(arm.learner) == digest and arm.learner._g9_context == port


# ---- red 10: the spend rows of a registered run ------------------------------------------------
@pytest.mark.parametrize("name", ["CLONE", "CLONE_PERM"])
def test_a_registered_challenger_tags_every_spend_row(tmp_path, monkeypatch, name):
    monkeypatch.setitem(gc.CHALLENGER_RECORDS, name, "fixture registration (this test only)")
    arm, ledger = _arm(), _ledger(tmp_path)
    out = gc.run_challenger(name, arm, ledger, admission=_admission(), epochs=2, train=TRAIN, k=1)
    assert set(out) == {"solved", "future_solved", "size", "state", "admitted"}  # shape only
    spends = [r for r in ledger.rows() if r.get("op") == "spend"]
    assert spends and all(r["challenger"] == name for r in spends)
    assert all(len(r["clone_parents"]) == 9 for r in spends)
    # the first batch: an empty segment, so TARGETED's draw
    assert spends[0]["clone_parents"] == [None] * 9
    assert sum(r["units"] for r in spends) == len(arm.segment)
    # every draw scored the whole admitted segment for parents: the loop reaches the parent rule
    n_val, before = len(arm.validation_rows()), 0
    for r in spends:
        assert r["evals"] == 9 * (len(arm.texts) * TRAIN["epochs"] + n_val) + before * n_val
        before += r["units"]
