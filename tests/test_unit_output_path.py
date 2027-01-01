"""G3 unit-source part 2 (output path, a2 owner-scoped) REDS: DESIGN
g3-unit-output-path-DESIGN-1207.md r1, sections 8 and 11.8 (A+B confirmed for build 2026-12-07
09:25Z at e962a18c). Written before any code.

Strict xfails fail only by a missing name or keyword until the code exists; building it turns each
into a pass. The fixture-rule reds exercise the Step 0' pick function in tests/unit_source_step0.py.
"""

import pytest


# ---- 1. R-SCOPE-DEFAULT / 9. R-SEED-UNIT / 12. R-SCOPE-REPLAY ------------------------------------
def test_r_scope_default_owner_only():
    """A new unit's scope is [owner] at birth; a non-owner actor's feed for it reads as zero."""
    from snn_data_lake.readout.posed_problem import scope_of

    assert scope_of({"unit_id": 7, "problem_id": "P", "scope": ["P"]}) == ("P",)
    assert scope_of({"unit_id": 7, "problem_id": "P"}) is None  # a1-era row: no scope field


def test_r_scope_feed_masks_non_owner():
    """feed_for(actor) zeroes every column whose unit's scope excludes the actor."""
    from snn_data_lake.readout.posed_problem import scoped_feed

    feed = [[0.5, 0.25], [0.5, -0.25]]
    scopes = (("P",), ("Q",))
    assert scoped_feed(feed, scopes, "P") == [[0.5, 0.0], [0.5, 0.0]]
    assert scoped_feed(feed, scopes, "Q") == [[0.0, 0.25], [0.0, -0.25]]


def test_r_scope_replay_rebuilds_exactly():
    """Scope = birth row scope + grant rows, in journal order; a carrier cannot widen it."""
    from snn_data_lake.readout.posed_problem import replay_scopes

    births = [{"unit_id": 1, "scope": ["P"]}, {"unit_id": 2, "scope": ["Q"]}]
    assert replay_scopes(births, grants=[]) == {1: ("P",), 2: ("Q",)}


# ---- 2. R-SCOPE-TRIPWIRE / 3. R-SCOPE-FROZEN / 13. R-GRANT-RESERVED ------------------------------
def test_r_grant_replays_in_order_as_a_new_object():
    """The grant op is built (G10, tests/test_g10_set_grant.py): a reader joins the list of each
    named unit, once; the lists it started from stay as they were."""
    from snn_data_lake.readout.posed_problem import PosedRefused, granted_scopes, replay_scopes

    births = [{"unit_id": 1, "scope": ["P"]}, {"unit_id": 2, "scope": ["Q"]}, {"unit_id": 3}]
    gifts = [{"problem_id": "Q", "unit_ids": [1]}, {"problem_id": "A", "unit_ids": [1, 2]}]
    lists = {1: ("A", "P", "Q"), 2: ("A", "Q"), 3: None}
    assert replay_scopes(births, gifts) == lists
    for again in ({"problem_id": "Q", "unit_ids": [2]}, {"problem_id": "Q", "unit_ids": [3]}):
        with pytest.raises(PosedRefused, match="HEARD_TWICE"):
            granted_scopes(lists, again)
    before = {1: ("P",)}
    assert granted_scopes(before, gifts[0]) == {1: ("P", "Q")} and before == {1: ("P",)}


def test_r_scope_tripwire_kept():
    """The door keeps non-owner step 2/3 checks as tripwires: a planted leak (scope bypassed) is
    refused."""
    from snn_data_lake.engine.brain import Brain

    assert callable(Brain._g9_scope_tripwire)


# ---- 4. R-CASCADE-SCOPE --------------------------------------------------------------------------
def test_r_cascade_scope():
    from snn_data_lake.readout.posed_problem import scoped_afferents

    aff = {2: ((3, 0.4),)}  # unit 2 receives from unit 1's spike at t=3
    assert scoped_afferents(aff, {1: ("P",), 2: ("Q",)}, sources={2: (1,)}) == {2: ()}


