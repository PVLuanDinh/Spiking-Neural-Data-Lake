# distinct-from: instruments/carried_state_campaign.py::_pool_invariance -- G1(c) 2.6's Settled invariance over shuffled fixture replays; this feeds the CI-IN drive to v26's arms and impulse pairs
# distinct-from: instruments/pool_ir.py -- the harness-built delay-line CONTROLS on KernelTick; this is the measurement on the brain's own pool (it reuses pool_ir's trace rule, P2)
# distinct-from: reservoir/recurrent_pool.py::pool_noise_red -- kicks one Carried pool with noise; no impulse frame, no lag curve, no encoder
"""G1C-NEW on the brain's own pool: the arms, POOL-IR and ENCODER-IR (PREREG-NEW v26, frozen sha256 555fe10d...20e8).

Sections 0a, 1b, 4 and 6 as re-pinned by 0a. The pool is the brain's (`engine.brain.make_reservoir`, D14's tuned LSM,
live pin (T_in, lambda) = (1, 0.9)); the drive of a frame is u = EncoderInput.apply(frame), computed ONCE per
recording from a reset encoder (0a item 3), and "zero drive" is u = 0 at the pool. Every arm starts each recording
from the zero pool state (a fresh pool); Carried never resets, Settled resets before every percept (64 uncounted
settle ticks, then T_in counted). The trace rule (0.02 cut, 80% of impulses, consecutive L_IR) is pool_ir's.

Pool seed: a brain seed (default 0, the canonical make_brain seed); which seed runs is an A-section pin.
"""

import copy

import numpy as np

from snn_data_lake.engine.brain import make_reservoir, reservoir_recording_seed
from snn_data_lake.instruments import ci_in_readout as cr
from snn_data_lake.instruments.g5_readout_cells import PD_POOL_CONFIG
from snn_data_lake.instruments.pool_ir import FRAMES, l_ir, present_lags, trace_lags
from snn_data_lake.reservoir.recurrent_pool import N_IN, drive, make_pool

PIN = (1, 0.9)  # (T_in, lambda), v26 0a item 1
POOL_SEED = 0
RECORDING_FRAMES = 100
# 0a item 3: the last 33 frames of one recording + all 100 of the next = 133 ticks
WARM_TAIL, WARM_FULL = 33, 100
CHANNELS, PLANT_SPIKES = 700, 20  # C (0a item 2) and the spikes per synthetic frame (section 5)
SHUFFLE_TAG, SHUFFLES = (
    303,
    4,
)  # D_shuf's frame shuffles (section 1b): SeedSequence([303, file_index, k])


def _pinned(pool):
    if (pool.t_in, pool.lam) != PIN:
        raise ValueError(
            f"REFUSED: pool pin {(pool.t_in, pool.lam)}, v26 is registered for {PIN} only"
        )
    return pool


def make_arm(form, seed=POOL_SEED, *, window=0):
    """A zero-state pool for one recording. carried = the brain's own reservoir; settled = the same
    network (same config and recording seed, so the same W_in and recurrent table) in form "settled";
    norec = carried with every recurrent weight zeroed (section 4 (ii), attribution only)."""
    if form == "settled":
        pool = make_pool(
            "lsm", PD_POOL_CONFIG, reservoir_recording_seed(seed), "settled", window=window
        )
    elif form in ("carried", "norec"):
        pool = (
            make_reservoir(seed)
            if window == 0
            else make_pool(
                "lsm", PD_POOL_CONFIG, reservoir_recording_seed(seed), "carried", window=window
            )
        )
        if form == "norec":
            pool.lesion()
    else:
        raise ValueError(f"REFUSED: unknown arm {form!r}")
    return _pinned(pool)


def drive_sequence(encoder_input, frames):
    """u for one recording: the encoder reset at its start, then one apply per frame (0a item 3)."""
    encoder_input.reset()
    return np.array([encoder_input.apply(f) for f in frames], dtype=np.float64)


def arm_features(u, form, seed=POOL_SEED, *, window=0):
    """phi_t = the pool's percept_drive after frame t (mean fired mask over T_in ticks), t = 0..len(u)-1."""
    pool = make_arm(form, seed, window=window)
    return np.array([pool.percept(x) for x in u])


def refuse_identical_arms(carried, settled):
    """Section 6 red (i): identical arms make the contrast vacuous; the run REFUSES."""
    if np.array_equal(carried, settled):
        raise ValueError(
            "REFUSED: Settled features equal Carried features (the arms are identical)"
        )
    return True


def settled_row_independent(u, i, seed=POOL_SEED):
    """Section 6 red (ii)'s independent derivation of Settled row i: a fresh zero pool, S_SETTLE
    uncounted ticks then T_in counted ticks on percept i ONLY, through step() (not percept_drive)."""
    pool = make_arm("carried", seed)
    x = drive(pool.w_in, u[i])
    for _ in range(pool.s_settle):
        pool.step(x)
    return sum(pool.step(x) for _ in range(pool.t_in)) / pool.t_in


