r"""G6 / T114 part (e): the staged sleep-bout RUNNER (R3's interface), its participation census and its
fabrication guard. Evaluation (learning OFF) is R3's; persistence and the interrupted-vs-uninterrupted check
are R2's; this module only executes a bout and reports it.

Pre-registration: specs/022-unified-brain-arc/evidence/g6-sleep-durable-memory.md, frozen at P0 (df19f61e):
section 2.7 (the runner, its carriers, G6's own (e) instruments), 2.11 (C16, C17, C19, C20's declaration),
2.13 P3b; the ruling that the BUILD does not wait on R3's verdicts (DEPENDENCIES ruling 2).

  run_bout(brain, stages, *, rng_seed) -> BoutReport
    stages: ordered [(name in {"nrem", "rem", "flat"}, {"presentations": int, "structural_candidates": int | None})]
    "nrem" -- ONE presentation = one eligible stored interaction (the learner's own replay ring; held-out
              entries never eligible) re-driven through the REAL learner with its recorded label:
              `interact(code, label, _record=False)`, exactly the live sleep replay's unit (T058).
    "rem"  -- integration/refinement over items ALREADY replayed in this bout: ONE presentation = a SYNTHETIC
              recombination (the elementwise mean of two already-replayed codes), refused by the fabrication
              guard if it carries any observed/label/reward flag, driven FORWARD only (no deposit, no reward)
              and followed by the learner's own label-free Benna-Fusi rest (`relax`) on the row it activates.
              A synthetic item never becomes a lake event, ring entry, label or held-out read (R3's K10).
    "flat" -- the equal-compute control: nrem's unit, one stage carrying the summed presentations.
    "noise" / "noise_uniform" -- EXPLORATORY drive controls (G6-RESEARCH-1221-WEIGHING, 2026-12-21; not in any
              frozen family): rem's unit (forward only + `relax`, fabrication-guarded, never a lake event) on a
              SYNTHETIC code. "noise": a RING-MARGINAL SURROGATE (reviewer A): each element drawn independently
              from that element's values across the eligible ring (at most 64 entries), so neither rates nor
              spike orders are matched; starves on an empty ring. "noise_uniform": each element uniform on
              [0, 1) (no ring needed: the naive-brain control's drive). Both draw on the runner RNG only, so
              R2's redo reproduces them from the plan. Conclusions drawn with them are scoped to a 64-entry ring.
              Deviation, recorded (reviewer B): Golden 2022 drove sleep with Poisson noise at each neuron's
              awake rate; here the drive is a stimulus code read through the rank-order encoder, so the
              uniform twin is iid uniform per element (a random spike order), not a rate-matched Poisson.
              ONE-WAY DOOR (reviewer B): a lake holding a bout plan with these names cannot be redone by a
              build that predates them (that build's `decode_bout` refuses the name); red kept.
    "rem_v2" -- PROFILE staged-bout.v2 (docs/handoff/G6-REM-RELAX-ROW-1221.md): ONLY the replay-on
              prereg's arm (docs/handoff/G6-REM-V2-PREREG-DRAFT-1221.md), never a default; nothing in src but
              this runner names it (static red; the prereg driver and tests are the only callers). Rem's
              presentation, but EVERY cascaded row is relaxed one step (the forward argmax is computed and
              reported only). The relax therefore no longer depends on the code: under v2, REM is a scheduled
              rest (red: different codes leave byte-equal weights), and C19's equal presentations no longer
              mean equal relax work (relax steps are reported per row). A plan with any v2 stage is written as
              staged-bout.v2; every other plan stays staged-bout.v1, byte-identical, so v1 bouts redo exactly
              forever. The drive stages are v1 only.
  LIFECYCLE (reviewers A+B, 2026-12-21) of the opt-in stages (rem_v2 and the two drive stages): if their read
  does not adopt them, a dated line adds them to NEW_PLANS_REFUSED: `bout_payload` then refuses a NEW plan
  naming them, while `decode_bout` and R2's redo keep reading a plan a lake already holds. Throwaway homes only.
  The order is a parameter (the stage-shuffle control). Every draw comes from ONE runner RNG seeded by
  `rng_seed`; no draw is conditional on wall time or another RNG, so R2's redo reproduces the bout from its
  carriers (`bout_rng_draws` counted). Pause reasons: budget | plateau | interference | wake_request (the
  last three only when the caller supplies `validate` / `wake_request`). The runner never ticks the brain,
  never advances wake chronology and never issues a motor command (asserted on `brain._step`).

  PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.engine.staged_sleep_bout   (self-check, brain-free)
"""

