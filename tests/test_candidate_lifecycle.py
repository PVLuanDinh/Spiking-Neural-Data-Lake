"""specs/022 T111 (G3) P2: ONE grower -- NGSNN.fit's candidate lifecycle factored for a second
consumer.

Pre-registration: specs/022-unified-brain-arc/evidence/g3-growth-loop.md 2.5 and 2.9 C6. The percept
consumer must be BYTE-IDENTICAL across the refactor: `growth_fingerprint` and the trajectory are
pinned below on `SyntheticPerceptStream` seeds 9000-9003 (200 and 600 ticks) and on
`online_readout`'s self-check engines, each value MEASURED on the unrefactored tree (base a363ad7a /
e1b3ae3c's ng_snn.py) on 2026-10-04, cpu and cuda equal. The float32 1e12-bonus tie is preserved
byte-for-byte (its fix is its own later commit, owner question O5). C6's red: reversing the
admission tie-break must change the fingerprint. Every later stacked commit on
`neurogenesis_engine.py` (R2's hydration, R3's replay_rows, G7's persistence arrays) re-runs this
file. Each run builds a bare engine (no Brain, no lake writer).
"""

import json
import zlib

import pytest

torch = pytest.importorskip("torch")

from snn_data_lake.growth import candidate_lifecycle  # noqa: E402
from snn_data_lake.growth.neurogenesis_engine import (  # noqa: E402
    NeurogenesisSelfImprove,
    SyntheticPerceptStream,
    growth_fingerprint,
)

# (seed, ticks) -> (growth_fingerprint, grown units); TRAJ = trajectory crc. T0-ERA = the values the
# committed T0 capture's bare_pins hold. DATED 2026-12-06: re-taken from the in-place Windows T0
# re-capture at d7448c3a (A+B option 1; causes c2418a74, bf9ca458 tie order + float64 Eq. 6).
# re-pinned 2026-12-15 win32 on H 5f6dd2888 (refit_seed, oracle fix row step 3): the T0-era
# tables follow the committed T0 capture's bare_pins (evidence/g3-t0-baseline.json, captured on H
# by Luan's PC). Old values (d7448c3a capture) in git history at 62142fbb8.
# re-pinned 2026-12-15 win32 key 23899e6d3eb6 on fd7255c2a (refit_seed, oracle fix row step 3):
# g3-t0-baseline.json replaced by the fd7255c2a capture (same PC); its bare_pins equal the
# 5f6dd2888 capture's on all 14, so these tables are unchanged.
# re-pinned 2026-12-16 win32 build key 9928c813e5e4 on bf01e2b4f (ORACLE ROUTE R3, main parity:
# every percept engine runs main's path, so all 14 move): g3-t0-baseline.json replaced by the
# bf01e2b4f capture (Luan's PC, lane r3-a-1216; lane b equal but the wall-clock lines); these
# tables = its bare_pins. Old values at a1d2f9ee8.
STREAM = {
    (9000, 200): (452866023, 11),
    (9001, 200): (3078134973, 7),
    (9002, 200): (97899718, 10),
    (9003, 200): (3362449400, 7),
    (9000, 600): (4153597545, 12),
    (9001, 600): (3409593730, 15),
    (9002, 600): (2073996705, 14),
    (9003, 600): (1887405787, 21),
}
TRAJ = {
    (9000, 200): 869405703,
    (9001, 200): 1746441905,
    (9002, 200): 3364797868,
    (9003, 200): 1141811203,
    (9000, 600): 1455820575,
    (9001, 600): 1991505230,
    (9002, 600): 2287058612,
    (9003, 600): 1128170985,
}
ONLINE = {
    (0, "batch"): (3259111491, 3695338077, 5),
    (0, "delta"): (543174110, 3695338077, 5),
    (0, "delta_open"): (3249242654, 320847952, 13),
    (1, "batch"): (1808905792, 4245214917, 2),
    (1, "delta"): (459976505, 4245214917, 2),
    (1, "delta_open"): (2441742469, 934839829, 7),
}


