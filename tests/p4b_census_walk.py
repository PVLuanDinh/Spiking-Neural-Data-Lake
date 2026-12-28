"""The restart census's two halves, each run in its own process on a throwaway home
(tests/test_p4b_learner_restart.py). Not a test file.

  parent HOME KILL_HOME TICKS   live, meet a contact, save, print what moved
  child HOME                    restart, print every field and what was loaded
  posed HOME                    solve two posed problems, live, restart, print both walks
  faults HOME EMPTY_HOME        restart on a spoiled record, then spoil live learners one by one
"""

import array
import collections
import json
import os
import random
import shutil
import sys
import types

import numpy as np

_NUMBER = (int, float, np.number, np.bool_)
_BOX = (list, tuple, collections.deque, dict, set, frozenset)
#: Neither a number nor a holder of one.
_SKIP = (
    str,
    bytes,
    type(None),
    type,
    types.FunctionType,
    types.MethodType,
    types.BuiltinFunctionType,
    types.MethodWrapperType,
)


def _plain(o):
    """Whether all that `o` holds, at every depth, is numbers and texts, which `repr` shows."""
    if isinstance(o, dict):
        return all(_plain(k) and _plain(v) for k, v in o.items())
    if isinstance(o, _BOX):
        return all(_plain(x) for x in o)
    return isinstance(o, (*_NUMBER, str, bytes, type(None)))


def _shown(o):
    """`o` with its kinds of box named and its keys sorted at every depth: the lake writes keys
    sorted, so their order is not learned."""
    if isinstance(o, dict):
        return ["dict", *sorted(([_shown(k), _shown(v)] for k, v in o.items()), key=repr)]
    if isinstance(o, (set, frozenset)):
        return ["set", *sorted(map(_shown, o), key=repr)]
    if isinstance(o, collections.deque):
        return ["deque", o.maxlen, *map(_shown, o)]
    return [type(o).__name__, *map(_shown, o)] if isinstance(o, (list, tuple)) else o


def _fields(o):
    """The attributes of one of this package's objects, slots included."""
    slots = [n for c in type(o).__mro__ for n in np.atleast_1d(vars(c).get("__slots__", ()))]
    return {**{n: getattr(o, n) for n in slots if hasattr(o, n)}, **getattr(o, "__dict__", {})}


def _generator_state(o):
    """A random generator's state, or None for anything else."""
    if isinstance(o, random.Random):
        return o.getstate()
    if isinstance(o, np.random.Generator):
        return o.bit_generator.state
    if isinstance(o, np.random.RandomState):
        return o.get_state()
    if type(o).__name__ == "Generator" and hasattr(o, "get_state"):  # torch
        return o.get_state().tolist()
    return None


def walk(root, unknown=None):
    """{path: value digest} of every number, array, tensor, random generator and container reachable
    from `root` through this package's objects. An object met twice is listed once, where it is met
    first. The type of an object that the walk cannot read is added to `unknown`: {type: path}."""
    seen, out = set(), {}
    unknown = {} if unknown is None else unknown

    def visit(o, path):
        if isinstance(o, _SKIP):
            return
        if isinstance(o, _NUMBER):
            out[path] = repr(o)
            return
        if id(o) in seen:
            return
        seen.add(id(o))
        if hasattr(o, "detach") and hasattr(o, "cpu"):  # a torch tensor
            o = o.detach().cpu().numpy()
        if isinstance(o, array.array):
            o = np.array(o)
        if isinstance(o, np.ndarray) and o.dtype == object:
            o = o.tolist()
        if isinstance(o, np.ndarray):
            out[path] = repr(o.shape) + str(hash(o.tobytes()))
        elif (state := _generator_state(o)) is not None:
            out[path] = str(hash(repr(state)))
        elif isinstance(o, _BOX) and _plain(o):
            out[path] = str(hash(repr(_shown(o))))
        elif isinstance(o, _BOX):
            for k, x in o.items() if isinstance(o, dict) else enumerate(o):
                visit(x, f"{path}[{k}]")
        elif type(o).__module__.startswith("snn_data_lake") or hasattr(o, "_parameters"):  # a layer
            for k, x in _fields(o).items():
                visit(x, f"{path}.{k}")
        else:
            unknown.setdefault(f"{type(o).__module__}.{type(o).__qualname__}", path)

    visit(root, "brain")
    return out


