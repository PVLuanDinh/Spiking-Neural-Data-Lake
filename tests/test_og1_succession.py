"""OG1 Stage 1 instrument: SYNTHETIC streams only. No real organoid byte is read by anything here.

t1-t7 are the brief's tests. Each gate has a constructed input that makes it refuse or fail,
asserted beside the input that makes it pass (P8: no reachable red, no criterion).
"""

import random
from collections import Counter

import numpy as np
import pytest

from snn_data_lake.instruments import og1_succession as og1

LENS = [6, 9, 12, 18, 25]


def markov_runs(rng, n_runs=80, n_states=8, lens=LENS):
    """A stream generated AS the run null: next state from the marginal, not the current one."""
    s, prev = [], None
    for _ in range(n_runs):
        prev = rng.choice([k for k in range(n_states) if k != prev])
        s.extend([prev] * rng.choice(lens))
    return s


def run_null_invariants(s, sur):
    (_, ln), (st2, ln2) = og1.runs_of(s), og1.runs_of(sur)
    return ln == ln2 and all(a != b for a, b in zip(st2[:-1], st2[1:], strict=True))


def test_t1_run_null_invariants_and_red():
    rng = random.Random(1)
    s = markov_runs(rng)
    st, ln = og1.runs_of(s)
    for k in range(20):
        sur = og1.run_null(st, ln, random.Random(f"t1:{k}"))
        assert run_null_invariants(s, sur)
    bad = s[:]
    random.Random(2).shuffle(bad)  # the red: a whole-sequence shuffle breaks the run structure
    assert not run_null_invariants(s, bad)
    with pytest.raises(ValueError):
        og1.run_null([3, 3], [4, 4], random.Random(0))


def test_t2_pc1_passes_at_realistic_run_lengths():
    res = og1.pc1([5, 8, 13, 21, 34], n_runs=200)
    assert res["passed"] and res["readable"], res
    assert res["E"] > 0.05


def test_pc2_cycle_passes_and_red_scrambled_cycle_does_not():
    rng = random.Random(3)
    s = markov_runs(rng, n_runs=200, n_states=6)
    assert og1.pc2(s)["passed"]
    st, ln = og1.runs_of(s)
    scrambled = og1.run_null(st, ln, random.Random(4))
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
        s = og1.persistence_only(random.Random(f"t4:{seed}"), n_runs=60, mean_len=16)
        res = og1.succession(s, f"t4:{seed}")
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


def test_t5_readability_refuses_below_the_bar_and_passes_above():
    few = [0] * 5 + [1] * 5 + [2] * 5 + [0] * 5 + [2] * 5 + [1] * 5
    res = og1.succession(few, "t5", 50)
    assert not res["readable"] and "pairs" in res["refusal"]
    many = markov_runs(random.Random(5), n_runs=80, n_states=3)
    assert og1.succession(many, "t5", 50)["readable"]
    assert not og1.succession([0] * 40, "t5", 50)["readable"]  # one state: nothing to read


def test_t5b_bins_are_the_wrong_denominator():
    """Few long runs: thousands of bins, too few transitions. The bar must count runs, not bins."""
    s = ([0] * 400 + [1] * 400 + [2] * 400) * 3
    res = og1.succession(s, "t5b", 50)
    assert res["n_bins"] == 3600 and not res["readable"]


def cell(readable, e=None):
    return {"readable": readable, "E": e}


def test_t6_transfer_guard_fires_at_two_unreadable_not_one():
    ok = cell(True, 1.0)
    assert (
        og1.verdict({"a": cell(False), "b": cell(False), "c": ok, "d": ok})["outcome"]
        == "INSTRUMENT_REFUSAL"
    )
    one = og1.verdict({"a": cell(False), "b": ok, "c": ok, "d": ok})
    assert one["outcome"] == "PASS" and one["n_positive"] == 3
    assert (
        og1.verdict({"a": ok, "b": ok, "c": cell(True, -0.1), "d": cell(True, -0.2)})["outcome"]
        == "FAIL"
    )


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
    assert all(v["failed"] for v in res.values())


def test_r1_red_a_planted_succession_in_the_same_alphabet_does_not_fail():
    planted = [(3 * i + 1) % 10 for i in range(256)]
    assert not og1.r1({"planted": planted})["planted"]["failed"]


def synthetic_session(subject, session, seed, duration=40.0, n_assemblies=4, ordered=True):
    """Assemblies of 10 units fire in 150 ms epochs, in a fixed cycle (ordered) or random order."""
    rng = np.random.default_rng(seed)
    n_units = n_assemblies * 10
    times = [[] for _ in range(n_units)]
    epoch, prev, t = 0.15, None, 0.0
    while t < duration:
        run = int(rng.integers(2, 6))
        if ordered:
            prev = 0 if prev is None else (prev + 1) % n_assemblies
        else:
            prev = int(rng.choice([a for a in range(n_assemblies) if a != prev]))
        for u in range(prev * 10, prev * 10 + 10):
            n = rng.poisson(60 * epoch * run)
            times[u].extend(t + rng.random(n) * epoch * run)
        t += epoch * run
    return {
        "subject": subject,
        "session": session,
        "duration_s": duration,
        "units": [np.sort(np.minimum(np.array(x), duration - 1e-6)) for x in times],
    }


