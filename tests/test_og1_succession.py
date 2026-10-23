"""OG1 Stage 1 instrument: SYNTHETIC streams only. No real organoid byte is read by anything here.

t1-t7 are the brief's tests. Each gate has a constructed input that makes it refuse or fail,
asserted beside the input that makes it pass (P8: no reachable red, no criterion).
"""

import ast
import hashlib
import json
import math
import random
import re
import shutil
import subprocess
from collections import Counter
from itertools import pairwise
from pathlib import Path

import numpy as np
import pytest

from snn_data_lake.instruments import og1_succession as og1

LENS = (6, 9, 12, 18, 25)


def markov_runs(rng, n_runs=80, n_states=8, lens=LENS):
    return og1.persistence_only(rng, n_runs=n_runs, n_states=n_states, lens=lens)


def run_null_invariants(st, sur):
    """A run-state surrogate: same length, no self-transition, only observed states."""
    return (
        len(sur) == len(st)
        and all(a != b for a, b in zip(sur[:-1], sur[1:], strict=True))
        and set(sur) <= set(st)
    )


def test_t1_run_null_invariants_and_red():
    rng = random.Random(1)
    s = markov_runs(rng)
    st, _ = og1.runs_of(s)
    for k in range(20):
        sur = og1.run_null(st, random.Random(f"t1:{k}"))
        assert run_null_invariants(st, sur)
    bad = st[:]
    random.Random(2).shuffle(bad)  # the red: a whole-sequence shuffle breaks the no-self-merge rule
    assert not run_null_invariants(st, bad)
    with pytest.raises(ValueError):
        og1.run_null([3, 3], random.Random(0))


def test_t2_pc1_passes_at_run_level():
    res = og1.pc1(n_runs=200)
    assert res["passed"] and res["readable"], res
    assert res["E"] > 0.05
    assert og1.pc1()["passed"]  # the default PC1_RUNS = 400


def test_pc1_reports_not_passed_when_unreadable():
    res = og1.pc1(n_runs=10)
    assert not res["readable"] and not res["passed"]


def test_pc2_cycle_passes_and_red_scrambled_cycle_does_not():
    rng = random.Random(3)
    s = markov_runs(rng, n_runs=200, n_states=6)
    assert og1.pc2(s)["passed"]
    st, _ = og1.runs_of(s)
    scrambled = og1.run_null(st, random.Random(4))
    assert og1.succession(scrambled, "t-pc2", 200)["E"] <= 0.05


def test_t3_calibration_run_null_stream_passes_at_most_10pct():
    passes = 0
    for seed in range(100):
        s = markov_runs(random.Random(f"t3:{seed}"), n_runs=100, n_states=3)
        res = og1.succession(s, f"t3:{seed}", disclose_shuffle=False)
        passes += res["E"] > 0
    assert passes <= 10, passes


def test_t4_persistence_only_fools_the_shuffle_not_the_run_null(capsys):
    shuffle_pass = run_pass = 0
    rows = []
    for seed in range(10):
        s = og1.persistence_only(random.Random(f"t4:{seed}"), n_runs=60, lens=(8, 12, 16, 20, 24))
        res = og1.succession(s, f"t4:{seed}", disclose_shuffle=True)
        shuffle_pass += res["shuffle_E"] > 0
        run_pass += res["E"] > 0
        rows.append((round(res["shuffle_E"], 3), round(res["E"], 3)))
    with capsys.disabled():
        print(
            f"\nt4 (shuffle_E, run_E) per seed: {rows}; "
            f"shuffle passes {shuffle_pass}/10, run null {run_pass}/10"
        )
    assert shuffle_pass == 10
    assert run_pass <= 2


def cycle_stream(n_runs, n_states=3, run_len=2):
    return [i % n_states for i in range(n_runs) for _ in range(run_len)]


def successor_stream(rng, step, n_runs=300):
    s, state = [], 0
    for _ in range(n_runs):
        s.extend([state] * rng.choice(LENS))
        state = step(state)
    return s


def test_t5_readability_refuses_below_the_bar_and_passes_above():
    few = [0] * 5 + [1] * 5 + [2] * 5 + [0] * 5 + [2] * 5 + [1] * 5
    res = og1.succession(few, "t5", 50)
    assert not res["readable"] and "pairs" in res["refusal"]
    many = markov_runs(random.Random(5), n_runs=80, n_states=3)
    assert og1.succession(many, "t5", 50)["readable"]
    assert not og1.succession([0] * 40, "t5", 50)["readable"]  # one state: nothing to read


def test_t5_boundary_is_exactly_ten_runs_per_distinct_pair():
    at = og1.succession(cycle_stream(30), "t5-edge", 20)
    below = og1.succession(cycle_stream(29), "t5-edge", 20)
    assert at["n_pairs"] == below["n_pairs"] == 3
    assert at["readable"] and not below["readable"]


def test_two_runs_are_refused_before_any_null_is_drawn():
    res = og1.succession([0] * 5 + [1] * 5, "t5-two", 20)
    assert not res["readable"] and res["E"] is None and not res["passed"]


def test_t5b_bins_are_the_wrong_denominator():
    """Few long runs: thousands of bins, too few transitions. The bar must count runs, not bins."""
    s = ([0] * 400 + [1] * 400 + [2] * 400) * 3
    res = og1.succession(s, "t5b", 50)
    assert res["n_bins"] == 3600 and not res["readable"]


def cell(readable, e=None):
    return {"readable": readable, "E": e}


def test_t6_transfer_guard_fires_at_two_unreadable_not_one():
    ok = cell(True, 1.0)
    unreadable = cell(False)
    two = og1.verdict({"a": unreadable, "b": unreadable, "c": ok, "d": ok})
    assert two["outcome"] == "INSTRUMENT_REFUSAL"
    one = og1.verdict({"a": unreadable, "b": ok, "c": ok, "d": ok})
    assert one["outcome"] == "PASS" and one["n_positive"] == 3
    neg = og1.verdict({"a": ok, "b": ok, "c": cell(True, -0.1), "d": cell(True, -0.2)})
    assert neg["outcome"] == "FAIL"


def test_verdict_needs_strictly_positive_e():
    zero = cell(True, 0.0)
    held = {"a": cell(True, 1.0), "b": cell(True, 1.0), "c": zero, "d": zero}
    assert og1.verdict(held)["outcome"] == "FAIL"


def test_t7_r1_live_pack_label_streams_fail(capsys):
    streams = og1.pack_label_streams()
    assert {len(v) for v in streams.values()} == {256}
    res = og1.r1(streams)
    with capsys.disabled():
        print(
            "\nt7 R1: "
            + "; ".join(
                f"{k}: E={v['E']:.4f} readable={v['readable']} runs={v['n_runs']}"
                for k, v in res.items()
            )
        )
    assert all(v["failed"] and v["vacuous"] for v in res.values())  # A2.2: R1 is vacuous here


def test_r1_red_a_planted_succession_in_the_same_alphabet_does_not_fail():
    planted = [(3 * i + 1) % 10 for i in range(256)]
    res = og1.r1({"planted": planted})["planted"]
    assert res["readable"] and res["passed"] and not res["failed"] and not res["vacuous"]


def test_pack_with_a_wrong_digest_is_refused(tmp_path):
    (tmp_path / "models").mkdir()
    for name in og1.PACK_SHA256:
        shutil.copy(og1.REPO / "models" / f"{name}_pack.npz", tmp_path / "models")
    og1.pack_label_streams(tmp_path)
    with (tmp_path / "models" / "shd_pack.npz").open("ab") as f:
        f.write(b"x")
    with pytest.raises(ValueError, match="REFUSED"):
        og1.pack_label_streams(tmp_path)


def synthetic_session(subject, session, seed, duration=40.0, n_assemblies=4, ordered=True, rate=25):
    """Assemblies of 10 units fire in 100 ms epochs (on every W grid), in a cycle or at random."""
    rng = np.random.default_rng(seed)
    n_units = n_assemblies * 10
    times = [[] for _ in range(n_units)]
    epoch, prev, t = 0.1, None, 0.0
    while t < duration:
        run = int(rng.integers(2, 6))
        if ordered:
            prev = 0 if prev is None else (prev + 1) % n_assemblies
        else:
            prev = int(rng.choice([a for a in range(n_assemblies) if a != prev]))
        for u in range(prev * 10, prev * 10 + 10):
            n = rng.poisson(rate * epoch * run)
            times[u].extend(t + rng.random(n) * epoch * run)
        t += epoch * run
    return {
        "subject": subject,
        "session": session,
        "duration_s": duration,
        "units": [np.sort(np.minimum(np.array(x), duration - 1e-6)) for x in times],
        **assembly_positions(n_assemblies),
    }