def _refit(b):
    """The growth gate's one question, for a life too short to reach a refit that asks it."""
    if b._growth_stop is None:
        b._growth_gate_verdict([(20, 3, 0.6)])


def parent(home, kill_home, ticks):
    from snn_data_lake.engine.brain import PROTOTYPES_STATE, make_brain
    from snn_data_lake.substrate.home import load_state

    b = make_brain(seed=7, persist=True)
    start = walk(b)
    for i in range(int(ticks)):
        b.tick()
        if i == 20:  # the contact no safe tick has: the amygdala learns from it
            b.brain.tick(dict(b._safe_ctx(), distance=0.0))
        if i == 30:  # a chat: the person saw the first move and not the second
            b._tom_update("I put the ball in the basket")
            b._tom_update("you moved the ball to the box while I was away")
    _refit(b)
    b._flush_prototypes()
    saved = load_state(PROTOTYPES_STATE)
    shutil.copytree(home, kill_home, dirs_exist_ok=True)  # what a kill here leaves behind
    b.close()
    unknown = {}
    end = walk(b, unknown)
    return {
        "unknown": unknown,
        "moved": {k: v for k, v in end.items() if start.get(k) != v},
        "saved": saved,
        "nights": b._nights,
        "note": b._prototypes_restore_note,
    }


def child(_home):
    from snn_data_lake.engine.brain import _record_id, make_brain
    from snn_data_lake.engine.learner_records import NAMES

    b = make_brain(seed=7, persist=True)
    fields, waiting = walk(b), sorted(b._prototypes_carried)
    records, loaded = b._learner_records, {}

    def held(name):
        return json.loads(json.dumps(records.record(name, b._arm_record_id)[0]))

    for name in NAMES:
        if name not in waiting:
            loaded[name] = held(name)
    load = records.load

    def spy(name, rec, arm_id):
        ok = load(name, rec, arm_id)
        if ok:
            loaded[name] = held(name)
        return ok

    records.load = spy
    _refit(b)
    for _ in range(40):  # it boots asleep; the first waking ticks build the rest
        if not b._prototypes_carried:
            break
        b.tick()
    cue = {"where": "None", "affect": "calm"}
    return {
        "fields": fields,
        "waiting": waiting,
        "loaded": loaded,
        "note": b._prototypes_restore_note,
        "episodes": len(b._episodic),
        "recall": b._episodic.complete(cue).get("key"),
        "arm": _record_id(b.brain.arm.learner.state_dict()),
    }


def posed(_home):
    """Two solved posed problems, the second grown through trials. The small texts and scripted
    exams of tests/test_g3_shared_home.py: they check what comes back, not learning."""
    import pytest
    import test_g3_shared_home as t

    patch = pytest.MonkeyPatch()
    t._small(patch)
    b = t.gc.make(t.SEED)
    start = walk(b)
    t.sh.mark(b.grower.ledger)
    t._exams(patch, {t.ONE: 9, t.TWO: 9})
    solved = [t.sh.teach(b, pid, t.SEED).state for pid in (t.ONE, t.TWO)]
    for _ in range(40):
        b.tick()
    answers = [t._answers(b, pid) for pid in (t.ONE, t.TWO)]
    b._flush_prototypes()
    unknown = {}
    end = walk(b, unknown)
    b = t._restarted(b)
    return {
        "unknown": unknown,
        "solved": solved,
        "moved": {k: v for k, v in end.items() if start.get(k) != v},
        "fields": walk(b),
        # under one loose row with the activity, so the test compares them by name
        "fixed": {k: v for k, v in end.items() if k.endswith(("arrays[thr]", "arrays[sign]"))},
        "waiting": sorted(b._prototypes_carried),
        "same answers": answers == [t._answers(b, pid) for pid in (t.ONE, t.TWO)],
    }


def _spoil(state):
    """The same record with its first number, at any depth, made a text."""
    if isinstance(state, dict):
        for k in sorted(state):
            if (new := _spoil(state[k])) is not None:
                return {**state, k: new}
    elif isinstance(state, list):
        for i, v in enumerate(state):
            if (new := _spoil(v)) is not None:
                return [*state[:i], new, *state[i + 1 :]]
    elif type(state) in (int, float):
        return "spoiled"
    return None


