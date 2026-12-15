"""G3 unit-source row: REDS (DESIGN g3-unit-source-row-DESIGN-1207.md r1, sections 8, 12, 13.10; A+B
confirmed for build 2026-12-07 09:07Z at 56776425). Written BEFORE any rule code (build order
13.11).

A red whose code is not built yet is a strict xfail that may only fail by the missing name
(AttributeError / ImportError / TypeError for a missing keyword). Building the code must turn it
into a pass; any other failure is a real red. Reds that guard what exists today (R-CODE-AGREE,
R-SPENT-REPLAY form, R-DRIVER-DIFF) pass now and must keep passing.
"""

import inspect
import pathlib
import subprocess

import pytest

UNBUILT_STEP0 = pytest.mark.xfail(
    strict=True,
    raises=(AttributeError, ImportError, TypeError),
    reason="UNBUILT: unit-source Step 0 tool (build order 13.11 step 2)",
)
ROOT = pathlib.Path(__file__).resolve().parents[1]
#: the forced-growth driver the re-run must keep byte-identical (13.4). d61aea55 = d9c99be1 plus
#: only the `--dev` arm argument (its __main__ block and usage line; the run path is unchanged),
#: so the pin is the held-block head d61aea55 (disclosed in the build record)
DRIVER_SHA = "d61aea55"


def _xor_support():
    """The signed xor RSTDP_D support (gate10-branch-k-exact-read/README.md, 270e00df): all 4 items
    vs their opposite label. Items in teach order; labels as read."""
    return (
        ("dog cat sky sun", "GREET"),
        ("cat dog sky sun", "GOAL"),
        ("cat dog sun sky", "GREET"),
        ("dog cat sun sky", "GOAL"),
    )


# ---- 1. R-ONE-SOURCE -----------------------------------------------------------------------------
def test_r_one_source_no_second_candidate_function():
    """Exactly one candidate trainer: trace_train. grown_source calls it; no other src function
    trains a candidate input row (a new name would be a second source, P2). Passes today; must keep
    passing."""
    from snn_data_lake.growth import growth_loop

    src = inspect.getsource(growth_loop.CanonicalGrowthAdapter.grown_source)
    assert src.count("trace_train(") == 1
    hits = []
    for path in (ROOT / "src").rglob("*.py"):
        text = path.read_text(encoding="utf-8")
        if "def trace_train(" in text:
            hits.append(path.name)
    assert hits == ["growth_loop.py"]


# ---- 2. R-NO-DRAW-UNLESS-CAPACITY ----------------------------------------------------------------
@pytest.mark.parametrize(
    "kind,licensed",
    [
        ("CAPACITY_IN_CONE", True),
        ("CAPACITY_IN_BAND", True),
        ("CAPACITY_AT_RESOLUTION", True),
        ("CAPACITY", True),
        ("SEPARABLE", False),
        ("SEPARABLE_IN_CONE", False),
        ("UNRESOLVED", False),
    ],
)
def test_r_no_draw_unless_capacity(kind, licensed):
    from snn_data_lake.growth.growth_loop import source_licensed

    assert source_licensed(kind) is licensed


# ---- 3. R-WITNESS-TARGET -------------------------------------------------------------------------
def test_r_witness_target_one_item():
    """Candidate assigned to support item 2: +1 there, -1 on the other support items, 0 off S."""
    from snn_data_lake.growth.growth_loop import witness_target

    support = (0, 1, 2, 3)
    tau = witness_target(support, n_items=6, assigned=2)
    assert tau == (-1, -1, 1, -1, 0, 0)


def test_r_witness_target_assignment_is_seeded_order():
    """Ordinal j targets the j-th item of S in the crc32-seeded order of its stream key; the order
    is a permutation of S and a function of the key only."""
    from snn_data_lake.growth.growth_loop import candidate_stream_key, witness_item

    support = (0, 1, 2, 3)
    keys = [candidate_stream_key(9920, "ii.xor", j) for j in range(8)]
    picks = [witness_item(support, k, j) for j, k in enumerate(keys)]
    assert sorted(picks[:4]) == list(support) and picks[4:] == picks[:4]
    assert picks == [witness_item(support, k, j) for j, k in enumerate(keys)]


