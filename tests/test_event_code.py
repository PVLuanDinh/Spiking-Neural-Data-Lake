"""T131 readout encoding row: the event-code subclass, the red that the incumbent is untouched, and
the contest runner's code paths on SYNTHETIC masks (no pool, no contest seed, no lake, no Brain)."""

import copy
import hashlib
import random

import pytest

from snn_data_lake.instruments import readout_contest
from snn_data_lake.readout import event_code as ec
from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner

#: sha256 of the incumbent's drives on the fixture below, with the incumbent's files as they are on
#: the landing branch at fae307ec (this branch does not edit them). A change to the incumbent's
#: encode, kernel or drive moves it.
INCUMBENT_DIGEST = "f45db898f3cff5b9de99f94a1c1e253c24b85945713f6ccac5f9e94bfb71310d"


def _masks(seed, items, n, p=0.115):
    rng = random.Random(seed)
    return [[1.0 if rng.random() < p else 0.0 for _ in range(n)] for _ in range(items)]


def _incumbent_digest(learner_cls=SpikingInteractionLearner):
    xs = _masks(8900, 12, 64)
    lr = learner_cls(["A", "B", "C"], 64, seed=8900)
    for i, x in enumerate(xs):
        lr.interact(x, "ABC"[i % 3], _record=False)
    rows = [[lr._drive(nr, lr.encode(x)) for nr in lr.neurons] for x in xs]
    return hashlib.sha256(repr(rows).encode()).hexdigest()


def test_incumbent_is_untouched():
    assert _incumbent_digest() == INCUMBENT_DIGEST


def test_incumbent_red_fires_on_a_planted_kernel_change():
    class Planted(SpikingInteractionLearner):
        def _psp(self, dt):
            return super()._psp(dt) * 1.0000001

    assert _incumbent_digest(Planted) != INCUMBENT_DIGEST


def test_self_check_runs():
    ec.main()


def test_no_carrier_until_adoption():
    lr = ec.EventCodeLearner(["A", "B"], 8, scale="raw")
    with pytest.raises(NotImplementedError):
        lr.state_dict()
    with pytest.raises(ValueError):
        ec.EventCodeLearner(["A", "B"], 8, scale="drive_over_active")


def test_runner_paths_and_reading_on_synthetic_masks():
    run = readout_contest
    row = run.run_seed(8900, X8=_masks(8900, 400, 2048), epochs=1, cap=1, t4=False)
    d = row["diag"]
    for w in ("256", "1024", "2048"):
        assert d[w]["R"]["t6_mults_per_neuron"] == int(w)
        assert not d[w]["R"]["t1_same"], "the incumbent's drives depend on line numbering"
        for arm in run.CANDS:
            assert d[w][arm]["t1_same"] and d[w][arm]["t2_same"]
            assert d[w][arm]["t6_ok"] and d[w][arm]["t8_ok"]
    assert d["256"]["T0"] == {"same": True, "red_fires": True}
    stub = {"R": True, **{arm: {"solved": True, "shuffled_solved": False} for arm in run.CANDS}}
    rows = [{**row, "seed": s, "t4": {"pd_p1": stub}} for s in run.SEEDS]
    out = run.reading(rows)
    assert set(out["arms"]) == set(run.CANDS) and out["t4_cells_counted"] == 10
    for arm in run.CANDS:
        tests = out["arms"][arm]["tests"]
        assert tests["T1"] and tests["T2"] and tests["T6"] and tests["T8"]
    # Erratum E2 (T7 b): read on the drive, on every last-epoch presentation, both signs.
    for w in ("256", "2048"):
        for arm in run.CANDS:
            cell = row["planted"][w][arm]
            assert cell["t7"]["own_change_min"] > 0 > cell["t7_flip"]["own_change_max"]
    assert (
        all(out["arms"][arm]["tests"]["T7b"] for arm in run.CANDS) and not out["void_seeds"]["T7"]
    )
    assert all(k.split("@")[0] in ("E.S1", "E.S2") for k in row["refused"]), "only arm E refuses"
    assert len(row["runner_sha256"]) == 64

    def edited(path, value):
        twin = [copy.deepcopy(r) for r in rows]  # per row: the rows share their cells
        cell = twin[0]
        for key in path[:-1]:
            cell = cell[key]
        cell[path[-1]] = value
        return run.reading(twin)

    dead = edited(("planted", "256", "E.S1", "t7_flip", "own_change_max"), 0.0)  # a dead red
    assert dead["void_seeds"]["T7"] == [run.SEEDS[0]]
    assert [run.SEEDS[0], "E.S1", "256"] == dead["void_reasons"][-1][1:4]
    low = edited(("planted", "1024", "ridge"), 0.5)  # the ceiling at 1,024 voids T3 AND T7
    assert low["void_seeds"]["T3"] == low["void_seeds"]["T7"] == [run.SEEDS[0]]
    weak = edited(("planted", "2048", "Eb.S2", "t7", "own_change_min"), 0.0)
    assert not weak["arms"]["Eb.S2"]["tests"]["T7b"] and weak["arms"]["E.S2"]["tests"]["T7b"]
    t0 = edited(("diag", "256", "T0"), {"same": False, "red_fires": True})  # T0 gates every arm
    assert not t0["T0"] and not any(a["adoptable"] for a in t0["arms"].values())


