# distinct-from: instruments/sleep_pressure.py::gate_from -- that closes one gate (A10's sleep off); this makes every event of an arm write nothing
"""G9 controls: the whole-engine freeze (A11, A11-planted).

Instruments, not mechanisms: nothing here runs unless a G9 arm names it (`g9_arms.CONTROL_MODULES`).

  * A11 is the frozen-engine floor (prereg section 2.3): the same events as A0, nothing written.
      - teaching: every lesson of the registered schedule is heard once, in order, through the posed
        read path (a read journals its event row and moves no learner);
      - growth: each growth slot is entered and admits nothing, so a budget gets the attempts A0's gets;
      - sleep: the clock runs and the gate opens as in A0, and the tick's four handlers (`HANDLERS`)
        do nothing. The composition the design input lists (`gate_from` False, `neuter_sleep`, the
        plasticity stack off) is not enough: with the gate shut the ticks run as WAKE ticks, which
        write, and the night's other learners (`_enter_sleep`) have no switch;
      - restart: the driver's own (`g9_recut_run.state_binding` compares the booted state).
    The freeze is checked, never assumed: `engine_digest` must be equal before and after the teaching
    and around the sleep, else `G9_A11_MOVED` names the part that moved.
  * A11-planted is A11 with one known change between two readings: one reservoir unit's input row
    scaled by `PLANT`. Every drift metric must leave the floor in its direction
    (`G9_A11_PLANT_UNSEEN`), and the row is put back exactly.

`drift` reads the four D1 metrics (prereg section 3.3) on one probe set, from a reset copy of the pool:
the population vector's, the ensemble rate's and the tuning curves' correlation, and `rsa_drift`. 1.0 is
no drift, lower is drift.

The drawn wirings (A8-imp, A8-rand, A8-rule) were removed (A and B, 2027-01-02); `g9_arms.UNBUILT` says why.

P3 DISPOSITION: dormant, off unless an arm names one; owner the G9 arms thread. Kept for G9's campaign, whose drift
readings need the frozen floor (prereg 2.3); reviewed with g9_shams, at the latest 2027-06-30.
"""

import contextlib
import hashlib
import weakref

from snn_data_lake.instruments.g9_arms import Control, G9ArmRefused

HANDLERS = ("_enter_sleep", "_sleep_tick", "_enter_wake", "_wake_tick")  # all that Brain.tick calls
COUNTERS = (
    "_cursor",
    "_g9_carriers",
)  # the chat learner's last event id and the posed reads' clock
PLANT = 2.0  # the planted twin's factor on one input row

_state = weakref.WeakKeyDictionary()  # brain -> what one arm has recorded on it


@contextlib.contextmanager
def _replaced(obj, **new):
    """`obj`'s attributes answer `new` for the block, then are exactly as they were."""
    old = {k: vars(obj)[k] for k in new if k in vars(obj)}
    vars(obj).update(new)
    try:
        yield
    finally:
        for k in new:
            if k in old:
                setattr(obj, k, old[k])
            else:
                delattr(obj, k)


def engine_digest(brain):
    """Digests of everything this brain has learned or grown, by part: what a freeze must not move.
    `chat` is `sleep_plasticity_ab.state_digest`'s learner state (weights, ring, rng, plasticity stack)
    without its two event counters, which count the reads a frozen engine still answers."""
    from snn_data_lake.engine.learner_records import chat_snapshot
    from snn_data_lake.instruments import sleep_plasticity_ab as spa
    from snn_data_lake.instruments.g9_recut_run import learning_digest
    from snn_data_lake.instruments.sleep_pressure import attractor_circuit, grower_circuit

    actors = brain._g9_actors or {}
    chat = chat_snapshot(brain.brain._ixn)["state"]["tree"]["attrs"]
    return {
        "posed": learning_digest(brain),
        # the pool's own fingerprint covers its recurrent table, not its input rows
        "encoder": hashlib.sha256(brain.reservoir.w_in.tobytes()).hexdigest(),
        "chat": spa.canonical_digest(
            [{k: v for k, v in chat.items() if k not in COUNTERS}, brain._rewirer is None]
        ),
        "units": spa.canonical_digest(
            [
                sorted(r["unit_id"] for r in brain.grower.ledger.units()),
                {pid: repr(a.units) for pid, a in actors.items()},
            ]
        ),
        "percept": spa.canonical_digest(grower_circuit(brain)()),
        "attractor": spa.canonical_digest(attractor_circuit(brain)()),
        "reasoning": spa.canonical_digest(brain._reason.state_dict()),
    }


