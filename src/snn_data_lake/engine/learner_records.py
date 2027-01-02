"""
Which of the live brain's learners a restart gives back, beyond the prototype stores (P4b, sections 7.2
and 7.3 of specs/022-unified-brain-arc/evidence/p4b-learner-persistence-DRAFT.md).

Thirty named sub-records of `growing_learners.json`. `Brain._flush_prototypes` writes them beside the
prototype stores and carries, keeps and supersedes them by the same rules; `Brain._restore_record`
reads them back. Each is `{"bind": ..., "state": ...}`: `state` comes from the learner's own
`state_dict()`, `bind` names what the learner cannot check by itself (the perception encoder its input
comes from, the action names in order, the arm body, the arm record its unit ids belong to). A record
whose `bind` differs, or whose learner refuses its `state`, is refused whole.

A learner that is built on its first tick has nothing to load into at restart. Its record waits until
the code that builds it calls `built(name)`.

  PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.engine.learner_records
"""

import base64
import copy
import hashlib
import json
from array import array

from snn_data_lake.engine.autonomous_loop import ACTIONS
from snn_data_lake.faculties.affective_memory import AffectiveEpisodicStore
from snn_data_lake.faculties.allocentric_map import AllocentricMap
from snn_data_lake.faculties.recursive_tom import t082_false_beliefs
from snn_data_lake.infra._mathutils import finite_nest
from snn_data_lake.substrate.signal_calibrator import SignalCalibrator

#: The plain numbers and tables of the `policy` and `arm_gains` records.
POLICY_TABLES = ("_drive_value", "_percept_value", "_recall_value")
INF = float("inf")
#: name -> the range its learning rule keeps it in.
GAINS = {
    "pfc_gain": (0.0, 1.0),
    "curiosity_gain": (0.0, 1.0),
    "empowerment_gain": (0.0, 1.0),
    "_cur_mag": (0.0, INF),
    "_emp_mag": (0.0, INF),
    "_rint_base": (0.0, INF),
    "_r_ovr": (-2.0, 2.0),
    "_r_hab": (-2.0, 2.0),
    "_stn_gain": (0.0, 2.0),
    "_stn_base": (0.0, 1.0),
    "_conflict_base": (0.0, INF),
}
GAIN_COUNTS = ("_n_ovr", "_n_hab")
#: The `baselines` record's running averages: name -> its range. The first two are None until their
#: first sample.
BASELINES = {
    "_lc_base": (0.0, INF),
    "_margin_base": (0.0, INF),
    "_lg_base": (0.0, INF),
    "_nov_base": (0.0, INF),
    "_pc_surprise_ema": (0.0, INF),
    "_access_ema": (0.0, 1.0),
}

#: Records whose learner reads the perception encoder's output.
ENCODER_BOUND = ("attention", "percept_readout", "percept_surprise", "baselines", "crossmodal")
#: Records keyed by the arm's unit ids: each names the arm record written with it.
ARM_BOUND = ("arm_gains", "curiosity", "day_buffer")
#: Records whose learner is built by the first tick that needs it, at a width only that tick knows.
LAZY = (
    "jepa",
    "valence",
    "percept_readout",
    "percept_surprise",
    "predictive_coding",
    "amygdala",
    "agency",
    "surprise_progress",
    "growth_stop",
)

NAMES = (
    "jepa",
    "valence",
    "attention",
    "percept_readout",
    "percept_surprise",
    "predictive_coding",
    "simulator",
    "appraisal",
    "self_model",
    "control_value",
    "forward_model",
    "task_set",
    "amygdala",
    "policy",
    "arm_gains",
    "place",
    "affective_memory",
    "novelty",
    "baselines",
    "curiosity",
    "day_buffer",
    "crossmodal",
    "links",
    "interoception",
    "agency",
    "surprise_progress",
    "criticality",
    "climb",
    "growth_stop",
    "chat_beliefs",
)


def _within(value, low, high):
    return finite_nest(value) and low <= value <= high


def _tuples(key):
    return tuple(_tuples(k) for k in key) if isinstance(key, list) else key


def rows_of(table):
    """A table keyed by (what, action) as `[what, action, value]` rows: JSON has no tuple keys, and
    turns an integer key into text."""
    return [[what, action, value] for (what, action), value in table.items()]