def test_t4_recut_cells_and_reading():
    run = readout_contest
    assert run._sha(ec.__file__) == run.READER_SHA256, "the reader file changed: nothing is carried"
    row = run.t4_seed(8900, epochs=1, pd_epochs=1, rates=False)
    assert row["reader_sha256"] == run.READER_SHA256 and set(row["s0c1"]) == set(run.T4_ARMS)
    # the accuracy twin agrees with the contest's own cell, which the t4 mode does not touch
    for arm in ("R", "E.S1"):
        assert (run.pd_p1_acc(8900, arm, 1, False) >= 0.90) == run.pd_p1_cell(8900, arm, 1, False)
    rates = {str(n): {"hist": [n] + [0] * 9, "ge_0.9": 0, "le_0.1": n} for n in run.WIDTHS}

    def rows(edit=()):
        edit, out = dict(edit), []
        for i, s in enumerate(run.T4_SEEDS):
            r = copy.deepcopy({**row, "seed": s, "rates": rates})
            r["pd_p1"] = {"R": 1.0, **{a: {"acc": 1.0, "shuffled_acc": 0.5} for a in run.T4_ARMS}}
            for q in run.T4_REPORT:
                r["report"][q]["R"]["acc"] = 0.75 + 0.125 * (i % 2)
                for a in run.T4_ARMS:
                    r["report"][q][a]["acc"] = 0.5
            if i in edit:
                edit[i](r)
            out.append(r)
        return out

    clean = run.t4_reading(rows())
    assert clean["counted_cells"] == 24 and not clean["t4_void_as_a_whole"]
    assert clean["dev_gate_pick"] == "E.S1" and all(a["t4_pass"] for a in clean["arms"].values())
    loss = clean["report_fixture_data_not_evidence_of_benefit"]["i.S1C0"]["Eb.S1"]
    assert loss["named_as_a_loss"] and loss["interval_95"][1] < 0  # a planted loss is named

    def fail(r):
        r["pd_p1"]["E.S1"]["acc"] = 0.8

    def unsolved(r):
        r["pd_p1"]["R"] = 0.8

    def leak(r):
        r["pd_p1"]["Eb.S1"]["shuffled_acc"] = 0.95

    one = run.t4_reading(rows({3: fail, 4: unsolved}))
    assert not one["arms"]["E.S1"]["t4_pass"] and one["arms"]["Eb.S1"]["t4_pass"]
    assert one["counted_cells"] == 23 and one["dev_gate_pick"] == "Eb.S1"
    assert one["arms"]["E.S1"]["failed_seeds"] == [run.T4_SEEDS[3]]
    assert one["uncounted_seeds"] == [run.T4_SEEDS[4]]
    two = run.t4_reading(rows({0: leak, 1: leak}))  # two VOID seeds do not void the test
    assert len(two["void_seeds"]) == 2 and not two["t4_void_as_a_whole"]
    three = run.t4_reading(rows({0: leak, 1: leak, 2: leak}))
    assert three["t4_void_as_a_whole"] and three["dev_gate_pick"] is None
    few = run.t4_reading(rows(dict.fromkeys(range(15), unsolved)))  # 9 counted cells
    assert few["counted_cells"] == 9 and few["t4_void_as_a_whole"]

    def other_reader(r):
        r["reader_sha256"] = "0" * 64

    with pytest.raises(SystemExit, match="reader file changed"):
        run.t4_reading(rows({5: other_reader}))
    # Errata E3: the floor is on live cells. 11 counted with 2 VOID = 9 live -> VOID as a whole.
    nine = run.t4_reading(rows({**dict.fromkeys(range(13), unsolved), 13: leak, 14: leak}))
    assert nine["counted_cells"] == 11 and nine["live_cells"] == 9 and nine["t4_void_as_a_whole"]
    # a crashed seed is VOID with its cause and counts toward the limit of 2
    full = rows()
    crash = run.t4_reading(full[2:], crashed=run.T4_SEEDS[:2])
    assert (
        crash["void_seeds"][str(run.T4_SEEDS[0])] == "crashed" and not crash["t4_void_as_a_whole"]
    )
    worse = run.t4_reading(rows({5: leak})[2:], crashed=run.T4_SEEDS[:2])
    assert worse["t4_void_as_a_whole"]
    with pytest.raises(SystemExit, match="not the pinned one"):
        run.t4_reading(full, pin="f" * 64)
    assert len(run.t4_pin()) == 64