# ---- CURRENT values, platform-keyed (pin rule A+B 2026-12-06 05:34Z; trace_compare.keyed_pin) ----
#: DATED 2026-12-06 (G3 thread, coordinator relay 09:21Z; cause named per B 09:32Z): MOVED BY
#: c2418a74 (Dec 5; dev seeds, one-grower-t2t3-admission-1205.md section 10), mechanism:
#: `NeurogenesisSelfImprove._refit` builds each refit's NGSNN with
#: seed = crc32("ngsnn-refit:{seed}:{batch}") (batch = `_batch_cursor()`, advanced by every
#: admission) instead of `self.seed`, so refits stop replaying one candidate stream (identical units
#: at adoption on the DEV seeds 7, 9000-9003: up to 2 per refit before, 0 after; a dev measurement,
#: no claim, dated 2026-12-10). It is in the ENGINE, so the bare engine moved
#: too, on every platform; the grower adds nothing (relative red in test_grower).
#: STREAM/TRAJ/ONLINE above are the T0-era values (re-taken 2026-12-06, see their dated line)
#: (test_g3_t0_baseline reads them against the committed T0 capture). The byte checks read the
#: CURRENT values below, keyed by platform; an unknown platform FAILS. Luan's Windows values were
#: recorded at PR 23 d07ff07b (via test_grower; the grower equals the bare engine, red there). The
#: Windows percept TRAJ crcs were not recorded in that run: None = OWED, the percept test fails on
#: that key until they are. Cloud vs Windows: 9 of 14 equal byte for byte; 5 differ (online
#: delta_open both seeds, units 17/17 and 9 vs 7; percept 9001-200, 9001-600, 9002-600, same
#: unit counts) -- one discrete difference (online[1-delta_open] grows 9 units in the cloud, 7 on
#: Windows), logged as a finding, not absorbed: it does not block these pins (A+B 09:32Z); a
#: first-differing-decision trace is owed before PR 23 heads for main (BATTERY-OWED-PR23).
#: RE-PINNED 2026-12-06 (G3 thread; A+B 09:39Z + 10:13Z): MOVED BY THE TIE-ORDER FIX bf9ca458
#: (DESIGN topk-tie-order-DESIGN-1206.md sec 5-7), two causes: (1) tie order -- the float32
#: `score + passes * 1e12` rank tied every passing candidate and torch.topk took the lowest index;
#: now (passes, score, pool index); (2) float32 resolution -- the score itself could not separate
#: a 9e-8 gap (the Windows trace's decision 59); the ranking score is now float64. Closing evidence
#: (sec 7 (a)): decision traces at a786ff6b on cloud and Windows, 9 cases (online[1-delta_open],
#: stream 9000-9003 x 200/600), zero differing decisions, equal unit counts. The Windows values
#: below come from the bare_pins of the ONE Windows T0 re-capture at d7448c3a (evidence/
#: g3-t0-recapture-windows-d7448c3a.json; .venv-lake, CPython 3.14.6t, torch 2.11.0+cu128,
#: throwaway home, threads 1). Cloud vs Windows: units and TRAJ equal on all 14; fingerprints
#: differ on 4 (online 0/1 batch, stream 9002-600, 9003-200: the solve's BLAS bytes).
#: RE-PINNED 2026-12-12 (G3 thread; reviewers A+B option (a) on the landing red
#: test_real_percept_stream, condition 3): MOVED BY T4 (a) e50b20b9f -- `NGSNN.decide` answers a
#: FIRED row whose scores all tie exactly from the prior (before: argmax column 0 by layout). Cause
#: of the ties: one-grower T4 10bd17fc0 (Dale signs by placement draw: an I-signed unit's readout
#: row can be all zero). Growth is unchanged (every STREAM fingerprint and unit count equal); only
#: the scored accuracy moved: TRAJ 9002-200 / 9002-600 / 9003-200 / 9003-600 (old values on each
#: line; 1-2 refits per case, e.g. 9002 tick 80 0.1538 -> 0.3077, 9003 tick 260 0.6333 -> 0.5667).
#: Taken on the cloud key at 1b4b328a2; the win32 values are the SAME numbers (TRAJ was equal
#: across the two keys on all 14 at the last capture), to be CONFIRMED by the win32 landing run --
#: a mismatch there is a red and a CROSS-PLATFORM FINDING, never an automatic re-pin (A,
#: 2026-12-12).
#: RE-PINNED 2026-12-12 (FINDING T4-ORACLE, reviewers A+B; record
#: evidence/finding-t4-oracle-1212.md): the T4 sign draw is DORMANT BY DEFAULT (6fd07a007), so
#: every percept engine here solves its readout unsigned again. Signs had reached growth too
#: (inherited rows' signs in `fit`, the signed prune), so ALL 14 cases move: unit counts,
#: fingerprints and TRAJ. The T4-era values (cloud and win32, incl. the T4 (a) TRAJ re-pin
#: e04b7b2b2) are in git history at e04b7b2b2. The cloud key is re-measured at 6fd07a007; the win32
#: key is OWED (None) until the landing lane measures it -- a win32 value is never carried over
#: from the cloud.
PINS = {
    # the cloud key, re-measured 2026-12-12 with the T4 sign draw OFF (FINDING T4-ORACLE)
    "linux|native:62bb43d42ca5|blas:scipy-openblas 0.3.34.237.2": {
        "STREAM": {
            (9000, 200): (2554194940, 6),
            (9000, 600): (3358387810, 11),
            (9001, 200): (1629244944, 8),
            (9001, 600): (314005432, 24),
            (9002, 200): (3298816795, 12),
            (9002, 600): (2595414017, 17),
            (9003, 200): (581653734, 8),
            (9003, 600): (147974644, 13),
        },
        "TRAJ": {
            (9000, 200): 3948067721,
            (9000, 600): 3072297154,
            (9001, 200): 2062326071,
            (9001, 600): 543498929,
            (9002, 200): 2973591289,
            (9002, 600): 2210065579,
            (9003, 200): 3520379879,
            (9003, 600): 3251334812,
        },
        "ONLINE": {
            (0, "batch"): (910367752, 1599709297, 4),
            (0, "delta"): (3240583869, 1599709297, 4),
            (0, "delta_open"): (3584937013, 3964288776, 11),
            (1, "batch"): (2162959918, 930910879, 4),
            (1, "delta"): (308388694, 930910879, 4),
            (1, "delta_open"): (491838262, 2747935473, 7),
        },
    },
    # re-pinned 2026-12-16 win32 build key 9928c813e5e4 on bf01e2b4f (ORACLE ROUTE R3,
    # ORACLE-ROUTE-R3-1216.md): the native_build sidecar key (both PC lanes print it). Values = the
    # bare_pins of the R3 T0 capture (g3-t0-baseline.json). R3 moves all 14 back to main's path.
    "win32|build:9928c813e5e4|blas:scipy-openblas 0.3.34.237.2": {
        "STREAM": {
            (9000, 200): (452866023, 11),
            (9000, 600): (4153597545, 12),
            (9001, 200): (3078134973, 7),
            (9001, 600): (3409593730, 15),
            (9002, 200): (97899718, 10),
            (9002, 600): (2073996705, 14),
            (9003, 200): (3362449400, 7),
            (9003, 600): (1887405787, 21),
        },
        "TRAJ": {
            (9000, 200): 869405703,
            (9000, 600): 1455820575,
            (9001, 200): 1746441905,
            (9001, 600): 1991505230,
            (9002, 200): 3364797868,
            (9002, 600): 2287058612,
            (9003, 200): 1141811203,
            (9003, 600): 1128170985,
        },
        "ONLINE": {
            (0, "batch"): (3259111491, 3695338077, 5),
            (0, "delta"): (543174110, 3695338077, 5),
            (0, "delta_open"): (3249242654, 320847952, 13),
            (1, "batch"): (1808905792, 4245214917, 2),
            (1, "delta"): (459976505, 4245214917, 2),
            (1, "delta_open"): (2441742469, 934839829, 7),
        },
    },
    # re-pinned 2026-12-15 win32 key 23899e6d3eb6 on fd7255c2a (refit_seed, oracle fix row
    # step 3): Luan's Windows machine (CPython 3.15.3 free-threading, torch 2.15.0+cu132,
    # scipy-openblas 0.3.34.237.2). Values = the bare_pins of the T0 capture on fd7255c2a
    # (g3-t0-baseline.json; same machine, head and run session as c2_pins.txt, whose run names
    # this key). Replaces the 5f6dd2888-era key 2e0908753951 (values taken from that era's T0
    # json, never confirmed by a test run; the PC rebuilds the pyd per lane and the Windows build
    # is not byte-deterministic, so the key moved 2e0908753951 -> 9eacb1a9b37a -> 23899e6d3eb6
    # on an identical native/ source). The two older win32 keys below predate refit_seed and are
    # not re-measured.
    "win32|native:23899e6d3eb6|blas:scipy-openblas 0.3.34.237.2": {
        "STREAM": {
            (9000, 200): (3772487608, 9),
            (9000, 600): (2787420713, 14),
            (9001, 200): (3720192224, 6),
            (9001, 600): (3103711566, 19),
            (9002, 200): (2237913813, 9),
            (9002, 600): (1889166822, 20),
            (9003, 200): (2002050778, 5),
            (9003, 600): (1769225518, 14),
        },
        "TRAJ": {
            (9000, 200): 1632698793,
            (9000, 600): 3206316768,
            (9001, 200): 3116372466,
            (9001, 600): 1724273617,
            (9002, 200): 428527210,
            (9002, 600): 3568191140,
            (9003, 200): 778447751,
            (9003, 600): 1580777011,
        },
        "ONLINE": {
            (0, "batch"): (747484861, 1692082901, 5),
            (0, "delta"): (1022921434, 1692082901, 5),
            (0, "delta_open"): (2505122765, 1917978778, 6),
            (1, "batch"): (1131570416, 756697496, 4),
            (1, "delta"): (950014454, 756697496, 4),
            (1, "delta_open"): (2324606877, 138092860, 8),
        },
    },
    # Luan's Windows machine, T4 sign draw OFF (FINDING T4-ORACLE), measured 2026-12-12 00:00
    # CST on land-g3-fixes-1211 at e41f67b99 (.venv-lake, CPython 3.14.6 free-threading, torch
    # 2.11.0+cu128, NORD_GPU unset). Identical under native 918dabe93a8c and 0eeb272decfa (the
    # battery's rebuild of the same native/ source). For A+B to sign. Disclosed: against the cloud
    # key re-measured at 6fd07a007, units and TRAJ agree on 6 of 8 STREAM cases and on all 6 ONLINE
    # cases; they differ at (9001, 600) (9 vs 24 units) and (9002, 600) (10 vs 17). The landing tree
    # and PR 23 differ in composition, so this is not a pure cross-platform comparison.
    "win32|native:918dabe93a8c|blas:scipy-openblas 0.3.33.112.0": {
        "STREAM": {
            (9000, 200): (2839973115, 6),
            (9000, 600): (4091635899, 11),
            (9001, 200): (1541780699, 8),
            (9001, 600): (2862581274, 9),
            (9002, 200): (3744909147, 12),
            (9002, 600): (378214776, 10),
            (9003, 200): (1312653471, 8),
            (9003, 600): (1440450956, 13),
        },
        "TRAJ": {
            (9000, 200): 3948067721,
            (9000, 600): 3072297154,
            (9001, 200): 2062326071,
            (9001, 600): 1663394741,
            (9002, 200): 2973591289,
            (9002, 600): 887556174,
            (9003, 200): 3520379879,
            (9003, 600): 3251334812,
        },
        "ONLINE": {
            (0, "batch"): (3111688441, 1599709297, 4),
            (0, "delta"): (3176847595, 1599709297, 4),
            (0, "delta_open"): (2070291006, 723706127, 12),
            (1, "batch"): (2122337266, 930910879, 4),
            (1, "delta"): (4147101004, 930910879, 4),
            (1, "delta_open"): (418039856, 3864943665, 7),
        },
    },
    "win32|native:0eeb272decfa|blas:scipy-openblas 0.3.33.112.0": {
        "STREAM": {
            (9000, 200): (2839973115, 6),
            (9000, 600): (4091635899, 11),
            (9001, 200): (1541780699, 8),
            (9001, 600): (2862581274, 9),
            (9002, 200): (3744909147, 12),
            (9002, 600): (378214776, 10),
            (9003, 200): (1312653471, 8),
            (9003, 600): (1440450956, 13),
        },
        "TRAJ": {
            (9000, 200): 3948067721,
            (9000, 600): 3072297154,
            (9001, 200): 2062326071,
            (9001, 600): 1663394741,
            (9002, 200): 2973591289,
            (9002, 600): 887556174,
            (9003, 200): 3520379879,
            (9003, 600): 3251334812,
        },
        "ONLINE": {
            (0, "batch"): (3111688441, 1599709297, 4),
            (0, "delta"): (3176847595, 1599709297, 4),
            (0, "delta_open"): (2070291006, 723706127, 12),
            (1, "batch"): (2122337266, 930910879, 4),
            (1, "delta"): (4147101004, 930910879, 4),
            (1, "delta_open"): (418039856, 3864943665, 7),
        },
    },
}


