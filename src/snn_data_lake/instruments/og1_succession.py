r"""OG1 Stage 1 -- the succession census, a permanent measurement instrument. NO NUMBER IN THIS FILE IS A READING.

The pre-registration this file implements is `specs/022-unified-brain-arc/evidence/og1-organoid-stream.md`:
section 3, FROZEN at a3a15806 (= ccf6a45b by patch-id 968e796794d13546f2a57cb123d64ea0a2c900c3), plus its
Amendments A1.2, A2.2, A3 and A4. A4 replaced section 3's encoding, statistic and null; where this file and
the frozen text differ, A4 is what is implemented. Its declared choices are A4.6 of that file. Question: can
SNDL's state encoding read succession in organoid spike recordings that PERSISTENCE does not explain? The
paper (van der Molen 2025) already claims sequences in these bytes, so this instrument's null is first a
claim about the instrument.

SCOPE (A4). The census reads SPATIALLY ORGANISED succession at the grain of electrode-position groups. A
sequence whose unit order is spatially interleaved within a group is invisible to it. Neither verdict is
about "the published preconfigured sequences" in general.

WHAT IS HERE:
  A4.1 `spatial_groups` `encode_states`   per SESSION, each unit goes to one of G spatial groups by a median
       split of the Units-table x (G = 2) or of x crossed with y (G = 4); a unit at the median goes to the
       lower group. A bin's state is the bit code of the groups holding at least 1 spike; 0 is silent.
       This replaced the L2-normalised population vector clustered by `_dpmeans`: every pairwise distance
       is at most sqrt(2), so on sparse bins DP-means opened about one state per unit. `_dpmeans`, `lam_at`,
       `LAM_SAMPLE` and `_marginal_dev` left this module with it; nothing clusters here.
  A4.2 `select_params`   the DEV grid W {5,10,20,50} ms x G {2,4}: the best dev-median E among cells readable
       on every dev subject; ties go to the larger W, then the smaller G; an empty readable set is an
       INSTRUMENT REFUSAL.
  A4.3 `succession`   E = mi_bits(r[:-1], r[1:]) minus the q95 of 200 null surrogates, where r is the
       run-state sequence (consecutive equal bin states collapsed, so persistence is excluded by
       construction). Readability is counted on run transitions: R >= 10 x distinct (state, next) pairs.
  A4.4 `block_bounds` `run_null`   the null is BLOCK-LOCAL: B = max(1, min(10, floor(R / 50))) contiguous
       blocks; each surrogate run's state is drawn from its own block's run-state distribution, the previous
       surrogate state excluded. B is recorded per session; B = 1 is flagged `drift_uncontrolled`.
  A4.5 `pc1` `pc2` `r1` `r2` `r3`   the controls (PC1 the 3-bit successor map at run level; PC2 the dev
       session with the most readable runs, silent runs kept, non-silent codes cycled; R1 SNDL's own packs,
       VACUOUS by construction; R2 one set-aside block-null draw; R3 per-unit Poisson with the real
       positions). The harness is BLIND unless some held-out subject carries a non-vacuous R3.
  A4.6 `verdict` `void_subjects` `subject_census`   the held-out verdict, the union guard and the
       multi-session rule. A VOID subject is read for readability only: its `E` is None, none is computed.
  A4.7 `campaign_preflight` `campaign` `run_campaign` `main`   the one-shot campaign entry and its record.
  `_selfcheck` (what `python -m snn_data_lake.instruments.og1_succession` runs) proves the guards on
  synthetic streams.

WHAT IT REUSES rather than rebuilds (P2; graph-exists 2026-10-23):
  * `attention_schema.mi_bits` and `N_MIN_PER_CELL` -- the tree's one MI estimator and its per-cell constant.
    `mi_read` is DISTINCT: its floor is a whole-sequence permutation and its denominator is bins, which is
    exactly the pair of choices the run-level statistic replaces.
  * `infra/_mathutils.q95`; Stage 0's `organoid_ingest.stream_sha256`, `pin_assets` and `artifact_name`.
  * `h01_distance_kernel.safe_output` and `write_exclusive` -- the tree's run-once output guard (refuses the live
    lake, an existing path, a missing parent; creates with O_EXCL). That module is frozen by the T3 campaign pin,
    so the pair was imported rather than moved to `infra/`; the import joins `h01_distance_kernel` and
    `paired_contrast` to this module's import closure (P2 debt: move the pair to `infra/` and re-export).

DECLARED, NOT READ FROM DATA (A4.6 lists them; these are the ones the code leans on):
  * R2's set-aside draw is null index `n_null` (the 201st), disjoint from the 200 behind the q95.
  * A2.2: a control red FAILS iff it does not PASS the verdict's test (readable AND E > 0). An UNREADABLE red
    is VACUOUS (`vacuous: true`): reported, no evidential weight. A held-out subject with no NON-vacuous
    failing red among R2/R3 is VOID and counts against PASS. A3: a subject that is VOID or unreadable is
    NON-INFORMATIVE and 2 or more of them are an INSTRUMENT REFUSAL (the union of the two guards). A readable
    PASSING R1 is BLIND.
  * the frozen "R2 and R3 must each FAIL on at least 3 of 4" bar stands beside the per-subject rule (A4.6.3),
    counting `failed` (vacuous fails included); missing it is BLIND.

KNOWN LIMITS, measured on SYNTHETIC streams (none is a claim about organoid data):
  * the null redraws run states from the pool it estimates on the very stream it tests, excluding only the
    previous state. Bins drawn independently from a skewed state distribution (no succession at all) read
    E > 0 once R is large: +0.03 to +0.33 bits at R of about 800 to 2800 for skews 0.4:0.3:0.2:0.1 to
    0.9:0.05:0.03:0.02 (near-uniform pools read about -0.002). R2's own draw shows the same bias, so a READABLE R2 or R3 can PASS and blind the run.
  * a drift change point INSIDE a block leaks (about 0.1 bit at R = 330); the block-local null controls drift
    only where the change sits on a block edge, and strong slow drift still passes.
  * silence alternating with bursts of RANDOM content reads E > 0 by the silence alternation alone: +0.57
    bits, 10 of 10 passing, at R = 800 (the null does not keep "a burst is always followed by silence").

Input is the Stage 0 npz contract (spike_times, spike_times_index, x_pos, y_pos, duration_s, subject, session;
the positions are written by the A4.8 Stage 0 change, which must land with this reader) and the
`og1_sessions.json` manifest. Tests are SYNTHETIC ONLY. The campaign runs once, on the pushed head, by
the integrator; every record carries its `wall_time_s`.
"""

