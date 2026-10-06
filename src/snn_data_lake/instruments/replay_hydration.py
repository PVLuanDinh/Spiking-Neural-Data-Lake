"""R2 / T103 campaign instrument: does a restarted brain's interaction learner -- restored from its
ring-free `r2.v1` checkpoint and HYDRATED from the lake's typed learner events -- equal an uninterrupted
twin through the next night's sleep replay? (specs/022 evidence/r2-typed-replay-hydration.md 2.2-2.4,
2.11, 2.12; the pre-registration is frozen at b6812e3f + 676d4f8d.)

Every process is a separate interpreter on its OWN fresh NORD_HOME (a restoring process gets a COPY of
the killed process's home), so a kill is a real `os._exit(0)` and a restart is a real fresh process.
Nothing here writes outside those homes; every fault is constructed inside one process (a monkeypatch
or a planted lake record) and production has no switch for any of them.

Kill points (2.2): K0 close; K1 the end-of-night boundary tick then `os._exit`; K2 as K1 plus M=6
post-boundary turns (4 respond, 1 correct, 1 re-correction of a ring utterance), then `os._exit`.
Twins run the same schedule and are never killed. After the kill point every restoring process and
its twin tick until S=6 sleep ticks of the next night have run, recording the LIVE objects (the
independent `_g0c_walk`, never the codec).

The incumbent arms I_K1 / I_K2 (2.11 D1, lead ruling L1) run THIS FILE at the base head e1b3ae3c with
PYTHONPATH=<base checkout>/src (`--head base`); each compares only to its own twin at that head.

  PYTHONUTF8=1 PYTHONPATH=src python src/snn_data_lake/instruments/replay_hydration.py --selfcheck
  ... --seed SEED OUT_DIR [--head base --base-src PATH]      one seed's processes
  ... --campaign OUT_DIR [--seeds a,b,...] [--base-src PATH]  the confirmatory block
"""

import copy
import json
import math
import os
import random
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

DEV_SEEDS = tuple(range(15000, 15008))
P1_SEEDS = tuple(range(15010, 15018))
P1_RESERVE = tuple(range(15020, 15028))
S_SLEEP = 6  # sleep ticks of the next night recorded after the kill point
M_POST = 6  # K2's post-boundary turns
_RUNTIME = (
    "_redo_count",
    "_hydrated",
    "_hydration_refusals",
)  # per-process fields, never continuation state

#: (role, parent pre-process whose home it restores from, or None for a fresh home)
R2_ROLES = (
    ("pre_K0", None),
    ("pre_K1", None),
    ("pre_K2", None),
    ("pre_FW", None),
    ("pre_FWold", None),
    ("twin_K1", None),  # the K0 and K1 twin: the same schedule, never closed, never killed
    ("twin_K2", None),
    ("twin_FW", None),
    ("twin_FWold", None),
    ("twin_rw", None),
    ("twin_off", None),
    ("res_K0", "pre_K0"),
    ("res_K1", "pre_K1"),
    ("res_K2", "pre_K2"),
    ("res_FW", "pre_FW"),
    ("res_FWold", "pre_FWold"),
    ("res_rw", "pre_K1"),
    ("O_rw", "pre_K1"),
    ("O_wm", "pre_K2"),
    ("O_hyd", "pre_K2"),
    ("O_rng", "pre_K2"),
    ("O_w", "pre_K2"),
    ("O_stack", "pre_K2"),
    ("DUP_on", "pre_K2"),
    ("DUP_off", "pre_K2"),
    ("REORDER_on", "pre_K2"),
    ("REORDER_off", "pre_K2"),
    ("HELDOUT_on", "pre_K2"),
    ("HELDOUT_off", "pre_K2"),
    ("MISSING_on", "pre_K2"),
    ("MISSING_off", "pre_K2"),
    ("CHRONO", "pre_K2"),
    ("MOTOR", "pre_K2"),  # the actuator check's red: the restore reaches So101Arm.apply() once
)
BASE_ROLES = (
    ("pre_K1", None),
    ("pre_K2", None),
    ("twin_K1", None),
    ("twin_K2", None),
    ("res_K1", "pre_K1"),
    ("res_K2", "pre_K2"),
)
#: planted-fault arms: (reason the guard must report, role pair)
_PLANTED = {
    "DUP": "duplicate_id",
    "REORDER": "seq_regression",
    "HELDOUT": "heldout",
    "MISSING": "missing_slot",
}
_COMPARED_BEFORE = ("walk", "ring", "rng", "cursor", "replay_counts", "rewirer")
_COMPARED_ROW = ("weights", "drawn", "drawn_ids", "rng", "replay_counts", "rewirer")


