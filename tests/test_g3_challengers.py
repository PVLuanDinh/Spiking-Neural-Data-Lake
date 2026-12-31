"""specs/022 T111 (G3): the growth CHALLENGER arms CLONE and CLONE_PERM.

g3-growth-challengers-DESIGN-1221.md D2 and its r1 lens folds. Fixture reds and construction
checks only: the ii.xor fixture, TRAIN's epochs cut to 2, on dev seed 9016 (r3, lens A A6/A7: a
dev seed outside every registered family and outside (h)'s halves 9000-9015, which a registration
now refuses); the default source's pinned draws (reds 1-2) stay on dev seed 9000, where their
pre-build digest was taken, and draw from no clone. No registered family is read and no arm
outcome is read. Both challengers are unregistered. The clone source itself refuses an
unregistered challenger (r1 fold 1), so every test that draws from it registers the challengers
by monkeypatch (`_register`), for itself only, on the fixture seed alone.
"""

import copy
import datetime
import hashlib
import platform
import random
import sys

import pytest

from snn_data_lake.gates import sample_size_gate as sg
from snn_data_lake.growth.candidate_lifecycle import contribution
from snn_data_lake.growth.grown_cascade import Link
from snn_data_lake.growth.grown_code import GrownUnit, segment_psp
from snn_data_lake.growth.growth_loop import BudgetValues, Ledger, make_admission, trace_train
from snn_data_lake.growth.placement import DENSITY_FIXTURE_PER_MM2
from snn_data_lake.instruments import growth_campaign as gc
from snn_data_lake.readout import taught_problems as tp

SEED = 9016  # r3 (A6/A7): a dev seed in no registered family and outside (h)'s 9000-9015
PIN_SEED = 9000  # reds 1-2 only: the default source's pre-build digest was taken on this seed
TRAIN = {**gc.TRAIN, "epochs": 2}  # fixture: fewer training epochs than V5's 20, for speed
N_IN, N_LABELS = 52, 9

#: sha256 of the DEFAULT source's two draws (3 slots, then 2; k = 2) on this fixture, taken on the
#: PRE-BUILD code (d4829a963, before any challenger line), with an empty segment and again with
#: `_planted()`. Float bytes are platform-keyed (port-golden rule): an unpinned platform skips,
#: disclosed, and the platform-free red below runs everywhere. linux/x86_64 below was measured
#: 2026-12-21 in the cloud build container (/home/claude/venv, CPython 3.14.6 free-threading, torch
#: 2.15.0+cu132, numpy 2.5.5 with scipy-openblas 0.3.34.237.2, native 62bb43d42ca5), and re-measured
#: the same day on a `git archive` of d4829a963 itself (r1 fold 7). win32/AMD64 measured 2026-12-21
#: on the owner's PC by the keeper (lane pre102-1221 AT d4829a963, native key 9928c813e5e4, CPython
#: 3.15.3, torch 2.15.0+cu132, numpy 2.5.5; empty and planted digests equal; record
#: /mnt/project-files/g3-pin-measure-1221.txt): byte-identical to linux/x86_64.
PRE_BUILD_DIGEST = {
    ("linux", "x86_64"): "466bae71413c0af9a0d00b697e21f51f623018d1ad71c9d0f87231642c3218e2",
    ("win32", "AMD64"): "466bae71413c0af9a0d00b697e21f51f623018d1ad71c9d0f87231642c3218e2",
}


NOTE = "specs/022-unified-brain-arc/evidence/g3-growth-challengers-DESIGN-1221.md"


def _register(monkeypatch, *names, seeds=(SEED,)):
    """A TEST-ONLY registration in the r1 record shape (fold 1), for the calling test alone."""
    for name in names:
        record = {"prereg": "fixture registration (this test only)", "seeds": seeds}
        monkeypatch.setitem(gc.CHALLENGER_RECORDS, name, record)