def assembly_positions(n_assemblies, per=10):
    """Assembly a: x = 100 * (a % 2), y = 100 * (a // 2): its own cell at G = 4."""
    a = np.repeat(np.arange(n_assemblies), per)
    jitter = np.tile(np.arange(per, dtype=np.float64), n_assemblies)
    return {"x_pos": 100.0 * (a % 2) + jitter, "y_pos": 100.0 * (a // 2) + jitter}


def three_phase_session(subject, session, seed, duration=10.0, rate=7.0, ordered=True):
    """Assemblies A (x low), B (x high), C (half low, half high) of 10 units fire in 100 ms
    epochs in the cycle A -> B -> C (ordered) or at random. At G = 2 the cycle reads as the codes
    1 -> 2 -> 3. At a mean rate near 7 Hz a rate-matched Poisson surrogate fills the four codes
    about evenly, so it has no run-level structure and R3 can be READABLE and FAIL."""
    rng = np.random.default_rng(seed)
    times = [[] for _ in range(30)]
    t, phase = 0.0, -1
    while t < duration:
        run = int(rng.integers(2, 6))
        phase = (phase + 1) % 3 if ordered else int(rng.choice([a for a in range(3) if a != phase]))
        for u in range(phase * 10, phase * 10 + 10):
            n = rng.poisson(rate * 0.1 * run)
            times[u].extend(t + rng.random(n) * 0.1 * run)
        t += 0.1 * run
    j = np.arange(30) % 10
    high = np.where(np.arange(30) < 20, np.arange(30) >= 10, j >= 5)
    return {
        "subject": subject,
        "session": session,
        "duration_s": duration,
        "units": [np.sort(np.minimum(np.array(x), duration - 1e-6)) for x in times],
        "x_pos": 100.0 * high + j,
        "y_pos": np.arange(30, dtype=np.float64),
    }


def save_session(ses, path, index_dtype=np.int64):
    ends = np.cumsum([len(u) for u in ses["units"]]).astype(index_dtype)
    np.savez(
        path,
        spike_times=np.concatenate(ses["units"]).astype(np.float64),
        spike_times_index=ends,
        x_pos=np.asarray(ses["x_pos"], dtype=np.float64),
        y_pos=np.asarray(ses["y_pos"], dtype=np.float64),
        duration_s=np.float64(ses["duration_s"]),
        subject=np.array(ses["subject"]),
        session=np.array(ses["session"]),
    )


@pytest.mark.parametrize("index_dtype", [np.int64, np.uint16])
def test_load_session_splits_units_on_cumulative_end_indices(tmp_path, index_dtype):
    units = [
        np.array([0.1, 0.2, 0.3]),
        np.array([]),
        np.array([1.0, 2.0, 3.0, 4.0, 5.0]),
        np.array([9.0, 9.5]),
    ]
    pos = {"x_pos": [5.0, 1.0, 9.0, 3.0], "y_pos": [2.0, 4.0, 6.0, 8.0]}
    ses = {"subject": "HO1", "session": "s9", "duration_s": 10.0, "units": units, **pos}
    save_session(ses, tmp_path / "a.npz", index_dtype)
    got = og1.load_session(tmp_path / "a.npz")
    assert (got["subject"], got["session"], got["duration_s"]) == ("HO1", "s9", 10.0)
    assert len(got["units"]) == 4
    for a, b in zip(got["units"], units, strict=True):
        assert np.array_equal(a, b)
    assert got["x_pos"].tolist() == pos["x_pos"] and got["y_pos"].tolist() == pos["y_pos"]


def test_load_session_refuses_a_file_without_positions(tmp_path):
    np.savez(
        tmp_path / "nopos.npz",
        spike_times=np.array([0.1, 0.2]),
        spike_times_index=np.array([1, 2], dtype=np.int64),
        duration_s=np.float64(1.0),
        subject=np.array("HO1"),
        session=np.array("s"),
    )
    with pytest.raises(ValueError, match="REFUSED.*x_pos"):
        og1.load_session(tmp_path / "nopos.npz")


def test_bin_counts_refuses_negative_spike_times_and_clips_the_tail():
    with pytest.raises(ValueError, match="REFUSED"):
        og1.bin_counts([np.array([-0.1, 0.2])], 1.0, 10)
    got = og1.bin_counts([np.array([0.0, 0.5, 5.0]), np.array([])], 1.0, 100)
    assert got.shape == (10, 2) and got[0, 0] == 1 and got[5, 0] == 1 and got[9, 0] == 1
    assert not got[:, 1].any()


def test_spatial_groups_split_at_the_session_median_and_the_median_goes_low():
    x = np.array([1.0, 2.0, 3.0, 4.0, 5.0])  # median 3.0: the unit AT it is in the lower group
    y = np.array([50.0, 10.0, 40.0, 20.0, 30.0])  # median 30.0
    assert og1.spatial_groups(x, y, 2).tolist() == [0, 0, 0, 1, 1]
    assert og1.spatial_groups(x, y, 4).tolist() == [2, 0, 2, 1, 1]  # x bit + 2 * y bit
    with pytest.raises(ValueError, match="G must be"):
        og1.spatial_groups(x, y, 3)


def test_spatial_groups_are_blind_to_spikes_and_follow_the_positions_only():
    x = np.array([9.0, 1.0, 5.0, 3.0])
    y = np.array([1.0, 1.0, 2.0, 2.0])
    assert og1.spatial_groups(x, y, 2).tolist() == [1, 0, 1, 0]
    assert og1.spatial_groups(x[::-1], y[::-1], 2).tolist() == [0, 1, 0, 1]


def test_encode_states_is_the_bit_code_of_the_groups_with_a_spike_and_zero_is_silent():
    counts = np.zeros((6, 4), dtype=np.float32)
    counts[1, 0] = 3  # group 0
    counts[2, 3] = 1  # group 1
    counts[3, [0, 3]] = 2  # both groups
    counts[4, 1] = 1  # group 0 (a second unit of it)
    groups = np.array([0, 0, 1, 1])
    assert og1.encode_states(counts, groups, 2) == [0, 1, 2, 3, 1, 0]
    groups4 = np.array([0, 1, 2, 3])
    assert og1.encode_states(counts, groups4, 4) == [0, 1, 8, 9, 2, 0]


def test_encode_states_has_at_most_2_to_the_g_states_whatever_the_unit_count():
    rng = np.random.default_rng(0)
    counts = rng.poisson(0.02, size=(500, 60)).astype(np.float32)
    x, y = rng.random(60), rng.random(60)
    for g in (2, 4):
        s = og1.encode_states(counts, og1.spatial_groups(x, y, g), g)
        assert set(s) <= set(range(2**g)) and len(set(s)) >= 2


def test_ordered_assemblies_read_and_random_assemblies_do_not():
    ord_ = og1.subject_census([synthetic_session("O", "a", 1)], 20, 4, n_null=100)
    rnd = og1.subject_census([synthetic_session("R", "a", 2, ordered=False)], 20, 4, n_null=100)
    assert ord_["readable"] and ord_["E"] > 0.02, ord_["E"]
    assert not rnd["readable"] or rnd["E"] < ord_["E"] / 2


def test_r3_poisson_surrogate_fails_on_ordered_data(capsys):
    ses = synthetic_session("P", "a", 3)
    s = og1.session_states(ses, 20, 4)
    real = og1.succession(s, "P", 100)
    fake = og1.r3(ses, 20, 4, n_null=100)
    with capsys.disabled():
        print(
            f"\nR3: real E={real['E']:.3f}, Poisson E={fake['E']:.3f} readable={fake['readable']}"
        )
    assert real["E"] > 0.02 and fake["failed"]


def test_r2_fails_on_a_strongly_ordered_stream_where_the_stream_itself_passes():
    s = successor_stream(random.Random(7), og1.SUCCESSOR_3BIT.__getitem__)
    st, _ = og1.runs_of(s)
    failed = 0
    names = [f"r2.{i}" for i in range(20)]
    for sub in names:
        # a mutant r2 that scored `s` itself would not fail: the stream passes on its own
        assert og1.succession(s, sub, 50, disclose_shuffle=False)["passed"]
        res = og1.r2(s, sub, 50)
        draw = og1.run_null(st, random.Random(f"og1.null:{sub}:50"), og1.block_bounds(len(st)))
        assert res["mi"] == pytest.approx(og1._mi(draw))
        failed += res["failed"]
        for k in range(50):  # the set-aside index is not one of the draws behind the q95
            q95_draw = og1.run_null(
                st, random.Random(f"og1.null:{sub}:{k}"), og1.block_bounds(len(st))
            )
            assert q95_draw != draw
    assert failed >= 16, (
        failed
    )  # one draw fails ~93% of the time; 16/20 leaves slack below that rate


def test_r2_extra_run_null_draw_fails_on_most_streams():
    failed = 0
    for k in range(4):
        s = markov_runs(random.Random(f"r2:{k}"), n_runs=100, n_states=3)
        failed += og1.r2(s, f"r2:{k}", 200)["failed"]
    assert failed >= og1.PASS_MIN, failed


def test_r2_counts_an_unreadable_surrogate_as_a_refusal_not_a_pass():
    """A structured stream over many states has few pairs; its run-null draw has many (> R/10)."""
    s = successor_stream(random.Random(8), lambda state: (state + 1) % 12)
    assert og1.succession(s, "r2u", 100)["readable"]
    res = og1.r2(s, "r2u", 100)
    assert not res["readable"] and res["failed"] and res["vacuous"]


UNREADABLE_POSITIVE = {"readable": False, "E": 0.1, "passed": False}


def test_an_unreadable_surrogate_with_positive_e_still_counts_as_a_failed_red(monkeypatch):
    """An unreadable surrogate is a refusal, not a pass, even with E > 0."""
    monkeypatch.setattr(og1, "succession", lambda *a, **k: dict(UNREADABLE_POSITIVE))
    ses = synthetic_session("U", "a", 4, duration=5.0)
    assert og1.r1({"x": [0, 1, 0, 1]})["x"]["failed"]
    assert og1.r2([0, 1, 2, 0, 1, 2], "u", 10)["failed"]
    assert og1.r3(ses, 20, 4, 10)["failed"] and og1.r3(ses, 20, 4, 10)["vacuous"]


def test_multisession_rule_drops_unreadable_and_counts(monkeypatch):
    answers = iter(
        [{"readable": True, "E": 0.4}, {"readable": False, "E": 0.9}, {"readable": True, "E": 0.2}]
    )
    monkeypatch.setattr(og1, "session_states", lambda ses, w, g: [0])
    monkeypatch.setattr(og1, "succession", lambda s, subject, n, **kw: next(answers))
    out = og1.subject_census([{"session": str(i), "subject": "X"} for i in range(3)], 10, 2)
    assert out["n_dropped"] == 1 and out["n_sessions"] == 3 and out["E"] == pytest.approx(0.3)


def test_a_subject_with_no_readable_session_is_unreadable(monkeypatch):
    monkeypatch.setattr(og1, "session_states", lambda ses, w, g: [0])
    monkeypatch.setattr(
        og1, "succession", lambda s, subject, n, **kw: {"readable": False, "E": None}
    )
    out = og1.subject_census([{"session": str(i), "subject": "X"} for i in range(2)], 10, 2)
    assert not out["readable"] and out["E"] is None and out["n_dropped"] == 2


def test_select_params_ties_go_to_the_larger_w_then_the_smaller_g_and_skip_unreadable(monkeypatch):
    def fake(sessions, w, g, n_null):
        if w == 50:
            return {"readable": False, "E": None}
        return {"readable": True, "E": 0.5 if (w, g) in ((10, 2), (20, 2), (20, 4)) else 0.1}

    monkeypatch.setattr(og1, "subject_census", fake)
    table, chosen = og1.select_params({s: [] for s in og1.DEV})
    assert (chosen["w_ms"], chosen["g"]) == (20, 2)
    assert len(table) == 8 and sum(c["all_readable"] for c in table) == 6
    assert {(c["w_ms"], c["g"]) for c in table} == {(w, g) for w in (5, 10, 20, 50) for g in (2, 4)}
    monkeypatch.setattr(og1, "subject_census", lambda *a: {"readable": False, "E": None})
    assert og1.select_params({s: [] for s in og1.DEV})[1] is None


def test_the_grid_is_w_by_g_and_the_old_lam_grid_is_gone():
    assert og1.W_GRID_MS == (5, 10, 20, 50) and og1.G_GRID == (2, 4)
    for gone in ("LAM_QUANTILES", "LAM_SAMPLE", "lam_at", "_dpmeans", "_unit_rows"):
        assert not hasattr(og1, gone), gone


@pytest.fixture
def campaign_dir(tmp_path, monkeypatch):
    """Eight synthetic subjects, a one-cell grid, and a manifest with one duplicate of HO1."""
    monkeypatch.setattr(og1, "W_GRID_MS", (20,))
    monkeypatch.setattr(og1, "G_GRID", (2,))
    entries = []
    for i, sub in enumerate(og1.DEV + og1.HELD_OUT):
        ses = three_phase_session(sub, "s1", 60 + i, duration=10.0)
        name = f"og1_{sub}_s1.npz"
        save_session(ses, tmp_path / name)
        split = "dev" if sub in og1.DEV else "held-out"
        entries.append(
            {"npz": name, "subject": sub, "session": "s1", "split": split, "duplicate_of": None}
        )
    shutil.copy(tmp_path / "og1_HO1_s1.npz", tmp_path / "og1_HO1_s2.npz")
    entries.append(
        {
            "npz": "og1_HO1_s2.npz",
            "subject": "HO1",
            "session": "s2",
            "split": "dev",
            "duplicate_of": "s1",
        }
    )
    write_manifest(tmp_path, entries)
    return tmp_path


def test_campaign_runs_distinct_recordings_only_and_lists_the_dropped(campaign_dir):
    rec = og1.run_campaign(campaign_dir, campaign_dir / "record.json", n_null=60)
    assert json.loads((campaign_dir / "record.json").read_text(encoding="utf-8"))["chosen"]
    assert rec["n_dropped_duplicates"] == 1
    assert rec["dropped_duplicates"][0]["duplicate_of"] == "s1"
    assert rec["grid"][0]["subjects"]["HO1"]["n_sessions"] == 1
    inputs = rec["provenance"]["inputs"]
    assert set(inputs) >= {"og1_HO1_s2.npz", "og1_HO8_s1.npz"}
    assert (
        inputs["og1_HO8_s1.npz"]
        == hashlib.sha256((campaign_dir / "og1_HO8_s1.npz").read_bytes()).hexdigest()
    )
    assert (
        rec["provenance"]["module_sha256"]
        == hashlib.sha256(Path(og1.__file__).read_bytes()).hexdigest()
    )
    assert {"pc1", "pc2", "r1", "r2", "r3"} <= set(rec["controls"])
    assert rec["controls_green"]  # deterministic on this fixture
    assert set(rec["heldout"]) == set(og1.HELD_OUT)
    assert rec["verdict"]["outcome"] == "PASS"


def red(failed=True, vacuous=False):
    return {"failed": failed, "vacuous": vacuous}


def green_controls(monkeypatch, r2=None, r3=None, **override):
    """Every control green; `override` replaces pc1/pc2/r1, `r2`/`r3` map subject -> red result."""
    r2, r3 = r2 or {}, r3 or {}
    monkeypatch.setattr(og1, "pc1", override.get("pc1", lambda *a, **k: {"passed": True}))
    monkeypatch.setattr(og1, "pc2", override.get("pc2", lambda *a, **k: {"passed": True}))
    monkeypatch.setattr(og1, "r1", override.get("r1", lambda *a, **k: {"x": red(True, True)}))
    monkeypatch.setattr(og1, "r2", lambda s, sub, n: r2.get(sub, red()))
    monkeypatch.setattr(og1, "r3", lambda ses, w, g, n: r3.get(ses["subject"], red()))


def test_baseline_with_every_control_passing_reads_the_heldout_set(campaign_dir, monkeypatch):
    green_controls(monkeypatch)
    rec = og1.run_campaign(campaign_dir, campaign_dir / "record.json", n_null=40)
    assert rec["controls_green"] and set(rec["heldout"]) == set(og1.HELD_OUT)
    assert rec["void_subjects"] == []
    assert rec["verdict"]["outcome"] in {"PASS", "FAIL", "INSTRUMENT_REFUSAL"}


@pytest.mark.parametrize(
    "override",
    [
        {"pc1": lambda *a, **k: {"passed": False}},
        {"pc2": lambda *a, **k: {"passed": False}},
        {"r1": lambda *a, **k: {"nmnist": red(True), "shd": red(False)}},  # a readable pack PASSES
    ],
)
def test_a_failed_control_voids_the_run_and_withholds_the_heldout_reading(
    campaign_dir, monkeypatch, override
):
    green_controls(monkeypatch, **override)
    rec = og1.run_campaign(campaign_dir, campaign_dir / "record.json", n_null=40)
    assert rec["verdict"] == {"outcome": "VOID_BLIND"} and not rec["controls_green"]
    assert "heldout" not in rec


def test_an_unreadable_r1_is_vacuous_and_never_blinds_the_run(campaign_dir, monkeypatch):
    green_controls(
        monkeypatch, r1=lambda *a, **k: {"nmnist": red(True, True), "shd": red(False, True)}
    )
    rec = og1.run_campaign(campaign_dir, campaign_dir / "record.json", n_null=40)
    assert rec["controls_green"] and "heldout" in rec


@pytest.mark.parametrize("which", ["r2", "r3"])
@pytest.mark.parametrize("n_fail, blind", [(4, False), (3, False), (2, True), (0, True)])
def test_r2_and_r3_must_each_fail_on_at_least_three_of_four(
    campaign_dir, monkeypatch, which, n_fail, blind
):
    reds = {s: red(s in og1.HELD_OUT[:n_fail], False) for s in og1.HELD_OUT}
    green_controls(monkeypatch, **{which: reds})
    rec = og1.run_campaign(campaign_dir, campaign_dir / "record.json", n_null=40)
    assert (rec["verdict"] == {"outcome": "VOID_BLIND"}) is blind
    assert ("heldout" not in rec) is blind


def test_t5_one_subject_with_vacuous_r2_and_r3_is_void_and_not_censused(campaign_dir, monkeypatch):
    both = {"HO5": red(True, True)}
    green_controls(monkeypatch, r2=both, r3=both)
    rec = og1.run_campaign(campaign_dir, campaign_dir / "record.json", n_null=40)
    assert rec["void_subjects"] == ["HO5"]
    assert set(rec["heldout"]) == set(og1.HELD_OUT)  # censused for readability (A3)
    assert rec["verdict"]["void"] == ["HO5"] and "HO5" in rec["verdict"]["non_informative"]
    assert rec["verdict"]["outcome"] in {"PASS", "FAIL"}


def test_t5_two_void_subjects_are_an_instrument_refusal(campaign_dir, monkeypatch):
    both = {"HO5": red(True, True), "HO6": red(True, True)}
    green_controls(monkeypatch, r2=both, r3=both)
    rec = og1.run_campaign(campaign_dir, campaign_dir / "record.json", n_null=40)
    assert rec["verdict"]["outcome"] == "INSTRUMENT_REFUSAL"
    assert rec["verdict"]["void"] == ["HO5", "HO6"]
    assert "heldout" not in rec


def test_t5_a_readable_failing_r2_keeps_the_subject_out_of_void(campaign_dir, monkeypatch):
    green_controls(monkeypatch, r2={"HO5": red(True, False)}, r3={"HO5": red(True, True)})
    rec = og1.run_campaign(campaign_dir, campaign_dir / "record.json", n_null=40)
    assert rec["void_subjects"] == [] and "HO5" in rec["heldout"]


def test_a_readable_passing_red_does_not_count_as_the_one_failing_red(campaign_dir, monkeypatch):
    green_controls(monkeypatch, r2={"HO5": red(False, False)}, r3={"HO5": red(True, True)})
    rec = og1.run_campaign(campaign_dir, campaign_dir / "record.json", n_null=40)
    assert rec["void_subjects"] == ["HO5"]


def test_a_void_subject_counts_against_pass():
    ok, bad = cell(True, 1.0), cell(True, -0.1)
    held = {"a": ok, "b": ok, "c": ok, "d": ok}
    assert og1.verdict(held, void=["d"])["outcome"] == "PASS"  # 3 informative positives
    assert (
        og1.verdict({**held, "c": bad}, void=["d"])["outcome"] == "FAIL"
    )  # the VOID one cannot make up 3


@pytest.mark.parametrize("a_readable", [True, False])
def test_r42_a_void_and_an_unreadable_subject_are_an_instrument_refusal(a_readable):
    """rv-a's case C-1: the old code skipped the VOID subject before the guard and said FAIL."""
    ok = cell(True, 1.0)
    held = {"a": cell(a_readable, 5.0 if a_readable else None), "b": cell(False), "c": ok, "d": ok}
    got = og1.verdict(held, void=["a"])
    assert got["outcome"] == "INSTRUMENT_REFUSAL"
    assert got["non_informative"] == ["a", "b"]


def test_r42_one_non_informative_subject_still_lets_the_other_three_pass():
    ok = cell(True, 1.0)
    for held, void in [
        ({"a": cell(True, 9.0), "b": ok, "c": ok, "d": ok}, ["a"]),  # VOID but readable
        ({"a": cell(False), "b": ok, "c": ok, "d": ok}, []),  # unreadable
    ]:
        got = og1.verdict(held, void)
        assert got["outcome"] == "PASS" and got["n_positive"] == 3


def test_r42_one_non_informative_subject_and_a_negative_is_a_fail():
    ok, bad = cell(True, 1.0), cell(True, -0.1)
    held = {"a": cell(True, 9.0), "b": ok, "c": ok, "d": bad}
    got = og1.verdict(held, void=["a"])
    assert got["outcome"] == "FAIL" and got["n_positive"] == 2


def test_the_e_of_a_void_subject_is_never_read():
    ok = cell(True, 1.0)
    held = {"a": cell(True, 99.0), "b": ok, "c": ok, "d": cell(True, -1.0)}
    assert og1.verdict(held, void=["a"])["n_positive"] == 2


def test_void_subjects_needs_a_nonvacuous_failing_red():
    r2s = {
        "a": red(True, False),
        "b": red(True, True),
        "c": red(False, False),
        "d": red(True, True),
    }
    r3s = {"a": red(True, True), "b": red(True, True), "c": red(True, True), "d": red(True, False)}
    assert og1.void_subjects(r2s, r3s) == ["b", "c"]


def test_reds_are_vacuous_exactly_when_unreadable(monkeypatch):
    monkeypatch.setattr(og1, "succession", lambda *a, **k: dict(UNREADABLE_POSITIVE))
    res = og1.r1({"x": [0, 1]})["x"]
    assert res["failed"] and res["vacuous"]
    monkeypatch.setattr(
        og1, "succession", lambda *a, **k: {"readable": True, "E": 0.1, "passed": True}
    )
    res = og1.r1({"x": [0, 1]})["x"]
    assert not res["failed"] and not res["vacuous"]


def pc2_input(campaign_dir, monkeypatch, s3_row):
    """Run the campaign with mocked states / census rows; return the stream pc2 was handed.
    HO1 has two kept sessions, s1 (5 runs, readable) and s3 (`s3_row`); the rest are readable."""
    green_controls(monkeypatch)
    save_session(synthetic_session("HO1", "s3", 99, duration=30.0), campaign_dir / "og1_HO1_s3.npz")
    manifest = read_manifest(campaign_dir)
    manifest.append(
        {"npz": "og1_HO1_s3.npz", "subject": "HO1", "session": "s3", "duplicate_of": None}
    )
    write_manifest(campaign_dir, manifest)
    short = [0] * 5 + [1] * 5 + [0] * 5 + [1] * 5 + [0] * 5
    states = {"s1": short, "s3": [0, 1] * 40}
    monkeypatch.setattr(
        og1, "session_states", lambda ses, w, g: states.get(ses["session"], [0, 1] * 2)
    )

    def rows(sub):
        row = {"session": "s", "B": 1, "readable": True}
        mine = [{**row, "n_runs": 5}]
        return mine + ([{**row, **s3_row}] if sub == "HO1" else [])

    cell = {
        "w_ms": 20,
        "g": 4,
        "dev_median_E": 0.1,
        "subjects": {s: {"sessions": rows(s)} for s in og1.DEV},
    }
    monkeypatch.setattr(og1, "select_params", lambda dev, n: ([], cell))
    monkeypatch.setattr(
        og1, "subject_census", lambda *a, **k: {"readable": True, "E": 1.0, "sessions": []}
    )
    seen = {}
    monkeypatch.setattr(og1, "pc2", lambda s, **k: (seen.setdefault("s", s), {"passed": True})[1])
    og1.run_campaign(campaign_dir, campaign_dir / "record.json", n_null=40)
    return seen["s"], short, states["s3"]


def test_pc2_is_built_from_a_readable_dev_session(campaign_dir, monkeypatch):
    got, short, _ = pc2_input(campaign_dir, monkeypatch, {"readable": False, "n_runs": 80})
    assert got == short  # the 80-run session is unreadable at the chosen cell, so it is not used


def test_a45_pc2_takes_the_readable_dev_session_with_the_most_runs(campaign_dir, monkeypatch):
    got, short, longer = pc2_input(campaign_dir, monkeypatch, {"readable": True, "n_runs": 40})
    assert got == longer and got != short


def test_the_record_carries_wall_time_and_checks_the_pack_digests_before_any_compute(
    campaign_dir, monkeypatch
):
    green_controls(monkeypatch)
    rec = og1.run_campaign(campaign_dir, campaign_dir / "record.json", n_null=40)
    assert rec["wall_time_s"] > 0
    monkeypatch.setattr(
        og1, "pack_label_streams", lambda: (_ for _ in ()).throw(ValueError("REFUSED"))
    )
    monkeypatch.setattr(og1, "select_params", lambda dev, n: pytest.fail("grid ran first"))
    with pytest.raises(ValueError, match="REFUSED"):
        og1.run_campaign(campaign_dir, campaign_dir / "record2.json", n_null=40)


def test_manifest_refuses_a_subject_that_disagrees_with_the_file(campaign_dir):
    manifest = read_manifest(campaign_dir)
    manifest[0]["subject"] = "HO5"  # a dev file claimed as held-out
    write_manifest(campaign_dir, manifest)
    with pytest.raises(ValueError, match="REFUSED"):
        og1.load_manifest(campaign_dir)


def test_manifest_refuses_a_file_listed_twice(campaign_dir):
    manifest = read_manifest(campaign_dir)
    write_manifest(campaign_dir, manifest + manifest[:1])
    with pytest.raises(ValueError, match="twice"):
        og1.load_manifest(campaign_dir)


def test_a_missing_listed_file_fails_before_any_compute(campaign_dir, monkeypatch):
    (campaign_dir / "og1_HO1_s2.npz").unlink()  # the dropped duplicate's file
    monkeypatch.setattr(og1, "select_params", lambda dev, n: pytest.fail("grid ran first"))
    with pytest.raises(FileNotFoundError):
        og1.run_campaign(campaign_dir, campaign_dir / "record.json", n_null=40)


def test_no_cell_readable_on_the_dev_set_is_an_instrument_refusal(campaign_dir, monkeypatch):
    monkeypatch.setattr(og1, "select_params", lambda dev, n: ([], None))
    rec = og1.run_campaign(campaign_dir, campaign_dir / "record.json", n_null=40)
    assert rec["verdict"]["outcome"] == "INSTRUMENT_REFUSAL" and "controls" not in rec


def test_run_null_keeps_length_and_only_uses_observed_states():
    st, _ = og1.runs_of(markov_runs(random.Random(12), n_runs=400))
    sur = og1.run_null(st, random.Random(13))
    assert len(sur) == len(st) and set(Counter(sur)) <= set(st)


def test_a43_e_is_read_on_run_transitions_minus_the_q95_of_run_null_surrogates():
    from snn_data_lake.infra._mathutils import q95
    from snn_data_lake.instruments.attention_schema import mi_bits  # the independent oracle

    s = successor_stream(random.Random(21), og1.SUCCESSOR_3BIT.__getitem__, n_runs=200)
    r, _ = og1.runs_of(s)
    res = og1.succession(s, "a43", 40, disclose_shuffle=False)
    draws = [
        mi_bits(sur[:-1], sur[1:])
        for sur in (
            og1.run_null(r, random.Random(f"og1.null:a43:{k}"), og1.block_bounds(len(r)))
            for k in range(40)
        )
    ]
    assert res["mi"] == pytest.approx(mi_bits(r[:-1], r[1:]))
    assert res["null_q95"] == pytest.approx(q95(draws))
    assert res["E"] == pytest.approx(res["mi"] - res["null_q95"])
    assert not any(k.startswith("marginal_dev") for k in res)  # A4.3: no bin marginal to distort
    assert not hasattr(og1, "_marginal_dev")


def test_a43_the_run_statistic_ignores_how_long_each_run_lasts():
    r = [(3 * i + 1) % 8 for i in range(120)]
    short = [x for x in r for _ in range(1)]
    stretched = [x for i, x in enumerate(r) for _ in range(2 + (i * 7) % 30)]
    a = og1.succession(short, "a43len", 40, disclose_shuffle=False)
    b = og1.succession(stretched, "a43len", 40, disclose_shuffle=False)
    assert (a["mi"], a["null_q95"], a["E"]) == (b["mi"], b["null_q95"], b["E"])


def long_silence_cycle(rng, n=400):
    """Lens A's shape: 20-40 silent bins between bursts of 2-4 bins whose states cycle 1..7."""
    s, b = [], 1
    for _ in range(n):
        s += [0] * rng.choice([20, 30, 40])
        s += [b] * rng.choice([2, 3, 4])
        b = b % 7 + 1
    return s


def test_a43_a_burst_cycle_between_long_silences_passes_at_run_level():
    """Run level passes this stream; a bin-level statistic reads about -2 bits (0 of 10 pass)."""
    passed = [
        og1.succession(long_silence_cycle(random.Random(f"a43:{i}")), f"a43:{i}", 100, False)[
            "passed"
        ]
        for i in range(10)
    ]
    assert all(passed), passed


@pytest.mark.parametrize(
    "n_runs, blocks",
    [(0, 1), (49, 1), (99, 1), (100, 2), (149, 2), (500, 10), (5000, 10), (123456, 10)],
)
def test_a44_the_block_count_is_floor_r_over_50_between_1_and_10(n_runs, blocks):
    bounds = og1.block_bounds(n_runs)
    assert len(bounds) - 1 == blocks and bounds[0] == 0 and bounds[-1] == n_runs


def test_a44_blocks_are_contiguous_and_of_near_equal_run_count():
    for n_runs in (100, 237, 499, 777):
        bounds = og1.block_bounds(n_runs)
        sizes = [b - a for a, b in pairwise(bounds)]
        assert sum(sizes) == n_runs and max(sizes) - min(sizes) <= 1 and min(sizes) >= 50


def halves_stream(rng, n_runs=800):
    """Lens A's drift: the first half draws run states from {0..3}, the second from {4..7}."""
    s, prev = [], None
    for i in range(n_runs):
        pool = range(4) if i < n_runs // 2 else range(4, 8)
        prev = rng.choice([k for k in pool if k != prev])
        s += [prev] * rng.choice([3, 5, 8])
    return s


def test_a44_each_surrogate_run_is_drawn_from_its_own_blocks_run_state_distribution():
    st, _ = og1.runs_of(halves_stream(random.Random(31)))
    bounds = og1.block_bounds(len(st))
    assert len(bounds) - 1 == 10
    for k in range(10):
        sur = og1.run_null(st, random.Random(f"a44:{k}"), bounds)
        assert run_null_invariants(st, sur)
        for a, b in pairwise(bounds):
            assert set(sur[a:b]) <= set(st[a:b])
        assert not set(sur[:400]) & {4, 5, 6, 7} and not set(sur[400:]) & {0, 1, 2, 3}
    one = og1.run_null(
        st, random.Random("a44:global")
    )  # the red: one global block mixes the halves
    assert set(one[:400]) & {4, 5, 6, 7} and set(one[400:]) & {0, 1, 2, 3}


def test_a44_the_previous_state_is_excluded_across_a_block_boundary():
    st = [0, 1] * 25 + [1, 0] * 25  # two blocks over the same two states: the boundary is 1 | 1
    bounds = og1.block_bounds(len(st))
    assert len(bounds) - 1 == 2
    for k in range(40):
        sur = og1.run_null(st, random.Random(f"a44b:{k}"), bounds)
        assert all(a != b for a, b in zip(sur[:-1], sur[1:], strict=True))


def test_a44_drift_halves_with_no_succession_fail_the_block_local_null():
    """A global null passes this stream 20 of 20 (lens A); each half's own distribution does not."""
    passed = [
        og1.succession(halves_stream(random.Random(f"a44h:{i}")), f"a44h:{i}", 100, False)["passed"]
        for i in range(10)
    ]
    assert sum(passed) <= 2, passed


def test_a44_b_is_recorded_per_session_and_b_equal_1_is_flagged():
    short = og1.succession(markov_runs(random.Random(41), n_runs=60, n_states=3), "a44s", 20)
    long_ = og1.succession(markov_runs(random.Random(42), n_runs=600, n_states=3), "a44l", 20)
    assert short["B"] == 1 and short["drift_uncontrolled"] is True
    assert long_["B"] == 10 and long_["drift_uncontrolled"] is False
    assert long_["n_runs"] == 600


def test_a45_pc2_keeps_the_silent_runs_and_cycles_the_non_silent_codes_in_order():
    s = [0] * 30 + [5] * 3 + [0] * 25 + [7] * 2 + [3] * 4 + [0] * 20 + [5] * 3
    want = [0] * 30 + [3] * 3 + [0] * 25 + [5] * 2 + [7] * 4 + [0] * 20 + [3] * 3
    assert og1.pc2_stream(s) == want  # cycle = sorted non-silent codes {3, 5, 7}


def test_a45_pc2_keeps_each_runs_length_and_the_silence_coupling():
    s = long_silence_random(random.Random(51), n=80)
    (st, ln), (st2, ln2) = og1.runs_of(s), og1.runs_of(og1.pc2_stream(s))
    assert ln2 == ln and [x == 0 for x in st2] == [x == 0 for x in st]
    assert all(a != b for a, b in zip(st2[:-1], st2[1:], strict=True))


def test_a45_pc2_passes_on_a_long_silence_session():
    assert og1.pc2(long_silence_random(random.Random(52), n=300))["passed"]


def test_a45_a_run_with_no_non_vacuous_failing_r3_is_blind(campaign_dir, monkeypatch):
    all_vacuous = {s: red(True, True) for s in og1.HELD_OUT}
    green_controls(monkeypatch, r3=all_vacuous)
    rec = og1.run_campaign(campaign_dir, campaign_dir / "record.json", n_null=40)
    assert rec["verdict"] == {"outcome": "VOID_BLIND"} and not rec["controls_green"]
    assert "heldout" not in rec
    green_controls(monkeypatch, r3={**all_vacuous, "HO6": red(True, False)})
    rec = og1.run_campaign(campaign_dir, campaign_dir / "record2.json", n_null=40)
    assert rec["controls_green"] and "heldout" in rec


def test_a45_r3_uses_the_real_positions():
    ses = three_phase_session("P", "a", 3, duration=10.0)
    flipped = {**ses, "x_pos": ses["x_pos"][::-1].copy()}
    a = og1.r3(ses, 20, 2, n_null=20)
    b = og1.r3(flipped, 20, 2, n_null=20)
    assert a["n_bins"] == b["n_bins"] and a["n_runs"] != b["n_runs"]


# ------------------------------------------------------------------------------------------------
# A4.5 SPIKE-LEVEL synthetic sessions, each with positions. The shapes are lens A's failure shapes,
# used as a specification: every one runs the full path spikes -> session_states -> succession.
# ------------------------------------------------------------------------------------------------
READ_W, READ_G = 20, 2


def read_session(ses, g=READ_G, n_null=100, w=READ_W):
    return og1.succession(og1.session_states(ses, w, g), ses["subject"], n_null, False)


def propagation_session(seed, propagate, duration=60.0, n_units=60):
    """Bursts of 200 ms after a shared onset, 0.5-1.5 s of silence between; every unit fires 5
    spikes per burst. `propagate`: unit of x-rank r fires inside its own 3.3 ms window (low x
    first, so the low-x group fires in the first 100 ms and the high-x group in the next).
    Otherwise the same unit fires at random times over the whole burst: same units, onsets and
    spike counts, no spatial order."""
    rng = np.random.default_rng(seed)
    x = rng.permutation(n_units).astype(np.float64)  # unit index is NOT the spatial order
    rank = np.argsort(np.argsort(x))
    times = [[] for _ in range(n_units)]
    t, width = 0.5, 0.2 / n_units
    while t < duration - 0.5:
        for u in range(n_units):
            lo, span = (t + rank[u] * width, width) if propagate else (t, 0.2)
            times[u].extend(lo + rng.random(5) * span)
        t += 0.2 + 0.1 * int(rng.integers(5, 16))
    return {
        "subject": f"prop{seed}",
        "session": "a",
        "duration_s": duration,
        "units": [np.sort(np.array(x_)) for x_ in times],
        "x_pos": x,
        "y_pos": rng.permutation(n_units).astype(np.float64),
    }


def group_session(seed, epochs, rate=80.0, per=10):
    """Four groups of `per` units, one per (x, y) quadrant. `epochs` = [(start_s, length_s, groups),
    ...]; the units of the listed groups fire at `rate` Hz over the epoch, everything else is
    silent."""
    rng = np.random.default_rng(seed)
    duration = max(start + length for start, length, _ in epochs) + 0.1
    times = [[] for _ in range(4 * per)]
    for start, length, groups in epochs:
        for g in groups:
            for u in range(g * per, (g + 1) * per):
                n = rng.poisson(rate * length)
                times[u].extend(start + rng.random(n) * length)
    g_of = np.repeat(np.arange(4), per)
    return {
        "subject": f"grp{seed}",
        "session": "a",
        "duration_s": duration,
        "units": [np.sort(np.minimum(np.array(x), duration - 1e-6)) for x in times],
        "x_pos": 100.0 * (g_of % 2) + np.tile(np.arange(per), 4),
        "y_pos": 100.0 * (g_of // 2) + np.tile(np.arange(per), 4),
    }


def back_to_back_epochs(n_epochs, pick, dwell):
    """`n_epochs` contiguous epochs (lengths in 100 ms ticks); `pick(i, prev)` the groups,
    `dwell(groups)` the ticks. A pick equal to the previous one is the caller's to exclude, so runs
    == epochs."""
    epochs, t, prev = [], 0.0, None
    for i in range(n_epochs):
        groups = pick(i, prev)
        epochs.append((t, 0.1 * dwell(groups), groups))
        t, prev = t + epochs[-1][1], groups
    return epochs


def test_a45_i_planted_spatial_propagation_passes_after_long_silences():
    res = [read_session(propagation_session(s, True)) for s in range(4)]
    assert all(r["passed"] and r["readable"] and r["E"] > 0.5 for r in res), [r["E"] for r in res]


def test_a45_ii_the_same_onsets_without_propagation_order_fail():
    res = [read_session(propagation_session(s, False)) for s in range(4)]
    assert not any(r["passed"] for r in res), [(r["readable"], r["E"]) for r in res]


def test_a45_iii_drift_halves_with_no_succession_fail():
    """400 back-to-back epochs: the first 200 fire a random non-empty subset of groups {0, 1}
    (codes 1, 2, 3), the last 200 of {2, 3} (codes 4, 8, 12), random order, no repeat. The
    change point is a block edge (B = 8). A global null passes this; the block-local null does
    not."""
    res = []
    for s in range(6):
        rng = random.Random(f"iii:{s}")
        pools = ([(0,), (1,), (0, 1)], [(2,), (3,), (2, 3)])

        def pick(i, prev, rng=rng, pools=pools):
            return rng.choice([g for g in pools[i >= 200] if g != prev])

        epochs = back_to_back_epochs(400, pick, lambda g, rng=rng: rng.choice([2, 3, 4]))
        res.append(read_session(group_session(s, epochs), g=4))
    assert sum(r["passed"] for r in res) <= 1, [(r["B"], r["n_runs"], r["E"]) for r in res]


def test_a45_iv_slow_drift_with_no_succession_fails():
    """The weights of groups {0, 1} fall from 1.3 to 0.7 over the session while those of {2, 3}
    rise; one group per epoch, drawn independently of the last (no repeat)."""
    res = []
    for s in range(6):
        rng = random.Random(f"iv:{s}")

        def pick(i, prev, rng=rng):
            drift = 0.3 * (1 - 2 * i / 500)
            keys = [g for g in range(4) if (g,) != prev]
            w = [1 + drift if g < 2 else 1 - drift for g in keys]
            return (rng.choices(keys, weights=w)[0],)

        epochs = back_to_back_epochs(500, pick, lambda g, rng=rng: rng.choice([2, 3, 4]))
        res.append(read_session(group_session(s, epochs), g=4))
    assert sum(r["passed"] for r in res) <= 1, [(r["B"], r["n_runs"], r["E"]) for r in res]


def test_a45_v_semi_markov_dwell_with_no_succession_fails():
    """Group 0 dwells 1-1.5 s, the others 0.2-0.3 s; the next group is drawn independently of the
    last."""
    res = []
    for s in range(6):
        rng = random.Random(f"v:{s}")

        def pick(i, prev, rng=rng):
            return (rng.choice([g for g in range(4) if (g,) != prev]),)

        def dwell(groups, rng=rng):
            return rng.choice([10, 12, 15]) if groups == (0,) else rng.choice([2, 3])

        res.append(read_session(group_session(s, back_to_back_epochs(450, pick, dwell)), g=4))
    assert sum(r["passed"] for r in res) <= 1, [(r["B"], r["n_runs"], r["E"]) for r in res]


def test_a45_vi_pc2_passes_on_a_long_silence_session():
    rng = random.Random("vi")
    epochs, t = [], 0.5
    while t < 58.0:
        epochs.append((t, 0.2, (rng.randrange(4),)))
        t += 0.2 + 0.1 * rng.randint(5, 12)
    s = og1.session_states(group_session(61, epochs), READ_W, 4)
    assert s.count(0) > 0.6 * len(s) and og1.pc2(s, n_null=100)["passed"]


def test_a46_10_read_only_reports_readability_and_draws_no_null(monkeypatch):
    def no_null(*a, **k):
        raise AssertionError("a read-only reading drew a null surrogate")

    s = markov_runs(random.Random(71), n_runs=120, n_states=3)
    full = og1.succession(s, "a46", 20, False)
    monkeypatch.setattr(og1, "run_null", no_null)
    got = og1.succession(s, "a46", 20, False, read_only=True)
    assert got["readable"] == full["readable"] and got["n_runs"] == full["n_runs"]
    assert got["E"] is None and got["passed"] is False and "null_q95" not in got
    assert og1.succession([0] * 30, "a46", 20, read_only=True)["readable"] is False


def test_a46_10_a_void_subject_is_censused_for_readability_with_no_e(campaign_dir, monkeypatch):
    both = {"HO5": red(True, True)}
    green_controls(monkeypatch, r2=both, r3=both)
    real, seen = og1.succession, []

    def spy(s, subject, *a, **k):
        seen.append((subject, k.get("read_only", False)))
        return real(s, subject, *a, **k)

    monkeypatch.setattr(og1, "succession", spy)
    rec = og1.run_campaign(campaign_dir, campaign_dir / "record.json", n_null=40)
    held = rec["heldout"]
    assert rec["void_subjects"] == ["HO5"] and set(held) == set(og1.HELD_OUT)
    assert held["HO5"]["E"] is None and isinstance(held["HO5"]["readable"], bool)
    assert all(row["E"] is None for row in held["HO5"]["sessions"])
    assert all(held[s]["E"] is not None for s in ("HO6", "HO7", "HO8"))
    assert [ro for sub, ro in seen if sub == "HO5"] == [True]
    assert [ro for sub, ro in seen if sub == "HO6"] == [False]
    assert rec["verdict"]["n_positive"] + len(rec["verdict"]["non_informative"]) <= 4


def test_a46_declared_choices_in_the_tracked_text():
    assert og1.PC1_RUNS == 400 and og1.pc1(n_null=20)["n_runs"] == 400  # A4.6.2
    assert (og1.PASS_MIN, og1.GUARD_MAX, og1.CONTROL_FAIL_MIN) == (3, 1, 3)  # A4.6.3
    assert og1.DEV == ("HO1", "HO2", "HO3", "HO4")
    assert og1.HELD_OUT == ("HO5", "HO6", "HO7", "HO8")


def test_a46_6_r3_is_seeded_og1_poisson_subject_session():
    ses = three_phase_session("HO5", "ses9", 5)
    counts = og1.bin_counts(ses["units"], ses["duration_s"], 20)
    rng = np.random.default_rng(og1._seed("og1.poisson:HO5:ses9"))
    fake = rng.poisson(np.broadcast_to(counts.mean(axis=0), counts.shape)).astype(np.float32)
    want = og1.succession(
        og1.encode_states(fake, og1.spatial_groups(ses["x_pos"], ses["y_pos"], 2), 2), "HO5", 30
    )
    got = og1.r3(ses, 20, 2, n_null=30)
    assert (got["mi"], got["E"], got["n_runs"]) == (want["mi"], want["E"], want["n_runs"])
    other = og1.r3({**ses, "session": "ses10"}, 20, 2, n_null=30)
    assert other["n_runs"] != got["n_runs"] or other["mi"] != got["mi"]


def test_a46_7_8_stage_order_and_first_kept_session_for_r2_and_r3(campaign_dir, monkeypatch):
    log = []

    def wrap(name, fn):
        def inner(*a, **k):
            log.append((name, a[0] if name in ("r2", "r3") else None))
            return fn(*a, **k)

        monkeypatch.setattr(og1, name, inner)

    green_controls(monkeypatch)
    for name in ("select_params", "pc1", "pc2", "r1"):
        wrap(name, getattr(og1, name))
    r2s, r3s = og1.r2, og1.r3
    monkeypatch.setattr(og1, "r2", lambda s, sub, n: log.append(("r2", sub)) or r2s(s, sub, n))
    monkeypatch.setattr(
        og1, "r3", lambda ses, w, g, n: log.append(("r3", ses["session"])) or r3s(ses, w, g, n)
    )
    census = og1.subject_census
    monkeypatch.setattr(
        og1,
        "subject_census",
        lambda sess, *a, **k: log.append(("census", sess[0]["subject"])) or census(sess, *a, **k),
    )
    og1.run_campaign(campaign_dir, campaign_dir / "record.json", n_null=40)
    names = [n for n, _ in log]
    ctl_idx = [i for i, n in enumerate(names) if n in ("r2", "r3", "pc1", "pc2", "r1")]
    held_idx = [i for i, (n, sub) in enumerate(log) if n == "census" and sub in og1.HELD_OUT]
    assert names.index("select_params") < min(ctl_idx) <= max(ctl_idx) < min(held_idx)
    assert {s for n, s in log if n == "r3"} == {"s1"}  # each held-out subject's first kept session


# ------------------------------------------------------------------------------------------------
# A4.7 campaign entry and provenance
# ------------------------------------------------------------------------------------------------
FREEZE = "a3a15806 (= ccf6a45b by patch-id 968e796794d13546f2a57cb123d64ea0a2c900c3)"


def synthetic_pin(data_dir):
    """A pin whose assets are exactly the fixture manifest's files (for real: the pinned 24)."""
    entries = read_manifest(data_dir)
    return {
        "assets": [
            {
                "path": f"sub-{e['subject']}/sub-{e['subject']}_ses-{e['session']}.nwb",
                "subject": e["subject"],
                "split": e["split"],
            }
            for e in entries
        ]
    }


def write_manifest(data_dir, entries):
    (data_dir / "og1_sessions.json").write_text(json.dumps(entries), encoding="utf-8")


def read_manifest(data_dir):
    return json.loads((data_dir / "og1_sessions.json").read_text(encoding="utf-8"))


def refused_record(path):
    rec = json.loads(path.read_text(encoding="utf-8"))
    assert rec["verdict"]["outcome"] == "CAMPAIGN_REFUSED", rec["verdict"]
    return rec


@pytest.mark.parametrize(
    "argv",
    [
        ["--bogus"],
        ["--campaign"],
        ["--campaign", "only-a-dir"],
        ["--campaign", "a", "b", "c"],
        ["a", "b"],
        ["--selfcheck"],
    ],
)
def test_a47_any_other_argv_is_refused(argv, capsys):
    assert og1.main(argv) != 0
    assert "usage" in capsys.readouterr().err.lower()


def test_a47_an_existing_record_path_is_refused_and_left_untouched(campaign_dir, tmp_path):
    rec = tmp_path / "already.json"
    rec.write_text("PRIOR RECORD", encoding="utf-8")
    assert og1.main(["--campaign", str(campaign_dir), str(rec)]) != 0
    assert rec.read_text(encoding="utf-8") == "PRIOR RECORD"


@pytest.mark.parametrize("which", ["data", "record"])
def test_a47_a_mnt_path_is_refused_and_nothing_is_written(which, campaign_dir, tmp_path, capsys):
    data, rec = str(campaign_dir), str(tmp_path / "rec.json")
    if which == "data":
        data = "/mnt/d/AI-project/data/organoid"
    else:
        rec = "/mnt/d/AI-project/rec.json"
    assert og1.main(["--campaign", data, rec]) != 0
    assert "/mnt/" in capsys.readouterr().err and not Path(rec).exists()


def test_a47_a_manifest_missing_a_pinned_asset_is_refused_and_written_as_the_record(
    campaign_dir, monkeypatch
):
    pin = synthetic_pin(campaign_dir)
    pin["assets"].append(
        {"path": "sub-HO8/sub-HO8_ses-zz.nwb", "subject": "HO8", "split": "held-out"}
    )
    monkeypatch.setattr(og1, "select_params", lambda *a: pytest.fail("compute ran first"))
    rc = og1.campaign(campaign_dir, campaign_dir / "rec.json", pin=pin)
    rec = refused_record(campaign_dir / "rec.json")
    assert (
        rc != 0 and "pinned" in rec["verdict"]["why"] and "og1_HO8_zz.npz" in rec["verdict"]["why"]
    )
    assert rec["frozen"] == FREEZE and re.fullmatch("[0-9a-f]{40}|REFUSED", rec["git_head"])


def test_a47_the_real_pin_has_24_assets_so_the_8_subject_fixture_is_refused(campaign_dir):
    assert len(og1.pin_assets()) == 24
    rc = og1.campaign(campaign_dir, campaign_dir / "rec.json")
    assert rc != 0 and "24" in refused_record(campaign_dir / "rec.json")["verdict"]["why"]


def test_a47_a_manifest_that_does_not_cover_all_eight_subjects_is_refused(campaign_dir):
    kept = [e for e in read_manifest(campaign_dir) if e["subject"] != "HO8"]
    write_manifest(campaign_dir, kept)
    assert (
        og1.campaign(campaign_dir, campaign_dir / "rec.json", pin=synthetic_pin(campaign_dir)) != 0
    )
    assert "HO8" in refused_record(campaign_dir / "rec.json")["verdict"]["why"]


def test_a47_splits_that_differ_from_dev_and_held_out_are_refused(campaign_dir):
    swapped = [
        {**e, "split": "held-out"} if e["subject"] == "HO4" else e
        for e in read_manifest(campaign_dir)
    ]
    write_manifest(campaign_dir, swapped)
    assert (
        og1.campaign(campaign_dir, campaign_dir / "rec.json", pin=synthetic_pin(campaign_dir)) != 0
    )
    assert "split" in refused_record(campaign_dir / "rec.json")["verdict"]["why"]


def test_a47_a_failed_pack_digest_is_refused_before_any_compute(campaign_dir, monkeypatch):
    def bad_pack(*a, **k):
        raise ValueError("REFUSED: pack digest mismatch for shd_pack.npz")

    monkeypatch.setattr(og1, "pack_label_streams", bad_pack)
    monkeypatch.setattr(og1, "select_params", lambda *a: pytest.fail("compute ran first"))
    assert (
        og1.campaign(campaign_dir, campaign_dir / "rec.json", pin=synthetic_pin(campaign_dir)) != 0
    )
    assert "pack digest" in refused_record(campaign_dir / "rec.json")["verdict"]["why"]


def test_a47_the_record_carries_the_provenance(campaign_dir, monkeypatch):
    green_controls(monkeypatch)
    rec_path = campaign_dir / "rec.json"
    rc = og1.campaign(campaign_dir, rec_path, pin=synthetic_pin(campaign_dir), n_null=40)
    rec = json.loads(rec_path.read_text(encoding="utf-8"))
    assert rc == 0 and rec["frozen"] == FREEZE
    assert re.fullmatch("[0-9a-f]{40}|REFUSED", rec["git_head"])
    src = Path(og1.__file__).parents[1]
    want = {
        m: hashlib.sha256((src / m).read_bytes()).hexdigest()
        for m in (
            "instruments/og1_succession.py",
            "instruments/attention_schema.py",
            "infra/_mathutils.py",
            "sensorimotor/organoid_ingest.py",
        )
    }
    prov = rec["provenance"]
    assert (
        prov["modules"] == want and prov["module_sha256"] == want["instruments/og1_succession.py"]
    )
    manifest = campaign_dir / "og1_sessions.json"
    assert prov["manifest_sha256"] == hashlib.sha256(manifest.read_bytes()).hexdigest()
    assert set(prov["inputs"]) == {e["npz"] for e in read_manifest(campaign_dir)}
    assert all(
        prov["inputs"][n] == hashlib.sha256((campaign_dir / n).read_bytes()).hexdigest()
        for n in prov["inputs"]
    )
    assert rec["invocation"]["data_dir"] == str(campaign_dir) and rec["wall_time_s"] > 0
    runs = rec["B_R"]
    assert set(runs) >= set(og1.DEV) | set(og1.HELD_OUT)
    assert all(
        {"session", "B", "n_runs"} <= set(row) and row["n_runs"] > 0
        for rows in runs.values()
        for row in rows
    )


def test_a47_git_head_is_refused_when_git_is_unavailable_and_is_the_40_hex_otherwise(monkeypatch):
    real = subprocess.run

    def missing(*a, **k):
        raise FileNotFoundError("git.exe")

    monkeypatch.setattr(subprocess, "run", missing)
    assert og1.git_head() == "REFUSED"
    monkeypatch.setattr(
        subprocess,
        "run",
        lambda *a, **k: subprocess.CompletedProcess(a, 0, stdout="not a sha\n", stderr=""),
    )
    assert og1.git_head() == "REFUSED"
    monkeypatch.setattr(subprocess, "run", real)
    assert re.fullmatch("[0-9a-f]{40}|REFUSED", og1.git_head())


def literal_assignment(path, name):
    for node in ast.parse(Path(path).read_text(encoding="utf-8")).body:
        if isinstance(node, ast.Assign) and any(
            isinstance(x, ast.Name) and x.id == name for x in node.targets
        ):
            return ast.literal_eval(node.value)
    raise AssertionError(f"no literal {name} in {path}")


def test_a47_pack_sha256_equals_the_memory_diagnostic_assets_literal():
    from snn_data_lake.instruments import memory_diagnostic

    assets = literal_assignment(memory_diagnostic.__file__, "ASSETS")
    assert og1.PACK_SHA256 == {
        name[: -len("_pack.npz")]: sha for name, sha in assets.items() if name.endswith("_pack.npz")
    }


# ------------------------------------------------------------------------------------------------
# main() self-check (B8, C9): every assertion has a mutant that turns it red
# ------------------------------------------------------------------------------------------------
def test_selfcheck_passes_and_names_what_it_proved(capsys):
    assert og1.main([]) == 0
    out = capsys.readouterr().out
    assert "persistence-only" in out and "self-check" in out


def shuffle_the_whole_sequence(states, rng, bounds=None):
    return rng.sample(states, len(states))


def test_selfcheck_reds_when_the_null_is_a_whole_sequence_shuffle(monkeypatch):
    """B8: a mutant that swaps the run null for a whole-sequence shuffle lets persistence PASS."""
    monkeypatch.setattr(og1, "run_null", shuffle_the_whole_sequence)
    with pytest.raises(AssertionError, match="persistence"):
        og1._selfcheck()
    s = og1.persistence_only(random.Random("og1.selfcheck"), n_runs=300, n_states=4)
    assert og1.succession(s, "selfcheck", 40, False)["passed"]  # what the mutant does to the stream


def test_selfcheck_reds_when_pc1_fails(monkeypatch):
    monkeypatch.setattr(og1, "pc1", lambda **k: {"passed": False})
    with pytest.raises(AssertionError, match="PC1"):
        og1._selfcheck()


def test_selfcheck_reds_when_readability_never_refuses(monkeypatch):
    monkeypatch.setattr(og1, "N_MIN_PER_CELL", 0)
    with pytest.raises(AssertionError, match="readability"):
        og1._selfcheck()


def test_selfcheck_reds_when_the_transfer_guard_is_loosened(monkeypatch):
    monkeypatch.setattr(og1, "GUARD_MAX", 2)
    with pytest.raises(AssertionError, match="transfer guard"):
        og1._selfcheck()


def test_selfcheck_reds_when_void_subjects_are_dropped_before_the_guard(monkeypatch):
    """The pre-A3 behaviour: VOID subjects leave `held` before the guard counts them."""
    real = og1.verdict
    monkeypatch.setattr(
        og1,
        "verdict",
        lambda held, void=(): real({s: r for s, r in held.items() if s not in void}, ()),
    )
    with pytest.raises(AssertionError, match="VOID"):
        og1._selfcheck()


def test_selfcheck_reds_when_the_union_is_counted_as_two_separate_guards(monkeypatch):
    real = og1.verdict

    def separate(held, void=()):
        if len(void) <= og1.GUARD_MAX:
            held = {s: r for s, r in held.items() if s not in void}
        return real(held, void if len(void) > og1.GUARD_MAX else ())

    monkeypatch.setattr(og1, "verdict", separate)
    with pytest.raises(AssertionError, match="union"):
        og1._selfcheck()


# ------------------------------------------------------------------------------------------------
# Efficiency: states cached per (session, W, G); the W2 shuffle is disclosed on final readings only
# ------------------------------------------------------------------------------------------------
def test_item10_states_are_cached_per_session_w_and_g(monkeypatch):
    ses = three_phase_session("C", "a", 1)
    calls = []
    real = og1.bin_counts
    monkeypatch.setattr(og1, "bin_counts", lambda *a: calls.append(a[2]) or real(*a))
    first = og1.session_states(ses, 20, 2)
    assert og1.session_states(ses, 20, 2) is first and calls == [20]
    og1.session_states(ses, 20, 4)
    og1.session_states(ses, 50, 2)
    assert calls == [20, 20, 50]  # one count per distinct (W, G)


def test_item10_the_cache_is_dropped_when_the_positions_or_the_units_are_replaced():
    ses = three_phase_session("C", "a", 2)
    before = og1.session_states(ses, 20, 2)
    moved = {**ses, "x_pos": ses["x_pos"][::-1].copy()}
    assert og1.session_states(moved, 20, 2) != before
    fewer = {
        **ses,
        "units": ses["units"][:-1],
        "x_pos": ses["x_pos"][:-1],
        "y_pos": ses["y_pos"][:-1],
    }
    assert len(og1.session_states(fewer, 20, 2)) == len(before)
    assert (
        og1.session_states(ses, 20, 2) == before
    )  # a copy sharing the cache never serves stale states


def test_item10_a_campaign_encodes_each_session_and_cell_once(campaign_dir, monkeypatch):
    green_controls(monkeypatch)
    counted = []
    real = og1.bin_counts
    monkeypatch.setattr(og1, "bin_counts", lambda *a: counted.append(a[2]) or real(*a))
    og1.run_campaign(campaign_dir, campaign_dir / "record.json", n_null=20)
    assert len(counted) == 8  # 8 distinct recordings x 1 cell; r2 / r3 are mocked here


def test_item10_the_shuffle_disclosure_runs_on_the_final_readings_only(campaign_dir):
    rec = og1.run_campaign(campaign_dir, campaign_dir / "record.json", n_null=20)
    grid_rows = [r for c in rec["grid"] for p in c["subjects"].values() for r in p["sessions"]]
    assert grid_rows and not any("shuffle_E" in r for r in grid_rows)
    final = [r for c in rec["heldout"].values() for r in c["sessions"]]
    assert final and all("shuffle_E" in r for r in final)


def test_item10_a_void_subjects_final_reading_has_no_shuffle_either(campaign_dir, monkeypatch):
    both = {"HO5": red(True, True)}
    green_controls(monkeypatch, r2=both, r3=both)
    rec = og1.run_campaign(campaign_dir, campaign_dir / "record.json", n_null=20)
    assert not any("shuffle_E" in r for r in rec["heldout"]["HO5"]["sessions"])
    assert all("shuffle_E" in r for r in rec["heldout"]["HO6"]["sessions"])


# ------------------------------------------------------------------------------------------------
# The module docstring's claims (item 11). The KNOWN LIMITS are measured behaviour of the instrument
# as A4 specifies it: if one turns red the limit was fixed, and the docstring must change with it.
# ------------------------------------------------------------------------------------------------
def test_item11_the_docstring_names_the_freeze_the_amendment_and_the_kind_of_module():
    doc = og1.__doc__
    assert "permanent measurement instrument" in doc
    assert "a3a15806 (= ccf6a45b by patch-id 968e796794d13546f2a57cb123d64ea0a2c900c3)" in doc
    assert "A4.6 of that file" in doc and "og1-organoid-stream.md" in doc
    assert "rows/" not in doc  # the declared choices live in the tracked evidence file
    assert "VOID subject is read for readability only" in doc and "`E` is None" in doc


def test_item11_the_docstring_does_not_describe_the_retired_mechanisms_as_present():
    doc = og1.__doc__
    assert "left this module with it" in doc and "nothing clusters here" in doc
    for gone in ("LAM_SAMPLE", "lam_at", "_marginal_dev", "_dpmeans"):
        assert not hasattr(og1, gone)


def test_item11_limit_bursts_of_random_content_between_silences_pass_by_alternation():
    res = [
        og1.succession(long_silence_random(random.Random(f"lim:{i}")), f"lim:{i}", 60, False)
        for i in range(4)
    ]
    assert all(r["passed"] and r["E"] > 0.3 for r in res), [r["E"] for r in res]


def long_silence_random(rng, n=400):
    s = []
    for _ in range(n):
        s += [0] * rng.choice([20, 30, 40]) + [rng.randrange(1, 8)] * rng.choice([2, 3, 4])
    return s


def iid_bins(rng, p, n_bins=3000):
    return rng.choices(range(len(p)), weights=p, k=n_bins)


def test_item11_limit_a_skewed_iid_stream_reads_positive_and_a_uniform_one_does_not():
    skew = [
        og1.succession(
            iid_bins(random.Random(f"sk:{i}"), [0.6, 0.2, 0.1, 0.1]), f"sk:{i}", 60, False
        )
        for i in range(4)
    ]
    flat = og1.succession(iid_bins(random.Random("flat"), [0.25] * 4), "flat", 60, False)
    assert all(r["passed"] and r["E"] > 0.05 for r in skew), [r["E"] for r in skew]
    assert not flat["passed"]


def test_item11_limit_a_change_point_inside_a_block_leaks_and_on_the_edge_does_not():
    def halves(split):
        rng, out, prev = random.Random("leak"), [], None
        for i in range(330):
            pool = (1, 2, 3) if i < split else (4, 8, 12)
            prev = rng.choice([k for k in pool if k != prev])
            out.append(prev)
        return out

    bounds = og1.block_bounds(330)
    edge = next(b for b in bounds if 150 <= b <= 180)
    on = og1.succession(halves(edge), "leak", 100, False)
    inside = og1.succession(halves(edge - 25), "leak", 100, False)
    assert on["E"] < 0.03 < 0.08 < inside["E"], (on["E"], inside["E"])


# ------------------------------------------------------------------------------------------------
# Rules and branches with no red elsewhere in this file
# ------------------------------------------------------------------------------------------------
def test_a42_select_params_rules_each_have_a_red(monkeypatch):
    """Cells: R (5, 2) readable on 3 of 4 dev subjects with a huge E; Q (20, 4) with median 0.2,
    mean 0.475 and max 2.0; P (10, 4) all 0.3. Only 'readable on EVERY subject', 'best median E
    first, W only after' and the median itself choose P."""
    table = {
        (5, 2): [9.0, 9.0, 9.0, None],
        (20, 4): [2.0, 0.2, 0.2, -0.5],
        (10, 4): [0.3, 0.3, 0.3, 0.3],
    }

    def fake(sessions, w, g, n_null):
        e = table.get((w, g), [None] * 4)[og1.DEV.index(sessions[0])]
        return {"readable": e is not None, "E": e}

    monkeypatch.setattr(og1, "subject_census", fake)
    _, chosen = og1.select_params({s: [s] for s in og1.DEV})
    assert (chosen["w_ms"], chosen["g"]) == (10, 4)
    assert chosen["dev_median_E"] == pytest.approx(0.3)


def test_a46_7_r2_and_r3_read_each_held_out_subjects_first_kept_session(campaign_dir, monkeypatch):
    save_session(
        three_phase_session("HO5", "s2", 777, duration=10.0), campaign_dir / "og1_HO5_s2.npz"
    )
    manifest = read_manifest(campaign_dir)
    manifest.append(
        {
            "npz": "og1_HO5_s2.npz",
            "subject": "HO5",
            "session": "s2",
            "split": "held-out",
            "duplicate_of": None,
        }
    )
    write_manifest(campaign_dir, manifest)
    green_controls(monkeypatch)
    r2_states, r3_sessions = {}, {}
    monkeypatch.setattr(og1, "r2", lambda s, sub, n: (r2_states.setdefault(sub, s), red())[1])
    monkeypatch.setattr(
        og1,
        "r3",
        lambda ses, w, g, n: (r3_sessions.setdefault(ses["subject"], ses["session"]), red())[1],
    )
    og1.run_campaign(campaign_dir, campaign_dir / "record.json", n_null=20)
    assert r3_sessions["HO5"] == "s1"
    first = og1.load_session(campaign_dir / "og1_HO5_s1.npz")
    assert r2_states["HO5"] == og1.session_states(first, 20, 2)


def test_a47_git_head_returns_the_sha_and_refuses_on_a_nonzero_rc_or_a_timeout(monkeypatch):
    sha = "0123456789abcdef0123456789abcdef01234567"

    def answer(rc, out):
        return lambda *a, **k: subprocess.CompletedProcess(a, rc, stdout=out, stderr="")

    monkeypatch.setattr(subprocess, "run", answer(0, sha + "\n"))
    assert og1.git_head() == sha
    monkeypatch.setattr(subprocess, "run", answer(1, sha + "\n"))
    assert og1.git_head() == "REFUSED"

    def slow(*a, **k):
        raise subprocess.TimeoutExpired("git.exe", 30)

    monkeypatch.setattr(subprocess, "run", slow)
    assert og1.git_head() == "REFUSED"


def test_a47_main_hands_a_well_formed_campaign_argv_to_campaign(tmp_path, monkeypatch):
    seen = []
    monkeypatch.setattr(og1, "campaign", lambda d, r: seen.append((d, r)) or 7)
    rec = str(tmp_path / "rec.json")
    assert og1.main(["--campaign", str(tmp_path), rec]) == 7
    assert seen == [(str(tmp_path), rec)]


def test_a47_a_backslash_mnt_path_is_refused_too(tmp_path):
    assert og1.campaign("\\mnt\\d\\x", str(tmp_path / "rec.json")) == 2
    assert not (tmp_path / "rec.json").exists()


def test_a47_campaign_itself_refuses_an_existing_record_and_never_truncates(campaign_dir):
    rec = campaign_dir / "rec.json"
    rec.write_text("PRIOR", encoding="utf-8")
    assert og1.campaign(campaign_dir, rec, pin=synthetic_pin(campaign_dir)) == 2
    assert rec.read_text(encoding="utf-8") == "PRIOR"
    with pytest.raises(FileExistsError):
        og1._write_record(rec, {"x": 1})
    assert rec.read_text(encoding="utf-8") == "PRIOR"


def test_a47_a_missing_pack_file_or_a_manifest_entry_without_keys_is_a_written_refusal(
    campaign_dir, monkeypatch
):
    def no_pack(*a, **k):
        raise FileNotFoundError("shd_pack.npz")

    pin = synthetic_pin(campaign_dir)
    with monkeypatch.context() as m:
        m.setattr(og1, "pack_label_streams", no_pack)
        assert og1.campaign(campaign_dir, campaign_dir / "a.json", pin=pin) == 2
    assert "FileNotFoundError" in refused_record(campaign_dir / "a.json")["verdict"]["why"]
    broken = [{k: v for k, v in e.items() if k != "subject"} for e in read_manifest(campaign_dir)]
    write_manifest(campaign_dir, broken)
    assert og1.campaign(campaign_dir, campaign_dir / "b.json", pin=pin) == 2
    assert "KeyError" in refused_record(campaign_dir / "b.json")["verdict"]["why"]


def test_a47_an_unreadable_manifest_is_a_written_refusal(tmp_path):
    assert og1.campaign(tmp_path, tmp_path / "rec.json", pin={"assets": []}) == 2
    assert "cannot read" in refused_record(tmp_path / "rec.json")["verdict"]["why"]


def test_a47_the_record_header_and_the_per_session_runs_match_the_readings(
    campaign_dir, monkeypatch
):
    green_controls(monkeypatch)
    rec_path = campaign_dir / "rec.json"
    assert og1.campaign(campaign_dir, rec_path, pin=synthetic_pin(campaign_dir), n_null=40) == 0
    rec = json.loads(rec_path.read_text(encoding="utf-8"))
    assert rec["amendments"] == og1.AMENDMENTS and rec["n_null"] == 40
    assert rec["data_dir"] == str(campaign_dir) == rec["invocation"]["data_dir"]
    assert rec["invocation"]["record_path"] == str(rec_path)
    cell = rec["grid"][0]
    assert rec["chosen"]["dev_median_E"] == cell["dev_median_E"]
    for sub in og1.DEV:
        want = [
            {"session": r["session"], "B": r["B"], "n_runs": r["n_runs"]}
            for r in cell["subjects"][sub]["sessions"]
        ]
        assert rec["B_R"][sub] == want
    for sub in og1.HELD_OUT:
        want = [
            {"session": r["session"], "B": r["B"], "n_runs": r["n_runs"]}
            for r in rec["heldout"][sub]["sessions"]
        ]
        assert rec["B_R"][sub] == want


def test_item10_no_control_row_carries_the_shuffle_disclosure(campaign_dir):
    rec = og1.run_campaign(campaign_dir, campaign_dir / "record.json", n_null=20)
    ctl = rec["controls"]
    rows = [ctl["pc1"], ctl["pc2"], *ctl["r2"].values(), *ctl["r3"].values(), *ctl["r1"].values()]
    assert rows and not any("shuffle_E" in r for r in rows)


def test_item10_the_cache_notices_replaced_units_alone():
    ses = three_phase_session("C", "a", 5)
    before = og1.session_states(ses, 20, 2)
    thinner = {**ses, "units": [u[: len(u) // 3] for u in ses["units"]]}
    assert og1.session_states(thinner, 20, 2) != before


def test_a46_passed_requires_readable_even_when_e_is_positive(monkeypatch):
    monkeypatch.setattr(og1, "N_MIN_PER_CELL", 10**6)
    res = og1.pc1(n_runs=120, n_null=40)
    assert res["E"] > 0.05 and not res["readable"] and res["passed"] is False


def test_a44_run_null_draws_in_proportion_to_the_block_counts():
    states = [0] * 60 + [1] * 30 + [2] * 10  # 3 states; after a 0 the next is 1 or 2 at 30 : 10
    after_zero = Counter()
    for k in range(300):
        sur = og1.run_null(states, random.Random(f"w:{k}"))
        after_zero.update(b for a, b in zip(sur, sur[1:], strict=False) if a == 0)
    assert after_zero[1] / (after_zero[1] + after_zero[2]) == pytest.approx(0.75, abs=0.03)


def test_a41_load_session_refuses_positions_that_do_not_match_the_units(tmp_path):
    ses = three_phase_session("C", "a", 6)
    for name, bad in {
        "short": {"x_pos": ses["x_pos"][:-1]},
        "nan": {"x_pos": np.where(np.arange(30) == 3, np.nan, ses["x_pos"])},
        "short_y": {"y_pos": ses["y_pos"][:-1]},
        "both_short": {"x_pos": ses["x_pos"][:-1], "y_pos": ses["y_pos"][:-1]},
        "inf_y": {"y_pos": np.where(np.arange(30) == 3, np.inf, ses["y_pos"])},
    }.items():
        save_session({**ses, **bad}, tmp_path / f"{name}.npz")
        with pytest.raises(ValueError, match="REFUSED.*per unit"):
            og1.load_session(tmp_path / f"{name}.npz")


def test_a44_the_verdict_discloses_the_held_out_sessions_read_at_b_equal_1():
    row = {"session": "s1", "drift_uncontrolled": True}
    ok = {"readable": True, "E": 1.0, "sessions": [row]}
    held = {
        "a": ok,
        "b": {**ok, "sessions": [{"session": "s2", "drift_uncontrolled": False}]},
        "c": ok,
        "d": ok,
    }
    assert og1.verdict(held)["drift_uncontrolled"] == ["a:s1", "c:s1", "d:s1"]
    assert og1.verdict({"a": cell(True, 1.0)})["drift_uncontrolled"] == []


def test_a44_a_campaign_verdict_names_the_b_equal_1_sessions(campaign_dir, monkeypatch):
    green_controls(monkeypatch)
    monkeypatch.setattr(og1, "RUNS_PER_BLOCK", 10**6)  # every session now reads at B = 1
    rec = og1.run_campaign(campaign_dir, campaign_dir / "record.json", n_null=20)
    flagged = {
        f"{sub}:{r['session']}"
        for sub, c in rec["heldout"].items()
        for r in c["sessions"]
        if r["B"] == 1
    }
    assert flagged and set(rec["verdict"]["drift_uncontrolled"]) == flagged


def test_a47_a_non_json_manifest_and_a_non_dict_entry_are_written_refusals(tmp_path):
    (tmp_path / "og1_sessions.json").write_text("{not json", encoding="utf-8")
    assert og1.campaign(tmp_path, tmp_path / "a.json", pin={"assets": []}) == 2
    assert "REFUSED" in refused_record(tmp_path / "a.json")["verdict"]["why"]
    write_manifest(tmp_path, [1, 2])
    assert og1.campaign(tmp_path, tmp_path / "b.json", pin={"assets": []}) == 2
    assert "TypeError" in refused_record(tmp_path / "b.json")["verdict"]["why"]


def test_a47_a_data_contract_refusal_while_loading_is_a_written_refusal(campaign_dir):
    """The preflight opens no npz: a file without positions is refused by load_session, later."""
    np.savez(
        campaign_dir / "og1_HO3_s1.npz",
        spike_times=np.array([0.1]),
        spike_times_index=np.array([1], dtype=np.int64),
        duration_s=np.float64(1.0),
        subject=np.array("HO3"),
        session=np.array("s1"),
    )
    rec_path = campaign_dir / "rec.json"
    assert og1.campaign(campaign_dir, rec_path, pin=synthetic_pin(campaign_dir), n_null=20) == 2
    assert "x_pos" in refused_record(rec_path)["verdict"]["why"]


def test_a47_a_name_listed_twice_is_a_written_refusal(campaign_dir):
    manifest = read_manifest(campaign_dir)
    write_manifest(campaign_dir, manifest + manifest[:1])
    rec_path = campaign_dir / "rec.json"
    assert og1.campaign(campaign_dir, rec_path, pin=synthetic_pin(campaign_dir), n_null=20) == 2
    assert "twice" in refused_record(rec_path)["verdict"]["why"]


def test_a43_the_statistic_is_the_plug_in_mi_in_bits_of_consecutive_run_states():
    """A deterministic 3-cycle carries log2(3) bits between neighbours; the wrapper adds nothing."""
    assert og1._mi([0, 1, 2] * 40) == pytest.approx(math.log2(3), abs=0.01)
    assert og1._mi([0, 1] * 40) == pytest.approx(1.0, abs=0.01)
    assert og1._mi([0, 1, 2, 3] * 40) == pytest.approx(2.0, abs=0.02)
    assert og1._mi([0, 1, 0, 2] * 40) == pytest.approx(1.0, abs=0.02)  # 0 is followed by 1 or 2


def test_a44_overlapping_blocks_each_use_their_own_frequencies_not_the_sessions():
    """Both blocks hold the states {0, 1, 2}; after a 1, block one favours 0 (40 : 5) and block two
    favours 2 (5 : 40). A session-wide pool would give both blocks the same split."""
    states = [0] * 40 + [1] * 5 + [2] * 5 + [0] * 5 + [1] * 5 + [2] * 40
    bounds = [0, 50, 100]
    after_one = {0: Counter(), 1: Counter()}
    for k in range(600):
        sur = og1.run_null(states, random.Random(f"ov:{k}"), bounds)
        for i in range(1, 100):
            if i not in (50,) and sur[i - 1] == 1:
                after_one[i // 50][sur[i]] += 1
    first, second = after_one[0], after_one[1]
    assert first[0] / (first[0] + first[2]) == pytest.approx(40 / 45, abs=0.03)
    assert second[2] / (second[0] + second[2]) == pytest.approx(40 / 45, abs=0.03)


def test_a47_a_listed_but_absent_npz_and_an_entry_without_duplicate_of_are_written_refusals(
    campaign_dir,
):
    pin = synthetic_pin(campaign_dir)
    (campaign_dir / "og1_HO6_s1.npz").unlink()
    assert og1.campaign(campaign_dir, campaign_dir / "a.json", pin=pin, n_null=20) == 2
    assert "FileNotFoundError" in refused_record(campaign_dir / "a.json")["verdict"]["why"]
    manifest = read_manifest(campaign_dir)
    del manifest[0]["duplicate_of"]
    write_manifest(campaign_dir, manifest)
    assert og1.campaign(campaign_dir, campaign_dir / "b.json", pin=pin, n_null=20) == 2
    assert "KeyError" in refused_record(campaign_dir / "b.json")["verdict"]["why"]


def test_a47_a_position_array_of_the_wrong_rank_is_a_written_refusal(campaign_dir):
    ses = three_phase_session("HO2", "s1", 5)
    np.savez(
        campaign_dir / "og1_HO2_s1.npz",
        spike_times=np.concatenate(ses["units"]),
        spike_times_index=np.cumsum([len(u) for u in ses["units"]]).astype(np.int64),
        x_pos=np.float64(1.0),
        y_pos=ses["y_pos"],
        duration_s=np.float64(10.0),
        subject=np.array("HO2"),
        session=np.array("s1"),
    )
    rec = campaign_dir / "rec.json"
    assert og1.campaign(campaign_dir, rec, pin=synthetic_pin(campaign_dir), n_null=20) == 2
    assert "REFUSED" in refused_record(rec)["verdict"]["why"]


def test_a47_a_plain_error_from_the_compute_propagates_and_writes_no_record(
    campaign_dir, monkeypatch
):
    def boom(*a, **k):
        raise ValueError("boom")

    monkeypatch.setattr(og1, "select_params", boom)
    rec = campaign_dir / "rec.json"
    with pytest.raises(ValueError, match="boom"):
        og1.campaign(campaign_dir, rec, pin=synthetic_pin(campaign_dir), n_null=20)
    assert not rec.exists()  # an instrument bug must not use up the run-once record path


def test_a44_the_verdict_has_no_drift_list_when_no_census_was_read():
    assert og1.verdict({}, ["HO5", "HO6"])["drift_uncontrolled"] is None