def _same(brain, before, where):
    now = engine_digest(brain)
    moved = sorted(k for k in now if now[k] != before[k])
    if moved:
        raise G9ArmRefused(f"G9_A11_MOVED: {where} moved {', '.join(moved)}")


# ---- the drift reading ------------------------------------------------------------------------------


def responses(brain, pid, texts):
    """(probes x pool lines): the pool's response to each text, each from a reset copy of the pool."""
    from snn_data_lake.instruments.growth_confirm import _lines

    return _lines(brain._g9_actors[pid], texts)


def drift(pre, post):
    """The D1 metrics between two response matrices over the same probes and lines. A line that answers
    every probe alike on either side has no tuning curve: it is left out of `tuning` and counted."""
    from snn_data_lake.infra._mathutils import pearson, rsa_drift
    from snn_data_lake.instruments import representational_drift as rd

    tuned = [i for i in range(pre.shape[1]) if len(set(pre[:, i])) > 1 and len(set(post[:, i])) > 1]
    if not tuned:
        raise G9ArmRefused("G9_DRIFT_FLAT: no line answers two probes differently")
    return {
        "pv": rd.pv_correlation(pre.T, post.T),
        "rate": float(pearson(pre.mean(0).tolist(), post.mean(0).tolist())),
        "tuning": float(rd.tuning_correlation(pre.T[tuned], post.T[tuned]).mean()),
        "rsa": rsa_drift(pre.tolist(), post.tolist()),
        "tuned_lines": len(tuned),
    }


METRICS = ("pv", "rate", "tuning", "rsa")


# ---- A11: the whole-engine freeze -------------------------------------------------------------------