def table_of(rows):
    """`rows_of` read back; ValueError on a bad row, an unknown action or a repeated key."""
    if type(rows) is not list:
        raise ValueError("not a list of rows")
    out = {}
    for what, action, value in rows:
        if action not in ACTIONS or not finite_nest(value):
            raise ValueError(f"bad row {[what, action, value]!r}")
        out[_tuples(what), action] = value
    if len(out) != len(rows):
        raise ValueError("a key is there twice")
    return out


class FixedList(list):
    """A list that is never edited, so its copies are itself. It equals, and prints as, the plain list."""

    __slots__ = ()

    def _refuse(self, *args, **kwargs):
        raise TypeError("a bound lesson plan is never edited: bind another one")

    append = extend = insert = remove = pop = clear = sort = reverse = _refuse
    __setitem__ = __delitem__ = __iadd__ = __imul__ = _refuse

    def __copy__(self):
        return self

    def __deepcopy__(self, memo):
        return self

    def __reduce_ex__(self, protocol):  # pickled as the plain list
        return list, (list(self),)


class LessonPlan(FixedList):
    """A bound lesson plan (`share_plan`) with the sha256 of its content, taken once."""

    __slots__ = ("digest",)

    def __init__(self, epochs, digest):
        super().__init__(epochs)
        object.__setattr__(self, "digest", digest)

    __setattr__ = __delattr__ = FixedList._refuse


def digest(state):
    return hashlib.sha256(json.dumps(state, sort_keys=True).encode("ascii")).hexdigest()


def pack_plan(plan):
    """An encoded lesson plan (a list of epochs, each a list of lessons) as each different lesson
    once plus the order. A plan of 1,600 epochs is 204,800 lessons of 128 kinds: 8.5 of the 9.2 MB
    a solved problem took in every saved learner (Dec 28 2026). Only `interaction_learner.json`
    holds this form; `unpack_plans` writes it out again before anything reads the learner."""
    kinds, order = {}, []
    for epoch in plan:
        for lesson in epoch:
            # repr tells 1, 1.0 and True apart
            order.append(kinds.setdefault(repr(lesson), (len(kinds), lesson))[0])
    code = "B" if len(kinds) <= 256 else "I"
    return {
        "__kind__": "plan",
        "items": [lesson for _, lesson in kinds.values()],
        "sizes": [len(epoch) for epoch in plan],
        "order": base64.b64encode(array(code, order).tobytes()).decode("ascii"),
    }


def unpack_plan(value):
    """The epochs `pack_plan` packed; ValueError on anything else."""
    if set(value) != {"__kind__", "items", "sizes", "order"}:
        raise ValueError("malformed checkpoint lesson plan")
    kinds, sizes, order = value["items"], value["sizes"], value["order"]
    if (
        type(kinds) is not list
        or type(order) is not str
        or type(sizes) is not list
        or any(type(n) is not int or n < 0 for n in sizes)
    ):
        raise ValueError("malformed checkpoint lesson plan")
    picks = array("B" if len(kinds) <= 256 else "I")
    picks.frombytes(base64.b64decode(order, validate=True))  # both refuse by ValueError
    if len(picks) != sum(sizes) or any(i >= len(kinds) for i in set(picks)):
        raise ValueError("malformed checkpoint lesson plan")
    lessons = iter(picks)
    return [[kinds[next(lessons)] for _ in range(n)] for n in sizes]


def _plan_homes(carriers):
    """The dict that holds each bound lesson plan of an encoded carrier map. A refused carrier is
    kept as it was saved, so it can hold anything (or be None): what is no carrier is passed over."""

    def fields(node):
        found = node.get("items") if type(node) is dict and node.get("__kind__") == "dict" else None
        return found if type(found) is dict else {}

    for carrier in fields(carriers).values():
        yield fields(fields(fields(carrier).get("factory")).get("engine_binding"))


def pack_plans(carriers):
    """Pack each bound lesson plan of an encoded carrier map, in place."""
    for home in _plan_homes(carriers):
        plan = home.get("schedule")
        if type(plan) is list and all(type(epoch) is list for epoch in plan):
            home["schedule"] = pack_plan(plan)


def unpack_plans(carriers):
    """Undo `pack_plans`, in place. A plan written out in full stays as it is."""
    for home in _plan_homes(carriers):
        plan = home.get("schedule")
        if type(plan) is dict and plan.get("__kind__") == "plan":
            home["schedule"] = unpack_plan(plan)


