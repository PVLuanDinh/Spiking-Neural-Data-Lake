"""D3 E1 runner (PREREG section 4, A3 B1/C4, A8; A14 DECIDED 09:23Z items 2-5). Pool-level, CPU.

Writes one JSON line per (stream, gain, seed, arm) cell: MC, rate, mean thr, mean drive. The reading
(sequential looks via seq_design.py, families, deltas) is a separate step under A8; this file only
measures. It runs nothing on a seed the board has not given this row (SELECTION_SEEDS / E1_SEEDS
below, filled from the board lines the coordinator passes). `selfcheck` runs a 60-tick code check on
brain seed 0 (a fixture seed the repo's tests already use); its numbers are not data, not written.

Pools: every arm is a fresh pool from the brain's reservoir factory (`make_reservoir(seed)`; the
adaptive arm is the same factory call with `thr_c_q`). The brain's own pool is never an arm.
Streams: rank1, multi (probe_a3's streams on today's reservoir) and wake (A14 item 5).
Arms (confirm): adapt, broken (thr from |ext_q| only, A3 C4 twin), tmatch (the twin's own cmatch,
A8 C2 T2), const (thr 1.0), cmatch, cfix, ratematched (A14 item 4), best_gain and best_single
(A3 B1, from the selection record).

usage:
  python -I e1_run.py selfcheck
  python -I e1_run.py select  <out.jsonl> <seed> [...]
  python -I e1_run.py confirm <out.jsonl> <selection.json> <seed> [...]
  python -I e1_run.py pilot   <out.jsonl> <selection.json> <seed> [...]  (A8 B1(b) pilot)
  python -I e1_run.py wakepilot <out.jsonl> <percepts> [--arms broken,adapt] <seed> [...]
  python -I e1_run.py wakeread  <out.jsonl> <percepts> [--arms broken,adapt] <seed> [...]
"""

import json
import math
import os
import sys
import tempfile

import numpy as np

C_Q = 98484  # FROZEN by the twelve-seed rule (A14 item 1; brain seeds 104-115, k 0.66545)
C_Q_EXT = 99416  # A8 C2 twin constant, re-measured by the same twelve-seed rule (k_ext 0.65921)
SELECTION_SEEDS = (362, 363, 364, 365)  # board SEEDS.md line 58 (A14 09:30Z line)
E1_SEEDS = tuple(range(212, 228)) + tuple(range(47100, 47190))  # board SEEDS.md lines 53 + 63
WAKE_READ_SEEDS = tuple(range(47200, 47331))  # board SEEDS.md line 70 (amended 11:25Z)
SPENT_SEEDS = frozenset(E1_SEEDS + WAKE_READ_SEEDS + SELECTION_SEEDS)  # A14 18:18Z item 7
GAINS = (0.1, 0.3, 1.0, 3.0, 10.0)
STREAMS = ("rank1", "multi", "wake")
TICKS, DELAYS, RIDGE, CH = 600, 5, 1e-2, 4
WAKE_CAP = 6000  # brain ticks per 600 percepts; scales with the wake length
GRID_J = tuple(range(-14, 11, 2))  # thr = 2**(j/2), 13 levels (A3 B1)
GRID_CAP = 19
RM_STEP, RM_TOL, RM_BISECT, RM_MAX, RM_UNMATCHED = 2 ** (1 / 8), 0.005, 8, 20, 0.0137


# ---- pools and one run ---------------------------------------------------------------------------


def _pool(seed, adaptive):
    from snn_data_lake.engine.brain import make_reservoir, reservoir_recording_seed
    from snn_data_lake.instruments.g5_readout_cells import PD_POOL_CONFIG
    from snn_data_lake.reservoir import recurrent_pool as rp

    if not adaptive:
        return make_reservoir(seed)
    # A14 18:18Z: the per-tick arm refuses the spent blocks (its null record); the 10x re-test's own
    # pre-registration names fresh seeds and its own runner
    if seed in SPENT_SEEDS:
        raise ValueError(f"REFUSED: seed {seed} is a spent D3 block for the per-tick arm")
    pool = rp.make_pool(
        "lsm", PD_POOL_CONFIG, reservoir_recording_seed(seed), "carried", window=0, thr_c_q=C_Q
    )
    if not np.array_equal(pool.w_in, make_reservoir(seed).w_in):
        raise ValueError("REFUSED: adaptive arm is not the brain's reservoir factory")
    return pool