def test_encode_states_time_order_and_silent_state():
    ses = synthetic_session("S", "a", 0, duration=10.0)
    counts = og1.bin_counts(ses["units"], ses["duration_s"], 20)
    assert counts.shape == (500, 40) and counts.sum() == sum(len(u) for u in ses["units"])
    s = og1.encode_states(counts, 0.5, "S")
    assert len(s) == 500 and s == og1.encode_states(counts, 0.5, "S")
    silent = s[int(np.flatnonzero(counts.sum(1) == 0)[0])] if (counts.sum(1) == 0).any() else None
    if silent is not None:
        assert all(s[i] == silent for i in np.flatnonzero(counts.sum(1) == 0))


def test_ordered_assemblies_read_and_random_assemblies_do_not():
    ord_ = og1.subject_census([synthetic_session("O", "a", 1)], 20, 0.5, n_null=100)
    rnd = og1.subject_census([synthetic_session("R", "a", 2, ordered=False)], 20, 0.5, n_null=100)
    assert ord_["readable"] and ord_["E"] > 0.02, ord_["E"]
    assert not rnd["readable"] or rnd["E"] < ord_["E"] / 2


def test_r3_poisson_surrogate_fails_on_ordered_data(capsys):
    ses = synthetic_session("P", "a", 3)
    s, lam = og1.session_states(ses, 20, 0.5)
    real = og1.succession(s, "P", 100)
    fake = og1.r3(ses, 20, lam, n_null=100)
    with capsys.disabled():
        print(
            f"\nR3: real E={real['E']:.3f}, Poisson E={fake['E']:.3f} readable={fake['readable']}"
        )
    assert real["E"] > 0.02 and fake["failed"]


def test_r2_extra_run_null_draw_fails():
    failed = 0
    for k in range(4):  # the campaign's own bar: FAIL on at least 3 of 4
        s = markov_runs(random.Random(f"r2:{k}"), n_runs=100, n_states=3)
        failed += og1.r2(s, f"r2:{k}", 200)["failed"]
    assert failed >= 3, failed


def test_multisession_rule_drops_unreadable_and_counts(monkeypatch):
    answers = iter(
        [{"readable": True, "E": 0.4}, {"readable": False, "E": 0.9}, {"readable": True, "E": 0.2}]
    )
    monkeypatch.setattr(og1, "session_states", lambda ses, w, q: ([0], 1.0))
    monkeypatch.setattr(og1, "succession", lambda s, subject, n: next(answers))
    out = og1.subject_census([{"session": str(i), "subject": "X"} for i in range(3)], 10, 0.5)
    assert out["n_dropped"] == 1 and out["n_sessions"] == 3 and out["E"] == pytest.approx(0.3)


def test_select_params_ties_go_to_the_larger_w_and_unreadable_cells_are_excluded(monkeypatch):
    def fake(sessions, w, q, n_null):
        if w == 50:
            return {"readable": False, "E": None}
        return {"readable": True, "E": 0.5 if (w, q) in ((10, 0.5), (20, 0.5)) else 0.1}

    monkeypatch.setattr(og1, "subject_census", fake)
    table, chosen = og1.select_params({s: [] for s in og1.DEV})
    assert (chosen["w_ms"], chosen["q"]) == (20, 0.5)
    assert len(table) == 12 and sum(c["all_readable"] for c in table) == 9
    monkeypatch.setattr(og1, "subject_census", lambda *a: {"readable": False, "E": None})
    assert og1.select_params({s: [] for s in og1.DEV})[1] is None


def test_campaign_writes_one_record_on_synthetic_subjects(tmp_path, monkeypatch):
    monkeypatch.setattr(og1, "W_GRID_MS", (20,))
    monkeypatch.setattr(og1, "LAM_QUANTILES", (0.5,))
    for i, sub in enumerate(og1.DEV + og1.HELD_OUT):
        ses = synthetic_session(sub, "s1", 10 + i, duration=30.0)
        t = np.concatenate(ses["units"])
        ends = np.cumsum([len(u) for u in ses["units"]])
        np.savez(
            tmp_path / f"og1_{sub}_s1.npz",
            spike_times=t,
            spike_times_index=ends.astype(np.int64),
            duration_s=np.float64(30.0),
            subject=np.array(sub),
            session=np.array("s1"),
        )
    out = tmp_path / "record.json"
    rec = og1.run_campaign(tmp_path, out, n_null=60)
    assert out.exists() and rec["chosen"]["w_ms"] == 20
    assert set(rec["heldout"]) == set(og1.HELD_OUT)
    assert {"pc1", "pc2", "r1", "r2", "r3"} <= set(rec["controls"])
    assert rec["verdict"]["outcome"] in {"PASS", "FAIL", "INSTRUMENT_REFUSAL", "VOID_BLIND"}
    # the planted ordered subjects must read: if every control is green the verdict is PASS
    if rec["controls_green"]:
        assert rec["verdict"]["outcome"] == "PASS"


def test_marginal_deviation_is_reported_and_small_for_balanced_runs():
    s = markov_runs(random.Random(11), n_runs=200)
    res = og1.succession(s, "dev", 50, disclose_shuffle=False)
    assert 0 <= res["marginal_dev_mean"] <= res["marginal_dev_max"] < 0.25


def test_run_null_preserves_state_counts_approximately():
    st, ln = og1.runs_of(markov_runs(random.Random(12), n_runs=400))
    sur = og1.run_null(st, ln, random.Random(13))
    assert abs(len(sur) - sum(ln)) == 0 and set(Counter(sur)) <= set(st)