# ---- 4. R-DETERMINISTIC --------------------------------------------------------------------------
def test_r_deterministic_no_feedback_draw():
    """Same key, witness and items -> same row byte for byte; the target form draws no feedback
    vector B (a seeded w0 is the only randomness: two keys give different rows)."""
    from snn_data_lake.growth.growth_loop import selective_w0, trace_train

    items = [((0, 1, 2, 3) + (12,) * 48, (1.0, 0.0), (0.5, 0.5))] * 2
    tau = (1, -1)
    a = trace_train(selective_w0("k1", 52), 1.0, 12, 8.0, items, 0.05, 20, "k1", target=tau)
    b = trace_train(selective_w0("k1", 52), 1.0, 12, 8.0, items, 0.05, 20, "k1", target=tau)
    c = trace_train(selective_w0("k2", 52), 1.0, 12, 8.0, items, 0.05, 20, "k2", target=tau)
    assert repr(a) == repr(b) and a != c
    # the feedback stream is not consulted: a different seed with the same w0 gives the same row
    d = trace_train(selective_w0("k1", 52), 1.0, 12, 8.0, items, 0.05, 20, "other", target=tau)
    assert repr(a) == repr(d)


# ---- 5 + 14 + 15. R-LIFT-EXACT / R-JUDGED-LIFT ---------------------------------------------------
@pytest.mark.parametrize(
    "recert,lift,column",
    [
        # 13.1: SEPARABLE_IN_CONE at margin >= T and not CAPACITY at 4 ulps: judged lift
        (
            {"kind": "SEPARABLE_IN_CONE", "margin": 0.30, "T": 0.21, "at_resolution": None},
            True,
            "lift",
        ),
        # 15: margin below T is no judged lift
        (
            {"kind": "SEPARABLE_IN_CONE", "margin": 0.10, "T": 0.21, "at_resolution": None},
            False,
            "below_T",
        ),
        # 14: y broken but the system stays CAPACITY_IN_BAND: no judged lift
        (
            {
                "kind": "CAPACITY_IN_BAND",
                "margin": None,
                "T": 0.21,
                "at_resolution": None,
                "y_fails": True,
            },
            False,
            "capacity",
        ),
        # the 4-ulp merged read still says CAPACITY: no judged lift
        (
            {
                "kind": "SEPARABLE_IN_CONE",
                "margin": 0.30,
                "T": 0.21,
                "at_resolution": "CAPACITY_AT_RESOLUTION",
            },
            False,
            "capacity_at_resolution",
        ),
        # build record line 3: UNRESOLVED never lifts and is counted apart
        (
            {"kind": "UNRESOLVED", "margin": None, "T": 0.21, "at_resolution": None},
            False,
            "unresolved",
        ),
    ],
)
def test_r_judged_lift(recert, lift, column):
    from snn_data_lake.growth.growth_loop import judged_lift

    out = judged_lift(recert)
    assert out["lift"] is lift and out["column"] == column


def test_r_lift_exact_y_fails_reported_beside():
    """'y fails' is reported beside the judged lift and never replaces it (13.1)."""
    from snn_data_lake.growth.growth_loop import judged_lift

    out = judged_lift(
        {
            "kind": "CAPACITY_IN_BAND",
            "margin": None,
            "T": 0.2,
            "at_resolution": None,
            "y_fails": True,
        }
    )
    assert out["y_fails"] is True and out["lift"] is False


# ---- 6 + 17. R-JITTER / R-JITTER-SAMPLED ---------------------------------------------------------
def test_r_jitter_enumerated_up_to_six():
    from snn_data_lake.growth.growth_loop import jitter_cases

    cases, label = jitter_cases(4, "key")
    assert label == "enumerated" and len(cases) == 81 and len(set(cases)) == 81
    assert all(set(c) <= {-1, 0, 1} and len(c) == 4 for c in cases)


def test_r_jitter_sampled_above_six_never_robust():
    from snn_data_lake.growth.growth_loop import jitter_cases

    cases, label = jitter_cases(7, "key")
    assert label.startswith("sampled")
    singles = [c for c in cases if sum(map(abs, c)) == 1]
    assert len(singles) == 14 and (-1,) * 7 in cases and (1,) * 7 in cases
    assert len(cases) <= 729 + 14 + 2
    assert cases == jitter_cases(7, "key")[0]  # keyed, reproducible


def test_r_jitter_latency_only_not_robust():
    """A unit whose lift depends on one item's one-step shift is reported latency-only, not
    robust."""
    from snn_data_lake.growth.growth_loop import jitter_reading

    # lifts at offset 0 only; any one-step move on item 1 removes it
    reading = jitter_reading(
        {(0, 0, 0, 0): True, **{(0, d, 0, 0): False for d in (-1, 1)}}, label="enumerated"
    )
    assert reading == "latency-only, not robust"