# ---- 5/11. R-COLUMN-FROM-CERT / R-NO-LABEL-LINES, 16. R-Y-FROM-LICENCE ---------------------------
def test_r_column_rule_constants_and_label():
    from snn_data_lake.growth import growth_loop as gl

    assert (gl.COLUMN_RULE, gl.COLUMN_L, gl.COLUMN_F0) == ("witness_lines_v1", 8, 0.5)
    assert gl.COLUMN_LABEL == (
        "column by witness sensitivity (heuristic); L=8, f0=0.5 chosen, not derived"
    )


def test_r_column_top_l_by_sensitivity():
    """column = f0*sign(d_l) on the L lines of largest |d_l| among keyed lines, 0 elsewhere; ties by
    line."""
    from snn_data_lake.growth.growth_loop import column_from_sensitivity

    d = {3: 0.2, 5: -0.9, 7: 0.9, 9: 0.0, 11: -0.1}
    col = column_from_sensitivity(d, n=16, L=2, f0=0.5)
    assert col[5] == -0.5 and col[7] == 0.5 and sum(1 for x in col if x) == 2


def test_r_no_label_lines():
    """A column request naming label neurons (the BYPASS form) is refused."""
    from snn_data_lake.growth.growth_loop import column_from_sensitivity

    with pytest.raises(ValueError, match="BYPASS"):
        column_from_sensitivity({"GOAL": 1.0}, n=16, L=1, f0=0.5)


@pytest.mark.parametrize(
    "kind,source",
    [
        ("CAPACITY_IN_BAND", "band"),
        ("CAPACITY_AT_RESOLUTION", "band"),
        ("CAPACITY_IN_CONE", "cone"),
    ],
)
def test_r_y_from_licence(kind, source):
    from snn_data_lake.growth.growth_loop import y_source

    assert y_source(kind) == source


# ---- 6. R-COLUMN-ONE-SOURCE / 15. R-PROJECTIONS-TEST-ONLY ----------------------------------------
def test_r_projections_test_only():
    """RE-DATED 2026-12-15 (F5 lift, A+B route c; re-dated, not deleted): 11.7's test-only clause is
    retired; non-zero columns are drawn by join_law_ordinal.v1 and recomputed at bind
    (tests/test_g3_f5_feed_law.py), and the live home refuses them at bind and boot."""
    from snn_data_lake.growth import growth_loop

    assert growth_loop.FEED_COLUMNS_LIVE_REFUSED is True
    assert not hasattr(growth_loop, "PROJECTIONS_TEST_ONLY")


# ---- 7/14. R-COLUMN-BIRTH-ROW / R-COLUMN-OLD-BUILD -----------------------------------------------
def test_r_column_birth_fields():
    from snn_data_lake.growth.grower import COLUMN_BIRTH_FIELDS

    assert COLUMN_BIRTH_FIELDS == ("feed_column", "feed_rule", "scope")


# ---- 8. R-SHAM-COLUMN ----------------------------------------------------------------------------
def test_r_sham_column_same_law():
    from snn_data_lake.growth.growth_loop import sham_column

    keyed = list(range(40))
    a = sham_column("g9:candidate:9920:P:0", keyed, n=256, L=8, f0=0.5)
    assert a == sham_column("g9:candidate:9920:P:0", keyed, n=256, L=8, f0=0.5)
    assert sum(1 for x in a if x) == 8 and set(abs(x) for x in a if x) == {0.5}
    assert all(i in keyed for i, x in enumerate(a) if x)


# ---- 10/17. R-FIXTURE-RULE / R-FIXTURE-RULE-ARM (Step 0' tool) -----------------------------------
def test_r_fixture_rule_first_passing_in_list_order():
    import unit_source_step0 as s0

    checks = {
        "A": {"c1": True, "c2": False, "c3": True, "c4": True},
        "B": {"c1": True, "c2": True, "c3": True, "c4": True},
        "C": {"c1": True, "c2": True, "c3": True, "c4": True},
    }
    assert s0.pick_fixture(["A", "B", "C"], checks) == "B"
    assert s0.pick_fixture(["A"], checks) is None


def test_r_fixture_rule_arm_never_rstdp_brain():
    import unit_source_step0 as s0

    assert s0.CHECK3_ARM in ("RSTDP_D", "label_margin_v1")
    with pytest.raises(ValueError, match="RSTDP_BRAIN"):
        s0.check3_arm("RSTDP_BRAIN")