def current(table, key):
    """The current pin `table`[`key`] for this platform (unknown platform or OWED value fails)."""
    from trace_compare import keyed_pin

    value = keyed_pin(PINS, table)[key]
    assert value is not None, f"{table}{key}: this platform's value is OWED (not recorded yet)"
    return value


def _traj(engine):
    return zlib.crc32(json.dumps(engine.trajectory, default=str).encode())


def _stream(seed, ticks):
    torch.set_num_threads(1)
    eng = NeurogenesisSelfImprove(seed=seed, device="cpu")
    SyntheticPerceptStream(seed=seed).drive(eng, ticks)
    return eng


@pytest.mark.usefixtures("absolute_growth_stop")
@pytest.mark.parametrize("seed,ticks", sorted(STREAM))
def test_percept_consumer_is_byte_identical(seed, ticks):
    eng = _stream(seed, ticks)
    assert (growth_fingerprint(eng), int(eng.grown_units)) == current("STREAM", (seed, ticks))
    assert _traj(eng) == current("TRAJ", (seed, ticks))


@pytest.mark.usefixtures("absolute_growth_stop")
@pytest.mark.parametrize("seed,name", sorted(ONLINE))
def test_online_readout_engines_are_byte_identical(seed, name):
    from snn_data_lake.readout.online_readout import ClosingGate, OnlineReadout, _run

    torch.set_num_threads(1)
    readout = None if name == "batch" else OnlineReadout("delta")
    gate = None if name == "delta_open" else ClosingGate(3)
    eng = _run(seed, readout, gate)
    assert (growth_fingerprint(eng), _traj(eng), int(eng.grown_units)) == current(
        "ONLINE", (seed, name)
    )