def faults(_home, empty_home):
    from snn_data_lake.engine.brain import PROTOTYPES_STATE, REFUSED_PREFIX, make_brain
    from snn_data_lake.engine.learner_records import NAMES
    from snn_data_lake.substrate.home import load_state, named_states, save_state

    out = {}
    saved = load_state(PROTOTYPES_STATE)
    other = {**saved["attention"], "bind": {"encoder": "another"}}
    save_state(PROTOTYPES_STATE, {**saved, "attention": other})
    b = make_brain(seed=7, persist=True)
    out["boot note"] = b._prototypes_restore_note
    b._flush_prototypes()
    out["carried"] = load_state(PROTOTYPES_STATE)["attention"] == other
    b._learned_attn.w = b._learned_attn.w * 1.01  # it learns afresh
    b._flush_prototypes()
    out["kept"] = [n for n, _ in named_states(f"{REFUSED_PREFIX}attention.")]
    out["written"] = load_state(PROTOTYPES_STATE)["attention"]["bind"] == saved["attention"]["bind"]
    for _ in range(40):
        if not b._prototypes_carried:
            break
        b.tick()

    _refit(b)
    records, arm_id = b._learner_records, b._arm_record_id
    out["accepted"], out["changed"] = [], []
    for name in NAMES:
        good = saved[name]
        before = json.dumps(records.record(name, arm_id))
        for kind, bad in (
            ("bind", {**good, "bind": {"other": 1}}),
            ("value", {**good, "state": _spoil(good["state"])}),
        ):
            try:
                if records.load(name, bad, arm_id):
                    out["accepted"].append(f"{name}: {kind}")
            except Exception:
                pass  # `_restore_record` counts a raise as a refusal
            if json.dumps(records.record(name, arm_id)) != before:
                out["changed"].append(f"{name}: {kind}")
    late = json.loads(json.dumps(saved["place"]))  # refused by its last part only
    late["state"]["position"]["est"] = [1.0]
    before = json.dumps(records.record("place", arm_id))
    for part in ("map", "grid", "position", "value"):
        lacks = {k: v for k, v in saved["place"]["state"].items() if k != part}
        try:
            records.load("place", {**saved["place"], "state": lacks}, arm_id)
        except KeyError:
            pass
        if json.dumps(records.record("place", arm_id)) != before:
            out["changed"].append(f"place without {part}")
    out["place"] = [
        records.load("place", late, arm_id),
        json.dumps(records.record("place", arm_id)) == before,
    ]

    b._drive_w["novelty"] = float("nan")
    b._flush_prototypes()
    out["next boot"] = make_brain(seed=7, persist=True)._prototypes_restore_note
    out["reason"] = b._prototypes_restore_note
    out["nan"] = [b._prototypes_flush_faults, load_state(PROTOTYPES_STATE)["policy"] is not None]
    b._drive_w["novelty"] = 0.1
    b.brain.arm.jepa.Wr = 1.0
    b._flush_prototypes()
    out["reward head"] = [b._prototypes_flush_faults, b._prototypes_restore_note]
    b.brain.arm.jepa.Wr = None
    b.brain.arm._stn_gain = float("inf")
    b._flush_prototypes()
    out["gains"] = b._prototypes_flush_faults
    out["held"] = [b.state()["prototypes_flushes_held"]]
    b.brain.arm._stn_gain = 0.3
    b._flush_prototypes()
    out["held"].append(b.state()["prototypes_flushes_held"])

    os.environ["NORD_HOME"] = empty_home
    c = make_brain(seed=7, persist=True)
    out["empty"] = [c._flush_prototypes()]
    c._drive_w["novelty"] = 0.2
    out["empty"].append(c._flush_prototypes())
    rec = load_state(PROTOTYPES_STATE)
    out["only"] = [n for n in NAMES if rec[n]]
    return out


if __name__ == "__main__":
    os.environ["NORD_HOME"] = sys.argv[2]
    print("CENSUS " + json.dumps(globals()[sys.argv[1]](*sys.argv[2:])))
    sys.stdout.flush()
    os._exit(0)  # a kill, not a goodbye
