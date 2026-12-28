"""PC-X's O2 readout arm (SELECTIVE-GROWN-READOUT r2, sections 6, 10-12): reds R-SEL-0..R-SEL-6.

Fixture checks only. Learner-level checks use G4 dev seeds 10584-10591 (mechanics, as in
test_g4_t2_cascade), never the registered 10410-10417, the r6 dev block 10592-10599 or the
fixture block 10580-10583.
"""

import concurrent.futures
import json
import pathlib
import random
import zlib

import pytest

from snn_data_lake.instruments import g4_t2_cascade as x

ROOT = pathlib.Path(__file__).resolve().parents[1]
NULL = ROOT / "specs/022-unified-brain-arc/evidence/g4-t2-cascade/o2-null-1217/null-400k.json"
DEV = x.DEV_SEEDS


class _Fake:
    """The smallest learner the gate accepts (stack and naca OFF, a label list) behind a reader."""

    def __init__(self, n_labels=2, stack=None, naca=None):
        self.stack, self.naca = stack, naca
        self.responses = [f"L{k}" for k in range(n_labels)]


class _Reader:
    def __init__(self, unit):
        self.unit = unit

    def teach(self, turns, label):
        return None


def _gate(mode="o2", n_labels=2, turns=32, theta=x.O2_THETA, cap=1000, items=1, cls=x.O2Gate):
    reader = _Reader(_Fake(n_labels))
    return cls(
        reader, 0, mode, 1, theta=theta, cap_epochs=cap, min_items=items, turns_per_epoch=turns
    )


# ---- R-SEL-1: the planted XOR {p, q, AND} plus a decoy (G4-local, "not O2 5.1") ----
# Labels: 0 = same (x == y), 1 = differ. p fires on x, q on y, AND on x & y, the decoy on a
# fair coin. The learner's pred (model): before any adoption it answers 0; once AND is adopted
# on label 0 it answers 0 when AND fires and 1 otherwise. Predicted order, written before
# running (section 11 (f)): AND earns first; p and q earn in an extension round or are pruned
# (both reported); the decoy never earns.
P, Q, AND, DECOY = 0, 1, 2, 3
ATTEMPT = 640  # taught turns an attempt: after the warm-up (256) every first window closes


def _xor_run(cls=x.O2Gate, mode="o2", seed=0, attempts=4):
    g = _gate(mode, cls=cls, turns=ATTEMPT)
    for uid in (P, Q, AND, DECOY):
        g.admit(uid)
    rng = random.Random(seed)
    for _ in range(attempts):
        for i in range(ATTEMPT):
            a, b = rng.random() < 0.5, rng.random() < 0.5
            spikes = {P: a, Q: b, AND: a and b, DECOY: rng.random() < 0.5}
            target = int(a != b)
            pred = (0 if spikes[AND] else 1) if g.units[AND]["earned"] == [0] else 0
            g.turn(i, spikes, target, pred)
        g.review()
    return g


class _TargetOnly(x.O2Gate):
    """The mutant (section 12 (f)): the trace with e replaced by the target indicator alone
    (no -pred term, no centring). It must fail R-SEL-1's decoy line or its order line."""

    def _signal(self, target, pred):
        e, _ = super()._signal(target, pred)
        return e, [float(k == target) for k in range(self.n_labels)]


def _order_holds(g):
    first = g.reviews[0]
    return (
        first["adopted"] == [AND]
        and g.units[AND]["earned"] == [0]
        and all(g.units[u]["state"] in ("adopted", "pruned") for u in (P, Q))
        and g.units[DECOY]["state"] != "adopted"
        and all(DECOY not in r["adopted"] for r in g.reviews)
    )


FIXTURES = range(200)  # synthetic coin streams, not seeds of any block


def test_r_sel_1_xor_and_earns_first_and_the_decoy_never():
    # stated before the r6 run: the order holds on >= 0.9 of the fixtures (a fully informative
    # unit's power at window close is a rate, not a certainty); the decoy never earns, and p
    # and q never earn before AND
    runs = [_xor_run(seed=s) for s in FIXTURES]
    assert sum(_order_holds(g) for g in runs) >= 180
    for g in runs:
        assert g.units[DECOY]["state"] != "adopted"
        assert not {P, Q, DECOY} & set(g.reviews[0]["adopted"])
        if g.reviews[0]["adopted"] == [AND]:
            assert {P, Q, DECOY} <= set(g.reviews[0]["extended"])  # extended because AND adopted