@pytest.mark.usefixtures("absolute_growth_stop")
def test_reversed_admission_tie_break_changes_the_fingerprint(monkeypatch):
    # C6's red: the equivalence check must be able to see a changed admission order
    original = candidate_lifecycle.select_block

    def reversed_order(*args, **kwargs):
        kwargs["reverse"] = True
        return original(*args, **kwargs)

    monkeypatch.setattr(candidate_lifecycle, "select_block", reversed_order)
    changed = [
        s
        for s in (9000, 9001, 9002, 9003)
        if growth_fingerprint(_stream(s, 200)) != current("STREAM", (s, 200))[0]
    ]
    assert changed, "reversing the tie-break changed no fingerprint: the equivalence check is blind"


def test_heldout_prune_is_consumer_agnostic():
    # the one-pass held-out discipline over any rate matrix: a duplicated column earns nothing
    g = torch.Generator().manual_seed(9900)
    S = torch.rand(40, 3, generator=g)
    S = torch.cat([S, S[:, :1]], 1)  # column 3 duplicates column 0
    y = torch.tensor([i % 2 for i in range(40)])
    Y = torch.zeros(40, 2)
    Y[torch.arange(40), y] = 1.0
    from snn_data_lake.growth.ng_snn import NGSNN

    solve = NGSNN(device="cpu")._solve_beta
    res = candidate_lifecycle.heldout_prune(S, Y, y.tolist(), solve)
    assert res.n_drop >= 1 and len(res.keep) >= 1
    assert set(res.keep) <= set(range(4)) and len(res.keep) + res.n_drop == 4