import copy
import json
import random
from dataclasses import asdict, dataclass, field

STAGE_NAMES = ("nrem", "rem", "flat", "noise", "noise_uniform", "rem_v2")
DRIVE_STAGES = ("noise", "noise_uniform")  # exploratory synthetic-drive controls (2026-12-21)
V2_STAGES = ("rem_v2",)  # profile staged-bout.v2: every cascaded row relaxed (opt-in)
PROFILES = ("staged-bout.v1", "staged-bout.v2")
#: opt-in stages retired for NEW plans by a dated line (see LIFECYCLE); redo of a held plan is unaffected.
#: 2026-12-21: rem_v2 NOT ADOPTED by its counted adoption screen (prereg r2 frozen b04479c1b; record + RESULT
#: docs/handoff/g6-rem-v2-screen-1221/ at 97f7e3d60; both branches NOT ADOPTED, confirmed by reviewers A+B).
NEW_PLANS_REFUSED = frozenset({"rem_v2"})


def plan_profile(names):
    """v2 iff the plan holds a v2 stage; drive stages never mix with v2 (they stay pinned to v1)."""
    names = list(names)
    if any(n in V2_STAGES for n in names):
        if any(n in DRIVE_STAGES for n in names):
            raise ValueError("a v2 plan may not carry the v1-pinned drive stages")
        return "staged-bout.v2"
    return "staged-bout.v1"


PAUSES = ("budget", "plateau", "interference", "wake_request")
PLATEAU_CHECKS = (
    3  # sustained plateau = no validation gain over this many consecutive checks (session call)
)

# 2026-10-13 owner2106 composition: this helper delegates, it introduces no learning rule.
GRADIENT_CLAIM = {
    "learner_bout": (
        "NOT_A_RULE",
        "Delegates to the existing staged runner on the staged learner; no update formula is "
        "computed here. The caller owns R2 effect admission.",
    ),
}

# distinct-from: readout/interaction_learning.py::replay -- the live per-tick replay of k ring draws on the
#   learner's OWN rng; this runner executes a STAGED bout of registered presentations on one runner RNG and
#   reports carriers for R2's redo. It calls the learner's own `interact` / `respond` and the stack's own
#   `relax`; no learning rule is re-spelled here. Site read.


class FabricationRefused(Exception):
    """A synthetic item carried an observed / label / reward flag (C16)."""


@dataclass
class Item:
    code: list
    label: object = None
    reward: object = None
    observed: bool = False
    synthetic: bool = False


def guard(item):
    """THE fabrication guard: a SYNTHETIC item may carry no observed flag, no label and no reward."""
    if item.synthetic and (item.observed or item.label is not None or item.reward is not None):
        raise FabricationRefused(
            f"synthetic item flagged observed={item.observed} label={item.label!r}"
        )
    return item


class CountingRng:
    """ONE runner RNG; every draw counted (R2's `bout_rng_draws` slot)."""

    def __init__(self, seed):
        self._r = random.Random(f"g6.bout:{seed}")
        self.draws = 0

    def randrange(self, n):
        self.draws += 1
        return self._r.randrange(n)

    def random(self):
        self.draws += 1
        return self._r.random()


@dataclass
class StageReport:
    name: str
    budget: int
    presentations: int = 0
    deposits: int = 0
    consolidate_calls: int = 0
    structural_edits: int = 0
    synthetic: int = 0
    refused: int = 0
    starved: int = (
        0  # budget NOT spent because the stage had nothing to draw (empty ring / < 2 replayed)
    )
    populations: list = field(
        default_factory=list
    )  # participation census: populations whose weights changed
    relaxed: dict = field(default_factory=dict)  # v2 stages only: {row index: relax steps}