# ---- 7. R-SILENCE-NEGATIVES ----------------------------------------------------------------------
def test_r_silence_negatives_trained_unit_quiet_on_negatives():
    """On a fixture where a selective unit exists (target item early ranks, negatives disjoint
    lines), the target-form unit crosses on its target and on no negative."""
    from snn_data_lake.growth.grown_code import GrownUnit, latency
    from snn_data_lake.growth.growth_loop import selective_w0, trace_train

    far = 12
    target = (0, 1) + (far,) * 50
    neg = (far, far, 0, 1) + (far,) * 48
    items = [(target, (1.0, 0.0), (0.5, 0.5))]
    row = trace_train(
        selective_w0("s", 52), 1.0, 12, 8.0, items, 0.05, 60, "s", target=(1,), negatives=(neg,)
    )
    unit = GrownUnit(0, row, 1.0, 12, -1, ())
    assert latency(unit, target, 8.0) is not None
    assert latency(unit, neg, 8.0) is None


# ---- 8. R-CAPS -----------------------------------------------------------------------------------
def test_r_caps():
    from snn_data_lake.growth.growth_loop import source_caps

    assert source_caps(4) == (4, 16)
    assert source_caps(1) == (1, 4)


# ---- 9. R-STOP-AT-LIFT / 16. R-NO-LICENCE-NO-OFFER (loop-level, planted certificates) ------------
def test_r_stop_at_lift_and_no_licence_no_offer():
    """A scripted loop: certificates CAPACITY, CAPACITY, then judged lift. The loop draws until the
    lift and then never again; a later checkpoint reads 'no draw licensed' and is not a starvation
    offer."""
    from snn_data_lake.growth.growth_loop import selective_loop_step

    state = {"admitted": 0, "draws": 0, "offers_licensed": 0}
    recerts = iter(
        [
            {"kind": "CAPACITY_IN_BAND"},
            {"kind": "CAPACITY_IN_BAND"},
            {"kind": "SEPARABLE_IN_CONE", "margin": 0.3, "T": 0.2, "at_resolution": None},
        ]
    )
    rows = [selective_loop_step(state, next(recerts), n_support=4) for _ in range(3)]
    assert [r["action"] for r in rows] == ["draw", "draw", "stop: judged lift"]
    after = selective_loop_step(
        state,
        {"kind": "SEPARABLE_IN_CONE", "margin": 0.3, "T": 0.2, "at_resolution": None},
        n_support=4,
    )
    assert after["action"] == "no draw licensed" and state["offers_licensed"] == 2


# ---- 10. R-DOOR-JUDGES ---------------------------------------------------------------------------
def test_r_door_judges_not_the_source():
    """The source's verdict object carries no admission decision: admission is the door's (5.4)."""
    from snn_data_lake.growth.growth_loop import SelectiveDraw

    fields = set(SelectiveDraw.__dataclass_fields__)
    assert not fields & {"admitted", "admit", "silent_ok", "door"}


# ---- 11. R-SPENT-REPLAY --------------------------------------------------------------------------
def test_r_spent_replay_old_form_unchanged():
    """The random-feedback form (spent runs' replays; this row's SHAM arm, 13.7) stays byte-
    identical: a pinned call returns the same row as at d61aea55. Passes today; the target form must
    not move it."""
    from snn_data_lake.growth.growth_loop import trace_train

    items = [
        ((0, 1, 2, 3) + (12,) * 48, (1.0, 0.0), (0.6, 0.4)),
        ((1, 0, 3, 2) + (12,) * 48, (0.0, 1.0), (0.4, 0.6)),
    ]
    row = trace_train([0.1] * 52, 1.0, 12, 8.0, items, 0.05, 20, seed="g9:candidate:9920:ii.xor:0")
    assert len(row) == 52
    assert repr(row[:4]) == PINNED_OLD_FORM_HEAD
    assert row[4:] == (0.1,) * 48


#: computed at d61aea55 when this red was written (builder, 2026-12-07)
PINNED_OLD_FORM_HEAD = (
    "(0.10003633878678467, 0.09996366121321534, 0.10004665992584308, 0.09995334007415693)"
)