# ---- LAYER 2 (A+B 2026-12-07 12:47Z): the witness-sensitivity producer and the cascade line ---
# A's three reds (cover B's): a G-only change moves d_l, a delta-only change moves d_l, and on a
# toy LP d_l matches a finite-difference re-solve of the margin to first order (envelope theorem).
def test_r_witness_d_g_only_nonzero():
    from snn_data_lake.growth.growth_loop import witness_sensitivity

    rows0, deltas = [[1.0, 0.0], [0.0, 1.0]], [0.2, 0.3]
    rows1 = [[1.5, 0.0], [0.0, 1.0]]  # the probe moves only a G column entry
    d = witness_sensitivity([0.6, 0.4], [0.5, -0.25], (rows0, deltas), (rows1, deltas))
    assert d == pytest.approx(0.6 * 0.5 * 0.5) and d != 0.0


def test_r_witness_d_delta_only_nonzero():
    from snn_data_lake.growth.growth_loop import witness_sensitivity

    rows = [[1.0, 0.0], [0.0, 1.0]]
    d = witness_sensitivity([0.6, 0.4], [0.5, -0.25], (rows, [0.2, 0.3]), (rows, [0.2, 0.1]))
    assert d == pytest.approx(0.4 * -0.2) and d != 0.0


def _toy_margin(rows, deltas):
    """max m s.t. delta_r + rows_r . c >= m, |c_j| <= 1: (m, c, y) with y the margin-row multipliers
    (sum y = 1 since m is free)."""
    import numpy as np
    from scipy.optimize import linprog

    rows = np.asarray(rows, float)
    k = rows.shape[1]
    a_ub = np.hstack([-rows, np.ones((len(rows), 1))])
    res = linprog(
        np.r_[np.zeros(k), -1.0],
        A_ub=a_ub,
        b_ub=np.asarray(deltas, float),
        bounds=[(-1.0, 1.0)] * k + [(None, None)],
        method="highs",
    )
    assert res.status == 0
    return -res.fun, res.x[:k], -res.ineqlin.marginals


def test_r_witness_d_matches_finite_difference_two_lines():
    """Two pool lines, each probe moving BOTH a G column and a delta: d_l agrees with the re-solved
    margin's change / eps to first order, and the two lines rank the same way."""
    from snn_data_lake.growth.growth_loop import witness_sensitivity

    rows = [[1.0, 0.2], [-0.3, 1.0], [0.5, -0.7]]
    deltas = [0.1, 0.4, -0.2]
    m0, c, y = _toy_margin(rows, deltas)
    assert y.sum() == pytest.approx(1.0) and (y > 1e-6).sum() >= 2
    probes = {  # line -> (dG, ddelta) per unit of probe column
        0: ([[0.3, 0.0], [0.0, 0.0], [0.0, -0.2]], [0.0, 0.1, 0.05]),
        1: ([[0.0, 0.0], [0.0, 0.4], [-0.1, 0.0]], [0.2, 0.0, 0.0]),
    }
    eps = 1e-5
    d, fd = {}, {}
    for line, (dg, dd) in probes.items():
        r1 = [
            [a + eps * b for a, b in zip(ra, rb, strict=True)]
            for ra, rb in zip(rows, dg, strict=True)
        ]
        t1 = [a + eps * b for a, b in zip(deltas, dd, strict=True)]
        d[line] = witness_sensitivity(y, c, (rows, deltas), (r1, t1)) / eps
        fd[line] = (_toy_margin(r1, t1)[0] - m0) / eps
        assert d[line] == pytest.approx(fd[line], rel=1e-3, abs=1e-6)
    assert (d[0] > d[1]) == (fd[0] > fd[1])


def test_r_licence_multipliers_fail_closed():
    from snn_data_lake.growth.growth_loop import licence_multipliers

    with pytest.raises(ValueError, match="COLUMN_Y_UNAVAILABLE"):
        licence_multipliers("CAPACITY_IN_BAND", {"farkas_band": [1.0]}, 1)
    read = {"farkas_band": [1.0, 2.0, 9.0], "band_c": [3]}
    y, c = licence_multipliers("CAPACITY_IN_BAND", read, 2)
    assert (y, c) == ([1.0, 2.0], [3])