# ---- the schedule (identical in every process of a seed; uses only calls both heads have) -------


def _lines():
    from snn_data_lake.readout.interaction_learning import _CONV_TRAIN, _conv_flat

    return [u for u, _ in _conv_flat(_CONV_TRAIN)]


def _tick_to_boundary(brain):
    """Tick until a night completes (`_enter_wake` ran and wrote the checkpoint)."""
    nights, ticks = brain._nights, 0
    while brain._nights == nights:
        brain.tick()
        ticks += 1
        if ticks > 4 * brain.day_period:
            raise RuntimeError("no completed night within four periods")
    return ticks


def _schedule(brain, seed, failwrite=False):
    """A seeded shuffle of the conversation set through `respond(human=False)` (self-labelled), two
    corrections, then ticks to the end of a night. `failwrite` (the FW arms): the second correction's
    event write fails, then a later turn on the same utterance succeeds (Codex 2's scenario)."""
    order = _lines()
    random.Random(seed).shuffle(order)
    for u in order:
        brain.respond(u, human=False)
    brain.correct(order[0], "MEMORY")
    if failwrite:
        import snn_data_lake.substrate.home as home_mod

        real = home_mod.save_episode

        def boom(episode, path=None):
            raise OSError("instrument: constructed lake write failure")

        home_mod.save_episode = boom
        try:
            brain.correct(order[3], "GOAL")
        finally:
            home_mod.save_episode = real
        brain.respond(order[3], human=False)
    else:
        brain.correct(order[3], "GOAL")
    _tick_to_boundary(brain)
    return order


def _post_boundary(brain, order):
    """K2's M=6 post-boundary turns: 4 respond, 1 correct, 1 re-correction of a ring utterance."""
    for u in order[4:8]:
        brain.respond(u, human=False)
    brain.correct(order[5], "GOAL")
    brain.correct(order[0], "GOAL")


# ---- records (read off the live objects) --------------------------------------------------------


def _walk(learner):
    from snn_data_lake.readout.interaction_learning import _g0c_walk

    tree = _g0c_walk(learner)
    for name in _RUNTIME:
        tree["fields"].pop(name, None)
    return tree


def _rewirer(brain):
    rw = getattr(brain, "_rewirer", None)
    if rw is None:
        return None
    v = vars(rw)
    return {
        "rng": repr(v["_rng"].getstate()),
        "signs": v["_signs"],
        "budget": v["_budget"],
        "cycles": v["_cycles"],
        "pairs_total": v["_pairs_total"],
        "last": repr(sorted(v["_last"].items())),
        "regen": repr(sorted(v["_regen_signs"].items())),
    }


def _chrono(brain):
    neuro = getattr(brain, "neuro", None)
    return {
        "step": brain._step,
        "nights": brain._nights,
        "observed": getattr(neuro, "observed", None),
        "live_n": getattr(neuro, "live_n", None),
    }


def _before(brain):
    lrn = brain.brain._ixn
    return {
        "walk": _walk(lrn),
        "ring": [[label, key] for _, label, key in lrn._replay],
        "ring_ids": list(getattr(lrn, "_replay_ids", [])),
        "rng": repr(lrn.rng.getstate()),
        "cursor": list(getattr(lrn, "_cursor", None) or []) or None,
        "replay_counts": dict(sorted(getattr(lrn, "_replay_counts", {}).items())),
        "rewirer": _rewirer(brain),
    }


class _MotorCount:
    """Counts calls reaching `So101Arm.apply()` in THIS process by wrapping the class attribute in
    memory. No envelope file is opened for writing or changed; the wrapper always delegates."""

    def __init__(self):
        self.n = 0
        try:
            from snn_data_lake.brainstem.so101_arm import So101Arm
        except Exception:  # noqa: BLE001 - no arm module: nothing can actuate, the count stays 0
            return
        real, counter = So101Arm.apply, self

        def counted(arm, *a, **kw):
            counter.n += 1
            return real(arm, *a, **kw)

        So101Arm.apply = counted


