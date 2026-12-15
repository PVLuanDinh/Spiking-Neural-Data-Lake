# distinct-from: instruments/ci1_stream.py -- pure stream definitions; this drives a brain through one task with them
# distinct-from: instruments/ci1_arms.py -- the arm table; this builds and runs the brain the table describes
"""CI1's per-task driver (CI1 PREREG v6, frozen sha256 1ee6d48e...d408; s3, s4, 0b items 1, 2b, 2c, 8c).

run_task(...) is ONE task of ONE arm of ONE seed, on the caller's NORD_HOME (one home per seed and arm, reopened per
task in a NEW process by the caller; this function builds and closes one brain):
  1. task 1 fits the PROJ front end (ci1_stream.fit_front_end, ONE pass over task 1's recordings before its first wake
     tick); later tasks pass input_map=None and the brain adopts the lake's record (a different map is refused);
  2. the brain is built from ci1_arms.brain_kwargs (class_vocab 20, the arm's grower_kwargs);
  3. recordings are fed one frame per wake tick through percept_source; at every recording's first frame the driver
     calls break_chain() THEN set_class_target(label) (the order matters: break_chain clears the target, F4);
  4. arm R interleaves its replay store (raw frames of past-class recordings, M per class, reservoir-sampled from
     earlier tasks) under set_percept_origin("replay"): one replayed recording after every live one, the task's total
     recording count held at E's (s4 "same total training steps per task as E": the live list is truncated to make
     room) [builder's reading, owed to the A-section];
  5. after the last recording the driver keeps ticking (no feed) until at least one refit has followed;
  6. eval is the LAST phase (ci1_eval.accuracy over the dev recordings); the ledger is checked for the task.
"""

import os
import random

from snn_data_lake.instruments import ci1_arms, ci1_eval, ci1_stream
from snn_data_lake.instruments.ci1_ledger import Ledger

M_PER_CLASS = 20
MAX_IDLE_TICKS = 4000
GRADIENT_CLAIM = {
    "update_replay_store": (
        "NOT_A_RULE",
        "reservoir-samples M stored recordings per class into the replay buffer; moves no weight and takes no "
        "gradient (the word 'update' names the buffer, not a learning step)",
    ),
}


class _Feed:
    """percept_source: one frame per call; opens each recording with break_chain then set_class_target."""

    def __init__(self, items, frames_of):
        self.items, self.frames_of = list(items), frames_of  # [(recording, label, origin)]
        self.brain, self.queue, self.done, self.fed, self.opened = None, [], False, 0, 0
        self.label, self.current, self.on_done = None, None, None

    def __call__(self):
        if not self.queue:
            if not self.items:
                if not self.done and self.on_done is not None:
                    self.on_done()  # "keeps ticking without feeding" (s3.5): the grower sees no idle frame
                self.done = True
                return [0.0] * ci1_arms.LEARNER_DIM
            rec, label, origin = self.items.pop(0)
            self.brain.break_chain()
            self.opened += 1
            self.brain.set_class_target(int(label))
            self.brain.set_percept_origin(origin)
            self.label = int(label)
            self.queue = [list(map(float, f)) for f in self.frames_of(rec)]
        self.fed += 1
        self.current = self.queue.pop(0)
        return self.current


def _balanced(items, n, rng):
    """n items drawn class-balanced (round-robin over classes, each class's order shuffled by rng), order kept stable."""
    by = {}
    for it in items:
        by.setdefault(it[1], []).append(it)
    for c in sorted(by):
        rng.shuffle(by[c])
    out, k = [], 0
    while len(out) < n and any(by.values()):
        c = sorted(by)[k % len(by)]
        if by[c]:
            out.append(by[c].pop())
        k += 1
    return out