# ---- 12. R-CODE-AGREE ----------------------------------------------------------------------------
def test_r_code_agree_chat_encode_equals_posed_ranks():
    """Section 12: the code the draw trains on == the code the posed read and the silence judges
    drive the unit with, on every taught text of every registered problem; n_in == the posed path's
    52."""
    from snn_data_lake.readout import inseparable_problem as ip
    from snn_data_lake.readout.interaction_learning import text_features
    from snn_data_lake.readout.taught_problems import PROBLEMS

    probe = ip._probe()
    assert probe.n_in == ip.N_IN == 52
    texts = set()
    for problem in PROBLEMS.values():
        if problem.id == "hx.draw":  # G10 X1 sec 13 B-2: labelling refuses
            continue
        (epoch,) = problem.teach_epochs(0, 1)
        texts |= {turn.text for episode in epoch for turn in episode}
    assert len(texts) >= 4
    for text in sorted(texts):
        assert tuple(probe.encode(text_features(text, probe.n_in))) == tuple(ip.ranks(text)), text


# ---- 13. R-LIFT-THROUGH-FEED (staged actor; Step 0 tool) -----------------------------------------
@UNBUILT_STEP0
def test_r_lift_through_feed_planted_unit_with_dead_feed():
    """A planted unit firing on support item 0 whose feed row is all zero reaches no pool line: it
    does not lift and is reported 'fires-on-S, no lift: feed'."""
    import unit_source_step0 as s0

    r = s0.planted_lift_read("ii.xor", "RSTDP_D", item=0, feed="zero")
    assert (
        r["fires_on_S"][0] is True
        and r["lift"] is False
        and r["column"] == "fires-on-S, no lift: feed"
    )


# ---- 18. R-DRIVER-DIFF ---------------------------------------------------------------------------
def _blob(sha, path):
    return subprocess.run(
        ["git", "show", f"{sha}:{path}"], cwd=ROOT, capture_output=True, check=True
    ).stdout


def _without_draw(text):
    """The file minus the body of `def _draw(` (up to the next top-level def)."""
    lines = text.decode("utf-8").splitlines(keepends=True)
    out, skip = [], False
    for line in lines:
        if line.startswith("def _draw("):
            skip = True
            continue
        if skip and line.startswith("def "):
            skip = False
        if not skip:
            out.append(line)
    return "".join(out)


def test_r_driver_diff_only_draw_may_change():
    """13.4: against d61aea55 (d9c99be1 + the --dev arm arg), the forced driver is byte-identical
    and the port driver differs at most in `_draw`. Passes today (nothing changed); the Q1 amendment
    may change `_draw` only."""
    forced = "tests/alpha_retention_forced.py"
    port = "tests/alpha_retention_port.py"
    assert (ROOT / forced).read_bytes() == _blob(DRIVER_SHA, forced)
    assert _without_draw((ROOT / port).read_bytes()) == _without_draw(_blob(DRIVER_SHA, port))


# ---- 19. R-P0-INPUT (Step 0 tool) ----------------------------------------------------------------
def test_r_p0_input_rows_equal_unit_drive():
    """13.8: P0-1's LP rows (per text and step, the PSP from each line) times any w equal the unit's
    own `grown_code._drive` on `ip.ranks(text)`, exactly, for every support and negative text."""
    import random

    import unit_source_step0 as s0

    from snn_data_lake.growth.grown_code import GrownUnit, _drive
    from snn_data_lake.readout import inseparable_problem as ip

    rng = random.Random(7)
    w = tuple(rng.uniform(-1, 1) for _ in range(52))
    unit = GrownUnit(0, w, 1.0, 12, -1, ())
    for text in [t for t, _ in _xor_support()] + list(s0.negative_texts("forced", 0)):
        rows = s0.lp_rows(text)
        assert len(rows) == unit.window
        for t, row in enumerate(rows, start=1):
            lp = sum(wi * ri for wi, ri in zip(w, row, strict=True) if wi != 0.0)
            assert lp == _drive(unit, ip.ranks(text), 8.0, t)


# ---- 20. R-SHAM-SAME -----------------------------------------------------------------------------
def test_r_sham_same_caps_negatives_draws_seeds():
    """13.7: SHAM and TARGETED see the same caps, negatives, draw count and seeds; only the target
    differs."""
    from snn_data_lake.growth.growth_loop import source_arm_spec

    t = source_arm_spec("TARGETED", n_support=4, negatives=("a", "b"), seed=9920)
    s = source_arm_spec("SHAM", n_support=4, negatives=("a", "b"), seed=9920)
    for k in ("caps", "negatives", "draws", "seed"):
        assert t[k] == s[k]
    assert t["target"] == "witness" and s["target"] == "random_feedback"


# ---- W_IN (build record line 5): fixed here, before any Step 0 read ------------------------------
def test_w_in_fixed_before_step0():
    import unit_source_step0 as s0

    assert s0.W_IN == 2.0  # = 2 theta; the LP's margin is reported in units of theta