def _watch_replay(brain, motor, windows):
    """Wrap the learner CLASS's `replay` to record chronology + motor calls around every call, and
    its `interact` to record each draw's (key, label) -- both heads have both methods. Class-level
    (this process has one learner), so the live instance carries no extra attribute: the walker and
    the brain's own checkpoint flush see exactly the learner production has."""
    cls = type(brain.brain._ixn)
    real_replay, real_interact = cls.replay, cls.interact
    draws = []

    def interact(self, stimulus, feedback, _record=True, _key=None, **kw):
        if not _record:
            draws.append([_key, feedback])
        return real_interact(self, stimulus, feedback, _record=_record, _key=_key, **kw)

    def replay(self, k=8):
        before, m0 = _chrono(brain), motor.n
        n = real_replay(self, k=k)
        windows.append({"before": before, "after": _chrono(brain), "motor": motor.n - m0})
        return n

    cls.interact, cls.replay = interact, replay
    return draws


def _sleep_rows(brain, draws):
    rows, ticks = [], 0
    lrn = brain.brain._ixn
    while len(rows) < S_SLEEP:
        del draws[:]
        state = brain.tick()
        ticks += 1
        if ticks > 4 * brain.day_period:
            raise RuntimeError("no sleep within four periods")
        if state == "asleep":
            rows.append(
                {
                    "weights": lrn.weights(),
                    "drawn": list(draws),
                    "drawn_ids": list(getattr(lrn, "_last_drawn", [])),
                    "rng": repr(lrn.rng.getstate()),
                    "replay_counts": dict(sorted(getattr(lrn, "_replay_counts", {}).items())),
                    "rewirer": _rewirer(brain),
                }
            )
    return rows


# ---- planted faults (written into a restoring process's COPIED home before its brain is built) --


def _plant(kind):
    from snn_data_lake.substrate.home import save_episode
    from snn_data_lake.substrate.learner_events import read_learner_events

    events, _ = read_learner_events(("teach", "turn"))
    last = events[-1]
    session, seq = int(last["session"]), int(last["seq"])
    if kind == "DUP":  # a byte-distinct record repeating a ring event's id
        e = dict(events[-3])
        e["target"] = "GREET" if e["target"] != "GREET" else "GOAL"
    elif kind == "REORDER":  # an unused id whose (session, seq) regresses
        e = dict(events[-1], event_id=f"0-{seq}", session="0", source="instrument reorder line")
    elif kind == "HELDOUT":  # eligible-looking, after everything, but held out
        e = dict(
            events[-1],
            event_id=f"{session}-{seq + 1}",
            seq=str(seq + 1),
            split="heldout",
            source="instrument heldout line",
        )
    else:  # MISSING: no target slot
        e = dict(
            events[-1],
            event_id=f"{session}-{seq + 1}",
            seq=str(seq + 1),
            source="instrument missing line",
        )
        del e["target"]
    save_episode(e)
    return e["event_id"]


def _neuter(kind):
    """The guard-OFF arm of a planted fault: the reader admits what its guard would refuse."""
    import snn_data_lake.substrate.learner_events as le

    if kind in ("DUP", "REORDER"):
        le._identity_refusal = lambda event, seen, last: None
        if kind == "DUP":
            # the first wins only through the identity guard; without it the repeat is a second entry
            pass
        return
    real = le._refusal
    reason = _PLANTED[kind]

    def faulted(event, spec, allow_instrument):
        if kind == "MISSING" and "target" not in event:
            event["target"] = "GREET"  # the reader pads the missing label (the fault)
        r = real(event, spec, allow_instrument)
        return None if r == reason else r

    le._refusal = faulted