def run(seed, gain, arm, inputs, kind):
    """arm: "adapt" | "broken" | a float constant thr. Returns (raster, mean thr, mean drive)."""
    pool = _pool(seed, arm == "adapt")
    if pool.t_in != 1:
        raise ValueError(f"REFUSED: T_in {pool.t_in}; E1 reads one pool tick per input")
    scale = float(2**pool.frac_bits)
    thr_arr = pool._kt.state.arrays["thr"]
    if arm not in ("adapt", "broken"):
        thr_arr[:] = np.float32(arm)
    orig, rec = pool.step, {"thr": [], "drive": [], "s": []}

    def step(u, _o=orig):
        ext = pool._quantize_drive(pool.g * np.asarray(u, dtype=np.float64))
        rec["drive"].append(float(np.abs(pool.acc + ext).sum()) / (pool.n * scale))
        if arm == "broken":  # A3 C4: the same formula with S = sum |ext_q|, a test twin only
            thr_q = max(1, (int(np.abs(ext).sum()) * C_Q_EXT) // (pool.n << 16))
            thr_arr[:] = np.float32(thr_q / scale)
        out = _o(u)
        rec["thr"].append(float(thr_arr.mean()))
        rec["s"].append(out > 0)
        return out

    pool.step = step
    for x in inputs:
        if kind == "wake":
            pool.percept(gain * x)
        else:
            pool.step(gain * x)
    if arm not in ("adapt", "broken") and not np.all(thr_arr == np.float32(arm)):
        raise ValueError("REFUSED: a constant arm's threshold moved during the run")
    return np.array(rec["s"]), float(np.mean(rec["thr"])), float(np.mean(rec["drive"]))


def capacity(raster, ys):
    half = len(ys) // 2
    feats = np.hstack([raster.astype(float), np.ones((len(ys), 1))])
    total = 0.0
    for j in range(ys.shape[1]):
        for d in range(1, DELAYS + 1):
            x_tr, y_tr = feats[d:half], ys[: half - d, j]
            x_te, y_te = feats[half + d :], ys[half : len(ys) - d, j]
            w = np.linalg.solve(x_tr.T @ x_tr + RIDGE * np.eye(x_tr.shape[1]), x_tr.T @ y_tr)
            pred = x_te @ w
            r = np.corrcoef(pred, y_te)[0, 1] if np.std(pred) > 0 else 0.0
            total += float(r * r) if np.isfinite(r) else 0.0
    return total


# ---- streams -------------------------------------------------------------------------------------


def wake_percepts(seed, n=TICKS, cap=WAKE_CAP):
    """A14 item 5: the brain's default wake percepts into Brain.reservoir, recorded, never replayed
    into the brain's own pool. Returns (percepts, brain ticks); fewer than n = WAKE-SHORT."""
    from snn_data_lake.engine.brain import make_brain

    os.environ["NORD_HOME"] = tempfile.mkdtemp(prefix="d3-e1-wake-")
    b = make_brain(seed=seed, persist=False)
    got, orig = [], b.reservoir.percept

    def percept(x, _o=orig):
        got.append(np.array(x, dtype=np.float64))
        return _o(x)

    b.reservoir.percept = percept
    ticks = 0
    while len(got) < n and ticks < cap:
        b.clock.phase = 0.25
        b.tick()
        ticks += 1
    b.close()
    return np.array(got[:n]), ticks


def stream(seed, name, n=TICKS):
    """(inputs, targets, kind, note). rank1/multi: probe_a3's law on today's reservoir encoder."""
    from snn_data_lake.reservoir import recurrent_pool as rp

    if name == "wake":
        xs, ticks = wake_percepts(seed, n, WAKE_CAP * n // TICKS)
        if len(xs) < n:
            note = {"WAKE_SHORT": True, "percepts": len(xs), "brain_ticks": ticks}
            return None, None, "wake", note
        half = n // 2
        mu = xs[:half].mean(0)
        _, _, vt = np.linalg.svd(xs[:half] - mu, full_matrices=False)
        ys = (xs - mu) @ vt[:CH].T  # components from the training half only
        return xs, ys, "wake", {"brain_ticks": ticks}
    w_in = _pool(seed, False).w_in
    rng = np.random.default_rng(seed * 1000 + 17)
    nch = 1 if name == "rank1" else CH
    pats = [rp.drive(w_in, rng.random(rp.N_IN)) for _ in range(nch)]
    ys = rng.random((n, nch))
    inputs = [sum(ys[t, j] * pats[j] for j in range(nch)) for t in range(n)]
    return inputs, ys, "drive", {}


# ---- arms that are found by a rule ---------------------------------------------------------------


PREFIX = 2400  # A14 10:59Z item 3: report-only MC on a long wake stream's first 2,400 percepts


def cell(seed, gain, arm, inputs, ys, kind):
    raster, mthr, mdrive = run(seed, gain, arm, inputs, kind)
    out = {"mc": capacity(raster, ys), "rate": float(raster.mean()), "thr": mthr, "drive": mdrive}
    if kind == "wake" and len(ys) > PREFIX:
        out["mc_prefix2400"] = capacity(raster[:PREFIX], ys[:PREFIX])
    return out


def rate_matched(seed, gain, inputs, ys, kind, r_a, thr0):
    """A14 item 4: bracket r_a by 2^(1/8) steps from cmatch, then geometric bisection."""
    seen = {}

    def ev(t):
        if t not in seen:
            seen[t] = cell(seed, gain, t, inputs, ys, kind)
        return seen[t]["rate"]

    lo = hi = thr0
    r0 = ev(thr0)
    # a higher threshold lowers the rate: walk up if too fast, down if too slow
    while len(seen) < RM_MAX and not (min(ev(lo), ev(hi)) <= r_a <= max(ev(lo), ev(hi))):
        if r0 > r_a:
            hi = hi * RM_STEP
        else:
            lo = lo / RM_STEP
    bracketed = min(ev(lo), ev(hi)) <= r_a <= max(ev(lo), ev(hi))
    for _ in range(RM_BISECT if bracketed else 0):
        if len(seen) >= RM_MAX or min(abs(r - r_a) for r in (ev(lo), ev(hi))) <= RM_TOL:
            break
        mid = math.sqrt(lo * hi)
        if (ev(lo) - r_a) * (ev(mid) - r_a) <= 0:
            hi = mid
        else:
            lo = mid
    best = min(sorted(seen), key=lambda t: abs(seen[t]["rate"] - r_a))  # sorted: tie -> lower thr
    out = dict(seen[best], level=best, residual=abs(seen[best]["rate"] - r_a), evaluated=len(seen))
    out["UNMATCHED"] = (not bracketed) or out["residual"] > RM_UNMATCHED
    return out


# ---- modes ---------------------------------------------------------------------------------------


def host():
    import platform
    import sysconfig

    pool = _pool(0, False)
    return {
        "host": {
            "frac_bits": pool.frac_bits,
            "p_parts": pool.p_parts,
            "threads": pool.threads,
            "python": sys.version.split()[0],
            "gil_disabled": sysconfig.get_config_var("Py_GIL_DISABLED"),
            "machine": platform.machine(),
            "processor": platform.processor() or platform.platform(),
            "blas_threads": {
                k: os.environ.get(k)
                for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS")
            },
            "c_q": C_Q,
            "c_q_ext": C_Q_EXT,
        }
    }


def _write(fh, row):
    fh.write(json.dumps(row, sort_keys=True) + "\n")
    fh.flush()


def _refuse(seeds, allowed, what):
    bad = [s for s in seeds if s not in allowed]
    if bad:
        raise SystemExit(f"REFUSED: {what} seeds {bad} have no board line for this row")


def select(out, seeds):
    """A3 B1 selection on the selection seeds: the wide grid with the edge-extension rule."""
    _refuse(seeds, SELECTION_SEEDS, "selection")
    sel = {"c_q": C_Q, "best_gain": {}, "best_single": {}, "UNCONTAINED": []}
    with open(out, "w") as fh:
        _write(fh, host())
        for name in STREAMS:
            data = {s: stream(s, name) for s in seeds}
            if any(v[0] is None for v in data.values()):
                notes = {s: v[3] for s, v in data.items()}
                raise SystemExit(f"REFUSED: WAKE-SHORT on a selection seed: {notes}")
            mc = {}

            def level_mean(j, g, _mc=mc, _data=data, _name=name):
                for s in seeds:
                    if (j, g, s) not in _mc:
                        r = cell(s, g, 2 ** (j / 2), _data[s][0], _data[s][1], _data[s][2])
                        _mc[(j, g, s)] = r["mc"]
                        row = {"stream": _name, "gain": g, "seed": s, "arm": f"grid_j{j}"}
                        _write(fh, {**row, **r})
                return float(np.mean([_mc[(j, g, s)] for s in seeds]))

            js = list(GRID_J)
            for g in GAINS:
                gj = list(js)
                while True:
                    best = max(gj, key=lambda j, g=g: (level_mean(j, g), -j))  # tie -> lower thr
                    at_lo, at_hi = best == min(gj), best == max(gj)
                    if not (at_lo or at_hi):
                        break
                    if len(gj) + 2 > GRID_CAP:
                        sel["UNCONTAINED"].append([name, g])
                        break
                    edge = min(gj) if at_lo else max(gj)
                    step = -2 if at_lo else 2
                    gj += [edge + step, edge + 2 * step]
                sel["best_gain"][f"{name}|{g}"] = 2 ** (best / 2)
                js = sorted(set(js) | set(gj))
            single = max(GRID_J, key=lambda j: (np.mean([level_mean(j, g) for g in GAINS]), -j))
            sel["best_single"][name] = 2 ** (single / 2)
    with open(out + ".selection.json", "w") as fh:
        json.dump(sel, fh, indent=1, sort_keys=True)
    return 0


def confirm(out, sel_path, seeds, pilot=False):
    if pilot:
        _refuse(seeds, SELECTION_SEEDS, "pilot")
    else:
        _refuse(seeds, E1_SEEDS, "E1")
    with open(sel_path) as fh:
        sel = json.load(fh)
    if sel["c_q"] != C_Q:
        raise SystemExit(f"REFUSED: selection ran at c_q {sel['c_q']}, this runner is at {C_Q}")
    with open(out, "w") as fh:
        _write(fh, host())
        for s in seeds:
            for name in STREAMS:
                inputs, ys, kind, note = stream(s, name)
                if inputs is None:
                    _write(fh, {"stream": name, "seed": s, "arm": "WAKE_SHORT", **note})
                    continue
                if note:
                    _write(fh, {"stream": name, "seed": s, "arm": "stream_note", **note})
                adapt = {g: cell(s, g, "adapt", inputs, ys, kind) for g in GAINS}
                cfix = adapt[1.0]["thr"]
                for g in GAINS:
                    broken = cell(s, g, "broken", inputs, ys, kind)
                    rows = {
                        "adapt": adapt[g],
                        "broken": broken,
                        "tmatch": cell(s, g, broken["thr"], inputs, ys, kind),  # A8 C2 T2
                        "const": cell(s, g, 1.0, inputs, ys, kind),
                        "cmatch": cell(s, g, adapt[g]["thr"], inputs, ys, kind),
                        "cfix": cell(s, g, cfix, inputs, ys, kind),
                        "ratematched": rate_matched(
                            s, g, inputs, ys, kind, adapt[g]["rate"], adapt[g]["thr"]
                        ),
                        "best_gain": cell(s, g, sel["best_gain"][f"{name}|{g}"], inputs, ys, kind),
                        "best_single": cell(s, g, sel["best_single"][name], inputs, ys, kind),
                    }
                    for arm, r in rows.items():
                        _write(fh, {"stream": name, "gain": g, "seed": s, "arm": arm, **r})
    return 0


def wakepilot(out, n, seeds, arms=("adapt",), allowed=None, what="wake pilot"):
    """A14 09:43Z item 4 / 09:46Z (2) / 11:15Z item 4: the wake stream at length n. `arms[0]` is the
    gating adaptive arm ("broken" = the ext-only twin since 11:15Z), written with const and
    "ratematched" (matched to its rate); any further arm runs report-only with its own
    "ratematched_<arm>". Pilot seeds only unless `allowed` names a claimed block."""
    _refuse(seeds, SELECTION_SEEDS if allowed is None else allowed, what)
    with open(out, "w") as fh:
        _write(fh, {**host(), "wake_percepts": n, "wake_arm": arms[0], "report_arms": arms[1:]})
        for s in seeds:
            inputs, ys, kind, note = stream(s, "wake", n)
            if inputs is None:
                _write(fh, {"stream": "wake", "seed": s, "arm": "WAKE_SHORT", **note})
                continue
            _write(fh, {"stream": "wake", "seed": s, "arm": "stream_note", **note})
            for g in GAINS:
                rows = {"const": cell(s, g, 1.0, inputs, ys, kind)}
                for i, arm in enumerate(arms):
                    a = cell(s, g, arm, inputs, ys, kind)
                    rm = rate_matched(s, g, inputs, ys, kind, a["rate"], a["thr"])
                    rows[arm] = a
                    rows["ratematched" if i == 0 else f"ratematched_{arm}"] = rm
                for name, r in rows.items():
                    _write(fh, {"stream": "wake", "gain": g, "seed": s, "arm": name, **r})
    return 0


def selfcheck():
    """Code check, not data: 60 ticks, brain seed 0, every arm kind once on each stream."""
    global TICKS
    TICKS = 60
    print(json.dumps(host()))
    for name in STREAMS:
        inputs, ys, kind, note = stream(0, name, 60)
        assert inputs is not None, note
        a = cell(0, 1.0, "adapt", inputs, ys, kind)
        b = cell(0, 1.0, "broken", inputs, ys, kind)
        c = cell(0, 1.0, 1.0, inputs, ys, kind)
        rm = rate_matched(0, 1.0, inputs, ys, kind, a["rate"], a["thr"])
        assert c["thr"] == 1.0, c
        assert a["thr"] != 1.0 and b["thr"] != 1.0, (a, b)
        print(f"{name}: adapt {a} | broken {b} | const {c} | ratematched {rm}")
    return 0


def main(argv):
    if argv[:1] == ["selfcheck"]:
        return selfcheck()
    if argv[:1] == ["select"]:
        return select(argv[1], [int(s) for s in argv[2:]])
    if argv[:1] == ["confirm"]:
        return confirm(argv[1], argv[2], [int(s) for s in argv[3:]])
    if argv[:1] in (["wakepilot"], ["wakeread"]):
        # --arms broken,adapt : the gating arm first (A14 11:15Z: the twin), the rest report-only
        arms = ("adapt",)
        if "--arms" in argv:
            arms = tuple(argv[argv.index("--arms") + 1].split(","))
        rest = [a for a in argv[3:] if a != "--arms" and "," not in a and not a.isalpha()]
        allowed = WAKE_READ_SEEDS if argv[0] == "wakeread" else None
        return wakepilot(argv[1], int(argv[2]), [int(x) for x in rest], arms, allowed, argv[0])
    if argv[:1] == ["pilot"]:
        return confirm(argv[1], argv[2], [int(s) for s in argv[3:]], pilot=True)
    raise SystemExit(__doc__)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