def warm_sequence(u_tail_rec, u_full_rec):
    """0a item 3's 133-frame warm-up: the last 33 u of one borrowed recording, then all 100 of a second
    (each u from its own reset-encoder run, which the caller supplies)."""
    if len(u_tail_rec) < WARM_TAIL or len(u_full_rec) != WARM_FULL:
        raise ValueError("REFUSED: a warm-up needs >= 33 frames then exactly 100")
    return np.concatenate([u_tail_rec[-WARM_TAIL:], u_full_rec])


def impulse_frame(u):
    """0a item 3: the first k with u_k not all-zero; None excludes the recording."""
    nz = np.flatnonzero(np.any(u != 0.0, axis=1))
    return int(nz[0]) if nz.size else None


def impulse_pair(u, k, *, driven, warm=None, seed=POOL_SEED, form="carried", impulse=None):
    """One POOL-IR impulse on the real pool. Zero start (warm=None): frames 0..k-1 are NOT fed and the
    impulse u_k reaches a zero pool. Warmed: the warm-up, then frames 0..k-1, then the impulse. The BASE
    pool gets u = 0 at the impulse frame; then FRAMES frames of zero drive, or (driven) the SAME u of the
    frames after k (zero once the recording ends). `impulse` overrides u_k (the no-impulse twin passes 0).
    Returns d (FRAMES+1,) over the frame outputs and the per-lag count of units whose membrane differs."""
    base = make_arm(form, seed)
    if warm is not None:
        for x in np.concatenate([warm, u[:k]]) if k else warm:
            base.percept(x)
    imp = copy.deepcopy(base)  # identical state, one frame-pulse apart from here
    zero = np.zeros(N_IN)
    outs_i, outs_b, v_diff = (
        [imp.percept(u[k] if impulse is None else impulse)],
        [base.percept(zero)],
        [],
    )
    v_diff.append(int(np.count_nonzero(imp.v != base.v)))
    for lag in range(1, FRAMES + 1):
        x = u[k + lag] if driven and k + lag < len(u) else zero
        outs_i.append(imp.percept(x))
        outs_b.append(base.percept(x))
        v_diff.append(int(np.count_nonzero(imp.v != base.v)))
    d = (np.array(outs_i) != np.array(outs_b)).mean(axis=1)
    return d, v_diff


def reading(per_impulse_d):
    """pool_ir's rule over R impulse curves: present lags, L_IR and the per-lag spread."""
    per = [trace_lags(d) for d in per_impulse_d]
    lags = present_lags(per)
    spread = {lag: sum(lag in p for p in per) for lag in range(1, FRAMES + 1)}
    return {"lags": lags, "l_ir": l_ir(lags), "spread": {k: v for k, v in spread.items() if v}}


def encoder_ir(encoder_input, frames, k):
    """0a item 7: two encoder copies from the state after frames 0..k-1; one gets frame k, the other the
    normalised-zero input (the raw MEAN frame, x_n = 0); then both get x_n = 0 for FRAMES frames. d_enc(L)
    = fraction of the 64 outputs that differ at lag L (context only, reported beside L_IR_eff)."""
    encoder_input.reset()
    for f in frames[:k]:
        encoder_input.apply(f)
    other = copy.deepcopy(encoder_input)
    mean = list(encoder_input.mean)
    a, b = [encoder_input.apply(frames[k])], [other.apply(mean)]
    for _ in range(FRAMES):
        a.append(encoder_input.apply(mean))
        b.append(other.apply(mean))
    return (np.array(a) != np.array(b)).mean(axis=1)


def synthetic_recording(tag, i, lag=None, channels=CHANNELS):
    """Section 5's synthetic recording from SeedSequence([tag, i]) in section 1b's draw order: all categories
    first (iid uniform, or the plant: the first `lag` uniform then c_t = (c_{t-lag} + 1) mod 20), then each
    frame's spikes in frame order, min(20, group size) channels of group c_t without replacement.
    Returns (categories, frames [100, channels])."""
    rng = np.random.default_rng(np.random.SeedSequence([tag, i]))
    cats = [int(c) for c in rng.integers(0, 20, size=RECORDING_FRAMES if lag is None else lag)]
    for t in range(len(cats), RECORDING_FRAMES):
        cats.append((cats[t - lag] + 1) % 20)
    size = channels // cr.GROUPS
    frames = np.zeros((RECORDING_FRAMES, channels))
    for t, c in enumerate(cats):
        group = np.arange(c * size, channels if c == cr.GROUPS - 1 else (c + 1) * size)
        frames[t, rng.choice(group, size=min(PLANT_SPIKES, len(group)), replace=False)] = 1.0
    return cats, frames


def shuffle_perm(file_index, k, tag=SHUFFLE_TAG):
    """The k-th within-recording frame shuffle (section 1b): whole frames move, categories are recomputed."""
    return np.random.default_rng(np.random.SeedSequence([tag, file_index, k])).permutation(
        RECORDING_FRAMES
    )