def test_r_scoped_cascade_refused_until_threaded():
    """A's dormancy line: with any scoped unit, an attachment whose source is a grown unit id is
    refused by name; label sources (today's only kind) pass; no scope = no check."""
    from snn_data_lake.readout.posed_problem import PosedRefused, refuse_scoped_cascade

    att = [{"source": "GOAL", "target": 2}, {"source": 1, "target": 2}]
    with pytest.raises(PosedRefused, match="G9_SCOPED_CASCADE"):
        refuse_scoped_cascade({2: ("P",)}, [1, 2], att)
    refuse_scoped_cascade({2: ("P",)}, [1, 2], att[:1])
    refuse_scoped_cascade({}, [1, 2], att)


def test_r_witness_column_restores_actor():
    """A's condition (12:59Z): the producer stages a probe unit on the owner actor and leaves it
    exactly as it found it (snapshot with object addresses masked, pool fingerprint, population
    state)."""
    import json
    import re

    from test_g9_posed_actor import _bind
    from unit_source_step0 import CHECK3_ARM, THETA, WINDOW, _seed_unit, check3_arm

    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.growth import growth_loop as gl
    from snn_data_lake.growth.grown_code import GrownUnit
    from snn_data_lake.readout import inseparable_problem as ip
    from snn_data_lake.readout.taught_problems import PROBLEMS
    from snn_data_lake.substrate import home

    pid = "i.S1C0"
    n_out = len(ip._probe().responses)
    with home.throwaway_home():
        home.require_isolated_home()
        b = make_brain(seed=0, persist=True)
        arm = check3_arm(CHECK3_ARM)
        _bind(b, problem_id=pid, origin="constructed", arm=arm, population=(_seed_unit(n_out),))
        a = b._g9_actors[pid]
        (epoch,) = PROBLEMS[pid].teach_epochs(0, 1)
        eps = list(epoch)
        episodes = [[(t.text, t.role, None) for t in ep] for ep in eps]
        labels = [ep[-1].label for ep in eps]

        def state():
            raw = json.dumps(a.snapshot(), default=repr, sort_keys=True)
            return (
                re.sub(r" at 0x[0-9a-fA-F]+", "", raw),
                a.reader.drive._pool.fingerprint(),
                a.population.state(),
                a.port,
            )

        before = state()
        probe = GrownUnit(101, (1.0,) * 52, THETA, WINDOW, 1, (0.0,) * n_out)  # +1: Dale ruling
        column, d, _ = gl.witness_column(a, probe, "CAPACITY_IN_BAND", episodes, labels)
        assert state() == before
        assert len(column) == len(a.population.feed) and any(d.values())


def test_r_bind_checked_refuses_a_column_the_bind_refuses():
    """B 14:03Z (Dale ruling): a planted / probe / k* unit passes the bind's own validation."""
    import pytest

    from snn_data_lake.growth import growth_loop as gl
    from snn_data_lake.growth.grown_code import GrownUnit

    def unit(sign):
        return GrownUnit(101, (1.0,) * 52, 1.0, 12, sign, (0.0,) * 9)

    feed = [[0.5] if k == 3 else [0.0] for k in range(256)]
    gl.bind_checked((unit(1),), feed)  # excitatory, +0.5: what the bind takes
    with pytest.raises(ValueError, match="REFUSED: unit 101 .sign -1.: synapse to pool unit 3"):
        gl.bind_checked((unit(-1),), feed)
    with pytest.raises(ValueError, match="REFUSED"):
        gl.bind_checked((unit(1),), [[-v for v in row] for row in feed])