def test_contribution_scores_dead_and_constant_features_zero():
    resid = [[1.0, -1.0], [-1.0, 1.0], [0.5, -0.5]]
    assert candidate_lifecycle.contribution([0.0, 0.0, 0.0], resid) == 0.0
    assert candidate_lifecycle.contribution([0.3, 0.3, 0.3], resid) == 0.0
    assert candidate_lifecycle.contribution([1.0, 0.0, 0.2], resid) > 0.0


def test_contribution_uses_the_incumbent_eq6_algebra_on_low_energy_residuals():
    # cp1 #16: Codex's case -- feature [1, 0], residual [[1e-4], [0]]: the incumbent regularizes
    # ||s||^2 * ||e_c||^2 + reg_eps, so its score is C * ||e||^2 with C = <e,s>^2 / (that)
    feature, residual = [1.0, 0.0], [[1e-4], [0.0]]
    proj2, sn, en = (1e-4) ** 2, 1.0, (1e-4) ** 2
    incumbent = proj2 / (sn * en + 1e-6) * en
    got = candidate_lifecycle.contribution(feature, residual)
    assert got == pytest.approx(incumbent, rel=1e-4)
    assert got != pytest.approx(
        proj2 / (sn + 1e-6), rel=0.5
    )  # the divergent form scores ~101x higher