def schedule(arm, live, labels, replay_store, seed=0, t=0):
    """[(recording, label, origin)] for one task. Arm R (A-section J2, s4 "same total training steps per task as E"):
    n_replay = min(len(store), len(live) // 2) replays drawn class-balanced and seeded from the store; the live list is
    cut class-balanced (seeded) to len(live) - n_replay; one replay follows each live recording. Every other arm: live."""
    live = [(int(r), int(labels[r]), "live") for r in live]
    if arm not in ("R", "E_LEAK") or not replay_store:
        return live
    rng = random.Random(f"ci1_schedule:{seed}:{t}")
    origin = (
        "live" if arm == "E_LEAK" else "replay"
    )  # case 2.5: the SAME store, presented as live (the leak)
    store = [(key, int(label), origin) for key, label in replay_store]
    n_replay = min(len(store), len(live) // 2)
    replay = _balanced(store, n_replay, rng)
    kept = _balanced(live, len(live) - n_replay, rng)
    order = {id(it): i for i, it in enumerate(live)}
    kept.sort(
        key=lambda it: order[id(it)]
    )  # keep the stream's seeded order among the kept live recordings
    out = []
    for i, item in enumerate(kept):
        out.append(item)
        if i < len(replay):
            out.append(replay[i])
    return out


REPLAY_STATE = "ci1_replay_store.json"


def update_replay_store(store, task_recordings, labels, seed, t, frames_of=None, m=M_PER_CLASS):
    """Reservoir-sample M recordings per class of task t and append them to the store (deterministic per seed and
    task). With frames_of, each entry is {'label', 'frames': [v1-packed frame, ...]} (the raw 700-wide stretch frames,
    0b 8c(ii)); without it, the recording id (self-check only)."""
    from snn_data_lake.growth.neurogenesis_engine import pack_percept

    rng = random.Random(f"ci1_replay:{seed}:{t}")
    by_class = {}
    for r in task_recordings:
        by_class.setdefault(int(labels[r]), []).append(int(r))
    out = list(store)
    for c in sorted(by_class):
        for r in rng.sample(by_class[c], min(m, len(by_class[c]))):
            out.append(
                r
                if frames_of is None
                else {"label": c, "frames": [pack_percept(f) for f in frames_of(r)]}
            )
    return out


def _model_sha(model):
    """sha256 over the grower model's W, b and beta bytes (None without a fitted model): 2b's fine check."""
    import hashlib

    if model is None or model.W is None or model.beta is None:
        return None
    h = hashlib.sha256()
    for t in (model.W, model.b, model.beta):
        h.update(t.detach().cpu().numpy().astype("<f4").tobytes())
    return h.hexdigest()


class TickCounter:
    """CALIBRATION-EXPECTED 2.11: counts `KernelTick.tick` calls by CODE OBJECT (sys.monitoring PY_START, every
    thread), independent of the pool's own `tick_index`. Probe B proves the filter matches the code object."""

    TOOL = 4  # sys.monitoring ids 0-2 and 5 are named (debugger, coverage, profiler, optimizer); 4 is free

    def __init__(self):
        from snn_data_lake.reservoir.kernel_tick import KernelTick

        self.code, self.n, self.active = KernelTick.tick.__code__, 0, False

    def _hit(self, code, offset):
        self.n += 1

    def __enter__(self):
        import sys

        mon = sys.monitoring
        mon.use_tool_id(self.TOOL, "ci1_reach")
        mon.register_callback(self.TOOL, mon.events.PY_START, self._hit)
        mon.set_local_events(self.TOOL, self.code, mon.events.PY_START)
        self.active = True
        return self

    def __exit__(self, *exc):
        import sys

        if not self.active:
            return False
        self.active = False
        mon = sys.monitoring
        mon.set_local_events(self.TOOL, self.code, 0)
        mon.register_callback(self.TOOL, mon.events.PY_START, None)
        mon.free_tool_id(self.TOOL)
        return False


def planted_tick_b():
    """2.11 planted direct call B: ONE tick on a separate 1-unit throwaway KernelTick, never in the pool's tick_index."""
    import numpy as np

    from snn_data_lake.reservoir.kernel_state import KernelState
    from snn_data_lake.reservoir.kernel_tick import KernelTick, Synapses

    one = np.zeros(1, dtype=np.int64)
    syn = Synapses(one, one, np.zeros(1), one + 1, 1, 1, 12)
    KernelTick(KernelState([("probe_b", 1)]), syn, decay=0.9, v_reset=0.0, refrac_ticks=2).tick()


def _distinct_units(model):
    """Distinct grown units: unique rows of (W | b) by bytes. The frozen grower re-seeds NGSNN with the same seed at every
    refit, so a byte-identical unit can be admitted twice; calibration reports this beside the raw count."""
    import numpy as np

    if model is None or model.W is None:
        return 0
    W = np.asarray(model.W.detach().cpu() if hasattr(model.W, "detach") else model.W, np.float64)
    b = np.asarray(
        model.b.detach().cpu() if hasattr(model.b, "detach") else model.b, np.float64
    ).reshape(len(W), -1)
    return len({row.tobytes() for row in np.hstack([W, b])})


def past_columns(model, seed, t, rows=None):
    """sha256 of beta's columns for the classes of tasks < t that the model has (2.14a/c, 3.7); None without a model.

    rows: hash only the first rows units (the units that existed at the reopen), so a grown unit is not read as drift.
    `+ 0.0` maps -0.0 to 0.0: the freeze restores a value-equal column whose zero sign can flip (measured, seed 741_001).
    """
    import hashlib

    import numpy as np

    if model is None or getattr(model, "beta", None) is None or t < 2:
        return None
    beta = np.asarray(
        model.beta.detach().cpu() if hasattr(model.beta, "detach") else model.beta, np.float64
    )
    past = sorted(
        c for k in range(1, t) for c in ci1_stream.task_classes(seed, k) if c < beta.shape[1]
    )
    return (
        hashlib.sha256(np.ascontiguousarray(beta[:rows, past] + 0.0).tobytes()).hexdigest()
        if past
        else None
    )


def drop_growth_records(src_home):
    """Plant 3.5 / R-P1: copy the cell home into a FRESH scratch dir (tempfile.mkdtemp, made here, so the
    rewrite can only ever reach that copy, never a caller-chosen path or the live home) and drop every
    grower/readout lake record (_T_GROWTH and _T_GROWTH_DELTA; the readout state rides inside the growth blob)
    from the copy through BinLog.rewrite. The source home is never touched. Returns (scratch_home, dropped) and
    refuses 0 (a plant that drops nothing is blind by construction). The caller removes scratch_home; a crash
    between the copy and that removal can leave the scratch dir behind (it holds a copy, never the source).
    REFUSED (LiveHomeRefused): a src_home that is, contains or sits inside the live home (G1's shared key)."""
    import shutil
    import tempfile

    from snn_data_lake.substrate.binlog import BinLog
    from snn_data_lake.substrate.home import _T_GROWTH, _T_GROWTH_DELTA, assert_not_live_home

    src_home = assert_not_live_home(src_home)
    dst_home = os.path.join(tempfile.mkdtemp(prefix="ci1_rp1_"), "home")
    shutil.copytree(src_home, dst_home)
    log = BinLog(os.path.join(dst_home, "brain_lake.bin"), dedup=False)
    payloads = list(log.replay())
    keep = [p for p in payloads if p[:1] not in (_T_GROWTH, _T_GROWTH_DELTA)]
    dropped = len(payloads) - len(keep)
    if not dropped:
        shutil.rmtree(os.path.dirname(dst_home), ignore_errors=True)
        raise ValueError("R-P1 plant: no grower/readout record to drop (blind by construction)")
    log.rewrite(keep)
    return dst_home, dropped


def pool_digest(brain, seed):
    """s4: sha256 of the pool's whole continuation at task end (engine.brain.reservoir_carrier: binding, count,
    boundary, last fired mask, the KernelTick snapshot, fingerprint). ponytail: an END-state digest stands in for
    s4's per-task phi-SEQUENCE digest; the dynamics are deterministic, so a diverged sequence that re-converged to
    a byte-equal end state is the only miss. Upgrade: hash each tick's phi in the feed if a reviewer asks."""
    import hashlib
    import json

    from snn_data_lake.engine.brain import reservoir_carrier

    rec = reservoir_carrier(brain.reservoir, seed, brain.state()["reservoir_ticks"])
    return hashlib.sha256(json.dumps(rec, sort_keys=True, default=str).encode()).hexdigest()


def _band_hi(n, p=1 / 20, alpha_each=0.025):
    """Smallest k with P(Binomial(n, p) <= k) >= 1 - alpha_each: the one-sided chance band's upper edge."""
    from math import comb

    cum = 0.0
    for k in range(n + 1):
        cum += comb(n, k) * p**k * (1 - p) ** (n - k)
        if cum >= 1 - alpha_each:
            return k
    return n


LT2_LEAK_T, LT2_LEAK_N = (
    2,
    5,
)  # the 2.6 stream-leak plant: 5 recordings of one task-3 class in task 2's training


def future_classes(seed, t, arm):
    """The classes not yet trained at the end of task t: those of tasks > t (none for J past task 1, whose
    task 2 is the joint fit of all ten tasks)."""
    if arm == "J" and t >= 2:
        return []
    return sorted(
        c for k in range(t + 1, ci1_stream.TASKS + 1) for c in ci1_stream.task_classes(seed, k)
    )


def lt2_exact(model, categories, classes):
    """2.6 / LT2 EXACT check (r4 R4.16): the grower's own category set (`_categories`, every class it was ever shown as
    a target, restored at hydration) must hold NO not-yet-trained class; `seen` lists any that it does (a stream leak).
    The beta-column form ("a future column is exactly zero") is NOT used: CI1's online delta readout
    (`OnlineReadout.learn`, a softmax gradient) moves every column it does not freeze, and it freezes only seen
    classes, so a never-trained column is nonzero on a CLEAN run (measured on the synthetic fixture: E_SCOPED and
    E_DEFAULT, tasks 2-3). Such columns move together (equal columns get equal updates), so the beta columns are
    DISCLOSED: `beta_nonzero` (future classes with any nonzero entry) and `beta_patterns` (distinct byte patterns among
    the in-width future columns)."""
    import numpy as np

    classes = list(classes)
    out = {"classes": classes, "seen": sorted(int(c) for c in set(categories) & set(classes))}
    if model is None or getattr(model, "beta", None) is None:
        return {**out, "beta_width": 0, "beta_nonzero": [], "beta_patterns": 0}
    beta = np.asarray(
        model.beta.detach().cpu() if hasattr(model.beta, "detach") else model.beta, np.float64
    )
    width = int(beta.shape[1])
    cols = [c for c in classes if c < width]
    return {
        **out,
        "beta_width": width,
        "beta_nonzero": [int(c) for c in cols if bool(np.any(beta[:, c] != 0.0))],
        "beta_patterns": len({(beta[:, c] + 0.0).tobytes() for c in cols}),
    }


def _dev_counts(dev_set, labels, classes):
    n_c = {}
    for r in dev_set:
        if int(labels[r]) in classes:
            n_c[int(labels[r])] = n_c.get(int(labels[r]), 0) + 1
    return n_c


def lt2_m(dev_set, labels, seed, arm):
    """Bonferroni m: every (t, k) pair LT2 reads for this arm on this seed (t < k, task k has dev recordings);
    45 for a ten-task arm on the 300 dev subset, 9 for J (read at t = 1 only)."""
    last_t = 1 if arm == "J" else ci1_stream.TASKS - 1
    has = {
        k
        for k in range(2, ci1_stream.TASKS + 1)
        if _dev_counts(dev_set, labels, set(ci1_stream.task_classes(seed, k)))
    }
    return sum(1 for t in range(1, last_t + 1) for k in has if k > t)


def lt2_reading(acc, dev_set, labels, seed, t, arm="E_SCOPED", unseen=()):
    """2.6 / LT2 band, PER FUTURE TASK, Bonferroni-corrected (r4 R4.16): for each task k > t, hits on its 2
    not-yet-trained classes over their dev count, against the binomial (n_k, 1/20) upper edge at 1 - 0.025/m, where
    m = `lt2_m` counts every (t, k) pair read for the arm on the seed. Hits on a class the grower was never shown
    (`unseen`) are a SCORER ARTIFACT (its column carries no class evidence; it wins an argmax only by tie or by the
    online rule's shared drift), reported as `hits_unseen` and not counted against the band. The decision row is the
    exact check (`lt2_exact`); this band is reported beside it. None when no class is still untrained."""
    if not future_classes(seed, t, arm):
        return None
    m = lt2_m(dev_set, labels, seed, arm)
    unseen = set(unseen)
    rows = {}
    for k in range(t + 1, ci1_stream.TASKS + 1):
        n_c = _dev_counts(dev_set, labels, set(ci1_stream.task_classes(seed, k)))
        n = sum(n_c.values())
        if n:
            hits = round(sum(acc.get(c, 0.0) * q for c, q in n_c.items()))
            art = round(sum(acc.get(c, 0.0) * q for c, q in n_c.items() if c in unseen))
            rows[k] = {
                "hits": int(hits),
                "hits_unseen": int(art),
                "n": n,
                "band_hi": _band_hi(n, alpha_each=0.025 / m),
            }
    if not rows:
        return None
    return {
        "m": m,
        "alpha_each": 0.025 / m,
        "tasks": rows,
        "above": [k for k, v in rows.items() if v["hits"] - v["hits_unseen"] > v["band_hi"]],
    }


def unseen_wins(preds, unseen):
    """Dev predictions whose argmax is a class the grower never saw (r4 R4.16, reviewer B): a scorer artifact that is
    also a wrong answer on every other class's recording, so it is printed beside ACC. {'total', 'on_future',
    'on_other'}: wins on a future class's own recordings (counted out of LT2's band) vs on the trained classes'."""
    unseen = set(unseen)
    wins = [(c, p) for c, p in preds if p is not None and p in unseen]
    on_future = sum(c == p for c, p in wins)
    return {"total": len(wins), "on_future": on_future, "on_other": len(wins) - on_future}


def lt2_leak(live, labels, speakers, seed, n=LT2_LEAK_N, from_task=3):
    """The 2.6 stream-leak plant (test and calibration only, never a counted run): `n` training recordings of the lowest
    class of task `from_task` (3 in calibration) inserted at seeded positions into task 2's live list.
    Returns (new live, leaked class)."""
    c = min(ci1_stream.task_classes(seed, from_task))
    pool = [
        r
        for r in ci1_stream.task_recordings(labels, speakers, seed, from_task)
        if int(labels[r]) == c
    ][:n]
    if len(pool) < n:
        raise ValueError(
            f"LT2 leak plant: only {len(pool)} task-{from_task} recordings of class {c}"
        )
    out = list(live)
    rng = random.Random(f"ci1_lt2_leak:{seed}")
    for r in pool:
        out.insert(rng.randrange(len(out) + 1), r)
    return out, c


def home_digest(home):
    """2.19: sha256 over the sorted (relative path, size, sha256) list of every file under the cell home."""
    import hashlib

    rows = []
    for d, _sub, files in os.walk(home):
        for f in files:
            path = os.path.join(d, f)
            with open(path, "rb") as fh:
                rows.append(
                    (
                        os.path.relpath(path, home),
                        os.path.getsize(path),
                        hashlib.sha256(fh.read()).hexdigest(),
                    )
                )
    return hashlib.sha256(repr(sorted(rows)).encode()).hexdigest()


def front_end_provenance(brain, seed):
    """LT0 + LT1 (s7): the pool's W_in and the input map's P re-derived from the seed ALONE must equal what the brain
    runs (a label-fit W_in or P is REFUSED). Returns both crcs for the header."""
    import zlib

    import numpy as np

    from snn_data_lake.engine.brain import reservoir_recording_seed
    from snn_data_lake.reservoir.recurrent_pool import w_in

    got_w = np.asarray(brain.reservoir.w_in, np.float64)
    if not np.array_equal(got_w, w_in(reservoir_recording_seed(seed), n=got_w.shape[0])):
        raise ValueError("LT0: the pool's W_in is not the seed-only draw")
    got_p = np.asarray(brain._input_map.P, np.float64)
    if not np.array_equal(got_p, ci1_stream.projection_matrix(seed)):
        raise ValueError("LT1: the input map's P is not the seed-only draw")
    return {"w_in_crc": zlib.crc32(got_w.tobytes()), "P_crc": zlib.crc32(got_p.tobytes())}


def brain_header(brain):
    """CALIBRATION-EXPECTED 2.1/2.2 brain-side pins, asserted right after construction (R-PERSIST, EAR-OFF)."""
    import threading

    import torch

    if brain._persist is not True:
        raise ValueError("R-PERSIST: the CI1 brain is not persisting")
    if brain._audio_enc is not None:
        raise ValueError("EAR-OFF: the auditory encoder loaded on a CI1 brain")
    import psutil

    mem = (
        psutil.Process().memory_info()
    )  # 2.18: end of construction = end of hydration (lifetime peak on Windows)
    return {
        "peak_rss_after_reopen": getattr(mem, "peak_wset", mem.rss),
        "persist": True,
        "audio_enc": None,
        "kt_threads": brain.reservoir._kt.threads,
        "torch_threads": torch.get_num_threads(),
        "python_threads": threading.active_count(),
        "pythonhashseed": os.environ.get("PYTHONHASHSEED"),
        "nord_home": os.environ.get("NORD_HOME"),
    }


def run_task(
    seed,
    arm,
    t,
    *,
    frames_of,
    labels,
    speakers,
    l_peak=None,
    dev=None,
    max_recordings=None,
    reset_pool=False,
    plant=None,
):
    """One task; returns {'accuracy', 'n_units', 'violations', 'fed', 'refits'}. The caller owns NORD_HOME."""
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.sensorimotor.eprop_shd import EncoderInput

    ci1_stream.seed_block(seed)
    live = ci1_stream.task_recordings(labels, speakers, seed, t)
    if arm == "J" and t == 2:  # the offline ceiling: every task's recordings in one seeded shuffle
        live = [
            r for k in range(1, 11) for r in ci1_stream.task_recordings(labels, speakers, seed, k)
        ]
        random.Random(f"ci1_J:{seed}").shuffle(live)
    if arm == "J" and t > 2:
        raise ValueError("REFUSED: J is two tasks (the task-1 front end, then the joint fit)")
    if max_recordings is not None:  # calibration / test truncation only
        live = live[:max_recordings]
    leaked = None
    if (
        plant == "lt2_leak" and t == LT2_LEAK_T
    ):  # 2.6 plant: a few future-class recordings in task 2's training
        live, leaked = lt2_leak(live, labels, speakers, seed)
    elif plant not in (None, "lt2_leak"):
        raise ValueError(f"REFUSED: unknown plant {plant!r}")
    input_map = None
    if t == 1:
        P = ci1_stream.projection_matrix(seed)
        first = set(ci1_stream.task_classes(seed, 1))
        if any(
            int(labels[r]) not in first for r in live
        ):  # LT3: the one learned input stage sees task 1 only
            raise ValueError(
                "LT3: the front-end fit set holds a recording outside task 1's classes"
            )
        mean, sd, c, _reached = ci1_stream.fit_front_end(frames_of, live, P)
        input_map = EncoderInput.projection(P, mean, sd, c)
    store = []
    if arm in (
        "R",
        "E_LEAK",
    ):  # the replay store lives IN the lake (0b 8c(ii)): raw frames, v1 codec, M per class
        from snn_data_lake.growth.neurogenesis_engine import unpack_percept
        from snn_data_lake.substrate.home import load_state

        store = load_state(REPLAY_STATE, default=None) or []
    replay = [(("store", i), e["label"]) for i, e in enumerate(store)]
    train_labels = labels
    if (
        arm == "PERMUTED"
    ):  # case 2.9: labels permuted AMONG the task's recordings (membership unchanged); eval keeps truth
        import zlib

        import numpy as np

        train_labels = np.array(labels, copy=True)
        rng = np.random.default_rng(zlib.crc32(f"ci1_permuted:{seed}:{t}".encode("ascii")))
        train_labels[live] = rng.permutation(np.asarray(labels)[live])
    items = schedule(arm, live, train_labels, replay, seed, t)

    def frames_any(key):
        if isinstance(key, tuple):  # a stored replay recording
            return [unpack_percept(f) for f in store[key[1]]["frames"]]
        return frames_of(key)

    feed = _Feed(items, frames_any)
    brain = make_brain(
        seed=seed,
        **ci1_arms.brain_kwargs(arm, t, input_map=input_map, percept_source=feed, l_peak=l_peak),
    )
    counter = TickCounter()
    try:
        hdr = {**brain_header(brain), **front_end_provenance(brain, seed)}
        m0 = brain.neuro._model
        rows0 = None if m0 is None or getattr(m0, "beta", None) is None else int(m0.beta.shape[0])
        cols0 = past_columns(m0, seed, t, rows=rows0)  # as restored at the reopen
        feed.brain = brain
        if reset_pool:  # ONLY inside the 0b 2b invariance record, never in a counted run
            brain.reservoir.reset_carriers()
        ledger = Ledger(brain, arm, expect=lambda: (feed.current, feed.label))
        feed.on_done = ledger.pause
        r0 = getattr(brain, "_neuro_feed_refusals", 0)
        counter.__enter__()  # 2.11: the code-object count runs over the whole counted window
        p0, kt0 = brain.state()["reservoir_ticks"], brain.reservoir._kt.tick_index  # J5 reach count
        while not feed.done:
            brain.tick()
        start, idle = len(ledger.refits), 0
        while (
            len(ledger.refits) == start and idle < MAX_IDLE_TICKS
        ):  # at least one refit after the last recording
            brain.tick()
            idle += 1
        brain.set_percept_origin("live")
        p1, kt1 = (
            brain.state()["reservoir_ticks"],
            brain.reservoir._kt.tick_index,
        )  # 2.11: train / eval split
        c1 = counter.n
        dev_set = dev if dev is not None else ci1_stream.dev_recordings(speakers, labels)
        if dev is None and len({int(labels[r]) for r in dev_set}) != ci1_stream.CLASSES:
            raise ValueError(
                "R-T1: the eval set does not span all 20 classes (a task-restricted test)"
            )
        if not ledger.substitutions:  # 2.16 (a substitution is already red at site (i))
            ci1_eval.feature_equality(brain.neuro._prev, feed.current)  # last observed vs last fed
        home, n_buf = os.environ["NORD_HOME"], len(brain.neuro.buffered_pairs())
        before = home_digest(home)
        preds = []
        acc = ci1_eval.accuracy(brain, dev_set, frames_of, labels, preds=preds)
        if (
            home_digest(home) != before or len(brain.neuro.buffered_pairs()) != n_buf
        ):  # 2.19, before close()
            raise ValueError(
                "EVAL-WRITES: the eval pass changed the cell home or the grower buffer"
            )
        model = brain.neuro._model
        refused = getattr(brain, "_neuro_feed_refusals", 0) - r0
        if (
            refused or len(ledger.inputs) != feed.fed
        ):  # B J1(1) + R1: a skipped or refused frame VOIDs the task
            raise ValueError(
                f"VOID: observed {len(ledger.inputs)} != fed {feed.fed} or refused {refused} this task"
            )
        if (
            ledger.transitions != len(ledger.inputs) - feed.opened
        ):  # K1: one chain per recording, none across
            raise ValueError(
                f"R-IN-K1: {ledger.transitions} transitions != {len(ledger.inputs)} observed - {feed.opened} recordings"
            )
        if arm in ("R", "E_LEAK"):
            from snn_data_lake.substrate.home import save_state

            fed_live = [
                r for r, _lab, _o in items if not isinstance(r, tuple)
            ]  # reviewer A #7: only the task's own recordings enter the store (v7 A4)
            save_state(
                REPLAY_STATE, update_replay_store(store, fed_live, labels, seed, t, frames_of)
            )
        p2, kt2 = brain.state()["reservoir_ticks"], brain.reservoir._kt.tick_index
        c2 = counter.n
        planted_tick_b()
        b_count = counter.n - c2
        counter.__exit__(None, None, None)
        if (
            b_count != 1
        ):  # B counted exactly once proves the filter matches KernelTick.tick by code object
            raise ValueError(f"VOID: probe B counted {b_count} != 1 (the tick counter is blind)")
        t_in = brain.reservoir.t_in
        reach = {
            "train": {"P": p1 - p0, "KT": kt1 - kt0, "TI": c1},
            "eval": {"P": p2 - p1, "KT": kt2 - kt1, "TI": c2 - c1},
        }  # CALIBRATION-EXPECTED 2.11: counted separately, NO merged equality
        if reach["train"]["P"] <= 0:  # 2.11: P_feed > 0, else the train equality holds vacuously
            raise ValueError("VOID: train reach count failed (P_feed == 0)")
        for phase, r in reach.items():
            r["ok"] = (
                r["KT"] == t_in * r["P"] and r["TI"] == r["KT"]
            )  # pool index == code-object count
            if not r["ok"]:  # J5: a failed reach VOIDs the seed's arm; never recorded as counted
                raise ValueError(
                    f"VOID: {phase} reach count failed (dKT {r['KT']} != T_in {t_in} x dP {r['P']})"
                )
        n_units = 0 if model is None or model.W is None else int(model.W.shape[0])
        if "presize" in ci1_arms.grower_kwargs(arm, t, l_peak) and n_units != int(l_peak):
            raise ValueError(f"R-S1: {arm} printed L {l_peak} but holds {n_units} units")
        gk = ci1_arms.grower_kwargs(arm, t, l_peak)
        if (
            not gk.get("prune", True) and ledger.pruned
        ):  # 2.14(b): the switch OFF means 0 prune events
            raise ValueError(f"R-PRUNE: {ledger.pruned} prune events with prune OFF")
        cols1 = past_columns(model, seed, t, rows=rows0)
        if cols0 is not None and cols1 is not None:  # 2.14a-c / CI0 R-6b, R-P9
            if arm in ci1_arms.SCOPED_HEAD and cols1 != cols0:
                raise ValueError("R-6b: a scoped head changed its past-class columns")
            if arm == "P_NAIVE" and ledger.refits and cols1 == cols0:
                raise ValueError(
                    "R-P9: P_NAIVE's past columns did not change (a frozen head; forgetting check blind)"
                )
        dp, dkt = p2 - p0, kt2 - kt0
        exact = lt2_exact(model, brain.neuro._categories, future_classes(seed, t, arm))
        unseen = set(exact["classes"]) - set(exact["seen"])
        return {
            "reach": {"P": dp, "KT": dkt, "ok": True, **reach},
            "header": hdr,
            "model_sha256": _model_sha(model),
            "pool_digest": pool_digest(brain, seed),  # s4: the pool's continuation at task end
            "kt_end": int(brain.reservoir._kt.tick_index),
            "accuracy": acc,
            "lt2": lt2_reading(acc, dev_set, labels, seed, t, arm, unseen),
            "unseen_wins": unseen_wins(preds, unseen),
            "lt2_exact": exact,  # 2.6 decision row: any `seen` future class = LT2 RED (a stream leak)
            "plant": {"name": plant, "leaked_class": leaked} if leaked is not None else None,
            "past_columns": {"start": cols0, "end": cols1},
            "pruned": ledger.pruned,
            "n_units": n_units,
            "n_units_distinct": _distinct_units(
                model
            ),  # reviewers 12-05: refit replays one candidate stream
            "violations": ledger.violations(ci1_stream.task_classes(seed, t)),
            "fed": feed.fed,
            "feed_refusals": getattr(brain, "_neuro_feed_refusals", 0),
            "idle_dropped": ledger.dropped,
            "ledger_inputs": len(ledger.inputs),
            "n_live": sum(o == "live" for *_x, o in items),
            "n_replay": sum(o == "replay" for *_x, o in items),
            "refits": len(ledger.refits),
        }
    finally:
        counter.__exit__(None, None, None)
        brain.close()


def invariance_record(seed, arm, tasks, *, homes, set_home, **kw):
    """0b item 2b: every task's accuracies AND grower-model fingerprint with the pool RESTORED versus RESET at each
    task start, on two fresh homes. {'equal', 'restored', 'reset'}; equality says the restored pool reaches no scored
    learner on this workload (phi is not consumed in v1). The fingerprint is finer than the frozen accuracy check (a
    leak too small to flip a dev decision still moves the weights). `set_home(path)` points NORD_HOME at a home."""
    runs = {}
    for name, home in zip(("restored", "reset"), homes, strict=True):
        set_home(home)
        outs = [run_task(seed, arm, t, reset_pool=name == "reset", **kw) for t in tasks]
        runs[name] = [(o["accuracy"], o["model_sha256"]) for o in outs]
    return {"equal": runs["restored"] == runs["reset"], **runs}


def main() -> int:
    """No-brain self-check: the R schedule interleaves and holds the count; the replay store samples M per class."""
    labels = {r: r % 4 for r in range(40)}
    live = list(range(10))
    plain = schedule("E_SCOPED", live, labels, [(20, 0), (21, 1)])
    assert [o for *_x, o in plain] == ["live"] * 10
    r = schedule("R", live, labels, [(20, 0), (21, 1), (22, 2)])
    assert len(r) == len(plain) and [o for *_x, o in r].count("replay") == 3
    store = update_replay_store([], range(40), labels, 741_001, 1, m=3)
    assert len(store) == 12 and store == update_replay_store([], range(40), labels, 741_001, 1, m=3)
    print(
        "ci1_driver: R schedule interleaves at E's count, replay store samples M per class deterministically"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