@contextlib.contextmanager
def freeze_teach(brain, pid):
    """The pose is A0's; after it every lesson is heard, never taught, and every growth slot is empty."""
    pose_taught = brain.grower.pose_taught

    def pose(owner, problem, **kw):
        if kw.get("fixed_schedule") is not True:  # a passed check would stamp the reader as solved
            raise G9ArmRefused("G9_A11_SCHEDULE: a frozen engine needs fixed_schedule=True")
        loop = pose_taught(owner, problem, **kw)
        lessons = [e for epoch in kw["teach_schedule"] for e in epoch]
        texts = sorted({e[-1].text for e in lessons})
        rec = _state[brain] = {"heard": 0, "slots": 0, "lessons": lessons, "texts": texts}
        rec["digest"], rec["pre"] = engine_digest(brain), responses(brain, pid, texts)
        run = [0]  # the growth slots of this budget so far

        def no_growth():
            if run[0] == int(loop.ledger.ledger(pid).budget // loop.batch):
                run[0] = 0
                return False
            run[0] += 1
            rec["slots"] += 1
            return True

        loop._grow = no_growth
        return loop

    def hear(problem_id, _episode, **masks):
        # the schedule's cursor counts TAUGHT lessons and stays at 0, so the next lesson is ours to pick
        rec = _state[brain]
        lesson = tuple(t._replace(label=None) for t in rec["lessons"][rec["heard"]])
        rec["heard"] += 1
        return brain.read_part_d_episode(problem_id, lesson, **masks)

    with _replaced(brain.grower, pose_taught=pose), _replaced(brain, learn_part_d_episode=hear):
        yield


def check_frozen(brain, pid, kw):
    """A11's red: everything was presented, nothing was written. Returns the drift floor."""
    rec = _state[brain]
    _same(brain, rec["digest"], "the teaching")
    values, batch = brain.grower.ledger.values, brain.grower.posed[pid]["batch"]
    slots = values.k_max * int(brain.grower.ledger.ledger(pid).budget // batch)
    if rec["heard"] != len(rec["lessons"]) or rec["slots"] != slots:
        raise G9ArmRefused(
            f"G9_A11_EVENTS: {rec['heard']} lessons of {len(rec['lessons'])}, "
            f"{rec['slots']} growth slots of {slots}"
        )
    return {
        "heard": rec["heard"],
        "slots": rec["slots"],
        "floor": drift(rec["pre"], responses(brain, pid, rec["texts"])),
    }


@contextlib.contextmanager
def freeze_sleep(brain):
    """The clock runs and the gate opens; no handler of the tick does anything."""
    if brain._night_practice is not None:
        raise G9ArmRefused("G9_A11_PRACTICE: the brain practises at night, a write path of its own")
    before = engine_digest(brain)
    with _replaced(brain, **dict.fromkeys(HANDLERS, lambda: None)):
        yield
    _same(brain, before, "the sleep")


def check_planted(brain, pid, kw):
    """A11's planted twin: the most tuned line's input row scaled by PLANT, read, and put back."""
    out, rec = check_frozen(brain, pid, kw), _state[brain]
    pool = brain._g9_actors[pid].reader.reservoir_of()
    line = int(rec["pre"].std(0).argmax())
    row = pool.w_in[line].copy()
    pool.w_in[line] = PLANT * row
    try:
        moved = drift(rec["pre"], responses(brain, pid, rec["texts"]))
        seen = engine_digest(brain)["encoder"] != rec["digest"]["encoder"]
    finally:
        pool.w_in[line] = row
    _same(brain, rec["digest"], "the planted change, after it was put back,")
    unseen = [m for m in METRICS if not moved[m] < out["floor"][m]]
    if unseen or not seen:
        raise G9ArmRefused(f"G9_A11_PLANT_UNSEEN: {unseen}, digest moved: {seen}")
    return {**out, "planted": {"line": line, "factor": PLANT, **moved}}


CONTROLS = {
    "A11": Control(check=check_frozen, teach=freeze_teach, sleep=freeze_sleep, frozen=True),
    "A11-planted": Control(
        check=check_planted, teach=freeze_teach, sleep=freeze_sleep, frozen=True
    ),
}


# ---- self-check -------------------------------------------------------------------------------------


def planted_checks():
    """(name, passed) for the drift reading; no brain is built."""
    import numpy as np

    def refuses(fn, name):
        try:
            fn()
        except G9ArmRefused as e:
            return str(e).startswith(name)
        return False

    rng = np.random.default_rng(0)
    pre = rng.random((6, 20))
    post = pre.copy()
    post[:, 3] = 3.0 * pre[::-1, 3]
    same, moved = drift(pre, pre), drift(pre, post)
    return [
        ("the same responses read no drift", all(same[m] > 1.0 - 1e-9 for m in METRICS)),
        ("one changed line reads as drift in every metric", all(moved[m] < 1.0 for m in METRICS)),
        ("a flat response refuses", refuses(lambda: drift(pre, 0 * pre), "G9_DRIFT_FLAT")),
    ]


def main():
    checks = planted_checks()
    for name, ok in checks:
        print(f"{'OK' if ok else 'FAIL'} {name}")
    print(f"g9_wiring_freeze self-check: {sum(ok for _, ok in checks)}/{len(checks)}")
    return 0 if all(ok for _, ok in checks) else 1


if __name__ == "__main__":
    import sys

    sys.exit(main())