# ---- cp1 #18 / C9: the shared silencing helper and the matched-source picker (2.5) ---------------


def test_silence_units_on_a_grown_segment():
    from snn_data_lake.growth.grown_code import GrownUnit

    units = tuple(GrownUnit(i, (1.0,), 0.5, 4, 1, (0.0,)) for i in (1, 2, 3))
    out = candidate_lifecycle.silence_units(units, [2])
    assert [u.active for u in out] == [True, False, True]
    assert all(u.active for u in units)  # the caller's segment is untouched
    with pytest.raises(KeyError):
        candidate_lifecycle.silence_units(units, [9])


def test_silence_units_on_an_ngsnn_readout():
    from snn_data_lake.growth.ng_snn import NGSNN

    m = NGSNN(device="cpu")
    m.W, m.b = torch.ones(3, 2), torch.zeros(3)
    m.beta = torch.ones(3, 2)
    out = candidate_lifecycle.silence_units(m, [0, 2])
    assert out.beta[:, 0].tolist() == [0.0, 1.0, 0.0] and m.beta.sum().item() == 6.0
    with pytest.raises(KeyError):
        candidate_lifecycle.silence_units(m, [3])


def test_match_sources_is_nearest_without_replacement_and_excludes_dead():
    targets = [("g1", 1.0, 0.5), ("g2", 1.0, 0.5), ("g3", 0.0, 0.5)]  # g3 is dead
    pool = [("d1", 1.1, 0.5), ("d2", 3.0, 0.5), ("d3", 0.9, 0.0), ("d4", 1.6, 0.6)]
    pairs = candidate_lifecycle.match_sources(targets, pool)
    assert pairs == [("g1", "d1"), ("g2", "d4")]  # d2: norm ratio 3 > 2; d3 dead; no reuse of d1


def test_match_feasibility_rule():
    ok = candidate_lifecycle.match_feasible
    S = candidate_lifecycle.DEV_SEEDS

    def d(*vals):
        return dict(zip(S, vals, strict=True))

    assert ok(d(*[5] * 8), d(*[9] * 8))
    assert not ok(d(*[5] * 7, 0), d(*[9] * 8))  # k >= 1 on EVERY seed
    assert not ok(d(*[4] * 3, *[5] * 5), d(*[9] * 8))  # half covered on only 5 of 8
    # Codex cp5 #8: an omitted dev seed is NOT feasible, and neither is a stranger seed in its place
    assert not ok({s: 5 for s in S[:6]}, {s: 9 for s in S[:6]})
    assert not ok({**d(*[5] * 8), 9099: 5}, d(*[9] * 8))
    assert not ok({s: 5 for s in (*S[:7], 9099)}, d(*[9] * 8))


# ---- the pure unearned-unit rule (P2: ONE rule for every pruner; G6 imports it) ----


def test_select_unearned_drops_every_unit_whose_removal_is_no_worse_than_base_plus_tol():
    base = 1.0
    assert candidate_lifecycle.select_unearned(base, [1.5, 1.0, 0.7, 2.0]) == ([1, 2], None)
    # <= : a cost exactly at base + tol is droppable; just above is not
    assert candidate_lifecycle.select_unearned(base, [1.25, 1.2500001], tol=0.25) == ([0], None)
    assert candidate_lifecycle.select_unearned(base, [3.0, 2.0]) == ([], None)  # none droppable


def test_select_unearned_keeps_exactly_the_costliest_removal_when_all_are_droppable():
    # costs 0.5 / 0.9 / 0.9 / 0.2 all <= base 1.0: survivor = largest cost, ties -> lowest index
    assert candidate_lifecycle.select_unearned(1.0, [0.5, 0.9, 0.9, 0.2]) == ([0, 2, 3], 1)
    assert candidate_lifecycle.select_unearned(1.0, [0.9, 0.9]) == ([1], 0)