def _bound_plan(factory):
    """(the bound settings, their lesson plan) of a posed factory; the plan is None when there is none."""
    bound = factory.get("engine_binding") if type(factory) is dict else None
    plan = bound.get("schedule") if type(bound) is dict else None
    if isinstance(plan, list) and all(isinstance(epoch, list) for epoch in plan):
        return bound, plan
    return bound, None


def share_plan(factory):
    """Let a factory's plan hold each different lesson once and refuse every edit, with its digest beside it, in
    place: no later check reads it again (`posed_problem.plan_by_digest`). Nothing edits a plan after the bind, and
    every list in it is one more object that each run of Python's memory collector walks with all threads
    halted: a solved problem's plan is 411,201 lists, at most 1,985 with this. Two problems share none
    (reviewers A and B, 2027-01-02): a wrong edit would reach both."""
    bound, plan = _bound_plan(factory)
    if plan is not None and type(plan) is not LessonPlan:
        # repr tells 1, 1.0 and True apart
        digest, kinds = hashlib.sha256(repr(plan).encode()).hexdigest(), {}

        def once(lesson):
            key = repr(lesson)
            if key not in kinds:
                kinds[key] = _nest(FixedList, lesson)
            return kinds[key]

        bound["schedule"] = LessonPlan((FixedList(map(once, epoch)) for epoch in plan), digest)


def _nest(kind, x):
    """`x` with every list in it as a `kind`."""
    return kind(_nest(kind, v) for v in x) if isinstance(x, list) else x


def encode_carriers(carriers):
    """`_encode_state(carriers)`, with each lesson object of the bound plans encoded once. That function refuses a
    `LessonPlan`, and its file is pinned by the capacity table: saved readers are written out here."""
    from snn_data_lake.readout.interaction_learning import _encode_state

    slim, plans = dict(carriers), {}
    for pid, carrier in carriers.items():
        factory = carrier.get("factory") if type(carrier) is dict else None
        bound, plan = _bound_plan(factory)
        if plan is not None:
            plans[pid] = plan
            slim[pid] = {
                **carrier,
                "factory": {**factory, "engine_binding": {**bound, "schedule": None}},
            }
    encoded, done = _encode_state(slim), {}

    def once(lesson):
        if id(lesson) not in done:  # the carriers hold it, so its id is not given out again
            done[id(lesson)] = _encode_state(_nest(list, lesson))
        return done[id(lesson)]

    for pid, home in zip(slim, _plan_homes(encoded), strict=True):
        if pid in plans:
            home["schedule"] = [[once(x) for x in epoch] for epoch in plans[pid]]
    return encoded


def chat_snapshot(ixn):
    """The chat learner's `_snapshot()`, its saved readers written out too. ["state"] is its `state_dict()`."""
    bare = copy.copy(ixn)  # the live learner's attributes are never swapped
    bare._g9_carriers = {}
    snap = bare._snapshot()
    snap["state"]["tree"]["attrs"]["_g9_carriers"] = encode_carriers(ixn._g9_carriers)
    return snap