def _patch_restore(role, seed):
    """Omission arms on the restoring side (2.4): each removes ONE carrier from the restore."""
    from snn_data_lake.readout import interaction_learning as ixn

    Learner = ixn.SpikingInteractionLearner
    real_load, real_hydrate = Learner.load_state_dict, Learner.hydrate

    if role in ("O_rng", "O_w", "O_stack"):

        def omitted(learner, state):
            state = copy.deepcopy(state)
            attrs, fresh = state["tree"]["attrs"], learner.state_dict()["tree"]["attrs"]
            if role == "O_w":
                for neuron, cold in zip(attrs["neurons"], fresh["neurons"], strict=True):
                    neuron["attrs"]["w"] = cold["attrs"]["w"]
            else:
                carrier = {"O_rng": "rng", "O_stack": "stack"}[role]
                attrs[carrier] = fresh[carrier]
            return real_load(learner, state)

        Learner.load_state_dict = omitted
    elif role == "O_hyd":

        def no_hydration(learner, events, *, redo=True):
            learner._hydrated = True
            return {"redone": 0, "ring": 0, "refused": {}, "redo": False}

        Learner.hydrate = no_hydration
    elif role == "O_wm":

        def no_watermark(learner, events, *, redo=True):
            learner._cursor = (
                None  # the watermark dropped: every event redone on top of the checkpoint
            )
            return real_hydrate(learner, events, redo=redo)

        Learner.hydrate = no_watermark
    elif role == "MOTOR":
        from snn_data_lake.brainstem.so101_arm import So101Arm
        from snn_data_lake.engine.brain import Brain

        real_restore = Brain._restore_interaction_learner

        def reaching(brain):
            real_restore(brain)
            try:  # counted by _MotorCount's wrapper before the dummy arm refuses it
                So101Arm.apply(object(), "HOME")
            except Exception:  # noqa: BLE001 - a dummy arm; the count is the red
                pass

        Brain._restore_interaction_learner = reaching
    elif role == "O_rw":
        from snn_data_lake.sleep.structural_rewiring import StructuralRewiring

        StructuralRewiring.load_state_dict = lambda self, d: None  # rewirer left fresh


def _old_write_rule():
    """The FWold arms: G0(c)'s rule (deposit despite a failed event write) restored in-process."""
    from snn_data_lake.readout import interaction_learning as ixn

    Learner = ixn.SpikingInteractionLearner
    real = Learner.learn_turn

    def old(self, utterance, firewall_intent, feedback=None):
        sink = self.event_sink
        if sink is None:
            return real(self, utterance, firewall_intent, feedback)
        key = ixn._utterance_key(utterance)
        kind, target = ("teach", feedback) if feedback is not None else ("turn", firewall_intent)
        event_id = sink(kind, key, target)  # None on failure -- and the turn is applied anyway
        return self._apply_turn(
            kind, key, target, event_id, ixn.text_features(utterance, self.n_in)
        )

    Learner.learn_turn = old


def _flip_one_weight(brain):
    """The O_rw construction (2.4): drive one live weight through zero identically in the twin and the
    restoring processes after the boundary, so the structural pass's sign identity is exercised."""
    w = brain.brain._ixn.neurons[0].w
    w[0] = -w[0] if w[0] != 0.0 else -1e-3


# ---- one process ------------------------------------------------------------------------------


def run_process(role, seed, home, out, head="r2"):
    os.environ["NORD_HOME"] = home
    if (
        os.path.abspath(home)
        .lower()
        .startswith(
            os.path.abspath(os.path.join(os.path.expanduser("~"), ".snn_data_lake")).lower()
        )
    ):
        raise ValueError("refused: the instrument never runs on the production home")
    result = {"role": role, "seed": seed, "head": head}
    motor = _MotorCount()
    if head == "r2":
        if role in ("pre_FWold", "twin_FWold", "res_FWold"):
            _old_write_rule()
        _patch_restore(role, seed)
        for kind in _PLANTED:
            if role.startswith(kind):
                result["planted"] = _plant(kind)
                if role.endswith("_off"):
                    _neuter(kind)
    from snn_data_lake.engine.brain import make_brain

    brain = make_brain(seed=seed, persist=True)
    result["construct_motor"] = motor.n
    result["construct_chrono"] = _chrono(brain)
    result["restore"] = getattr(brain, "_ixn_restore", None)
    if role.startswith("pre_") or role.startswith("twin_"):
        if role == "twin_off":
            brain.neuter_sleep("replay")
        kp = role.split("_", 1)[1]
        order = _schedule(brain, seed, failwrite=kp in ("FW", "FWold"))
        if kp == "K2":
            _post_boundary(brain, order)
        if role.startswith("pre_"):
            if kp == "K0":
                brain.close()
            _write(out, result)
            os._exit(0)
    if role == "CHRONO":
        brain.tick()  # the red: "hydration" ticks the brain once
        result["construct_chrono"] = _chrono(brain)
    if role in ("twin_rw", "res_rw", "O_rw"):
        _flip_one_weight(brain)
    result["before"] = _before(
        brain
    )  # BEFORE the replay wrappers exist: the walk sees the live learner only
    windows = []
    draws = _watch_replay(brain, motor, windows)
    result["rows"] = _sleep_rows(brain, draws)
    result["replay_windows"] = windows
    result["motor_total"] = motor.n
    _write(out, result)
    os._exit(0)