def test_r_sel_1_the_target_only_mutant_fails():
    assert sum(_order_holds(_xor_run(cls=_TargetOnly, seed=s)) for s in FIXTURES) == 0


# ---- R-SEL-2: the null bound behind theta ----
def test_r_sel_2_theta_is_the_committed_null_and_every_bound_holds():
    d = json.loads(NULL.read_text())
    assert d["theta"] == x.O2_THETA and d["N"] == 400_000 and d["conf"] == 0.99
    assert (d["T"], d["W"], d["windows"], d["n_min"]) == (x.O2_T, x.O2_W, x.O2_WINDOWS, x.O2_T)
    assert d["P_max"] == pytest.approx(0.01 / (9 * 3))
    assert len(d["runs"]) == 16 and all(r["cp99_upper"] <= d["P_max"] for r in d["runs"])


def test_r_sel_2_the_gate_trace_earns_no_independent_decoy():
    # the gate's own trace on 300 label-independent decoys at spike rate 1/2, start configuration
    g = _gate(n_labels=2, turns=64)
    for uid in range(300):
        g.admit(uid)
    rng = random.Random(7)
    for _ in range(3):
        for _ in range(2 * x.O2_W * 2):
            g.turn(None, {u: rng.random() < 0.5 for u in range(300)}, int(rng.random() < 0.5), 0)
        g.review()
    assert sum(u["state"] == "adopted" for u in g.units.values()) == 0


# ---- R-SEL-3: refused on a stack-ON or naca-ON learner, and with unfrozen values ----
def test_r_sel_3_refuses_stack_or_naca_on_and_unfrozen_values():
    ok = {"theta": 0.3, "cap_epochs": 5, "min_items": 8, "turns_per_epoch": 32}
    for fake in (_Fake(stack=object()), _Fake(naca=object())):
        with pytest.raises(x.O2Refused):
            x.O2Gate(_Reader(fake), 0, "o2", 1, **ok)
    for key, bad in (
        ("theta", None),
        ("theta", 0),
        ("theta", 1),
        ("cap_epochs", None),
        ("cap_epochs", 0),
        ("cap_epochs", 5.0),
        ("min_items", None),
        ("min_items", 0),
        ("min_items", 8.0),
    ):
        with pytest.raises(x.O2Refused):
            x.O2Gate(_Reader(_Fake()), 0, "o2", 1, **dict(ok, **{key: bad}))
    with pytest.raises(x.O2Refused):
        x.O2Gate(_Reader(_Fake()), 0, "naive", 1, **ok)
    with pytest.raises(x.O2Refused):
        x.run_cell(DEV[0], "PORT", x.planted_record(), budget=1, epochs=1, readout="O2")


def test_r_sel_3_a_counted_o2_row_refuses_while_a_value_is_unfrozen(monkeypatch):
    for name in ("O2_CAP_EPOCHS", "O2_MIN_ITEMS"):  # lens B C1: live whatever is frozen today
        with monkeypatch.context() as m:
            m.setattr(x, name, None)
            with pytest.raises(x.O2Refused):
                x.run_cell(DEV[0], "PORT", x.planted_record(), budget=1, epochs=1, readout="o2")


# ---- R-SEL-4: only g4_t2_cascade reaches the arm (static scan) ----
def test_r_sel_4_no_other_module_or_script_reaches_the_o2_arm():
    # lens B F-6: the whole repo, and any run_cell call that passes a readout
    allowed = {
        "src/snn_data_lake/instruments/g4_t2_cascade.py",
        "tests/test_g4_t2_o2.py",
        "tests/test_out_of_trial_guard.py",  # names the class in its list of `units` writers, runs nothing
        # evidence scripts are kept as .py.txt (p4c_ratchet), so none of them is listed here
    }
    hits = []
    for f in ROOT.rglob("*.py"):
        rel = f.relative_to(ROOT).as_posix()
        if rel.startswith((".git/", ".venv")) or "/site-packages/" in rel:
            continue
        text = f.read_text(encoding="utf-8", errors="replace")
        o2 = any(k in text for k in ("O2Gate", "o2_sham", "o2_permsham", 'readout="o2'))
        if o2 or ("run_cell(" in text and "readout=" in text and "g4_t2_cascade" in text):
            hits.append(rel)
    assert set(hits) <= allowed, hits