@dataclass
class BoutReport:
    stages: list
    pause_reason: str
    bout_rng_draws: int
    carriers: list  # per presentation: {stage_index, stage_name, presentations_spent, pending, bout_rng_draws}

    def total_presentations(self):
        return sum(s.presentations for s in self.stages)

    def to_dict(self):
        # v1 records stay byte-identical: `relaxed` is written only for a v2 stage
        d = asdict(self)
        for st in d["stages"]:
            if not st["relaxed"]:
                del st["relaxed"]
        return d


# ---- populations for the participation census (the legacy learned circuits; born units join via `extra`) ----
def populations(brain, extra=None):
    """{label: flat weight snapshot} of every learned population the census reads."""
    out = {"legacy:ixn": [w for n in brain.brain._ixn.neurons for w in n.w]}
    att = getattr(brain, "attractor", None)
    if att is not None:
        out["legacy:attractor"] = [w for row in att.W for w in row]
    neuro = getattr(brain, "neuro", None)
    model = getattr(neuro, "_model", None) if neuro is not None else None
    if model is not None and getattr(model, "W", None) is not None:
        out["legacy:grower"] = [float(x) for x in model.W.reshape(-1).tolist()]
    for k, read in (extra or {}).items():
        out[k] = list(read())
    return out


def changed(before, after):
    return sorted(k for k in after if k not in before or before[k] != after[k])


def participation_red(report, solved_populations):
    """C17: red when no measured change happened OUTSIDE the solved problem's populations."""
    moved = {p for s in report.stages for p in s.populations}
    return not (moved - set(solved_populations))


def check_compute(staged, flat):
    """C19: a staged bout and its flat control must report the same total REALIZED presentations (a stage
    that starved spent less than its budget; `StageReport.starved` names it)."""
    return staged.total_presentations() == flat.total_presentations()


def stages_total(stages):
    return sum(int(b["presentations"]) for _, b in stages)


def flat_of(stages):
    """The equal-compute control of a staged list: one 'flat' stage with the summed presentations."""
    return [("flat", {"presentations": stages_total(stages), "structural_candidates": None})]


def _eligible_ring(ixn):
    """Replay-eligible ring entries: `teach` is the ONLY problem split sleep may replay (2.4); a key carrying
    any other split (validation, future, future_d, heldout, or one not yet invented) is never eligible. Entries
    with no split are the legacy learner's own teaching and stay eligible."""
    out = []
    for code, fb, key in ixn._replay:
        split = key.get("split") if isinstance(key, dict) else None
        if split in (None, "teach") and isinstance(fb, str):
            out.append((code, fb, key))
    return out


def bout_payload(stages, rng_seed, *, _held=False):
    """Owner2106, 2026-10-13: versioned deterministic plan, without synthetic items. `_held`: the canonical
    re-encode of a plan a lake already holds (decode_bout), exempt from NEW_PLANS_REFUSED."""
    if type(rng_seed) is not int:
        raise ValueError("R2 sleep_bout seed must be an integer")
    if not _held and any(name in NEW_PLANS_REFUSED for name, _ in stages):
        raise ValueError("R2 sleep_bout stage retired for new plans (LIFECYCLE)")
    profile = plan_profile(name for name, _ in stages)
    plan = []
    for name, budget in stages:
        if (
            type(budget) is not dict
            or set(budget) != {"presentations", "structural_candidates"}
            or type(name) is not str
            or name not in STAGE_NAMES
            or type(budget["presentations"]) is not int
            or budget["presentations"] < 0
            or not (
                budget["structural_candidates"] is None
                or type(budget["structural_candidates"]) is int
                and budget["structural_candidates"] == 0
            )
        ):
            raise ValueError("R2 sleep_bout stage plan refused")
        plan.append([name, budget["presentations"], budget["structural_candidates"]])
    return json.dumps(
        {"profile": profile, "seed": rng_seed, "stages": plan},
        sort_keys=True,
        separators=(",", ":"),
    )