def _write(out, result):
    Path(out).write_text(json.dumps(result, ensure_ascii=True, allow_nan=False), encoding="utf-8")


# ---- comparisons and the verdict --------------------------------------------------------------


def records_equal(a, b, skip=()):
    """Exact equality on every compared record; a missing record is never equal. `skip` names
    records left out -- only the base-head I arms use it (the rewirer: G0(c) never carried it, and
    R2 adds it as a carrier, so the incumbent is compared on G0(c)'s own records, disclosed)."""
    if not a or not b or "before" not in a or "before" not in b:
        return False
    before = [k for k in _COMPARED_BEFORE if k not in skip]
    row = [k for k in _COMPARED_ROW if k not in skip]
    if any(a["before"].get(k) != b["before"].get(k) for k in before):
        return False
    if len(a["rows"]) != len(b["rows"]):
        return False
    return all(ra.get(k) == rb.get(k) for ra, rb in zip(a["rows"], b["rows"]) for k in row)


def chrono_clean(r):
    """Hydration and redo tick nothing (construction leaves a fresh clock) and replay advances no
    chronology and reaches no actuator (R2-c5's instrument-level half)."""
    c = r.get("construct_chrono") or {}
    windows = r.get("replay_windows") or []
    return (
        r.get("construct_motor") == 0
        and c.get("step") == 0
        and c.get("nights") == 0
        and all(w["before"] == w["after"] and w["motor"] == 0 for w in windows)
    )


def comparator_controls(record):
    """R2-c4's comparator half, on a real record: a planted 1-ulp weight change and one swapped ring
    entry must each be flagged; the unmodified copy must compare equal."""
    if not record or "rows" not in record or len(record["before"]["ring"]) < 2:
        return False
    same = records_equal(record, copy.deepcopy(record))
    ulp = copy.deepcopy(record)
    w = ulp["rows"][0]["weights"][0]
    w[0] = math.nextafter(w[0], math.inf)
    ring = copy.deepcopy(record)
    r = ring["before"]["ring"]
    r[0], r[1] = r[1], r[0]
    return same and not records_equal(record, ulp) and not records_equal(record, ring)


def seed_comparisons(arms, base=None):
    """Every per-seed reading of 2.3, from the R2-head arms (and the base-head arms when given)."""
    eq = records_equal
    c = {
        "c1": {
            "K0": eq(arms.get("res_K0"), arms.get("twin_K1")),
            "K1": eq(arms.get("res_K1"), arms.get("twin_K1")),
            "K2": eq(arms.get("res_K2"), arms.get("twin_K2")),
            "FW": eq(arms.get("res_FW"), arms.get("twin_FW")),
            "rw": eq(arms.get("res_rw"), arms.get("twin_rw")),
        },
        "chrono": {
            r: chrono_clean(arms.get(r, {}))
            for r in ("res_K0", "res_K1", "res_K2", "res_FW", "res_rw")
        },
        "reds": {
            r: not eq(arms.get(r), arms.get("twin_K2"))
            for r in ("O_wm", "O_hyd", "O_rng", "O_w", "O_stack")
        },
        "planted": {},
        "c4_replay_moves": bool(arms.get("twin_off"))
        and bool(arms.get("twin_K1"))
        and arms["twin_off"]["rows"][-1]["weights"] != arms["twin_K1"]["rows"][-1]["weights"],
        "c4_comparator": comparator_controls(arms.get("twin_K2")),
    }
    c["reds"]["O_rw"] = not eq(arms.get("O_rw"), arms.get("twin_rw"))
    c["reds"]["FWold"] = not eq(arms.get("res_FWold"), arms.get("twin_FWold"))
    c["reds"]["CHRONO"] = not chrono_clean(arms.get("CHRONO", {}))
    c["reds"]["MOTOR"] = not chrono_clean(arms.get("MOTOR", {}))
    for kind, reason in _PLANTED.items():
        on, off = arms.get(f"{kind}_on", {}), arms.get(f"{kind}_off", {})
        refused = ((on.get("restore") or {}).get("reader_refusals") or {}).get(reason, 0)
        entry = {
            "guard_on_equal": eq(on, arms.get("twin_K2")),
            "guard_on_refused": refused >= 1,
            "guard_off_differs": not eq(off, arms.get("twin_K2")),
        }
        if kind == "HELDOUT":
            entry["heldout_in_ring"] = off.get("planted") in (off.get("before") or {}).get(
                "ring_ids", []
            )
        c["planted"][kind] = entry
    if base is not None:
        skip = ("rewirer", "drawn_ids", "replay_counts", "cursor")  # absent at the base head
        c["c2"] = {
            "I_K1_equal": eq(base.get("res_K1"), base.get("twin_K1"), skip),
            "I_K2_differs": not eq(base.get("res_K2"), base.get("twin_K2"), skip),
        }
    return c