import hashlib
import json
import math
import random
import re
import statistics
import subprocess
import sys
import time
from collections import Counter
from itertools import accumulate, pairwise
from operator import itemgetter
from pathlib import Path

import numpy as np

from snn_data_lake.infra._mathutils import q95
from snn_data_lake.instruments.attention_schema import N_MIN_PER_CELL, mi_bits
from snn_data_lake.instruments.h01_distance_kernel import (
    OutputRefused,
    safe_output,
    write_exclusive,
)
from snn_data_lake.sensorimotor.organoid_ingest import artifact_name, pin_assets, stream_sha256

REPO = Path(__file__).resolve().parents[3]
SRC = Path(__file__).resolve().parents[1]
FREEZE = "a3a15806 (= ccf6a45b by patch-id 968e796794d13546f2a57cb123d64ea0a2c900c3)"
AMENDMENTS = "A1.2 + A2.2 + A3 + A4"
MODULES = (  # hashed into every record (A4.7), relative to src/snn_data_lake
    "instruments/og1_succession.py",
    "instruments/attention_schema.py",
    "infra/_mathutils.py",
    "sensorimotor/organoid_ingest.py",
)
N_NULL = 200  # run-null surrogates behind every q95 (frozen 3)
W_GRID_MS = (5, 10, 20, 50)  # frozen 3
G_GRID = (2, 4)  # spatial groups per session (A4.1): x median split, then x crossed with y
DEV = ("HO1", "HO2", "HO3", "HO4")
HELD_OUT = ("HO5", "HO6", "HO7", "HO8")
MAX_BLOCKS = 10  # blocks behind the block-local null (A4.4)
RUNS_PER_BLOCK = 50
CONTROL_FAIL_MIN = 3  # frozen (A4.6.3): R2 and R3 each FAIL on at least 3 of 4 held-out subjects
PASS_MIN = 3  # held-out subjects (of 4, VOID ones counting against) with E > 0 for PASS
GUARD_MAX = 1  # non-informative (VOID or unreadable) held-out subjects tolerated; more is a REFUSAL
PC1_RUNS = 400
SUCCESSOR_3BIT = {
    s: (3 * s + 1) % 8 for s in range(8)
}  # W2 stage -1(b): deterministic, no fixed point
PACK_SHA256 = {  # must equal memory_diagnostic.ASSETS
    "nmnist": "9863a50ead6190ae",
    "shd": "295eef1755e2993a",
}


def _seed(label):
    return int.from_bytes(hashlib.sha256(label.encode()).digest()[:8], "big")


def _sha256(path):
    # P2 fold (OG1 promotion): the digest is Stage 0's streamed helper, organoid_ingest.stream_sha256,
    #   not a second read_bytes copy beside growth/h01_ingest._sha256_of.
    return stream_sha256(path)[0]