def test_t4_attempt_marker_refuses_a_rerun(tmp_path, monkeypatch):
    run = readout_contest
    seed = run.T4_SEEDS[0]

    def crash(*a, **k):
        raise RuntimeError("planted crash")

    monkeypatch.setattr(run, "t4_seed", crash)
    with pytest.raises(RuntimeError):
        run.t4_main(["t4", str(tmp_path), str(seed)])
    assert (tmp_path / f"t4_seed_{seed}.json.attempt").exists()
    assert not (tmp_path / f"t4_seed_{seed}.json").exists()
    with pytest.raises(SystemExit, match="was attempted"):
        run.t4_main(["t4", str(tmp_path), str(seed)])
    with pytest.raises(SystemExit, match="never attempted"):
        run.t4_main(["t4read", str(tmp_path)])


def test_confirmatory_reading_and_marker(tmp_path, monkeypatch):
    run = readout_contest
    probs = (*run.CONF_HELD, *run.CONF_TAUGHT)

    def row(seed, e=1.0, r=0.8, shuf=0.5, chance=0.5):
        cell = {
            "R": {"acc": r},
            "E.S1": {"acc": e},
            "E.S1_shuffled": {"acc": shuf},
            "chance": chance,
        }
        return {
            "seed": seed,
            "runner_sha256": "a" * 64,
            "reader_sha256": run.READER_SHA256,
            "problems": {q: copy.deepcopy(cell) for q in probs},
            "refused": {},
        }

    seeds = run.CONF_SEEDS
    good = [row(s, r=0.75 + 0.125 * (i % 3)) for i, s in enumerate(seeds)]
    out = run.conf_reading(good, pin="a" * 64)
    assert out["claim_no_loss_all_eight"] and not out["void_as_a_whole"]
    assert all(p["no_loss"] and p["E_at_ceiling_all_seeds"] for p in out["problems"].values())
    # a planted loss on one problem fails the claim and names that problem only
    lossy = copy.deepcopy(good)
    for i, r in enumerate(lossy):
        r["problems"]["c1d"]["E.S1"]["acc"] = r["problems"]["c1d"]["R"]["acc"] - 0.125 * (i % 2)
    out = run.conf_reading(lossy)
    assert not out["claim_no_loss_all_eight"]
    assert [q for q, p in out["problems"].items() if not p["no_loss"]] == ["c1d"]
    # the shuffled red: at chance + 0.15 the problem is VOID and cannot pass
    leak = copy.deepcopy(good)
    for r in leak:
        r["problems"]["aii"]["E.S1_shuffled"]["acc"] = 0.65
    out = run.conf_reading(leak)
    assert out["problems"]["aii"]["void"] and not out["claim_no_loss_all_eight"]
    # crashes: 16 of 320 (5%) do not void the read; 17 do
    assert not run.conf_reading(good[16:], crashed=seeds[:16])["void_as_a_whole"]
    assert run.conf_reading(good[17:], crashed=seeds[:17])["void_as_a_whole"]
    with pytest.raises(SystemExit, match="not the pinned one"):
        run.conf_reading(good, pin="b" * 64)
    bad = copy.deepcopy(good)
    bad[0]["reader_sha256"] = "0" * 64
    with pytest.raises(SystemExit, match="reader file changed"):
        run.conf_reading(bad)
    assert len(run.conf_pin()) == 64

    def crash(*a, **k):
        raise RuntimeError("planted crash")

    monkeypatch.setattr(run, "conf_seed", crash)
    with pytest.raises(RuntimeError):
        run.conf_main(["conf", str(tmp_path), str(seeds[0])])
    with pytest.raises(SystemExit, match="was attempted"):
        run.conf_main(["conf", str(tmp_path), str(seeds[0])])
    with pytest.raises(SystemExit, match="never attempted"):
        run.conf_main(["confread", str(tmp_path)])