def decode_bout(payload):
    """Unknown or malformed bout profiles refuse by name, even before a checkpoint cursor."""
    try:
        data = json.loads(payload)
        if (
            type(data) is not dict
            or set(data) != {"profile", "seed", "stages"}
            or data["profile"] not in PROFILES
            or type(data["stages"]) is not list
            or any(type(s) is not list or len(s) != 3 for s in data["stages"])
        ):
            raise ValueError("unknown profile or malformed plan")
        stages = [
            (s[0], {"presentations": s[1], "structural_candidates": s[2]}) for s in data["stages"]
        ]
        if bout_payload(stages, data["seed"], _held=True) != payload:
            raise ValueError("noncanonical payload")
        return stages, data["seed"]
    except (TypeError, ValueError, KeyError) as exc:
        raise ValueError(f"R2 sleep_bout payload refused: {exc}") from exc


def bout_progress(report):
    return {
        "drawn": json.dumps(report.carriers, sort_keys=True, separators=(",", ":")),
        "presentations_spent": str(report.total_presentations()),
    }


def learner_bout(ixn, stages, seed):
    """Same runner on the staged learner during preview/reconciliation; no other Brain effects."""
    from types import SimpleNamespace

    proxy = SimpleNamespace(brain=SimpleNamespace(_ixn=ixn), _plasticity=ixn.stack, _step=0)
    return _run_bout(proxy, stages, rng_seed=seed)


def run_bout(brain, stages, *, rng_seed, validate=None, wake_request=None, extra_populations=None):
    """Persistent bouts use the same R2 admission boundary (owner2106, 2026-10-13)."""
    if getattr(brain, "_persist", False):
        if validate is not None or wake_request is not None:
            raise ValueError("R2 sleep_bout validation/wake callbacks are unbound")
        return brain._r2_run_bout(stages, rng_seed=rng_seed, extra_populations=extra_populations)
    return _run_bout(
        brain,
        stages,
        rng_seed=rng_seed,
        validate=validate,
        wake_request=wake_request,
        extra_populations=extra_populations,
    )


PART_SEEDS = 1000  # a night's part i runs on seed rng_seed * PART_SEEDS + i


class NightRefused(Exception):
    """This night can't go on from what the lake and the learner hold: NIGHT_TAUGHT_INTO, NIGHT_OUT_OF_ORDER,
    or NIGHT_MOVED (the learner is not as the last part left it)."""


def night_parts(stages, rng_seed):
    """[(stages, seed)]: the stage list cut before each `flat` and where another stage follows a `rem`. Each part
    is one ordinary bout: a night can stop between two, and `rem` recombines what its own part replayed."""
    parts = [[]]
    for stage in stages:
        after_rem = parts[-1] and parts[-1][-1][0] == "rem" and stage[0] != "rem"
        if after_rem or parts[-1] and stage[0] == "flat":
            parts.append([])
        parts[-1].append(stage)
    if len(parts) > PART_SEEDS:
        raise ValueError(f"a night has at most {PART_SEEDS} parts, not {len(parts)}")
    return [(part, rng_seed * PART_SEEDS + i) for i, part in enumerate(parts)]


def _night_state(brain, cursor=None):
    """The learner's state digests with its place in the journal set to `cursor`: a bout's saved digests hold
    the place before it, and events that teach nothing (a percept) move that place."""
    from snn_data_lake.substrate.learner_events import sleep_digests

    learner = copy.copy(brain.brain._ixn)
    learner._cursor = cursor
    return sleep_digests(learner, brain._rewirer)


def _parts_done(brain, parts):
    """How many of the night's parts the lake holds: its first ones, in order, with no lesson in between, the
    learner still as the last of them left it."""
    from snn_data_lake.readout.interaction_learning import event_order
    from snn_data_lake.substrate.home import iter_episodes
    from snn_data_lake.substrate.learner_events import KIND_SPECS

    plan = [bout_payload(stages, seed) for stages, seed in parts]
    done, before, last = 0, None, None
    for event in iter_episodes(kinds=set(KIND_SPECS) - {"ctxread"}):
        open_night = 0 < done < len(plan)
        if event["kind"] in ("teach", "turn") and open_night:
            raise NightRefused("NIGHT_TAUGHT_INTO: a lesson came after this night's first part")
        if event["kind"] == "sleep_bout":
            if event["bout"] in plan[done:][:1]:
                done, last = done + 1, (event, before)
            elif event["bout"] in plan or open_night:
                raise NightRefused("NIGHT_OUT_OF_ORDER: a bout is saved out of its place")
        before = event_order(event["event_id"])
    if 0 < done < len(plan):
        event, cursor = last
        if any(event[k] != v for k, v in _night_state(brain, cursor).items()):
            raise NightRefused("NIGHT_MOVED: the learner is not as this night's last part left it")
    return done