def load_session(path):
    with np.load(path, allow_pickle=False) as z:
        if "x_pos" not in z.files or "y_pos" not in z.files:
            raise ValueError(
                f"REFUSED: {Path(path).name} carries no x_pos / y_pos (A4.1 needs positions)"
            )
        units = np.split(z["spike_times"], z["spike_times_index"][:-1].astype(np.int64))
        x, y = z["x_pos"], z["y_pos"]
        ses = {
            "subject": str(z["subject"]),
            "session": str(z["session"]),
            "duration_s": float(z["duration_s"]),
            "units": units,
            "x_pos": x,
            "y_pos": y,
        }
    if not (len(x) == len(y) == len(units) and np.isfinite(x).all() and np.isfinite(y).all()):
        raise ValueError(
            f"REFUSED: {Path(path).name} needs one finite x_pos and y_pos per unit "
            f"({len(units)} units, {len(x)} x, {len(y)} y)"
        )
    return ses


# distinct-from: prior_drift_harness.py, h01_partb_tangential.py, memory_diagnostic.py,
#   sleep_pruner_census.py, eligible_circuit_census.py -- those project or count brain units / fit
#   cell profiles; none bins recorded spike TIMES (seconds) onto a W-ms grid.
def bin_counts(units, duration_s, w_ms):
    """(n_bins, n_units) spike counts on a grid of `w_ms` bins covering [0, duration_s]."""
    n_bins = max(1, math.ceil(duration_s * 1000.0 / w_ms))
    out = np.zeros((n_bins, len(units)), dtype=np.float32)
    for u, t in enumerate(units):
        t = np.asarray(t)
        if t.size and t.min() < 0:
            raise ValueError(f"REFUSED: negative spike time {t.min()} in unit {u}")
        idx = np.minimum((t * 1000.0 / w_ms).astype(np.int64), n_bins - 1)
        out[:, u] = np.bincount(idx, minlength=n_bins)
    return out


def spatial_groups(x, y, g):
    """A4.1: each unit's spatial group from the session's Units-table positions (metadata, blind to activity).
    G = 2: x above the session median -> 1, else (the median included) 0. G = 4: that bit plus 2 x the same
    split on y."""
    if g not in G_GRID:
        raise ValueError(f"G must be one of {G_GRID}, got {g}")
    x, y = np.asarray(x, dtype=np.float64), np.asarray(y, dtype=np.float64)
    group = (x > np.median(x)).astype(np.int64)
    if g == 4:
        group += 2 * (y > np.median(y))
    return group


# distinct-from: polychronization.py, percept_surprise.py, affective_appraisal.py, tempotron.py -- those
#   encode a feature vector or a brain spike train by latency or rate; none maps recorded spike counts to
#   the bit code of which spatial groups fired in a bin.
def encode_states(counts, groups, g):
    """A4.1: a bin's state is the bit code of the groups holding at least 1 spike in it; 0 is silent. So G = 2
    gives at most 4 states and G = 4 at most 16."""
    member = np.zeros((counts.shape[1], g), dtype=np.float32)
    member[np.arange(len(groups)), groups] = 1.0
    fired = (counts @ member) > 0
    return (fired * (1 << np.arange(g))).sum(axis=1).tolist()


def runs_of(s):
    states, lens = [], []
    for x in s:
        if states and states[-1] == x:
            lens[-1] += 1
        else:
            states.append(x)
            lens.append(1)
    return states, lens