# ---- R-SEL-5: the counted sham is label-blind ----
def test_r_sel_5_the_turn_shift_sham_earns_nothing_on_the_xor_fixture():
    for s in FIXTURES:
        assert not any(r["adopted"] for r in _xor_run(mode="o2_sham", seed=s).reviews)


def test_r_sel_5_the_sham_pairs_each_items_error_with_a_fixed_other_items_spike():
    seen = []

    class _Spy(x.O2Gate):
        def _trace(self, item, spikes, target, pred):
            seen.append((item, spikes["s"], target, pred))

    order = [5, 2, 7, 0, 3, 6, 1, 4]
    g = _gate("o2_sham", turns=8, cls=_Spy)
    for n, i in enumerate(order):
        g.turn(i, {"s": i}, i % 2, 100 + i)
        assert seen == [] or n == 7
    assert seen == [(g.pi[i], g.pi[i], i % 2, 100 + i) for i in order]
    seen.clear()
    g = _gate("o2_permsham", turns=8, cls=_Spy)
    for i in order:
        g.turn(i, {"s": i}, i, 100 + i)
    assert seen == [(i, i, g.pi[i], 100 + i) for i in order]
    assert sorted(g.pi) == list(range(8)) and g.pi != list(range(8))
    g = _gate("o2_sham", turns=8)
    g.turn(0, {}, 0, 0)
    with pytest.raises(x.O2Refused):  # lens A fold 8: a review inside an epoch
        g.review()
    g = _gate("o2_sham", turns=2)
    g.turn(0, {}, 0, 0)
    with pytest.raises(x.O2Refused):  # an epoch must teach each item once
        g.turn(0, {}, 0, 0)


# ---- the section 13 deviations (lens A fold 4, lens B F-2/F-3) ----
def _warm(g, n=x.O2_WARM):
    for i in range(n):  # targets alternate 0/1, pred always wrong: ebar stays near 0
        g.turn(None, {}, i % 2, 1 - i % 2)


def _feed(g, uid, spikes, item=lambda i: i):
    """`uid` spikes `spikes` times, on every target-0 turn (alternating with target-1 turns)."""
    for i in range(2 * spikes):
        g.turn(item(i), {uid: i % 2 == 0}, i % 2, 1 - i % 2)


def test_a_window_traces_only_its_w_spikes():
    g = _gate()
    g.admit(0)
    _warm(g)
    _feed(g, 0, x.O2_W)
    frozen = list(g.units[0]["r"])
    _feed(g, 0, 400)
    assert g.units[0]["n"] == x.O2_W and g.units[0]["r"] == frozen and frozen[0] > g.theta