def verdict(per_seed, seeds):
    """2.3 + 2.11 D4 over the confirmatory seeds: c1 on EVERY seed, c2 load-bearing on every VALID
    seed (an I_K2 that equals its twin makes that seed INVALID), every red on at least one seed,
    controls on every seed. Equality has no variance: no statistic, no majority."""
    valid = [s for s in seeds if per_seed[s].get("c2", {}).get("I_K2_differs")]
    invalid = [s for s in seeds if s not in valid]
    every = lambda f: bool(valid) and all(f(per_seed[s]) for s in valid)  # noqa: E731
    any_ = lambda f: any(f(per_seed[s]) for s in valid)  # noqa: E731
    c1 = every(lambda c: all(c["c1"].values()) and all(c["chrono"].values()))
    c2 = every(lambda c: c["c2"]["I_K1_equal"])
    reds = {r: any_(lambda c, r=r: c["reds"][r]) for r in next(iter(per_seed.values()))["reds"]}
    planted = {
        k: any_(lambda c, k=k: c["planted"][k]["guard_off_differs"])
        and every(
            lambda c, k=k: c["planted"][k]["guard_on_equal"] and c["planted"][k]["guard_on_refused"]
        )
        for k in _PLANTED
    }
    c3 = all(reds.values()) and all(planted.values())
    c4 = every(lambda c: c["c4_replay_moves"] and c["c4_comparator"])
    halted = len(invalid) > 2
    return {
        "seeds": list(seeds),
        "invalid_seeds": invalid,
        "halted": halted,
        "R2-c1": "PASS" if c1 and not halted else "RED",
        "R2-c2": "PASS" if c2 and not halted else "RED",
        "R2-c3": "PASS" if c3 and not halted else "RED",
        "reds": reds,
        "planted": planted,
        "R2-c4": "PASS" if c4 and not halted else "RED",
        "verdict": "PASS" if (c1 and c2 and c3 and c4 and not halted) else "RED",
        "scope": "same-code restarts at K0-K2; the interaction learner and the sleep carriers that "
        "touch it; R2-c5 is pytest; I arms at base e1b3ae3c compare only to their own twins",
    }


# ---- orchestration ----------------------------------------------------------------------------


def run_seed(seed, out_dir, head="r2", src=None):
    """All of one seed's processes for one head, each on its own home; restoring arms get a copy of
    their parent's home. Returns {role: record}."""
    here = Path(__file__).resolve()
    src = Path(src) if src else here.parents[2]
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    roles = R2_ROLES if head == "r2" else BASE_ROLES
    arms = {}
    with tempfile.TemporaryDirectory(prefix=f"r2h-{head}-{seed}-") as scratch:
        scratch = Path(scratch)
        for role, parent in roles:
            home = scratch / role
            if parent is None:
                home.mkdir()
            else:
                shutil.copytree(scratch / parent, home)
            out = out_dir / f"{head}-{seed}-{role}.json"
            proc = subprocess.run(
                [sys.executable, str(here), "--proc", role, str(seed), str(home), str(out), head],
                env=dict(os.environ, NORD_HOME=str(home), PYTHONPATH=str(src), PYTHONUTF8="1"),
                capture_output=True,
                text=True,
                timeout=900,
            )
            if out.exists():
                arms[role] = json.loads(out.read_text(encoding="utf-8"))
            else:
                arms[role] = {
                    "role": role,
                    "error": f"exit {proc.returncode}",
                    "stderr": proc.stderr[-3000:],
                }
                (out_dir / f"{head}-{seed}-{role}.stderr.txt").write_text(
                    proc.stderr, encoding="utf-8"
                )
            print(
                f"R2 {head} seed {seed} {role}: {'ok' if 'error' not in arms[role] else 'FAILED'}",
                flush=True,
            )
    return arms