def test_confirmatory_seed_cells_run():
    row = readout_contest.conf_seed(8900, epochs=1, pd_epochs=1)
    assert set(row["problems"]) == {*readout_contest.CONF_HELD, *readout_contest.CONF_TAUGHT}
    assert row["reader_sha256"] == readout_contest.READER_SHA256
    for cell in row["problems"].values():
        assert 0 < cell["chance"] <= 0.5 and {"R", "E.S1", "E.S1_shuffled"} <= set(cell)


def test_ladder_nested_b_equals_copies_and_pilot_refuses_fresh_seeds(tmp_path):
    """The ladder teaches B in nested steps; that must equal deep copies of the post-A learner
    taught each length from the same state. The pilot reads exposed seeds only."""
    rc = readout_contest
    X = _masks(5, 400, 64, p=0.2)
    (xa, ya), (xb, yb), extra = rc.ladder_data(5, X)
    assert len(xa) == len(xb) == 200 and extra == 16 and len(xa[0]) == 80
    for arm in rc.LADDER_ARMS:
        cell = rc.ladder_cell(5, arm, X, a_epochs=2, b_lengths=(1, 3))
        lr = rc.make(arm, "AB", 80, 5)
        rc.teach(lr, xa, ya, 1)
        order = list(range(len(xa)))
        lr.rng.shuffle(order)
        for i in order:
            rc.teach_one(lr, xa[i], ya[i])
        assert rc.acc(lr, xa, ya) == cell["a_before"]
        for length in (1, 3):
            twin = copy.deepcopy(lr)
            rc.teach(twin, xb, yb, length)
            assert rc.acc(twin, xa, ya) == cell["a_after"][str(length)]
    (_, _), (xc, yc), _ = rc.ladder_data(5, X, conflict=True)
    for xp, xq, y in zip(xb, xc, yb, strict=True):  # twin: same pool lines, block 1 now carries B
        assert xp[16:] == xq[16:] and len(xq) == 80 and y in "AB"
    with pytest.raises(SystemExit, match="exposed"):
        rc.ladder_main(["ladderpilot", str(tmp_path), "48753"])


def test_ladder_block_reading_rules_and_attempts(tmp_path, monkeypatch):
    rc = readout_contest

    def cell(drop60=0.0, b60=1.0, twin60=0.95, lost=0):
        d = {"5": 0.0, "25": 0.0, "60": drop60}
        return {
            "a_before": 1.0,
            "drop": d,
            "lost": {"5": 0, "25": 0, "60": lost},
            "b_acc_at": {"5": 0.5, "25": 0.95, "60": b60},
            "_twin": {"5": 0.0, "25": 0.05, "60": twin60},
        }

    def row(i, loss=0.0, b60=1.0, twin60=0.95):
        plain = cell(drop60=0.02 * (i % 3) - 0.02 + loss, b60=b60)
        twin = cell()
        twin["drop"] = cell(twin60=twin60 + 0.01 * (i % 2))["_twin"]
        rungs = {str(n): {"E.S1": plain, "E.S1.conflict": twin} for n in rc.LADDER_RUNGS}
        if i < 24:
            for n in rungs:
                rungs[n]["R"] = cell(drop60=0.05)
        return {
            "seed": i,
            "runner_sha256": "a" * 64,
            "reader_sha256": rc.READER_SHA256,
            "with_r": i < 24,
            "rungs": rungs,
            "refused": {},
        }

    good = [row(i) for i in range(rc.LADDER_N)]
    out = rc.ladder_reading(good, pin="a" * 64)
    assert out["claim_binds_to"] == 16384 and len(out["must_carry"]) == 2
    assert all(r["status"] == "PASS" for r in out["rungs"].values())
    assert out["rungs"]["256"]["R_report"]["seeds"] == 24
    assert out["rungs"]["256"]["b25_named_cell"]["would_qualify"] is False  # twin B25 has no teeth
    # no teeth -> NOT READ, never a pass; B not learned -> NOT READ
    out = rc.ladder_reading([row(i, twin60=0.2) for i in range(rc.LADDER_N)])
    assert (
        out["rungs"]["2048"]["status"].startswith("NOT READ (no teeth")
        and out["claim_binds_to"] is None
    )
    out = rc.ladder_reading([row(i, b60=0.85) for i in range(rc.LADDER_N)])
    assert out["rungs"]["256"]["status"] == "NOT READ (B not learned)"
    mixed = [row(i, b60=0.85 if i < 10 else 1.0) for i in range(rc.LADDER_N)]
    bar = rc.ladder_reading(mixed)["rungs"]["256"]["lengths"]["60"]
    assert bar["seeds_b_below_090"] == 10 and "upper_95_without_those_seeds" in bar
    # a planted loss at the bar fails
    out = rc.ladder_reading([row(i, loss=0.08) for i in range(rc.LADDER_N)])
    assert out["rungs"]["256"]["status"] == "FAIL" and out["claim_binds_to"] is None
    # crashes: 12 of 244 (under 5%) keep the read; 13 void it
    assert not rc.ladder_reading(good[12:], crashed=range(12))["void_as_a_whole"]
    assert rc.ladder_reading(good[13:], crashed=range(13))["claim_binds_to"] is None
    with pytest.raises(SystemExit, match="not the pinned one"):
        rc.ladder_reading(good, pin="b" * 64)
    # attempts: a fault leaves .crash and refuses a rerun; a cut-off (marker only) re-runs
    seeds = tuple(range(100, 100 + rc.LADDER_N))
    monkeypatch.setattr(
        rc, "ladder_seed", lambda s, with_r: (_ for _ in ()).throw(RuntimeError("x"))
    )
    with pytest.raises(RuntimeError):
        rc.ladder_one(str(tmp_path), 100, seeds)
    with pytest.raises(SystemExit, match="already finished or crashed"):
        rc.ladder_one(str(tmp_path), 100, seeds)
    (tmp_path / "ladder_seed_101.json.attempt").write_text("started\n")
    monkeypatch.setattr(rc, "ladder_seed", lambda s, with_r: {"seed": s, "with_r": with_r})
    rc.ladder_one(str(tmp_path), 101, seeds)
    assert (tmp_path / "ladder_seed_101.json.cutoffs").exists()
    # a second cut-off of the same seed is written as a crash (C's fold)
    (tmp_path / "ladder_seed_102.json.attempt").write_text("started\n")
    (tmp_path / "ladder_seed_102.json.cutoffs").write_text("cut off; re-run from the start\n")
    with pytest.raises(SystemExit, match="cut off twice"):
        rc.ladder_one(str(tmp_path), 102, seeds)
    assert (tmp_path / "ladder_seed_102.json.crash").exists()
    assert '"with_r": true' in (tmp_path / "ladder_seed_101.json").read_text()
    rc.ladder_one(str(tmp_path), 100 + 30, seeds)
    assert '"with_r": false' in (tmp_path / "ladder_seed_130.json").read_text()