def _arm(segment=(), seed=SEED):
    arm = gc.ArmLearner(
        tp.canonical_incumbent(seed), tp.PROBLEMS["ii.xor"], seed, t_post_g=gc.T_POST_G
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


def _feature(arm, unit):
    """A unit's validation feature: its PSP on every validation presentation."""
    return [segment_psp((unit,), r[0], TRAIN["tau"], gc.T_POST_G)[0] for r in arm.validation_rows()]


def _score(arm, unit):
    """The candidates' own scorer: Eq. 6 on the validation residual of the CURRENT drives."""
    residual = [[y - p for y, p in zip(r[1], r[2], strict=True)] for r in arm.validation_rows()]
    return contribution(_feature(arm, unit), residual)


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
    source = gc.targeted_source(_arm(segment, seed=PIN_SEED), train=TRAIN, k=2)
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


BAD_COMBINATIONS = [
    {"clone": "random"},
    {"clone": "best", "shuffle": True},
    {"clone": "perm", "masked": (0,)},
    {"clone": "best", "negatives": ((0,) * N_IN,)},
]


@pytest.mark.parametrize("bad", BAD_COMBINATIONS)
def test_clone_refuses_an_unknown_start_and_every_unregistered_combination(bad):
    with pytest.raises(ValueError):
        gc.targeted_source(_arm(), train=TRAIN, k=1, **bad)


@pytest.mark.parametrize("bad", BAD_COMBINATIONS)
def test_a_registration_does_not_admit_an_unregistered_combination(monkeypatch, bad):
    _register(monkeypatch, "CLONE", "CLONE_PERM")
    with pytest.raises(ValueError):
        gc.targeted_source(_arm(), train=TRAIN, k=1, **bad)


# ---- r1 fold 1: the registry guards the mechanism, not only the name ---------------------------
@pytest.mark.parametrize("start", ["best", "perm"])
def test_the_clone_source_itself_refuses_an_unregistered_challenger(tmp_path, start):
    """r0's hole (lenses A and B): `run_arm("TARGETED", source=targeted_source(arm, clone=...))`
    ran an unregistered clone with no row tag. The source now refuses before any draw."""
    arm, ledger = _arm(_planted()), _ledger(tmp_path)
    with pytest.raises(PermissionError):
        gc.run_arm(
            "TARGETED",
            arm,
            ledger,
            admission=_admission(),
            epochs=2,
            source=gc.targeted_source(arm, train=TRAIN, k=1, clone=start),
        )
    assert ledger.rows() == [] and arm.segment == _planted() and arm.epochs_taught == 0


NOT_REGISTRATIONS = [
    "fixture registration (r0's shape: a bare string)",
    {"prereg": "x.md"},
    {"seeds": (SEED,)},
    {"prereg": " ", "seeds": (SEED,)},
    {"prereg": 7, "seeds": (SEED,)},
    {"prereg": "x.md", "seeds": ()},
    {"prereg": "x.md", "seeds": [SEED]},
    {"prereg": "x.md", "seeds": (SEED, True)},
    {"prereg": "x.md", "seeds": (SEED, 8999)},
    {"prereg": "x.md", "seeds": (SEED, 10000)},
    {"prereg": "x.md", "seeds": (SEED,), "go": True},
    {},
    0,
]


@pytest.mark.parametrize("record", NOT_REGISTRATIONS, ids=range(len(NOT_REGISTRATIONS)))
def test_a_record_that_does_not_name_a_prereg_and_a_seed_block_is_refused(
    tmp_path, monkeypatch, record
):
    """The record names its pre-registration and its seed block, {"prereg": path, "seeds": a
    non-empty tuple of int seeds inside G3's block}; anything else registers nothing."""
    ledger = _ledger(tmp_path)
    for name, start in gc.CHALLENGERS.items():
        monkeypatch.setitem(gc.CHALLENGER_RECORDS, name, record)
        arm = _arm()
        with pytest.raises(PermissionError):
            gc.targeted_source(arm, train=TRAIN, k=1, clone=start)
        with pytest.raises(PermissionError):
            gc.run_challenger(name, arm, ledger, admission=_admission(), epochs=2, train=TRAIN, k=1)
        assert arm.segment == () and arm.epochs_taught == 0
    assert ledger.rows() == []


#: r3 (lens A A6): seeds no challenger record may hold: (h)'s setting and check halves 9000-9015,
#: the confirmatory family and its reserve 9400-9415, every other registered family of G3 (feed
#: 9200-9215, T1 9300-9315, retention 9440-9455) and the old block 9100-9115 (exposed / withdrawn)
FAMILY_SEEDS = [9000, 9008, 9015, 9400, 9407, 9408, 9415]
FAMILY_SEEDS += [9200, 9215, 9300, 9315, 9440, 9455, 9100, 9115]


@pytest.mark.parametrize("family_seed", FAMILY_SEEDS)
def test_a_record_holding_a_registered_family_or_h_half_seed_is_refused(
    tmp_path, monkeypatch, family_seed
):
    """A6: the record's block admitted any seed of 9000-9999, so a dev smoke could land on (h)'s
    setting half or a registered family. A block touching one registers nothing, with nothing
    written, even for an arm on a seed that is otherwise in the block."""
    _register(monkeypatch, "CLONE", "CLONE_PERM", seeds=(SEED, family_seed))
    ledger = _ledger(tmp_path)
    for name, start in gc.CHALLENGERS.items():
        arm = _arm()
        with pytest.raises(PermissionError, match="registered family"):
            gc.targeted_source(arm, train=TRAIN, k=1, clone=start)
        with pytest.raises(PermissionError, match="registered family"):
            gc.run_challenger(name, arm, ledger, admission=_admission(), epochs=2, train=TRAIN, k=1)
        assert arm.segment == () and arm.epochs_taught == 0
    assert ledger.rows() == []


def test_a_registered_challenger_runs_only_on_its_registered_seed_block(tmp_path, monkeypatch):
    _register(monkeypatch, "CLONE", "CLONE_PERM", seeds=(SEED + 1, SEED + 2))
    ledger = _ledger(tmp_path)
    for name, start in gc.CHALLENGERS.items():
        arm = _arm()
        with pytest.raises(PermissionError):
            gc.targeted_source(arm, train=TRAIN, k=1, clone=start)
        with pytest.raises(PermissionError):
            gc.run_challenger(name, arm, ledger, admission=_admission(), epochs=2, train=TRAIN, k=1)
        assert arm.segment == () and arm.epochs_taught == 0
    assert ledger.rows() == []


# ---- r1 fold 2: the P3 row's expiry is read against today -------------------------------------
def test_the_challenger_p3_row_has_not_outlived_its_expiry():
    """P3 (D2.9): owner G3, dated 2026-12-21, expiry 2027-03-31: registered or deleted by then
    (the form of the retired stop_rule and out_band P3 lines)."""
    assert gc.CHALLENGER_P3_EXPIRES == "2027-03-31"
    assert datetime.date.today() <= datetime.date(2027, 3, 31) or all(
        gc.CHALLENGER_RECORDS.values()
    ), "the CLONE/CLONE_PERM P3 row is past 2027-03-31 unregistered: register them or delete them"


# ---- r1 fold 5: the note is declared not a pre-registration -----------------------------------
def test_the_design_note_is_declared_not_a_pre_registration_and_the_gate_is_quiet_on_it():
    assert NOTE in sg.NOT_PREREGISTRATIONS and NOTE not in sg.GRANDFATHERED
    assert [r for r in sg.check().reds if r.where == NOTE] == []


# ---- reds 6-9: the clone rule ------------------------------------------------------------------
def test_the_planted_segments_scores_are_the_fixtures_premise():
    """Not a challenger read: the planted parents' Eq. 6 order red 6 relies on (90 ties 94)."""
    arm = _arm(_planted())
    score = {u.unit_id: _score(arm, u) for u in arm.segment if not u.pre}
    assert score[90] == score[94] > score[91] > 0.0
    assert score[96] > 0.0 and score[92] == 0.0 and score[93] == 0.0


def test_clone_starts_each_slot_from_its_signs_ranked_parent_and_selects_as_targeted(monkeypatch):
    _register(monkeypatch, "CLONE")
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


def test_perm_starts_from_the_same_parent_permuted_by_the_parents_own_stream(monkeypatch):
    _register(monkeypatch, "CLONE_PERM")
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
def test_with_no_eligible_parent_the_clone_draws_the_default_units(monkeypatch, start):
    """D2.4: an empty segment (every first batch) and a segment with no eligible parent start
    every slot flat; only the scored unit's evaluations differ."""
    _register(monkeypatch, "CLONE", "CLONE_PERM")
    for segment, scored in (((), 0), ((_dead(92), _line(93, 51, active=False)), 1)):
        units, evals = gc.targeted_source(_arm(segment), train=TRAIN, k=2)(3)
        arm = _arm(segment)
        source = gc.targeted_source(arm, train=TRAIN, k=2, clone=start)
        assert source(3) == (units, evals + scored * len(arm.validation_rows()))
        assert source.parents == [[None, None, None]]


@pytest.mark.parametrize("start", ["best", "perm"])
def test_parents_are_read_and_never_written(monkeypatch, start):
    _register(monkeypatch, "CLONE", "CLONE_PERM")
    arm = _arm(_planted())
    digest, port = gc.TrialFork.digest(arm.learner), copy.deepcopy(arm.learner._g9_context)
    source = gc.targeted_source(arm, train=TRAIN, k=1, clone=start)
    source(3)
    source(2)
    assert arm.segment == _planted() and len(source.parents) == 2
    assert gc.TrialFork.digest(arm.learner) == digest and arm.learner._g9_context == port


@pytest.mark.parametrize("start", ["best", "perm"])
def test_each_slot_records_whether_its_kept_unit_has_its_parents_feature(monkeypatch, start):
    """r1 fold 4 (lens B): specialisation can leave a clone with its parent's validation feature
    (a duplicate, (g)'s dilution case). Per slot: None for a flat start, else whether the kept
    unit's feature equals its parent's (never the permuted twin's) on the draw's validation rows."""
    _register(monkeypatch, "CLONE", "CLONE_PERM")
    arm = _arm(_planted())
    source = gc.targeted_source(arm, train=TRAIN, k=2, clone=start)
    units, _ = source(5)
    parent = {u.unit_id: u for u in arm.segment}
    slots = zip(units, source.parents[0], strict=True)
    assert source.same_as_parent == [
        [_feature(arm, u) == _feature(arm, parent[pid]) for u, pid in slots]
    ]
    for segment in ((), (_dead(92),)):  # no eligible parent: every slot flat, every entry None
        flat = gc.targeted_source(_arm(segment), train=TRAIN, k=1, clone=start)
        flat(3)
        assert flat.same_as_parent == [[None, None, None]]


# ---- red 10: the spend rows of a registered run ------------------------------------------------
@pytest.mark.parametrize("name", ["CLONE", "CLONE_PERM"])
def test_a_registered_challenger_tags_every_spend_row(tmp_path, monkeypatch, name):
    _register(monkeypatch, name)
    arm, ledger = _arm(), _ledger(tmp_path)
    out = gc.run_challenger(name, arm, ledger, admission=_admission(), epochs=2, train=TRAIN, k=1)
    assert set(out) == {"solved", "future_solved", "size", "state", "admitted"}  # shape only
    spends = [r for r in ledger.rows() if r.get("op") == "spend"]
    assert spends and all(r["challenger"] == name for r in spends)
    assert all(len(r["clone_parents"]) == 9 for r in spends)
    for r in spends:
        # r1 fold 3: the batch's count of slots that took a parent, readable without a recount
        assert r["cloned"] == sum(p is not None for p in r["clone_parents"])
        # r1 fold 4: one "same feature as parent" entry per slot, None exactly at a flat start
        assert [s is None for s in r["same_as_parent"]] == [p is None for p in r["clone_parents"]]
        # r1 fold 6: the fixture's train/k overrides of V5 and V3 are on every row
        assert r["overrides"] == {"epochs": 2, "k": 1}
    # the first batch: an empty segment, so TARGETED's draw
    assert spends[0]["clone_parents"] == [None] * 9 and spends[0]["cloned"] == 0
    assert sum(r["units"] for r in spends) == len(arm.segment)
    # every draw scored the whole admitted segment for parents: the loop reaches the parent rule
    n_val, before = len(arm.validation_rows()), 0
    for r in spends:
        assert r["evals"] == 9 * (len(arm.texts) * TRAIN["epochs"] + n_val) + before * n_val
        before += r["units"]