class LearnerRecords:
    """The records of one brain. `encoder` and `audio` identify its two perception encoders (None
    without one)."""

    def __init__(self, brain, encoder, audio=None):
        self._b = brain
        self._encoder, self._audio = encoder, audio
        self._fresh = {}  # name -> digest of the learner's state before it learned or loaded anything
        for name in NAMES:
            self.note_fresh(name)

    # ---- the live objects ------------------------------------------------------------------------
    def _live(self, name):
        """The live learner behind a record, or None while it is not built (or is switched off)."""
        b, loop = self._b, self._b.brain
        arm = loop.arm
        return {
            "jepa": arm.jepa,
            "valence": arm._valence,
            "attention": b._learned_attn,
            "percept_readout": b._percept_readout,
            "percept_surprise": b._percept_surprise,
            "predictive_coding": loop._pc,
            "simulator": b._cfsim,
            "appraisal": b._affect_appraisal,
            "self_model": b._gsm,
            "control_value": b._learned_evc,
            "forward_model": arm.efferent._fm,
            "task_set": b._task_set,
            "amygdala": arm.amyg,
            "policy": b,
            "arm_gains": arm,
            "place": arm._allo if b._grid_place is not None and b._grid_can is not None else None,
            "affective_memory": arm._affmem,
            "novelty": b._novelty,
            "baselines": b,
            "curiosity": arm.curiosity,
            "day_buffer": b.buffer,
            "crossmodal": b._xmodal,
            "links": b._reentrant,
            "interoception": b._insula if b._thal_relay is not None else None,
            "agency": arm._agency,
            "surprise_progress": b._lp,
            "criticality": b._critic,
            "climb": arm,
            "growth_stop": b._growth_stop,
            "chat_beliefs": b._recursive_tom,
        }[name]

    def _bind(self, name, arm_id):
        arm = self._b.brain.arm
        if name == "crossmodal":  # an object is a sight and a sound
            return {"encoder": self._encoder, "audio": self._audio}
        if name in ENCODER_BOUND:
            return {"encoder": self._encoder}
        if name in ("simulator", "place"):
            return {"actions": list(ACTIONS)}
        if name == "task_set":  # its rule matrices are drawn from the seed
            return {"seed": self._b._seed}
        if name == "policy":
            return {"actions": list(ACTIONS), "drives": sorted(self._b._drive_w)}
        if name in ("forward_model", "climb"):
            return {"body": type(arm.arm).__name__}
        if name in ARM_BOUND:
            return {"arm": arm_id}
        return {}

    # ---- writing ---------------------------------------------------------------------------------
    def _state(self, name):
        live = self._live(name)
        if live is None:
            return None
        if name == "jepa":
            goal = self._b.brain.arm._z_goal
            return {"model": live.state_dict(), "goal": None if goal is None else list(goal)}
        if name == "policy":
            return {
                "drive_w": dict(live._drive_w),
                "rpe_base": live._rpe_base,
                "learned_latency": live._learned_latency,
                **{t: rows_of(getattr(live, t)) for t in POLICY_TABLES},
            }
        if name == "arm_gains":
            return {
                **{k: getattr(live, k) for k in (*GAINS, *GAIN_COUNTS)},
                "paid": bool(live._paid),
                "visits": rows_of(live._visits),
                "rext_base": [[u, v] for u, v in live._rext_base.items()],
            }
        if name == "place":
            return {
                "value": rows_of(self._b._place_value),
                **{k: part.state_dict() for k, part in self._place_parts().items()},
                "grid_xy": self._b._grid_can_xy and list(self._b._grid_can_xy),
                "grid_prev": self._b._grid_can_prev and list(self._b._grid_can_prev),
            }
        if name == "baselines":
            arm, mood = self._b.brain.arm, self._b._affect_int
            return {
                **{k: getattr(live, k) for k in BASELINES},
                "conflict": live._metacog._conf_base,
                "reliability": live._metacog._rel_q.snapshot(),
                "mood": None if mood is None else mood._mood_slow,
                "percept": None if arm._sal_ema is None else list(arm._sal_ema),
                "salience": [arm._sal_base, arm._sal_n],
            }
        if name == "links":
            return {t: [[w, *k] for k, w in getattr(live, t).items()] for t in ("_assoc", "_use")}
        if name == "interoception":
            relay = self._b._thal_relay
            return {
                "insula": [live._mean, live._var, live._seen],
                "relay": [relay._mean, relay._rise, relay._seen],
            }
        if name == "climb":
            return dict(live._climb)
        if name == "chat_beliefs":
            return {"about": self._b._tom_obj, "told": live.state_dict()}
        return live.state_dict()

    def _place_parts(self):
        return {
            "map": self._b._grid_place,
            "grid": self._b._grid_can,
            "position": self._b.brain.arm._allo,
        }

    def record(self, name, arm_id):
        """(the sub-record to write, whether the live learner has learned anything). None for a learner
        that is not built or still is as it was built."""
        state = self._state(name)
        if state is None or digest(state) == self._fresh.get(name):
            return None, False
        return {"bind": self._bind(name, arm_id), "state": state}, True

    # ---- reading ---------------------------------------------------------------------------------
    def note_fresh(self, name):
        try:
            state = self._state(name)
        except (
            Exception
        ):  # a learner that cannot be written counts as moved, and its flush says why
            state = None
        if state is not None:
            self._fresh[name] = digest(state)

    def waits(self, name, rec):
        """True if this record's learner is only built, or only gets the record's width, on a later
        tick."""
        live = self._live(name)
        if name == "amygdala" and live is not None:
            return rec["state"].get("n") != live.n
        return name in LAZY and live is None

    def load(self, name, rec, arm_id):
        """Load a record into its live learner; False, with the learner unchanged, if it is refused."""
        if not isinstance(rec, dict) or rec.get("bind") != self._bind(name, arm_id):
            return False
        arm, state = self._b.brain.arm, rec["state"]
        if name == "place" and arm._allo is None and arm._allo_on:
            arm._allo = AllocentricMap(seed=arm._seed)
            self.note_fresh(name)
        if name == "affective_memory" and arm._affmem is None and arm._affmem_on:
            arm._affmem = AffectiveEpisodicStore(capacity=256)
            self.note_fresh(name)
        live = self._live(name)
        if live is None:
            return False
        special = getattr(self, f"_load_{name}", None)
        return bool(special(live, state) if special else live.load_state_dict(state))

    def _load_jepa(self, jepa, d):
        goal = d["goal"]
        if goal is not None and not finite_nest(goal, jepa.L):
            return False
        if not jepa.load_state_dict(d["model"]):
            return False
        self._b.brain.arm._z_goal = goal
        return True

    def _load_policy(self, brain, d):
        weights, base, latency = d["drive_w"], d["rpe_base"], d["learned_latency"]
        tables = {t: table_of(d[t]) for t in POLICY_TABLES}
        if weights.keys() != brain._drive_w.keys():
            return False
        if not all(_within(v, 0.0, 1.0) for v in weights.values()):
            return False
        if not all(_within(v, -1.0, 1.0) for table in tables.values() for v in table.values()):
            return False
        if not (_within(base, 0.0, INF) and type(latency) is int and latency >= 0):
            return False
        brain._drive_w = {k: weights[k] for k in brain._drive_w}
        brain._rpe_base, brain._learned_latency = base, latency
        for t, table in tables.items():
            setattr(brain, t, table)
        return True

    def _load_arm_gains(self, arm, d):
        visits, rext = table_of(d["visits"]), dict(d["rext_base"])
        if (
            not all(_within(d[k], *span) for k, span in GAINS.items())
            or type(d["paid"]) is not bool
        ):
            return False
        if not all(
            type(n) is int and n >= 0 for n in (*(d[k] for k in GAIN_COUNTS), *visits.values())
        ):
            return False
        if not self._arm_units((*rext, *(u for u, _ in visits))):
            return False
        if not all(_within(v, -1.0, 1.0) for v in rext.values()):
            return False
        for k in (*GAINS, *GAIN_COUNTS):
            setattr(arm, k, d[k])
        arm._paid, arm._visits, arm._rext_base = d["paid"], visits, rext
        return True

    def _load_place(self, _allo, d):
        """All four together or none: a part that refuses puts the earlier ones back."""
        value, xy, prev = table_of(d["value"]), d["grid_xy"], d["grid_prev"]
        if not all(p is None or finite_nest(p, 2) for p in (xy, prev)):
            return False
        if not all(_within(v, -1.0, 1.0) for v in value.values()):
            return False
        parts = self._place_parts()
        states = {k: d[k] for k in parts}  # a missing part raises here, before any load
        before = {k: part.state_dict() for k, part in parts.items()}
        try:
            done = all(part.load_state_dict(states[k]) for k, part in parts.items())
        except Exception:
            done = False
        if not done:
            for k, part in parts.items():
                part.load_state_dict(before[k])
            return False
        self._b._place_value = value
        self._b._grid_can_xy = xy and tuple(xy)
        self._b._grid_can_prev = prev and tuple(prev)
        return True

    def _load_baselines(self, brain, d):
        arm, metacog, mood = self._b.brain.arm, brain._metacog, brain._affect_int
        for k, span in BASELINES.items():
            if not (_within(d[k], *span) or (d[k] is None and getattr(brain, k) is None)):
                return False
        percept, (base, n) = d["percept"], d["salience"]
        if percept is not None and not finite_nest(percept, len(percept)):
            return False
        if not (_within(base, 0.0, INF) and type(n) is int and n >= 0):
            return False
        if not (d["conflict"] is None or finite_nest(d["conflict"])):
            return False
        if (d["mood"] is None) != (mood is None) or not (mood is None or finite_nest(d["mood"])):
            return False
        reliability = _quantile(d["reliability"], metacog._rel_q.q.p)
        if reliability is None:
            return False
        for k in BASELINES:
            setattr(brain, k, d[k])
        metacog._conf_base, metacog._rel_q.q = d["conflict"], reliability
        if mood is not None:
            mood._mood_slow = d["mood"]
        arm._sal_ema, arm._sal_base, arm._sal_n = percept, base, n
        return True

    def _load_curiosity(self, drive, d):
        return self._arm_units(row[0] for row in d["ctx"]) and drive.load_state_dict(d)

    def _load_day_buffer(self, buffer, d):
        return self._arm_units(row[0] for row in d["rows"]) and buffer.load_state_dict(d)

    def _arm_units(self, ids):
        units = self._b.brain.arm.learner.n_units
        return all(type(u) is int and 0 <= u < units for u in ids)

    def _load_crossmodal(self, binder, d):
        if not binder.load_state_dict(d):
            return False
        self._b._xmodal_known = set(binder.objects)
        return True

    def _load_links(self, workspace, d):
        tables = {}
        for t in ("_assoc", "_use"):
            tables[t] = {(who, _tuples(content)): w for w, who, content in d[t]}
            if len(tables[t]) != len(d[t]) or not all(type(who) is str for who, _ in tables[t]):
                return False
            if not all(_within(w, 0.0, 1.0) for w in tables[t].values()):
                return False
        workspace._assoc, workspace._use = tables["_assoc"], tables["_use"]
        return True

    def _load_interoception(self, insula, d):
        relay = self._b._thal_relay
        (mean, var, seen), (relay_mean, rise, relay_seen) = d["insula"], d["relay"]
        for live, table in (
            (insula._mean, mean),
            (insula._var, var),
            (relay._mean, relay_mean),
            (relay._rise, rise),
        ):
            if live.keys() != table.keys() or not all(finite_nest(v) for v in table.values()):
                return False
        if not all(type(n) is int and n >= 0 for n in (seen, relay_seen)):
            return False
        if min(var.values()) < 0.0:
            return False
        # in the live order: the lake sorts keys, and a sum over channels follows the order
        insula._mean = {k: mean[k] for k in insula._mean}
        insula._var = {k: var[k] for k in insula._var}
        relay._mean = {k: relay_mean[k] for k in relay._mean}
        relay._rise = {k: rise[k] for k in relay._rise}
        insula._seen, relay._seen = seen, relay_seen
        return True

    def _load_chat_beliefs(self, tracker, d):
        if not (d["about"] is None or type(d["about"]) is str):
            return False
        if not tracker.load_state_dict(d["told"]):
            return False
        first, nested = t082_false_beliefs(tracker)  # derived after every statement
        self._b._tom_obj, self._b._false_beliefs = d["about"], first + nested
        return True

    def _load_climb(self, arm, d):
        if not all(command in ACTIONS and finite_nest(dz) for command, dz in d.items()):
            return False
        arm._climb = dict(d)
        return True