@pytest.mark.parametrize("signed", [False, True])
def test_r_witness_column_refuses_a_probe_the_bind_refuses_and_restores(signed):
    """The producer's +f0 probe on a sign -1 unit is a synapse the bind refuses: refused before
    any read, the actor left exactly as found. signed=True (report-only, A 15:27Z): the -f0 probe
    passes the bind's checks and the Dale column is <= 0; the actor is restored."""
    import json
    import re

    import pytest
    from test_g9_posed_actor import _bind
    from unit_source_step0 import CHECK3_ARM, THETA, WINDOW, _seed_unit, check3_arm

    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.growth import growth_loop as gl
    from snn_data_lake.growth.grown_code import GrownUnit
    from snn_data_lake.readout import inseparable_problem as ip
    from snn_data_lake.readout.taught_problems import PROBLEMS
    from snn_data_lake.substrate import home

    pid = "i.S1C0"
    n_out = len(ip._probe().responses)
    with home.throwaway_home():
        home.require_isolated_home()
        b = make_brain(seed=0, persist=True)
        _bind(
            b,
            problem_id=pid,
            origin="constructed",
            arm=check3_arm(CHECK3_ARM),
            population=(_seed_unit(n_out),),
        )
        a = b._g9_actors[pid]
        (epoch,) = PROBLEMS[pid].teach_epochs(0, 1)
        eps = list(epoch)
        episodes = [[(t.text, t.role, None) for t in ep] for ep in eps]
        labels = [ep[-1].label for ep in eps]

        def state():
            raw = json.dumps(a.snapshot(), default=repr, sort_keys=True)
            return re.sub(r" at 0x[0-9a-fA-F]+", "", raw), a.population.state(), a.port

        before = state()
        probe = GrownUnit(101, (1.0,) * 52, THETA, WINDOW, -1, (0.0,) * n_out)
        if signed:
            col, d, _ = gl.witness_column(
                a, probe, "CAPACITY_IN_BAND", episodes, labels, dale=-1, signed_probe=True
            )
            assert all(v <= 0.0 for v in col) and any(d.values())
        else:
            with pytest.raises(ValueError, match="REFUSED: unit 101"):
                gl.witness_column(a, probe, "CAPACITY_IN_BAND", episodes, labels)
        assert state() == before


def test_r_kstar_planted_read_goes_through_bind_checked():
    """The k* tool writes each planted unit's column into the bound feed: the bind's validation
    runs on that feed before the read (source scan: the write and the check are adjacent)."""
    import pathlib

    src = pathlib.Path(__file__).with_name("unit_source_kstar.py").read_text()
    write = src.index("row[k] = float(col[line])")
    check = src.index("gl.bind_checked(a.population.units, a.population.feed)")
    assert write < check < src.index("_read(a, episodes, labels)", write)


def _staged_dphi_fixture():
    """i.S1C0 bound on a throwaway home with one seed unit (witness_column's restore fixture)."""
    from test_g9_posed_actor import _bind
    from unit_source_step0 import CHECK3_ARM, _seed_unit, check3_arm

    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.readout import inseparable_problem as ip
    from snn_data_lake.readout.taught_problems import PROBLEMS

    pid = "i.S1C0"
    n_out = len(ip._probe().responses)
    b = make_brain(seed=0, persist=True)
    _bind(
        b,
        problem_id=pid,
        origin="constructed",
        arm=check3_arm(CHECK3_ARM),
        population=(_seed_unit(n_out),),
    )
    a = b._g9_actors[pid]
    (epoch,) = PROBLEMS[pid].teach_epochs(0, 1)
    episodes = [[(t.text, t.role, None) for t in ep] for ep in epoch]
    return a, episodes, n_out


def _actor_state(a):
    import json
    import re

    raw = json.dumps(a.snapshot(), default=repr, sort_keys=True)
    return (
        re.sub(r" at 0x[0-9a-fA-F]+", "", raw),
        a.reader.drive._pool.fingerprint(),
        a.population.state(),
        a.port,
    )


@pytest.mark.parametrize("staged", [False, True])
def test_r_staged_pair_dphi_restores_actor(staged):
    """A+B 2026-12-11 (lane compose): the actor after staged_pair_dphi is byte-equal to before,
    with no unit and with a unit + feed column staged."""
    from unit_source_step0 import THETA, WINDOW

    from snn_data_lake.growth import growth_loop as gl
    from snn_data_lake.growth.grown_code import GrownUnit
    from snn_data_lake.substrate import home

    with home.throwaway_home():
        home.require_isolated_home()
        a, episodes, n_out = _staged_dphi_fixture()
        before = _actor_state(a)
        unit = GrownUnit(101, (1.0,) * 52, THETA, WINDOW, 1, (0.0,) * n_out) if staged else None
        col = [0.0] * len(a.population.feed) if staged else None
        out = gl.staged_pair_dphi(a, episodes, [(0, 1)], unit, col)
        assert _actor_state(a) == before
        assert set(out) == {(0, 1)}