def test_no_spike_enters_a_trace_in_the_warm_up_and_an_adoption_restarts_it():
    g = _gate()
    g.admit(0)
    _warm(g, x.O2_WARM - 2)
    _feed(g, 0, 1)
    assert g.units[0]["n"] == 0  # the warm-up's last turns: not traced
    _feed(g, 0, x.O2_W)
    assert g.review()["adopted"] == [0] and g.seen == 0
    g.admit(1)
    _feed(g, 1, x.O2_WARM // 2 - 1)
    assert g.units[1]["n"] == 0


def test_a_unit_on_fewer_than_the_item_floor_is_never_adopted():
    g = _gate(items=3)
    g.admit(0)
    _warm(g)
    _feed(g, 0, x.O2_W, item=lambda i: i % 4)  # spikes on items 0 and 2 only, a strong signal
    assert g.units[0]["crossed"][0]
    rec = g.review()
    assert rec["adopted"] == [] and rec["pruned"] == [0] and rec["items"] == {0: 2}


def test_the_cap_counts_from_the_windows_first_traced_turn_and_extension_counts_afresh():
    g = _gate(turns=32, cap=2)
    g.admit(0)
    _warm(g)  # 8 epochs of warm-up: outside the cap
    _feed(g, 0, 1)  # first traced turn, then 62 more turns
    _warm(g, 61)
    assert g.review()["pruned"] == []  # 63 turns since the first traced turn < 2 epochs
    _warm(g, 1)
    assert g.review()["pruned"] == [0]
    g = _gate()
    for uid in (0, 1):
        g.admit(uid)
    _warm(g)
    _feed(g, 0, x.O2_W)
    g.units[1]["n"] = x.O2_W  # close 1's window with no crossing beside 0's adoption
    rec = g.review()
    assert rec["adopted"] == [0] and rec["extended"] == [1]
    u = g.units[1]
    assert (u["n"], u["items"], u["r"], u["start_turn"]) == (0, set(), [0.0, 0.0], None)


# ---- R-SEL-0 and R-SEL-6 on a real learner ----
def test_r_sel_0_readout_none_is_todays_row():
    a = x.run_cell(DEV[0], "PORT", x.planted_record(), budget=1, epochs=1)
    b = x.run_cell(DEV[0], "PORT", x.planted_record(), budget=1, epochs=1, readout=None)
    assert a == b and not {"o2", "attempts", "blocked_attempts"} & set(a)


def test_r_sel_0_rows_match_the_pre_r6_digest():
    # lens B F-5: crc32 of the sorted-key JSON row, measured at ae9797c43^ (before the O2 arm)
    pins = {"PORT": 847107557, "INCAPABLE": 1746670931}
    for cell, pin in pins.items():
        r = x.run_cell(DEV[0], cell, x.planted_record(), budget=2, epochs=2)
        assert zlib.crc32(json.dumps(r, sort_keys=True).encode()) == pin, cell


def test_r_sel_6_o2_state_never_reaches_the_learner_state():
    from snn_data_lake.readout import taught_problems as tp

    plain = tp.canonical_incumbent(DEV[0])
    plain.stack = None
    learner = tp.canonical_incumbent(DEV[0])
    learner.stack = None
    reader = tp.Reader(learner)
    g = x.O2Gate(reader, 0, "o2", DEV[0], theta=0.3, cap_epochs=5, min_items=1, turns_per_epoch=32)
    g.admit(0)
    g.units[0]["earned"] = [1]
    assert reader.teach == g._teach and type(reader).teach is not g._teach  # this reader only
    assert "teach" not in vars(tp.Reader(plain)) and "interact" not in vars(learner)
    from types import SimpleNamespace

    turn = [SimpleNamespace(text="hello there", label=None)]
    reader.teach(turn, learner.responses[0])
    tp.Reader(plain).teach(turn, plain.responses[0])
    a, b = learner.state_dict(), plain.state_dict()
    assert json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


def test_o2_cell_on_the_real_path_adopts_and_deposits_only_on_earned_labels(monkeypatch):
    # lens B F-4: past the warm-up on a real learner; a low fixture theta forces an adoption
    from snn_data_lake.readout import posed_problem as pp

    masks, orig = [], pp.grown_out_deposit

    def spy(units, li, ranks, tau, t_post_g, afferents, eligible, *a, **kw):
        masks.append({u.unit_id: (li, eligible[k][li]) for k, u in enumerate(units)})
        return orig(units, li, ranks, tau, t_post_g, afferents, eligible, *a, **kw)

    monkeypatch.setattr(pp, "grown_out_deposit", spy)
    r = x.run_cell(
        DEV[0],
        "PORT",
        x.planted_record(),
        budget=2,  # the second admission's attempt teaches through the adopted first unit
        epochs=16,
        readout="o2",
        o2_theta=0.02,
        o2_cap_epochs=40,
        o2_min_items=1,
    )
    o2 = r["o2"]
    assert o2["o2_label"] == x.O2_LABEL and o2["adopted"] >= 1, o2
    earned_by = {int(u): e for u, e in o2["earned"].items()}
    assert any(ok for m in masks for (_, ok) in m.values())
    assert all(not ok or li in earned_by.get(u, ()) for m in masks for u, (li, ok) in m.items())


# ---- r7: the wide problem c1dw.t64 (o2-c1dw-1228/DESIGN-r7.md) ----
def _shifted_purity(pi):
    """The label purity of the items whose partner is a (1, 1)-cell text (sorted c1dw.t64 texts)."""
    from snn_data_lake.readout import taught_problems as tp

    items = tp.resolve(x.WIDE).items(10580, "teach")
    by_text = {tp.combo_text(tp.C1DW, it): it for it in items}
    keys = sorted(by_text)
    hit = [by_text[k] for k, j in zip(keys, pi, strict=True) if by_text[keys[j]][:2] == (1, 1)]
    same = sum(p == q for p, q, *_ in hit)
    return max(same, len(hit) - same) / len(hit)


def test_r7_the_sham_destroys_the_cell_and_a_rotation_does_not():
    pure = [_shifted_purity([(j + lag) % 256 for j in range(256)]) for lag in range(1, 256)]
    assert sum(p >= 0.9 for p in pure) > 128  # r6's sham: most rotations leave a pure unit
    for seed in range(200):
        g = x.O2Gate(
            _Reader(_Fake()), 0, "o2_sham", seed, theta=0.3, cap_epochs=1, min_items=64,
            turns_per_epoch=256,
        )  # fmt: skip
        assert _shifted_purity(g.pi) < 0.75


def test_r7_an_unearned_window_is_retried_up_to_the_paid_for_count():
    g = _gate(cap=1)
    g.admit(0)
    _warm(g)
    for w in (1, 2):
        for i in range(2 * x.O2_W):  # fires on both labels alike: never earns
            g.turn(i, {0: True}, i % 2, 1 - i % 2)
        assert g.review(retry=True)["extended"] == [0] and g.units[0]["window"] == w + 1
    for i in range(2 * x.O2_W):
        g.turn(i, {0: True}, i % 2, 1 - i % 2)
    assert g.review(retry=True)["pruned"] == [0]


def test_r7_the_wide_problem_needs_an_o2_readout():
    with pytest.raises(x.O2Refused):
        x.run_cell(DEV[0], "PORT", x.planted_record(), problem=x.WIDE)
    with pytest.raises(x.O2Refused):
        x.run_cell(DEV[0], "PORT", x.planted_record(), problem="c1dw.t128", readout="o2")


def test_r7_port_earns_and_solves_and_its_sham_buys_no_attempt():
    """On a spent fixture seed: a cell detector's relay is adopted on that cell's label only."""
    kw = dict(budget=2, problem=x.WIDE)
    r = x.run_cell(10581, "PORT", x.planted_record(), readout="o2", **kw)
    assert (r["state"], r["u"], r["future_solved"], r["problem"]) == ("SOLVED", 1, True, x.WIDE)
    assert list(r["o2"]["earned"].values()) == [[0]]  # GREET, the label of cell (1, 1)
    sham = x.run_cell(10581, "PORT", x.planted_record(), readout="o2_sham", **kw)
    assert (sham["censored"], sham["attempts"], sham["o2"]["adopted"]) == (True, 0, 0)


class _Arm:
    """An arm with scripted epoch-end reads; `earn` = the unit the gate adopts in that epoch."""

    def __init__(self, gate, reads, earn=()):
        self.gate, self.script, self.earn = gate, list(reads), dict(earn)
        self.attempts, self.n = [], 0

    def attempt(self, epochs):
        reads = [self.script.pop(0) for _ in range(epochs)]
        self.n += epochs
        self.gate.seen = x.O2_WARM
        uid = self.earn.get(self.n)
        if uid is not None:
            u = self.gate.units[uid]
            u.update(n=x.O2_W, crossed=[True, False], items=set(range(64)))
        self.attempts.append({"reads": reads})
        return epochs > 1 and all(reads)


def test_r7_a_solve_in_probation_counts_only_through_an_adoption(monkeypatch):
    """Lens B: after an adoption, ten solved reads in a row over probation epochs are a solve.
    Before any adoption the same reads contradict the certificate, and run_cell voids the row."""
    monkeypatch.setattr(x, "_o2_mask", lambda arm, gate: None)

    def first_solve(reads, earn):
        g = _gate()
        g.seen = x.O2_WARM
        arm = _Arm(g, reads, earn)
        for uid in range(6):
            g.admit(uid)
            if x._wide_attempt(arm, g, uid, 2, [0, 0]):
                return uid, bool(g.adopted())
        return None

    no, yes = [False] * 3, [True] * 40
    assert first_solve(no + yes, {1: 0}) == (4, True)  # adopted in epoch 1, attempt = epochs 2-3
    assert first_solve(no + yes, {}) == (4, False)
    assert first_solve([True] * 9 + [False] * 40, {}) is None


def test_r7_a_cell_solved_before_any_adoption_is_void(monkeypatch):
    monkeypatch.setattr(x, "_wide_attempt", lambda *a: True)
    r = x.run_cell(10581, "PORT", x.planted_record(), readout="o2", budget=1, problem=x.WIDE)
    assert (r["state"], r["u"], r["censored"]) == ("VOID", None, None)


def _wide_rows():
    rows = []
    for s in range(8):
        for c in x.WIDE_CELLS:
            ok = c in ("PORT", "CORRECT")
            kept = [[s % 2]] if ok or c == x.SHAM else [[]]
            u = {"PORT": 1, "CORRECT": 10 + s}.get(c, 65)
            rows.append(
                dict(seed=s, cell=c, u=u, censored=not ok, future_solved=ok, witness_kept=kept)
                | dict(state="SOLVED" if ok else "CENSORED", link_rule="keep1", links=[1])
                | dict(sources=[[0]], o2={"adopted": int(ok)})
            )
    return rows


def test_r7_the_reading_and_each_of_its_reds():
    def read(cell=None, n=0, **change):
        rows = _wide_rows()
        for r in [r for r in rows if r["cell"] == cell][:n]:
            r.update(change)
        return x.reading_wide(rows)["reading"]

    assert read() == x.SEPARATES
    assert read(x.FROZEN, 1, state="VOID") == "VOID"
    assert read(x.SHAM, 1, o2={"adopted": 1}) == x.SEPARATES
    assert read(x.SHAM, 2, o2={"adopted": 1}) == x.REFUSED
    assert read(x.SHAM, 2, witness_kept=[[]]) == x.SEPARATES
    assert read(x.SHAM, 3, witness_kept=[[]]) == x.REFUSED
    assert read(x.SHAM, 1, state="SOLVED", o2={"adopted": 1}) == x.REFUSED
    assert read("INCAPABLE", 1, censored=False) == x.REFUSED
    assert read("PORT", 2, censored=True) == x.REFUSED
    assert x.reading_wide(_wide_rows()[1:])["reading"] == "INCOMPLETE"


def test_r7_the_runner_resumes_and_refuses_other_code_and_registered_seeds(tmp_path, monkeypatch):
    rows_dir = tmp_path / "rows"
    # threads see the patched wide_row; a spawned or forkserver worker would run the real cells
    monkeypatch.setattr(
        concurrent.futures, "ProcessPoolExecutor", concurrent.futures.ThreadPoolExecutor
    )
    monkeypatch.setattr(
        x,
        "wide_row",
        lambda s, c, go: _wide_rows()[s % 10 * 7 + x.WIDE_CELLS.index(c)] | {"seed": s},
    )
    out = x.wide_campaign(range(10500, 10508), rows_dir)
    assert out["reading"] == x.SEPARATES and len(list(rows_dir.iterdir())) == 56
    monkeypatch.setattr(x, "wide_row", None)  # nothing is run again
    assert x.wide_campaign(range(10500, 10508), rows_dir) == out
    with pytest.raises(x.SeedRefused):
        x.wide_campaign(x.POSITIVE_CONTROL_SEEDS, rows_dir)
    with pytest.raises(x.SeedRefused):
        x.wide_campaign(x.T2_SEEDS, rows_dir, go=True)
    one = next(rows_dir.iterdir())
    one.write_text(one.read_text().replace('"code": "', '"code": "0'))
    with pytest.raises(ValueError):
        x.wide_campaign(range(10500, 10508), rows_dir)


def test_r7_the_quick_decoy_stream_is_g2s_decoy_stream():
    """The array skip never drops a decoy c16_embed would build, on either problem."""
    from snn_data_lake.instruments import delayed_cue as dc
    from snn_data_lake.instruments import growth_campaign as gc
    from snn_data_lake.readout import taught_problems as tp

    for problem in (x.PROBLEM, x.WIDE):
        learner = tp.canonical_incumbent(10581)
        learner.stack = None
        arm = gc.ArmLearner(learner, tp.resolve(problem), 10581, allowed_block=x.G4_BLOCK)
        want = []
        for u in dc.decoy_units(sorted(set(arm.texts)), 60, arm.seed):
            try:
                want.append(gc.c16_embed(arm, 2 + len(want), u.w, u.fires))
            except gc.C16Refused:
                continue
        got = x.Sources(arm, "WITNESS", problem)
        assert len(want) > 2 and [got.get(2 + k) for k in range(len(want))] == want