def _selfcheck():
    """The scorer's own reds, on synthetic records (no process runs): equal records compare equal,
    a 1-ulp weight and a swapped ring entry are flagged, a dirty chronology is flagged, and a
    verdict with an I_K2 equal to its twin marks the seed INVALID."""
    rec = {
        "before": {k: [1, 2] for k in _COMPARED_BEFORE},
        "rows": [{k: [[0.5, 0.25]] if k == "weights" else [1] for k in _COMPARED_ROW}],
        "construct_motor": 0,
        "construct_chrono": {"step": 0, "nights": 0},
        "replay_windows": [{"before": {"step": 3}, "after": {"step": 3}, "motor": 0}],
    }
    assert records_equal(rec, copy.deepcopy(rec))
    assert comparator_controls(rec)
    dirty = copy.deepcopy(rec)
    dirty["replay_windows"][0]["after"]["step"] = 4
    assert chrono_clean(rec) and not chrono_clean(dirty)
    per = {
        1: {
            "c1": {"K": True},
            "chrono": {"r": True},
            "reds": {"O": True},
            "planted": {
                k: {"guard_off_differs": True, "guard_on_equal": True, "guard_on_refused": True}
                for k in _PLANTED
            },
            "c4_replay_moves": True,
            "c4_comparator": True,
            "c2": {"I_K1_equal": True, "I_K2_differs": True},
        },
    }
    per[2] = copy.deepcopy(per[1])
    per[2]["c2"]["I_K2_differs"] = False
    v = verdict(per, [1, 2])
    assert v["verdict"] == "PASS" and v["invalid_seeds"] == [2], v
    per[1]["reds"]["O"] = False
    assert verdict(per, [1, 2])["R2-c3"] == "RED"
    print(
        "replay_hydration selfcheck: OK -- scorer equal/ulp/swap/chronology/INVALID-seed reds all fire"
    )


def run_campaign(out_dir, seeds, base_src=None, workers=4):
    """The confirmatory block: per seed, the R2-head arms and (with `base_src`) the base-head I arms;
    seeds in `workers` threads, each seed's processes serial. Writes per-seed comparisons and the
    verdict; returns the verdict."""
    from concurrent.futures import ThreadPoolExecutor

    out_dir = Path(out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    def one(seed):
        arms = run_seed(seed, out_dir / "arms")
        base = run_seed(seed, out_dir / "arms", head="base", src=base_src) if base_src else None
        return seed, seed_comparisons(arms, base)

    with ThreadPoolExecutor(max_workers=workers) as pool:
        per_seed = dict(pool.map(one, seeds))
    (out_dir / "per_seed.json").write_text(
        json.dumps(per_seed, indent=1, sort_keys=True), encoding="utf-8"
    )
    v = verdict(per_seed, list(seeds))
    (out_dir / "verdict.json").write_text(json.dumps(v, indent=2), encoding="utf-8")
    print(f"R2 P1: {v['verdict']}")
    return v


def main(argv):
    if argv[:1] == ["--proc"]:
        role, seed, home, out, head = argv[1], int(argv[2]), argv[3], argv[4], argv[5]
        run_process(role, seed, home, out, head)
        return
    if argv[:1] == ["--seed"]:
        seed, out_dir = int(argv[1]), argv[2]
        head = argv[argv.index("--head") + 1] if "--head" in argv else "r2"
        src = argv[argv.index("--base-src") + 1] if "--base-src" in argv else None
        arms = run_seed(seed, out_dir, head=head, src=src)
        print(json.dumps({r: "error" in a for r, a in arms.items()}))
        return
    if argv[:1] == ["--campaign"]:
        out_dir = argv[1]
        seeds = (
            tuple(int(s) for s in argv[argv.index("--seeds") + 1].split(","))
            if "--seeds" in argv
            else P1_SEEDS
        )
        base_src = argv[argv.index("--base-src") + 1] if "--base-src" in argv else None
        run_campaign(out_dir, seeds, base_src=base_src)
        return
    _selfcheck()


if __name__ == "__main__":
    main(sys.argv[1:])