@pytest.mark.parametrize("mutant", ["keep_units", "keep_feed"])
def test_r_staged_pair_dphi_restore_red_has_teeth(mutant):
    """A's mutants: a restore that skips the staged unit or its feed column must make the
    comparison above fail."""
    from unit_source_step0 import THETA, WINDOW

    from snn_data_lake.growth import growth_loop as gl
    from snn_data_lake.growth.grown_code import GrownUnit
    from snn_data_lake.substrate import home

    with home.throwaway_home():
        home.require_isolated_home()
        a, episodes, n_out = _staged_dphi_fixture()
        before = _actor_state(a)
        unit = GrownUnit(101, (1.0,) * 52, THETA, WINDOW, 1, (0.0,) * n_out)
        col = [0.0] * len(a.population.feed)
        gl.staged_pair_dphi(a, episodes, [(0, 1)], unit, col)
        pop = a.population
        if mutant == "keep_units":
            pop.units = tuple(pop.units) + (unit,)  # the units restore skipped
        else:
            pop.feed = [row + [c] for row, c in zip(pop.feed, col, strict=True)]  # feed skipped
        assert _actor_state(a) != before


def _fields(a):
    """The digest's covered fields read directly (snapshot() refuses the cold port stub mid-call):
    units + feed (population state), the port's kind, the clock."""
    return (a.population.state(), type(a.port).__name__, float(a.clock))


def _planted_writer(monkeypatch, a, seen):
    """P8 fixture (A+B 16:22Z): posed_keys reads a COPY of the fork, so on any real fixture the
    staged read moves nothing the digest covers and rollback has nothing to restore. The planted
    writer wraps posed_keys: it records the digest mid-call AFTER the staging step (units, feed and
    port staged), then moves the actor's clock (a digest field) as a writing read would."""
    real = type(a).posed_keys

    def writing_keys(self, *args, **kw):
        seen["staged"] = _fields(self)  # after staging, before the read
        out = real(self, *args, **kw)
        self.clock = float(self.clock) + 1.0  # the planted write
        seen["written"] = _fields(self)
        return out

    monkeypatch.setattr(type(a), "posed_keys", writing_keys)


# On real fixtures the staged read writes nothing the digest covers (posed_keys reads a copy of
# the fork). This rollback red guards against a future writer and is shown only against a planted
# writer. It is not evidence that the present code writes.
@pytest.mark.parametrize("rollback", ["real", "noop"])
def test_r_staged_pair_dphi_rollback_is_observable(rollback, monkeypatch):
    """A+B 16:22Z: staging provably changes the actor (mid-call digest != before), the planted
    write moves the clock; the real rollback returns the digest to before, and a no-op rollback
    leaves it different (the red fires)."""
    from unit_source_step0 import THETA, WINDOW

    from snn_data_lake.growth import growth_loop as gl
    from snn_data_lake.growth.grown_code import GrownUnit
    from snn_data_lake.substrate import home

    with home.throwaway_home():
        home.require_isolated_home()
        a, episodes, n_out = _staged_dphi_fixture()
        before, fields0, seen = _actor_state(a), _fields(a), {}
        _planted_writer(monkeypatch, a, seen)
        if rollback == "noop":
            monkeypatch.setattr(type(a), "rollback", lambda self, snap: None)
        unit = GrownUnit(101, (1.0,) * 52, THETA, WINDOW, 1, (0.0,) * n_out)
        gl.staged_pair_dphi(a, episodes, [(0, 1)], unit, [0.0] * len(a.population.feed))
        assert seen["staged"][:2] != fields0[:2]  # B: staging changed units/feed and port mid-call
        assert seen["written"][2] != seen["staged"][2]  # the plant moved a digest field (clock)
        after = _actor_state(a)
        if rollback == "real":
            assert after == before
        else:
            assert after != before  # the rollback-removed mutant is caught