def run_night(brain, stages, *, rng_seed, stop=None):
    """G6 (e), docs/handoff/G6-SOLVE-SLEEP-DESIGN-1228.md: a longer sleep as saved parts. `stop()` is asked
    before each part. The same call in a later process does the parts the lake does not hold yet, so a stopped
    night ends as the uninterrupted one; a night already whole does nothing. Returns (reports of the parts
    run now, parts done, parts in all). A saving brain only. P3 DISPOSITION, dated 2026-12-28 (reviewer B): no live
    caller, only `sleep_length_arms`; owner = thread "Let solved problems ask for sleep"; removed in the
    first batch after 33, at the latest 2027-03-31. Removal agreed by A and B on 2027-01-01; nothing uses it."""
    if not getattr(brain, "_persist", False):
        raise ValueError("run_night needs a saving brain: the lake holds how far the night got")
    parts = night_parts(stages, rng_seed)
    done, reports, left = _parts_done(brain, parts), [], None
    for part, seed in parts[done:]:
        if stop is not None and stop():
            break
        if left is not None and _night_state(brain) != left:
            raise NightRefused("NIGHT_MOVED: the learner is not as this night's last part left it")
        reports.append(run_bout(brain, part, rng_seed=seed))
        left = _night_state(brain)
    return reports, done + len(reports), len(parts)


def _run_bout(brain, stages, *, rng_seed, validate=None, wake_request=None, extra_populations=None):
    """Execute one bout; see the module docstring. `validate()` -> a score (higher is better) read by the
    caller with learning OFF; `wake_request()` -> bool."""
    for name, b in stages:
        if b.get("structural_candidates") not in (
            None,
            0,
        ):  # P3: no consumer exists yet, so no silent no-op
            raise ValueError(
                f"stage {name!r}: structural_candidates={b['structural_candidates']!r} has no consumer "
                "(accepted only as None or 0 until a structural rewirer consumes it)"
            )
        if name not in STAGE_NAMES or int(b.get("presentations", -1)) < 0:
            raise ValueError(f"bad stage {name!r} {b!r}; names are {STAGE_NAMES}")
    ixn = brain.brain._ixn
    stack = getattr(brain, "_plasticity", None)
    rng = CountingRng(rng_seed)
    step0 = brain._step
    ring = _eligible_ring(ixn)
    replayed = []
    reports, carriers = [], []
    pause = "budget"
    best = validate() if validate else None
    start = best
    flat_checks = 0
    deposits = [0]
    o_dep = ixn._deposit
    had_own = "_deposit" in vars(ixn)  # a class-level method must not become instance state

    def dep(*a, **k):
        deposits[0] += 1
        return o_dep(*a, **k)

    ixn._deposit = dep
    try:
        for si, (name, b) in enumerate(stages):
            rep = StageReport(name=name, budget=int(b["presentations"]))
            before = populations(brain, extra_populations)
            c0 = stack.consolidation_calls() if stack is not None else 0
            d0 = deposits[0]
            for _ in range(rep.budget):
                if wake_request is not None and wake_request():
                    pause = "wake_request"
                    break
                if name in ("nrem", "flat"):
                    if not ring:
                        break
                    code, fb, key = ring[rng.randrange(len(ring))]
                    item = guard(Item(list(code), label=fb, observed=True))
                    ixn.interact(item.code, item.label, _record=False, _key=key)
                    replayed.append(list(code))
                else:
                    if name == "noise":
                        if not ring:
                            break
                        dims = len(ring[0][0])
                        code = [ring[rng.randrange(len(ring))][0][j] for j in range(dims)]
                    elif name == "noise_uniform":
                        code = [rng.random() for _ in range(ixn.n_in)]
                    else:
                        if len(replayed) < 2:
                            break
                        a = replayed[rng.randrange(len(replayed))]
                        c = replayed[rng.randrange(len(replayed))]
                        code = [(x + y) / 2.0 for x, y in zip(a, c)]
                    try:
                        item = guard(Item(code, synthetic=True))
                    except FabricationRefused:
                        rep.refused += 1
                        continue
                    rep.synthetic += 1
                    li = ixn._argmax_label(
                        ixn.encode(item.code)
                    )  # forward only: no deposit, no reward
                    rows = range(len(ixn.neurons)) if name in V2_STAGES else (li,)
                    if stack is not None:
                        for r in rows:
                            settled = stack.relax(r, 1)
                            if settled is not None:
                                ixn.neurons[r].w = list(settled)
                                if name in V2_STAGES:
                                    rep.relaxed[r] = rep.relaxed.get(r, 0) + 1
                rep.presentations += 1
                carriers.append(
                    {
                        "stage_index": si,
                        "stage_name": name,
                        "presentations_spent": rep.presentations,
                        "pending": [],
                        "bout_rng_draws": rng.draws,
                    }
                )
                if validate is not None:
                    score = validate()
                    if start is not None and score < start - 1e-12:
                        pause = "interference"
                        break
                    if best is None or score > best + 1e-12:
                        best, flat_checks = score, 0
                    else:
                        flat_checks += 1
                        if flat_checks >= PLATEAU_CHECKS:
                            pause = "plateau"
                            break
            if pause == "budget":
                rep.starved = rep.budget - rep.presentations
            rep.deposits = deposits[0] - d0
            rep.consolidate_calls = (stack.consolidation_calls() if stack is not None else 0) - c0
            rep.populations = changed(before, populations(brain, extra_populations))
            reports.append(rep)
            if pause != "budget":
                break
    finally:
        if had_own:
            ixn._deposit = o_dep
        else:
            del ixn._deposit
    if brain._step != step0:
        raise AssertionError("the runner advanced wake chronology")
    if carriers:
        carriers[-1]["pause_reason"] = pause
    return BoutReport(
        stages=reports, pause_reason=pause, bout_rng_draws=rng.draws, carriers=carriers
    )


