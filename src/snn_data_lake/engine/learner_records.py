"""
Which of the live brain's learners a restart gives back, beyond the prototype stores (P4b, section 7.2
of specs/022-unified-brain-arc/evidence/p4b-learner-persistence-DRAFT.md).

Eighteen named sub-records of `growing_learners.json`. `Brain._flush_prototypes` writes them beside the
prototype stores and carries, keeps and supersedes them by the same rules; `Brain._restore_record`
reads them back. Each is `{"bind": ..., "state": ...}`: `state` comes from the learner's own
`state_dict()`, `bind` names what the learner cannot check by itself (the perception encoder its input
comes from, the action names in order, the arm body, the arm record its unit ids belong to). A record
whose `bind` differs, or whose learner refuses its `state`, is refused whole.

A learner that is built on its first tick has nothing to load into at restart. Its record waits until
the code that builds it calls `built(name)`.

  PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.engine.learner_records
"""

import hashlib
import json

from snn_data_lake.engine.autonomous_loop import ACTIONS
from snn_data_lake.faculties.affective_memory import AffectiveEpisodicStore
from snn_data_lake.faculties.allocentric_map import AllocentricMap
from snn_data_lake.infra._mathutils import finite_nest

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

#: Records whose learner reads the perception encoder's output.
ENCODER_BOUND = ("attention", "percept_readout", "percept_surprise")
#: Records whose learner is built by the first tick that needs it, at a width only that tick knows.
LAZY = ("jepa", "valence", "percept_readout", "percept_surprise", "predictive_coding", "amygdala")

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


def digest(state):
    return hashlib.sha256(json.dumps(state, sort_keys=True).encode("ascii")).hexdigest()


class LearnerRecords:
    """The eighteen records of one brain. `encoder` identifies its perception encoder (None without
    one)."""

    def __init__(self, brain, encoder):
        self._b = brain
        self._encoder = encoder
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
        }[name]

    def _bind(self, name, arm_id):
        arm = self._b.brain.arm
        if name in ENCODER_BOUND:
            return {"encoder": self._encoder}
        if name in ("simulator", "place"):
            return {"actions": list(ACTIONS)}
        if name == "task_set":  # its rule matrices are drawn from the seed
            return {"seed": self._b._seed}
        if name == "policy":
            return {"actions": list(ACTIONS), "drives": sorted(self._b._drive_w)}
        if name == "forward_model":
            return {"body": type(arm.arm).__name__}
        if name == "arm_gains":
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
        units = arm.learner.n_units
        if not all(type(u) is int and 0 <= u < units for u in (*rext, *(u for u, _ in visits))):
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


def main():
    table = {(3, "HOLD"): 0.5, (("w", "door"), "ENGAGE"): -0.25, ("7@1", "RELEASE"): 1.0}
    assert table_of(json.loads(json.dumps(rows_of(table)))) == table
    for bad in ([[3, "FLY", 0.5]], [[3, "HOLD", float("nan")]], [[3, "HOLD", 1.0]] * 2, {}):
        try:
            table_of(bad)
        except ValueError:
            continue
        raise AssertionError(f"accepted {bad!r}")
    assert len(NAMES) == 18 and set(LAZY) | set(ENCODER_BOUND) <= set(NAMES)
    print("learner_records: 18 records; integer, text and pair keys come back as they were: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