def block_bounds(n_runs):
    """A4.4: B = max(1, min(10, floor(R / 50))) contiguous blocks of near-equal run count, as the B + 1
    boundaries of `range(R)`."""
    b = max(1, min(MAX_BLOCKS, n_runs // RUNS_PER_BLOCK))
    return [n_runs * i // b for i in range(b + 1)]


# distinct-from: gesture_recognition.py, deep_stdp.py, executive_control.py -- none redraws the
#   states of a run-state sequence under a no-self-merge constraint.
def run_null(states, rng, bounds=None):
    """C2 + A4.4: one surrogate run-state sequence. Each run's state is drawn from the run-state distribution
    of its OWN block (`bounds`, default one block) with the previous surrogate run's state excluded
    (renormalized), also across a block boundary."""
    bounds = bounds or [0, len(states)]
    by_prev = {}
    out, prev = [], None
    for blk, (a, b) in enumerate(pairwise(bounds)):
        pop = Counter(states[a:b])
        for _ in range(b - a):
            if (blk, prev) not in by_prev:
                keys = [k for k in sorted(pop) if k != prev]
                if not keys:
                    raise ValueError("run null needs at least two distinct run states")
                by_prev[blk, prev] = (keys, list(accumulate(pop[k] for k in keys)))
            keys, cum = by_prev[blk, prev]
            prev = rng.choices(keys, cum_weights=cum)[0]
            out.append(prev)
    return out


def _mi(s):
    return mi_bits(s[:-1], s[1:])


def succession(s, subject, n_null=N_NULL, disclose_shuffle=False, read_only=False):
    """C3 + C4 on one bin-state sequence. A4.3: `E` is read on the RUN-state sequence r (consecutive equal bin
    states collapsed, so r has no self-transition and persistence is excluded by construction):
    E = mi_bits(r[:-1], r[1:]) minus the q95 of `n_null` block-local run-null surrogates (A4.4: B blocks,
    recorded as `B`; B = 1 leaves drift uncontrolled and is flagged `drift_uncontrolled`). `E` is NOT gated
    by readability: any consumer must test `readable` first, as `passed` does. `read_only` (A4.6.10, the
    VOID subjects) reports readability and draws no surrogate: `E` is None. `disclose_shuffle` adds W2's
    whole-sequence shuffle line (`shuffle_E`, over the BIN sequence) and is for final readings only (A4.6.9)."""
    s = list(s)
    states, _ = runs_of(s)
    bounds = block_bounds(len(states))
    pairs = len(set(zip(states[:-1], states[1:], strict=True)))
    out = {
        "n_bins": len(s),
        "n_runs": len(states),
        "B": len(bounds) - 1,
        "drift_uncontrolled": len(bounds) == 2,
        "n_states": len(set(s)),
        "n_pairs": pairs,
        "n_null": n_null,
        "min_runs": N_MIN_PER_CELL * pairs,
    }
    if out["n_states"] < 2 or len(states) < 3:
        return {
            **out,
            "readable": False,
            "refusal": "fewer than two states or three runs",
            "E": None,
            "passed": False,
        }
    readable = out["n_runs"] >= out["min_runs"]
    refusal = None if readable else f"R={out['n_runs']} < {N_MIN_PER_CELL} x {pairs} pairs"
    if read_only:
        return {**out, "readable": readable, "refusal": refusal, "E": None, "passed": False}
    mi = _mi(states)
    draws = [
        _mi(run_null(states, random.Random(f"og1.null:{subject}:{k}"), bounds))
        for k in range(n_null)
    ]
    floor = q95(draws)
    out.update(mi=mi, null_q95=floor, E=mi - floor, readable=readable, refusal=refusal)
    out["passed"] = readable and out["E"] > 0
    if disclose_shuffle:
        rng = random.Random(f"og1.shuffle:{subject}")
        sh = []
        for _ in range(n_null):
            t = s[:]
            rng.shuffle(t)
            sh.append(_mi(t))
        out["shuffle_q95"] = q95(sh)
        out["shuffle_E"] = _mi(s) - out["shuffle_q95"]
    return out


def session_states(session, w_ms, g):
    """The session's state sequence at (W, G), cached on the session dict: the dev grid, the chosen cell and the
    controls each ask for the same (session, W, G). An entry is reused only while the session still holds the
    very same units list and position arrays it was made from (replace them, never edit them in place)."""
    x, y, key = session["x_pos"], session["y_pos"], (w_ms, g)
    hit = session.get("_states", {}).get(key)
    if hit and hit[0] is session["units"] and hit[1] is x and hit[2] is y:
        return hit[3]
    counts = bin_counts(session["units"], session["duration_s"], w_ms)
    s = encode_states(counts, spatial_groups(x, y, g), g)
    session.setdefault("_states", {})[key] = (session["units"], x, y, s)
    return s


def subject_census(sessions, w_ms, g, n_null=N_NULL, read_only=False, disclose_shuffle=False):
    """C6's multi-session rule: E per session, the subject's E = median over readable sessions,
    unreadable sessions dropped and counted. No readable session = the subject is unreadable.
    `read_only` (a VOID subject, A4.6.10) reads readability only: no E is computed, the subject's `E` is None.
    `disclose_shuffle` adds W2's whole-sequence shuffle line to each session row: for the final readings only."""
    rows = []
    for ses in sessions:
        s = session_states(ses, w_ms, g)
        row = succession(
            s, ses["subject"], n_null, disclose_shuffle=disclose_shuffle, read_only=read_only
        )
        rows.append({"session": ses["session"], **row})
    readable = [r for r in rows if r["readable"]]
    return {
        "readable": bool(readable),
        "E": None if read_only or not readable else statistics.median(r["E"] for r in readable),
        "n_sessions": len(rows),
        "n_dropped": len(rows) - len(readable),
        "sessions": rows,
    }


def select_params(dev_sessions, n_null=N_NULL):
    """C5 + A4.2: `dev_sessions` is {subject: [session, ...]}. Returns the cell table and the chosen cell:
    the best dev-median E among cells readable on every dev subject, ties to the larger W then the smaller G.
    Chosen None (an INSTRUMENT REFUSAL, never a silent fallback) when no cell is readable on every dev
    subject."""
    table = []
    for w in W_GRID_MS:
        for g in G_GRID:
            per = {sub: subject_census(ses, w, g, n_null) for sub, ses in dev_sessions.items()}
            ok = all(p["readable"] for p in per.values())
            med = statistics.median(p["E"] for p in per.values()) if ok else None
            table.append(
                {"w_ms": w, "g": g, "all_readable": ok, "dev_median_E": med, "subjects": per}
            )
    cells = [c for c in table if c["all_readable"]]
    chosen = max(cells, key=lambda c: (c["dev_median_E"], c["w_ms"], -c["g"])) if cells else None
    return table, chosen


def verdict(held, void=()):
    """C6 + A3: `held` is {subject: subject_census result} for EVERY held-out subject (VOID ones included, so
    their readability is known); `void` the VOID subjects (A2.2). A subject is NON-INFORMATIVE if it is VOID or
    unreadable at the frozen (W, lam); 2 or more of them are an INSTRUMENT REFUSAL (one guard, the union).
    Otherwise PASS needs E > 0 on at least 3 subjects and a non-informative one counts as not passing. No E of
    a VOID subject is read. `drift_uncontrolled` lists the held-out sessions read at B = 1 (A4.4: drift is
    uncontrolled there, and the verdict says so)."""
    unreadable = [s for s, r in held.items() if not r["readable"]]
    non_informative = sorted(set(unreadable) | set(void))
    drift = sorted(
        f"{sub}:{row['session']}"
        for sub, r in held.items()
        for row in r.get("sessions", ())
        if row.get("drift_uncontrolled")
    )
    out = {
        "unreadable": unreadable,
        "void": list(void),
        "non_informative": non_informative,
        "drift_uncontrolled": drift,
    }
    if len(non_informative) > GUARD_MAX:
        return {"outcome": "INSTRUMENT_REFUSAL", "n_positive": None, **out}
    pos = [s for s, r in held.items() if s not in void and r["readable"] and r["E"] > 0]
    return {"outcome": "PASS" if len(pos) >= PASS_MIN else "FAIL", "n_positive": len(pos), **out}


def void_subjects(r2s, r3s):
    """A2.2: the held-out subjects with no NON-vacuous failing red among their R2/R3."""
    return [s for s in r2s if not any(c[s]["failed"] and not c[s]["vacuous"] for c in (r2s, r3s))]


def pc1(n_runs=PC1_RUNS, n_null=N_NULL, seed="og1.pc1"):
    """Positive control 1 (A4.5): W2's deterministic 3-bit successor map read at run level, `n_runs` runs."""
    s, state = [], 0
    for _ in range(n_runs):
        s.append(state)
        state = SUCCESSOR_3BIT[state]
    return succession(s, seed, n_null)


def pc2_stream(s):
    """A4.5: `s` with the real (state, length) coupling kept -- every run keeps its length and every SILENT run
    (code 0) stays in place -- and its non-silent run codes replaced, in order, by a deterministic cycle
    over the non-silent codes `s` actually shows (sorted)."""
    states, lens = runs_of(s)
    cycle = sorted(set(states) - {0})
    out, j = [], 0
    for x, n in zip(states, lens, strict=True):
        if x:
            x, j = cycle[j % len(cycle)], j + 1
        out.extend([x] * n)
    return out


def pc2(s, n_null=N_NULL, seed="og1.pc2"):
    """Positive control 2: `pc2_stream(s)` must PASS."""
    return succession(pc2_stream(s), seed, n_null)


def pack_label_streams(root=REPO):
    """The W2 3.1c live-pack label streams: the tracked packs' labels in frame order (no Brain)."""
    out = {}
    for name, prefix in PACK_SHA256.items():
        path = root / "models" / f"{name}_pack.npz"
        if not _sha256(path).startswith(prefix):
            raise ValueError(f"REFUSED: pack digest mismatch for {path.name}")
        with np.load(path, allow_pickle=False) as z:
            out[name] = [int(x) for x in z["labels"]]
    return out


def _red(res):
    """A2.2: a red FAILS iff it does not PASS; an unreadable red is also VACUOUS."""
    return {**res, "failed": not res["passed"], "vacuous": not res["readable"]}


def r1(streams, n_null=N_NULL):
    """Reachable red 1: SNDL's own packs must FAIL."""
    return {name: _red(succession(x, f"og1.r1:{name}", n_null)) for name, x in streams.items()}


def r2(s, subject, n_null=N_NULL):
    """Reachable red 2: ONE extra run-null draw (index `n_null`, set aside from the q95's 200) must FAIL."""
    states = runs_of(s)[0]
    draw = run_null(
        states, random.Random(f"og1.null:{subject}:{n_null}"), block_bounds(len(states))
    )
    return _red(succession(draw, subject, n_null))


def r3(session, w_ms, g, n_null=N_NULL):
    """Reachable red 3: a per-unit Poisson surrogate at each unit's mean rate on the real bin grid, with the
    units' real positions and the real (W, G), must FAIL."""
    counts = bin_counts(session["units"], session["duration_s"], w_ms)
    rate = counts.mean(axis=0)
    rng = np.random.default_rng(_seed(f"og1.poisson:{session['subject']}:{session['session']}"))
    fake = rng.poisson(np.broadcast_to(rate, counts.shape)).astype(np.float32)
    s = encode_states(fake, spatial_groups(session["x_pos"], session["y_pos"], g), g)
    return _red(succession(s, session["subject"], n_null))


def load_manifest(data_dir):
    """Stage 0's og1_sessions.json -> (kept sessions by subject, dropped duplicate entries, sha256 per listed
    npz). All files are hashed first, so a missing file fails before compute. REFUSED: a file whose own
    subject differs from the manifest's (it could cross the dev/held-out split), and a file name listed twice."""
    data_dir = Path(data_dir)
    entries = json.loads((data_dir / "og1_sessions.json").read_text(encoding="utf-8"))
    kept, dropped, digests = {}, [], {}
    for e in entries:
        name = Path(e["npz"]).name
        if name in digests:
            raise ValueError(f"REFUSED: manifest lists {name} twice")
        digests[name] = _sha256(data_dir / name)
        if e["duplicate_of"] is not None:
            dropped.append(e)
            continue
        ses = load_session(data_dir / name)
        if ses["subject"] != e["subject"]:
            raise ValueError(
                f"REFUSED: {name} holds subject {ses['subject']}, manifest says {e['subject']}"
            )
        kept.setdefault(e["subject"], []).append(ses)
    return kept, dropped, digests


# distinct-from: agency_monitor.py, recursive_tom.py, learn_daemon.py, prior_drift_harness._git_head,
#   h01_partb_tangential.provenance,
#   docs_only_battery._git, move_gate._git -- each runs a bare `git rev-parse HEAD` inline (or a private git
#   wrapper) and lets a failure raise; none is a shared helper, and none returns the 40-hex-or-"REFUSED"
#   contract this record needs from the Windows `git.exe`. P2 debt: a shared helper could replace all of them.
def git_head(root=REPO):
    """The checkout's HEAD sha via `git.exe rev-parse HEAD` (the Windows git the lanes use), or "REFUSED" when
    git is unavailable or answers anything but a 40-hex sha."""
    try:
        got = subprocess.run(
            ["git.exe", "rev-parse", "HEAD"], cwd=root, capture_output=True, text=True, timeout=30
        )
    except (OSError, subprocess.SubprocessError):
        return "REFUSED"
    head = got.stdout.strip()
    return head if got.returncode == 0 and re.fullmatch("[0-9a-f]{40}", head) else "REFUSED"


def campaign_preflight(data_dir, pin=None):
    """A4.7, before any compute: the session manifest covers every pinned asset (24 for real: the pin is
    `tools/og1_dandi_pin.json`) and every DEV and HELD_OUT subject, its splits equal this instrument's DEV
    and HELD_OUT, and the pack digests verify. A failure raises ValueError("REFUSED: ...")."""
    try:
        entries = json.loads((Path(data_dir) / "og1_sessions.json").read_text(encoding="utf-8"))
    except OSError as e:
        raise ValueError(f"REFUSED: cannot read og1_sessions.json under {data_dir}: {e}") from None
    pinned = [artifact_name(a) for a in pin_assets(pin)]
    listed = {Path(e["npz"]).name for e in entries}
    if missing := sorted(set(pinned) - listed):
        raise ValueError(
            f"REFUSED: the manifest lacks {len(missing)} of {len(pinned)} pinned assets: {missing[:3]}"
        )
    subjects = {e["subject"] for e in entries}
    if absent := sorted((set(DEV) | set(HELD_OUT)) - subjects):
        raise ValueError(f"REFUSED: the manifest covers no session of {absent}")
    split = {}
    for e in entries:
        split.setdefault(e.get("split"), set()).add(e["subject"])
    if split != {"dev": set(DEV), "held-out": set(HELD_OUT)}:
        raise ValueError(f"REFUSED: manifest splits {split} differ from DEV / HELD_OUT")
    pack_label_streams()


# distinct-from: h01_partb_tangential.provenance -- that hashes LF-normalised harness files for the H01
#   ledger; this hashes the four named modules, the manifest and every npz byte-for-byte (A4.7).
def _provenance(data_dir, digests=None):
    return {
        "module_sha256": _sha256(__file__),
        "modules": {m: _sha256(SRC / m) for m in MODULES},
        "manifest_sha256": _sha256(Path(data_dir) / "og1_sessions.json"),
        **({"inputs": digests} if digests is not None else {}),
    }


def _header(data_dir, invocation):
    return {
        "frozen": FREEZE,
        "amendments": AMENDMENTS,
        "git_head": git_head(),
        "data_dir": str(data_dir),
        "invocation": invocation,
    }


def _write_record(path, record):
    write_exclusive(path, json.dumps(record, indent=1, default=float))  # never truncates (run once)


def campaign(data_dir, record_path, pin=None, n_null=N_NULL):
    """A4.7: refuse a `/mnt/` path (the venv is a Windows interpreter: it would silently resolve to
    D:\\mnt\\...) and an existing record path (run once; `safe_output`, then an exclusive write), then
    preflight, then `run_campaign`. A preflight refusal, or a `REFUSED` data-contract error raised while the
    sessions load, is itself WRITTEN as the record and returns 2."""
    if any(str(p).replace("\\", "/").startswith("/mnt/") for p in (data_dir, record_path)):
        print(
            "REFUSED: pass Windows-form paths (a /mnt/ path resolves to D:\\mnt\\...)",
            file=sys.stderr,
        )
        return 2
    try:
        safe_output(record_path)
    except OutputRefused as e:
        print(f"REFUSED: {e}", file=sys.stderr)
        return 2
    invocation = {"data_dir": str(data_dir), "record_path": str(record_path)}

    def refuse(e):
        why = str(e) if str(e).startswith("REFUSED") else f"REFUSED: {type(e).__name__}: {e}"
        record = {
            **_header(data_dir, invocation),
            "verdict": {"outcome": "CAMPAIGN_REFUSED", "why": why},
        }
        _write_record(record_path, record)
        print(why, file=sys.stderr)
        return 2

    try:
        campaign_preflight(data_dir, pin)
    except (ValueError, OSError, KeyError, TypeError) as e:
        return refuse(e)
    try:
        run_campaign(data_dir, record_path, n_null, invocation)
    except (
        ValueError
    ) as e:  # a data-contract refusal raised while loading (load_session, load_manifest)
        if not str(e).startswith("REFUSED"):
            raise
        return refuse(e)
    return 0


def run_campaign(data_dir, out_path, n_null=N_NULL, invocation=None):
    """C7: ONE record JSON. Order: dev grid -> chosen cell -> controls -> held-out census. The held-out
    census is NOT run when the harness is BLIND (PC1/PC2/R1 or the R2/R3 3-of-4 bar fails) or when 2 or
    more subjects are VOID (A2.2); VOID subjects are censused only for readability (A3), never for E. Only
    manifest entries with `duplicate_of` null are run (A1.2). R2/R3 use each held-out subject's first kept
    session. The pack digests are checked before any compute; `wall_time_s` is recorded.
    NEVER call this on real data from a lane."""
    start = time.monotonic()
    sessions, dropped, digests = load_manifest(data_dir)
    streams = pack_label_streams()
    dev = {s: sessions[s] for s in DEV}
    held_sessions = {s: sessions[s] for s in HELD_OUT}
    table, cell = select_params(dev, n_null)
    record = {
        **_header(data_dir, invocation),
        "n_null": n_null,
        "dropped_duplicates": [
            {k: e[k] for k in ("npz", "subject", "session", "duplicate_of")} for e in dropped
        ],
        "n_dropped_duplicates": len(dropped),
        "provenance": _provenance(data_dir, digests),
        "grid": table,
    }
    if cell is None:
        record["verdict"] = {
            "outcome": "INSTRUMENT_REFUSAL",
            "why": "no cell readable on all dev subjects",
        }
    else:
        w, g = cell["w_ms"], cell["g"]
        record["chosen"] = {"w_ms": w, "g": g, "dev_median_E": cell["dev_median_E"]}
        readable_dev = [
            (row["n_runs"], x)
            for sub, ses in dev.items()
            for x, row in zip(ses, cell["subjects"][sub]["sessions"], strict=True)
            if row["readable"]
        ]
        pc2_session = max(readable_dev, key=itemgetter(0))[1]
        ctl = {"r2": {}, "r3": {}}
        for sub, ses in held_sessions.items():
            s = session_states(ses[0], w, g)
            ctl["r2"][sub] = r2(s, sub, n_null)
            ctl["r3"][sub] = r3(ses[0], w, g, n_null)
        ctl["pc1"] = pc1(n_null=n_null)
        ctl["pc2"] = pc2(session_states(pc2_session, w, g), n_null=n_null)
        ctl["r1"] = r1(streams, n_null)
        blind = (
            not ctl["pc1"]["passed"]
            or not ctl["pc2"]["passed"]
            or any(not v["vacuous"] and not v["failed"] for v in ctl["r1"].values())
            or sum(v["failed"] for v in ctl["r2"].values()) < CONTROL_FAIL_MIN
            or sum(v["failed"] for v in ctl["r3"].values()) < CONTROL_FAIL_MIN
            or not any(v["failed"] and not v["vacuous"] for v in ctl["r3"].values())
        )
        void = void_subjects(ctl["r2"], ctl["r3"])
        record.update(controls=ctl, controls_green=not blind, void_subjects=void)
        if blind:
            record["verdict"] = {"outcome": "VOID_BLIND"}
        elif len(void) > GUARD_MAX:
            record["verdict"] = verdict({}, void)
        else:
            record["heldout"] = {
                s: subject_census(
                    x, w, g, n_null, read_only=s in void, disclose_shuffle=s not in void
                )
                for s, x in held_sessions.items()
            }
            record["verdict"] = verdict(record["heldout"], void)
    record["B_R"] = _runs_per_session(cell, record.get("heldout"))
    record["wall_time_s"] = time.monotonic() - start
    _write_record(out_path, record)
    return record


def _runs_per_session(cell, heldout):
    """B and the run count R of every session the census read, at the chosen cell (A4.7)."""
    subjects = {**(cell["subjects"] if cell else {}), **(heldout or {})}
    return {
        sub: [{"session": r["session"], "B": r["B"], "n_runs": r["n_runs"]} for r in c["sessions"]]
        for sub, c in subjects.items()
    }


def persistence_only(rng, n_runs=60, n_states=8, lens=(6, 9, 12, 16, 20)):
    """Persistence with no succession: drawn by the run null's own process, so its E should not clear the
    run-null floor."""
    s, prev = [], None
    for _ in range(n_runs):
        prev = rng.choice([k for k in range(n_states) if k != prev])
        s.extend([prev] * rng.choice(lens))
    return s


def _selfcheck():
    """Constructed reds on SYNTHETIC streams only; needs no download and no Brain (B8, C9). A persistence-only
    stream (the run null's own process: states drawn independently, no repeat, long dwells) must FAIL the
    run-level null while the whole-sequence shuffle is fooled by it; PC1 must PASS; the readability refusal,
    the transfer guard and the A3 union guard (one case with two VOID subjects, one with a VOID plus an
    unreadable subject) must each fire. A mutant that swaps the null for a whole-sequence shuffle lets the
    persistence-only stream PASS and reds the first of these."""
    p1 = pc1(n_runs=120, n_null=40)
    assert p1["passed"], f"PC1 must PASS: {p1}"
    stream = persistence_only(random.Random("og1.selfcheck"), n_runs=300, n_states=4)
    res = succession(stream, "selfcheck", 40, disclose_shuffle=True)
    print(f"persistence-only: E={res['E']:.4f} shuffle_E={res['shuffle_E']:.4f}")
    assert res["readable"] and not res["passed"], f"persistence alone must FAIL the run null: {res}"
    assert res["shuffle_E"] > 0, (
        "the shuffle null must be fooled by persistence (that is the point)"
    )
    few = succession([0] * 5 + [1] * 5 + [2] * 5 + [0] * 5 + [2] * 5 + [1] * 5, "selfcheck", 40)
    assert not few["readable"], "readability must refuse below the bar"
    cell = {"readable": False, "E": None}
    ok = {"readable": True, "E": 1.0}
    got = verdict({"a": cell, "b": cell, "c": ok, "d": ok})
    assert got["outcome"] == "INSTRUMENT_REFUSAL", "the transfer guard must fire"
    got = verdict({"a": ok, "b": ok, "c": ok, "d": ok}, void=["a", "b"])
    assert got["outcome"] == "INSTRUMENT_REFUSAL", "two VOID subjects must refuse"
    got = verdict({"a": ok, "b": cell, "c": ok, "d": ok}, void=["a"])
    assert got["outcome"] == "INSTRUMENT_REFUSAL", (
        "a VOID and an unreadable subject (the union) must refuse"
    )
    print(
        "og1_succession self-check: persistence-only FAIL, PC1 pass, readability refuse, "
        "transfer guard fire, VOID refuse, union refuse"
    )
    return 0


USAGE = (
    "usage: python -m snn_data_lake.instruments.og1_succession"
    "  (self-check)  |  --campaign <data_dir> <record_path>"
)


def main(argv=None):
    """No argument: the self-check. `--campaign <data_dir> <record_path>`: the one-shot campaign (A4.7), whose
    path and run-once refusals live in `campaign`. Any other argv is refused (rc 2)."""
    argv = sys.argv[1:] if argv is None else list(argv)
    if not argv:
        return _selfcheck()
    if len(argv) != 3 or argv[0] != "--campaign":
        print(USAGE, file=sys.stderr)
        return 2
    data_dir, record_path = argv[1], argv[2]
    return campaign(data_dir, record_path)


if __name__ == "__main__":
    sys.exit(main())
