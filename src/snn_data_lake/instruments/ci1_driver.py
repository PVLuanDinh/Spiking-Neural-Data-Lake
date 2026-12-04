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

import random

from snn_data_lake.instruments import ci1_arms, ci1_eval, ci1_stream
from snn_data_lake.instruments.ci1_ledger import Ledger

M_PER_CLASS = 20
MAX_IDLE_TICKS = 4000


class _Feed:
    """percept_source: one frame per call; opens each recording with break_chain then set_class_target."""

    def __init__(self, items, frames_of):
        self.items, self.frames_of = list(items), frames_of  # [(recording, label, origin)]
        self.brain, self.queue, self.done, self.fed = None, [], False, 0

    def __call__(self):
        if not self.queue:
            if not self.items:
                self.done = True
                return [0.0] * ci1_arms.LEARNER_DIM
            rec, label, origin = self.items.pop(0)
            self.brain.break_chain()
            self.brain.set_class_target(int(label))
            self.brain.set_percept_origin(origin)
            self.queue = [list(map(float, f)) for f in self.frames_of(rec)]
        self.fed += 1
        return self.queue.pop(0)


def schedule(arm, live, labels, replay_store):
    """[(recording, label, origin)] for one task: live recordings, and for arm R one replay after each live one."""
    live = [(int(r), int(labels[r]), "live") for r in live]
    if arm != "R" or not replay_store:
        return live
    replay = [(int(r), int(labels[r]), "replay") for r in replay_store]
    keep = len(live) - min(len(replay), len(live) // 2)
    out = []
    for i, item in enumerate(live[:keep]):
        out.append(item)
        if i < len(replay):
            out.append(replay[i])
    return out


def update_replay_store(store, task_recordings, labels, seed, t, m=M_PER_CLASS):
    """Reservoir-sample M recordings per class of task t into the store (deterministic per seed and task)."""
    rng = random.Random(f"ci1_replay:{seed}:{t}")
    by_class = {}
    for r in task_recordings:
        by_class.setdefault(int(labels[r]), []).append(int(r))
    out = list(store)
    for c in sorted(by_class):
        out += rng.sample(by_class[c], min(m, len(by_class[c])))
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


def run_task(
    seed,
    arm,
    t,
    *,
    frames_of,
    labels,
    speakers,
    l_peak=None,
    replay_store=(),
    dev=None,
    max_recordings=None,
    reset_pool=False,
):
    """One task; returns {'accuracy', 'n_units', 'violations', 'fed', 'refits'}. The caller owns NORD_HOME."""
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.sensorimotor.eprop_shd import EncoderInput

    ci1_stream.seed_block(seed)
    live = ci1_stream.task_recordings(labels, speakers, seed, t)
    if max_recordings is not None:  # calibration / test truncation only
        live = live[:max_recordings]
    input_map = None
    if t == 1:
        P = ci1_stream.projection_matrix(seed)
        mean, sd, c, _reached = ci1_stream.fit_front_end(frames_of, live, P)
        input_map = EncoderInput.projection(P, mean, sd, c)
    feed = _Feed(schedule(arm, live, labels, replay_store), frames_of)
    brain = make_brain(
        seed=seed,
        **ci1_arms.brain_kwargs(arm, t, input_map=input_map, percept_source=feed, l_peak=l_peak),
    )
    try:
        feed.brain = brain
        if reset_pool:  # ONLY inside the 0b 2b invariance record, never in a counted run
            brain.reservoir.reset_carriers()
        ledger = Ledger(brain, arm)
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
        acc = ci1_eval.accuracy(
            brain,
            dev if dev is not None else ci1_stream.dev_recordings(speakers),
            frames_of,
            labels,
        )
        model = brain.neuro._model
        dp, dkt = brain.state()["reservoir_ticks"] - p0, brain.reservoir._kt.tick_index - kt0
        return {
            "reach": {"P": dp, "KT": dkt, "ok": dkt == brain.reservoir.t_in * dp},
            "model_sha256": _model_sha(model),
            "accuracy": acc,
            "n_units": 0 if model is None or model.W is None else int(model.W.shape[0]),
            "violations": ledger.violations(ci1_stream.task_classes(seed, t)),
            "fed": feed.fed,
            "ledger_inputs": len(ledger.inputs),
            "refits": len(ledger.refits),
        }
    finally:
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
    plain = schedule("E_SCOPED", live, labels, [20, 21])
    assert [o for *_x, o in plain] == ["live"] * 10
    r = schedule("R", live, labels, [20, 21, 22])
    assert len(r) == len(plain) and [o for *_x, o in r].count("replay") == 3
    store = update_replay_store([], range(40), labels, 741_001, 1, m=3)
    assert len(store) == 12 and store == update_replay_store([], range(40), labels, 741_001, 1, m=3)
    print(
        "ci1_driver: R schedule interleaves at E's count, replay store samples M per class deterministically"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