# ---- gated_v1 (A+B 2026-12-07 13:28Z; dev-informed, disclosed) -----------------------------------
def gated_detectors(trace_train, clamp=4.0, pid="i.S1C0", seed=0):
    """{own text: (own texts the drawn unit fires on, loud held negatives)} for a gated_v1 witness
    draw per distinct own text of pid (problem seed 0): tau +1 on the text, -1 on every other own
    text; negatives = the solved forced set's held texts (read-only, unit_source_step0)."""
    import unit_source_step0 as s0

    from snn_data_lake.growth import growth_loop as gl
    from snn_data_lake.growth.grown_code import GrownUnit, latency
    from snn_data_lake.readout import inseparable_problem as ip
    from snn_data_lake.readout.taught_problems import PROBLEMS

    (epoch,) = PROBLEMS[pid].teach_epochs(seed, 1)
    own = list(dict.fromkeys(t.text for ep in epoch for t in ep))
    items = [(tuple(ip.ranks(t)), [0.0] * 9, [1 / 9] * 9) for t in own]
    neg = [tuple(ip.ranks(t)) for t in s0.negative_texts("forced", seed, exclude=(pid,))]
    out = {}
    for text in own:
        key = f"red:{pid}:{text}"
        row = trace_train(
            list(gl.selective_w0(key, 52)),
            1.0,
            12,
            8.0,
            items,
            gl.GATED_ETA,
            gl.GATED_EPOCHS,
            key,
            negatives=neg,
            target=tuple(1 if t == text else -1 for t in own),
            target_form=gl.GATED_V1,
            clamp=clamp,
        )
        u = GrownUnit(0, row, 1.0, 12, 1, ())
        fires = [t for t, it in zip(own, items, strict=True) if latency(u, it[0], 8.0) is not None]
        out[text] = (fires, sum(latency(u, n, 8.0) is not None for n in neg))
    return out


def test_r_gated_v1_draws_one_text_detectors():
    """Every own text of i.S1C0 gets a detector that fires on it alone and on no held negative
    (clamp 4.0, 200 epochs, eta 0.05: fixed from the dev probe, never re-tuned)."""
    from snn_data_lake.growth.growth_loop import trace_train

    got = gated_detectors(trace_train)
    assert got == {t: ([t], 0) for t in got}


def test_r_gated_v1_values_fixed_and_sham_identical():
    from snn_data_lake.growth import growth_loop as gl

    assert (gl.GATED_EPOCHS, gl.GATED_ETA, gl.GATED_CLAMP) == (200, 0.05, 4.0)
    t = gl.source_arm_spec("TARGETED", n_support=4, negatives=(), seed=1)
    s = gl.source_arm_spec("SHAM", n_support=4, negatives=(), seed=1)
    same = ("caps", "negatives", "draws", "seed", "target_form", "epochs", "eta", "clamp")
    assert all(t[k] == s[k] for k in same) and (t["target"], s["target"]) == (
        "witness",
        "random_feedback",
    )
    assert t["target_form"] == gl.GATED_V1 and t["clamp"] == gl.GATED_CLAMP


def test_r_gated_v1_sham_form_is_gated_and_clamped():
    """SHAM's random-feedback target under gated_v1: the gate changes the draw (it is applied) and
    the clamp holds; target_form None stays the ungated form (replays)."""
    from snn_data_lake.growth.growth_loop import GATED_V1, trace_train

    items = [
        ((0, 1, 2) + (12,) * 49, [1.0, 0.0], [0.4, 0.6]),
        ((2, 1, 0) + (12,) * 49, [0.0, 1.0], [0.7, 0.3]),
    ]
    kw = dict(threshold=1.0, window=12, tau=8.0, items=items, eta=0.5, epochs=30, seed="sham-red")
    plain = trace_train([0.1] * 52, **kw)
    gated = trace_train([0.1] * 52, **kw, target_form=GATED_V1, clamp=4.0)
    assert gated != plain and max(abs(v) for v in gated) <= 4.0
    assert trace_train([0.1] * 52, **kw, target_form=None) == plain


def test_r_source_sign_is_excitatory_and_one_for_both_arms():
    """A+B 14:03Z Dale ruling: the row's units are +1 in both arms, through source_arm_spec."""
    from snn_data_lake.growth.growth_loop import SOURCE_SIGN, source_arm_spec

    t = source_arm_spec("TARGETED", n_support=4, negatives=("a",), seed=9920)
    s = source_arm_spec("SHAM", n_support=4, negatives=("a",), seed=9920)
    assert SOURCE_SIGN == 1 and t["sign"] == s["sign"] == 1