def arm_d(frames, encoder_input, seed=POOL_SEED, *, look_ahead=False):
    """D for one recording: accuracy(Carried) - accuracy(Settled) through a fresh section 1b readout per arm,
    categories from the frames, one precomputed drive u shared by both arms. look_ahead=True is the
    PLANTED leak of section 4 (the Carried row after frame t+1 stands in for the row after frame t, so the
    Carried path sees the target frame); it exists only to prove dependency-removed red (a) can fire."""
    cats = [cr.frame_category(f) for f in frames]
    u = drive_sequence(encoder_input, frames)
    carried, settled = arm_features(u, "carried", seed), arm_features(u, "settled", seed)
    if look_ahead:
        carried = np.vstack([carried[1:], carried[-1:]])
    return cr.frame_accuracy(carried, cats) - cr.frame_accuracy(settled, cats)


def gate2_t(
    tag, encoder_input, *, lag=None, seed=POOL_SEED, n=cr.GATE2_RECORDINGS, look_ahead=False
):
    """Section 5's reading on synthetic recordings 1..n of `tag`: the paired one-sided t of D and the Ds."""
    ds = [
        arm_d(synthetic_recording(tag, i, lag)[1], encoder_input, seed, look_ahead=look_ahead)
        for i in range(1, n + 1)
    ]
    return cr.paired_t(ds), ds


def oracle_look_ahead_t(tag, n=cr.GATE2_RECORDINGS):
    """Section 4's planted look-ahead case, oracle leg: features that see c_t itself against e1 (must MET)."""
    diffs = []
    for i in range(1, n + 1):
        cats = synthetic_recording(tag, i)[0]
        leak = np.array([cr._onehot(cats[min(t + 1, len(cats) - 1)]) for t in range(len(cats))])
        diffs.append(cr.frame_accuracy(leak, cats) - cr.frame_accuracy(cr.e1_feats(cats), cats))
    return cr.paired_t(diffs)


READABLE_TAG = 9003  # test-only TAG of FINDING-LOOKAHEAD-1202's localisation run


def readable_drive(cats, n_in=N_IN):
    """v27 B2.1's category-readable drive (rebuilt 2026-12-06; the Dec 2 drawing code was not kept): category c of
    1b's 21 sets block c of 21 contiguous blocks of n_in elements (n_in // 21 each, the remainder to the last) to 1.0,
    everything else 0. No RNG, so nothing is drawn or picked; at 64 and 700 wide the mean square (3/64, 33/700, about
    0.047) is r5's input law target (1.73^2 / 64)."""
    if n_in < cr.CATEGORIES:
        raise ValueError(f"REFUSED: n_in {n_in} < {cr.CATEGORIES} categories")
    size = n_in // cr.CATEGORIES
    u = np.zeros((len(cats), n_in))
    for t, c in enumerate(cats):
        u[t, c * size : n_in if c == cr.CATEGORIES - 1 else (c + 1) * size] = 1.0
    return u


def readable_d(cats, seed=POOL_SEED, *, look_ahead=False):
    """arm_d with the input map's output replaced by readable_drive (same arms, shift, readout)."""
    u = readable_drive(cats)
    carried, settled = arm_features(u, "carried", seed), arm_features(u, "settled", seed)
    if look_ahead:
        carried = np.vstack([carried[1:], carried[-1:]])
    return cr.frame_accuracy(carried, cats) - cr.frame_accuracy(settled, cats)


def readable_t(*, look_ahead, n=cr.GATE2_RECORDINGS, tag=READABLE_TAG, seed=POOL_SEED):
    """v27 B2.1's positive control on synthetic recordings 1..n of the test-only TAG: (paired t, Ds)."""
    ds = [
        readable_d(synthetic_recording(tag, i)[0], seed, look_ahead=look_ahead)
        for i in range(1, n + 1)
    ]
    return cr.paired_t(ds), ds


def main() -> int:
    """Self-check on synthetic drive (never a CI-IN recording): the pin, red (i) and (ii), the no-impulse
    twin and the leak-only zero-drive reading."""
    rng = np.random.default_rng(
        np.random.SeedSequence([9001, 1, 1])
    )  # test-only TAG, no registered use
    u = np.clip(rng.random((RECORDING_FRAMES, N_IN)) - 0.6, 0.0, 1.0)
    carried = arm_features(u, "carried")
    assert refuse_identical_arms(carried, arm_features(u, "settled"))
    try:
        refuse_identical_arms(carried, arm_features(u, "settled", window=256))
        raise AssertionError("red (i) did not fire: window 256 Settled was accepted")
    except ValueError as err:
        assert "REFUSED" in str(err)
    assert np.array_equal(arm_features(u[:3], "settled")[2], settled_row_independent(u, 2))
    k = impulse_frame(u)
    twin, _ = impulse_pair(u, k, driven=True, impulse=np.zeros(N_IN))
    assert float(twin.max()) == 0.0
    leak, _ = impulse_pair(u, k, driven=False, form="norec")
    assert leak[0] > 0 and float(leak[1:].max()) == 0.0
    print("g1c_real_pool: pin, red (i), red (ii), no-impulse twin and leak-only zero-drive OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