def test_select_unearned_never_drops_or_keeps_an_infinite_cost_and_one_unit_is_never_pruned():
    inf = float("inf")
    # an infeasible removal (cost +inf) is not droppable and is never the all-droppable survivor
    assert candidate_lifecycle.select_unearned(1.0, [inf, 0.5, 0.9]) == ([1, 2], None)
    assert candidate_lifecycle.select_unearned(1.0, [inf, inf]) == ([], None)
    # n <= 1: nothing to prune
    assert candidate_lifecycle.select_unearned(1.0, [0.0]) == ([], None)
    assert candidate_lifecycle.select_unearned(1.0, []) == ([], None)


def test_select_unearned_is_the_rule_heldout_prune_runs():
    # control: planted duplicate column through the real held-out prune drops the same index set
    S = torch.tensor([[1.0, 1.0, 0.0]] * 12 + [[0.0, 0.0, 1.0]] * 12)
    Y = torch.zeros(24, 2)
    Y[:12, 0] = 1.0
    Y[12:, 1] = 1.0
    y = [0] * 12 + [1] * 12

    def solve(Sx, Yx):
        return torch.linalg.lstsq(Sx, Yx).solution

    res = candidate_lifecycle.heldout_prune(S, Y, y, solve)
    assert res.keep is not None and res.n_drop == 3 - len(res.keep)


def test_select_unearned_refuses_a_non_finite_base_or_tolerance():
    # Codex b2 MINOR: base=inf or tol=inf made a +inf (infeasible) removal droppable
    inf = float("inf")
    for base, tol in ((inf, 0.0), (1.0, inf), (float("nan"), 0.0), (1.0, float("nan"))):
        with pytest.raises(ValueError, match="finite"):
            candidate_lifecycle.select_unearned(base, [inf, 0.5], tol=tol)


def test_select_unearned_refuses_a_threshold_that_overflows_to_inf():
    # Codex b2 p2p3 m2: finite base and tol whose SUM is inf bypassed the guard (1e308 + 1e308)
    with pytest.raises(ValueError, match="finite"):
        candidate_lifecycle.select_unearned(1e308, [float("inf"), 0.5], tol=1e308)


# R-TIE-ORDER / R-PASS-FIRST (DESIGN topk-tie-order-DESIGN-1206.md r1, A+B 09:39Z): the admitted
# block is ranked lexicographically by (passes, float64 score, pool position); planted pools only.
def _pool(score, passes, dtype=torch.float32):
    n = len(score)
    return candidate_lifecycle.Pool(
        W=torch.zeros(n, 2),
        b=torch.zeros(n),
        score=torch.tensor(score, dtype=dtype),
        passes=torch.tensor(passes, dtype=torch.bool),
        zero=torch.zeros(n, dtype=torch.bool),
    )


def _reference(score, passes, k):
    s = torch.tensor(score, dtype=torch.float32).double().tolist()
    return sorted(range(len(s)), key=lambda j: (-bool(passes[j]), -s[j], j))[:k]


def test_r_tie_order_a_exact_ties_pick_lowest_position_in_either_order():
    score, passes = [3.0] * 6, [True] * 6
    pool = _pool(score, passes)
    assert candidate_lifecycle.select_block(pool, 2, 10, 1) == [0, 1]
    assert candidate_lifecycle.select_block(pool, 2, 10, 1, reverse=True) == [5, 4]
    for _ in range(3):  # deterministic run to run
        assert candidate_lifecycle.select_block(pool, 2, 10, 1) == [0, 1]


@pytest.mark.parametrize("threads", [1, max(2, torch.get_num_threads())])
def test_r_tie_order_b_pick_equals_the_reference_rank(threads):
    old = torch.get_num_threads()
    torch.set_num_threads(threads)
    try:
        g = torch.Generator().manual_seed(9950)
        for trial in range(20):
            n = 40
            base = (torch.rand(n, generator=g) * 5.0).tolist()
            # exact ties and sub-65,536-ulp gaps among passing candidates
            score = [round(x, 1) if trial % 2 else x for x in base]
            passes = (torch.rand(n, generator=g) < 0.5).tolist()
            k = 1 + trial % 7
            pick = candidate_lifecycle.select_block(_pool(score, passes), k, 100, 1)
            assert pick == [j for j in _reference(score, passes, k) if score[j] > 0 or passes[j]]
            perm = torch.randperm(n, generator=g).tolist()
            ps, pp = [score[p] for p in perm], [passes[p] for p in perm]
            ppick = candidate_lifecycle.select_block(_pool(ps, pp), k, 100, 1)
            ref = [j for j in _reference(ps, pp, k) if ps[j] > 0 or pp[j]]
            assert [perm[j] for j in ppick] == [perm[j] for j in ref]
    finally:
        torch.set_num_threads(old)