# R2's carrier format {class, where, boundary, owner, omission_red} (2.7; C20 is run by R2's R2-c6)
CARRIERS = [
    {
        "class": "bout progress",
        "where": "R2 sleep progress event (r2.v1)",
        "boundary": "end of each learner-affecting sleep tick",
        "owner": "R2 (slot) / G6 (value)",
        "omission_red": f"redo cannot place the bout at its {k}",
        "field": k,
    }
    for k in ("stage_index", "stage_name", "presentations_spent", "pending")
] + [
    {
        "class": "runner rng",
        "where": "R2 sleep progress event",
        "boundary": "end of each learner-affecting sleep tick",
        "owner": "R2 (slot) / G6 (value)",
        "omission_red": "redo draws a different item",
        "field": "bout_rng_draws",
    },
    {
        "class": "pause",
        "where": "R2 sleep progress event (bout's last tick only)",
        "boundary": "bout end",
        "owner": "R2 (slot) / G6 (value)",
        "omission_red": "a resumed bout re-enters a paused stage",
        "field": "pause_reason",
    },
]


# ================================================================================================
# self-check (brain-free): a stand-in learner exercising the runner's accounting
# ================================================================================================
class _Neuron:
    def __init__(self, n):
        self.w = [0.0] * n


class _Learner:
    def __init__(self, n=4, labels=("A", "B")):
        self.responses = list(labels)
        self.n_in = n
        self.neurons = [_Neuron(n) for _ in labels]
        self._replay = []

    def encode(self, s):
        return list(s)

    def _argmax_label(self, code):
        scores = [sum(w * x for w, x in zip(nr.w, code)) for nr in self.neurons]
        return scores.index(max(scores))

    def _deposit(self, li, code, d):
        self.neurons[li].w = [w + d * x for w, x in zip(self.neurons[li].w, code)]

    def interact(self, stimulus, feedback, _record=True, _key=None):
        self._deposit(self.responses.index(feedback), stimulus, 0.1)