def test_tail_reading_share_bar():
    rc = readout_contest
    assert abs(rc.clopper_pearson_upper(12, 400) - 0.0482) < 0.0005
    assert abs(rc.clopper_pearson_upper(13, 400) - 0.0512) < 0.0005

    def cell(drop, b=1.0):
        return {
            "drop": {"5": 0.0, "25": 0.0, "60": drop},
            "lost": {"5": 0, "25": 0, "60": int(drop * 200) if drop > 0 else 0},
            "b_acc_at": {"5": 0.5, "25": 0.9, "60": b},
        }

    def row(i, tails, b=1.0, twin=0.95, big=False):
        rungs = {}
        for n in (*rc.TAIL_RUNGS, *((rc.TAIL_BIG,) if big else ())):
            rungs[str(n)] = {
                "E.S1": cell(0.21 if i < tails else 0.0, b),
                "E.S1.conflict": cell(twin + 0.01 * (i % 2)),
            }
        return {
            "seed": i,
            "runner_sha256": "a" * 64,
            "reader_sha256": rc.READER_SHA256,
            "candidate": "E.S1",
            "big": big,
            "rungs": rungs,
            "refused": {},
        }

    ok = [row(i, 12, big=i < 120) for i in range(rc.TAIL_N)]
    out = rc.tail_reading(ok, pin="a" * 64)
    assert out["claim_binds_to"] == 16384 and out["rungs"]["256"]["above_020"] == 12
    assert (
        out["report_65536"]["status"].startswith("REPORT ONLY")
        and out["report_65536"]["seeds"] == 120
    )
    assert (
        rc.tail_reading([row(i, 13) for i in range(rc.TAIL_N)])["rungs"]["2048"]["status"] == "FAIL"
    )
    no_teeth = rc.tail_reading([row(i, 0, twin=0.1) for i in range(rc.TAIL_N)])
    assert no_teeth["rungs"]["256"]["status"].startswith("NOT READ (no teeth")
    assert no_teeth["claim_binds_to"] is None
    out = rc.tail_reading([row(i, 0, b=0.8) for i in range(rc.TAIL_N)])
    assert out["rungs"]["256"]["status"] == "NOT READ (B not learned)"
    assert rc.tail_reading(ok[21:], crashed=range(21))["void_as_a_whole"]
    with pytest.raises(SystemExit, match="TAIL-CANDIDATE|TAIL-SEEDS"):
        rc.tail_seed(1, False)