def test_r_tie_order_c_sub_spacing_gaps_pick_the_highest_score():
    # 5.06 + 1e12 and 4.0 + 1e12 are one float32 value (spacing 65,536): the old additive bonus
    # picks index 0; the lexicographic rank picks the higher score at index 3.
    score, passes = [4.0, 4.5, 3.9, 5.06, 4.8], [True] * 5
    assert candidate_lifecycle.select_block(_pool(score, passes), 1, 10, 1) == [3]
    assert candidate_lifecycle.select_block(_pool(score, passes), 3, 10, 1) == [3, 4, 1]


def test_r_tie_order_float64_score_separates_a_sub_float32_gap():
    # the Windows trace case (decision 59): a 9e-8 gap below float32 resolution is ranked in float64
    score = [19.28571426052923, 19.28571417006859]
    pool = _pool(score, [False, False], dtype=torch.float64)
    assert candidate_lifecycle.select_block(pool, 1, 10, 1) == [0]
    pool = _pool(score[::-1], [False, False], dtype=torch.float64)
    assert candidate_lifecycle.select_block(pool, 1, 10, 1) == [1]


def test_r_pass_first_any_passing_candidate_outranks_every_non_passing_one():
    score, passes = [50.0, 0.01, 40.0, 0.02], [False, True, False, True]
    assert set(candidate_lifecycle.select_block(_pool(score, passes), 2, 10, 1)) == {1, 3}
    pick = candidate_lifecycle.select_block(_pool(score, passes), 3, 10, 1)
    assert set(pick[:2]) == {1, 3} and pick[2] == 0


def test_r_tie_order_draw_ranks_on_a_float64_score_and_float32_passes():
    from snn_data_lake.growth.ng_snn import NGSNN

    model = NGSNN(device="cpu")
    g = torch.Generator().manual_seed(9950)
    X = torch.rand(30, 4, generator=g)
    E = torch.rand(30, 2, generator=g) - 0.5
    pool = candidate_lifecycle.draw_and_score(model, 4, X, E, (E * E).sum(0), 0.0, 0)
    assert pool.score.dtype == torch.float64
    assert pool.passes.dtype == torch.bool


def test_closed_mask_rule_silence_units_refuses_a_root_without_its_active_readers():
    from snn_data_lake.growth.grown_cascade import SILENCING_SITES, Link
    from snn_data_lake.growth.grown_code import GrownUnit

    assert SILENCING_SITES["growth/candidate_lifecycle.py::silence_units"]
    lk = Link(1, 1, 0.2, 1, 10.0, 10.0)
    root = GrownUnit(1, (1.0,), 0.5, 4, 1, (0.0,))
    reader = GrownUnit(2, (1.0,), 0.5, 4, 1, (0.0,), pre=(lk,), depth=1, chain=1)
    grand = GrownUnit(
        3, (1.0,), 0.5, 4, 1, (0.0,), pre=(Link(2, 1, 0.2, 1, 10.0, 10.0),), depth=2, chain=2
    )
    seg = (root, reader, grand)
    with pytest.raises(ValueError, match=r"closed-mask rule: active units \[2\]"):
        candidate_lifecycle.silence_units(seg, [1])
    with pytest.raises(ValueError, match=r"active units \[3\]"):
        candidate_lifecycle.silence_units(seg, [1, 2])
    assert not any(u.active for u in candidate_lifecycle.silence_units(seg, [1, 2, 3]))
    assert candidate_lifecycle.silence_units(seg, [3])[2].active is False  # a leaf may go alone
    off = (root, reader.silenced(), grand)  # an inactive reader is no descendant
    assert [u.active for u in candidate_lifecycle.silence_units(off, [1])] == [False, False, True]
    assert all(u.active for u in seg)  # a copy: the caller's segment is never touched (never saved)