class _Stack:
    def __init__(self, ixn):
        self.ixn, self.calls = ixn, 0

    def consolidation_calls(self):
        return self.calls

    def relax(self, i, steps):
        self.calls += 1
        return [w * 0.99 for w in self.ixn.neurons[i].w]


class _Brain:
    def __init__(self):
        class _LB:
            pass

        self.brain = _LB()
        self.brain._ixn = _Learner()
        self._plasticity = _Stack(self.brain._ixn)
        self._step = 0
        self.brain._ixn._replay = [
            ([1, 0, 0, 0], "A", None),
            ([0, 1, 0, 0], "B", None),
            ([0, 0, 1, 0], "A", {"split": "heldout"}),
        ]


def main():
    stages = [
        ("nrem", {"presentations": 6, "structural_candidates": None}),
        ("rem", {"presentations": 4, "structural_candidates": None}),
        ("nrem", {"presentations": 2, "structural_candidates": None}),
    ]
    b1, b2 = _Brain(), _Brain()
    r1 = run_bout(b1, stages, rng_seed=7)
    r2 = run_bout(b2, stages, rng_seed=7)
    assert r1.to_dict() == r2.to_dict() and r1.bout_rng_draws == r2.bout_rng_draws, (
        "one RNG -> redo-exact"
    )
    assert r1.total_presentations() == 12 and r1.pause_reason == "budget"
    assert r1.stages[0].deposits == 6 and r1.stages[1].deposits == 0 and r1.stages[1].synthetic == 4
    assert r1.stages[1].consolidate_calls == 4, (
        "rem = forward + the learner's own rest, never a deposit"
    )
    assert len(_eligible_ring(b1.brain._ixn)) == 2, (
        "held-out ring entries are never replay-eligible"
    )

    flat = run_bout(_Brain(), flat_of(stages), rng_seed=7)
    assert check_compute(r1, flat), "C19: flat carries the summed presentations"
    planted = run_bout(_Brain(), flat_of(stages[:2]) + [("flat", {"presentations": 3})], rng_seed=7)
    assert not check_compute(r1, planted), (
        "C19: one extra presentation must be refused as compute-unmatched"
    )
    # R3 refutation R1: a rem-first order starves (nothing replayed yet), spends less, and must be refused
    rem_first = run_bout(
        _Brain(), [("rem", {"presentations": 4}), ("nrem", {"presentations": 4})], rng_seed=7
    )
    assert rem_first.stages[0].starved == 4 and rem_first.stages[1].starved == 0, rem_first.stages
    assert not check_compute(
        rem_first,
        run_bout(
            _Brain(),
            flat_of([("rem", {"presentations": 4}), ("nrem", {"presentations": 4})]),
            rng_seed=7,
        ),
    )

    try:
        guard(Item([0.5] * 4, synthetic=True, observed=True))
        raise AssertionError("C16: a synthetic item flagged observed must be refused")
    except FabricationRefused:
        pass
    guard(Item([0.5] * 4, label="A", observed=True))  # a real item with its label passes

    assert participation_red(r1, {"legacy:ixn"}), "C17: touching only the solved populations reds"
    assert not participation_red(r1, {"born:p1"})

    seq = iter([0.5, 0.6, 0.4])
    r3 = run_bout(_Brain(), stages, rng_seed=7, validate=lambda: next(seq))
    assert r3.pause_reason == "interference", r3.pause_reason
    r4 = run_bout(_Brain(), stages, rng_seed=7, wake_request=lambda: True)
    assert r4.pause_reason == "wake_request" and r4.total_presentations() == 0
    assert r1.carriers[-1]["pause_reason"] == "budget" and {c["field"] for c in CARRIERS} >= {
        "stage_index",
        "stage_name",
        "presentations_spent",
        "pending",
        "bout_rng_draws",
        "pause_reason",
    }
    print(
        "staged_sleep_bout self-check OK: one RNG redo-exact (draws equal); nrem deposits, rem synthetic + rest "
        "only; held-out ring entries excluded; C19 flat equal and a planted extra presentation refused; C16 "
        "synthetic-observed refused; C17 solved-only participation reds; pauses interference + wake_request; "
        "carriers declared"
    )


if __name__ == "__main__":
    main()