def _quantile(d, p):
    """A `SignalCalibrator.snapshot()` as its running quantile, or None if it is not one for `p`."""
    if d["p"] != p or type(d["_n_seen"]) is not int or d["_n_seen"] < 0:
        return None
    filled = d["_n_seen"] >= 5
    for k in ("_q", "_np", "_npd", "_dnp"):
        if not (finite_nest(d[k], 5) if filled else d[k] is None):
            return None
    if not (d["_buf"] is None if filled else finite_nest(d["_buf"], d["_n_seen"])):
        return None
    return SignalCalibrator("", p=p).load(d).q


def main():
    table = {(3, "HOLD"): 0.5, (("w", "door"), "ENGAGE"): -0.25, ("7@1", "RELEASE"): 1.0}
    assert table_of(json.loads(json.dumps(rows_of(table)))) == table
    for bad in ([[3, "FLY", 0.5]], [[3, "HOLD", float("nan")]], [[3, "HOLD", 1.0]] * 2, {}):
        try:
            table_of(bad)
        except ValueError:
            continue
        raise AssertionError(f"accepted {bad!r}")
    assert len(NAMES) == 30 and {*LAZY, *ENCODER_BOUND, *ARM_BOUND} <= set(NAMES)
    print("learner_records: 30 records; integer, text and pair keys come back as they were: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
