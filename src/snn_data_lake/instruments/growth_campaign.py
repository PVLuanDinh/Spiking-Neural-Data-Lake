"""specs/022 T111 (G3) P4b: the growth campaign's learner-independent instrument (pre-registration 2.8, 2.12, 2.12a).

BUILT here: the seed families and `preflight` (a confirmatory seed is refused unless it is the exact registered
block AND the lead's written go is entered), the arm table, the restricted solve/failure score R(arm, s) with the
size-grid failure penalty (2.8, Codex b1 G3 #6), the superiority contrasts D_sel / D_rand under ruling 9 (a
degenerate sample reads NOT MET), the "fewer neurons" licence (both arms solve on >= 6 of 8 seeds), the
non-inferiority reading under ruling 9a (a degenerate sample reads by its common value), and 2.12a's campaign
isolation: one fresh home per (seed, arm), the live lake refused, one frozen ledger snapshot digest per seed that
every paired arm must equal, and a child launched without its home that refuses to start.

BUILT 2026-12-05 (dev and fixture seeds only; no arm of 2.8 has been run on a registered family): the arm
runners' learner adapter `ArmLearner` over the taught learner's EXISTING grown-segment port (`_g9_context`
read by `posed_problem.chat_grown_drives` / `chat_grown_deposit`; no second port, P2), with the registered
attempt (E = 400, early end at the first stable-10 run of validation reads, the actual epochs recorded: the
2026-10-15 amendment's 2.6 debt), the trace-trained `targeted_source` (2.5, against the CURRENT drives, D4),
and `run_arm` for INCUMBENT, TARGETED and SHAM.

The six values the registration left open are fixed by the DATED PRE-DATA AMENDMENT 2026-12-05 (owner-ruled; V1-V6 in
g3-growth-loop.md): `random_source` (V1), `presized_outcome` (V2), K = 4 candidates per slot selected by Eq. 6 on
validation (V3), gamma 0 (V4: plain `latency`, no column coupling), T_POST_G and TRAIN (V5), INCUMBENT taught the
targeted arm's epochs (V6). Reviewers A and B owe their confirmation before a registered family runs. NOT built:
C16, C9-C11, the literal-loop pair and the T1 / Astra / feed runners.

BUILT 2026-12-21, DORMANT (g3-growth-challengers-DESIGN-1221.md D2, r1 after lenses A and B): the challenger
arms CLONE and CLONE_PERM (`targeted_source(clone=)`, `run_challenger`). They are unregistered. `run_arm` and
`arm_home` refuse their names. The clone source itself, and so `run_challenger`, refuses them until a dated
pre-registration enters a record naming itself and its seed block (`CHALLENGER_RECORDS`), and then runs only on
that block's seeds.
"""

import copy
import hashlib
import itertools
import json
import os
import random
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from snn_data_lake.growth import capacity_certificate
from snn_data_lake.growth.column_batch import K_PRIMARY
from snn_data_lake.growth.grower import (
    SOLVE_SNAPSHOT_READER,
    Grower,
    Held,
    TaughtRefused,
    unit_batch,
)
from snn_data_lake.growth.grown_code import GrownUnit, _drive, admit_rows
from snn_data_lake.growth.growth_loop import (
    A_MAX,
    label_probabilities,
    trace_train,
)
from snn_data_lake.infra import paired_statistic as pc
from snn_data_lake.instruments import delayed_cue as dc
from snn_data_lake.readout import taught_problems as tp
from snn_data_lake.readout.interaction_learning import text_features
from snn_data_lake.readout.posed_problem import (
    _chat_context,
    chat_grown_drives,
    unit_rows,
    units_from_rows,
)
from snn_data_lake.substrate import home as home_mod

#: Read statically by `gates/gradient_claim_gate.py`; never imported by it.
GRADIENT_CLAIM = {
    "_c16g_learner": (
        "NOT_A_RULE",
        "Builds G3's canonical incumbent learner for one C16g cell and switches its plasticity stack "
        "off (C16's stack-OFF binding). No weight update happens here; the enumeration caught it on the learner build",
    ),
}

DEV_SEEDS = tuple(
    range(9000, 9100)
)  # exposed: design measurements, smoke runs (9040-9047 the T1 pilot)
# Dated pre-data amendment 2026-12-05 (b) (g3-growth-loop.md): the confirmatory block and its reserve
# moved off 9100-9115 after F32's posed-fork probe ran on 9100-9105 (the block was contaminated).
CONFIRMATORY_SEEDS = tuple(range(9400, 9408))  # S = 8, the primary family, read once
RESERVE_SEEDS = tuple(range(9408, 9416))
EXPOSED_F32 = tuple(range(9100, 9106))  # exposed to F32's probe: never confirmatory, never reserve
WITHDRAWN = tuple(range(9106, 9116))  # unrun; withdrawn from confirmatory and reserve use
#: The canonical board's claim on 9400-9415 (SEEDS.md is not in the repo): a dict with file, line,
#: time and sha256, recorded on the owner's machine (board grep 9400-9415 clean, positive control
#: 11510 found). None would mean unclaimed, and `preflight` refuses every seed of the moved blocks.
G3_BOARD_CLAIM = {
    "file": "memory/archive/sndl-board-live/SEEDS.md",
    "line": 47,  # 48: 9100-9105 EXPOSED (F32); 49: 9106-9115 WITHDRAWN; 50: 9060-9070 F32 rerun
    "time": "2026-12-05T08:57Z",
    "sha256": "5aab931167f1e87c10078a97b9604af8246bf5e59fdb4f4d95ff2803a6ce94b8",
}
FEED_SEEDS = tuple(range(9200, 9208))
FEED_RESERVE_SEEDS = tuple(range(9208, 9216))
T1_SEEDS = tuple(range(9300, 9308))  # T1 + Astra, PRESIZED included
T1_RESERVE_SEEDS = tuple(range(9308, 9316))
# Dated pre-data amendment 2026-12-05 (j), re-dated (g3-growth-loop.md): the retention fresh-block
# plan's block (g3-retention-fresh-block-PLAN-DRAFT-1205.md r2, confirmed by reviewers A and B). Its
# first claim, 9600-9615, was WITHDRAWN before any run (the frozen widening prereg, PR 17, uses
# 9600-9604 and 9610-9699). Nothing has run. The block sits beside the confirmatory block 9400-9415:
# two distinct families, and `preflight` admits neither with a seed of the other.
RETENTION_SEEDS = tuple(range(9440, 9448))  # read once
RETENTION_RESERVE_SEEDS = tuple(
    range(9448, 9456)
)  # the plan's section 7 sizing only, never a retry
RETENTION_BOARD_CLAIM = {
    "file": "memory/archive/sndl-board-live/SEEDS.md",
    "line": 80,  # line 77 (9600-9615) withdrawn 17:45Z, never run
    "time": "2026-12-05T17:43Z",
    "sha256": "f4d8cd34c127f222fe8d5977a586ceebba94a1ece65d46f94aa5aa6be8da6535",
}
RED_SEEDS = tuple(range(9900, 10000))  # constructed reds and fixtures
FAMILIES = (
    CONFIRMATORY_SEEDS,
    RESERVE_SEEDS,
    FEED_SEEDS,
    FEED_RESERVE_SEEDS,
    T1_SEEDS,
    T1_RESERVE_SEEDS,
    RETENTION_SEEDS,
    RETENTION_RESERVE_SEEDS,
)
BLOCK = (9000, 10000)
REGISTERED = frozenset(DEV_SEEDS).union(*FAMILIES, RED_SEEDS)

#: the lead's written go for a confirmatory read; None until entered by a dated amendment, never by hand here
GO = None

ARMS = (
    "INCUMBENT",  # no growth: must stay unsolved
    "PRESIZED_FROZEN",  # lifecycle random source at the final size, never selected
    "PRESIZED_SELECTED",  # the targeted arm's candidate source, equal evaluations, chosen all at once
    "TARGETED",  # certificate-gated loop with trace-trained candidates
    "RANDOM",  # same schedule and batch, untrained, unselected units
    "SHAM",  # identical bookkeeping, output synapses held at zero
)
_SEPARATORS = ("/", "\\", ":")  # a family is one path component: no separator, no drive
# "fewer neurons" is licensed only when both arms of a contrast solve on >= 6 of 8 registered seeds: the
# registered fraction 3/4 of S, so it follows len(CONFIRMATORY_SEEDS) when the P1 section fixes S (D-73)
MIN_SOLVING_FRACTION = (3, 4)
#: paired one-sided t bars by degrees of freedom (S - 1), alpha 0.05: paired_contrast's registered bars only
T_BARS = {7: pc.T_BAR, 30: pc.T_BAR_S31}


def min_solving_seeds(n):
    """ceil(3/4 * n): 6 of 8, 24 of 31."""
    num, den = MIN_SOLVING_FRACTION
    return -(-n * num // den)


def t_bar(n):
    """The registered bar for n paired seeds ((n - 1) d.f.); an unregistered d.f. is refused, never 1.895."""
    if n - 1 not in T_BARS:
        raise ValueError(
            f"no registered t bar for {n - 1} d.f. ({n} seeds): registered {sorted(T_BARS)}"
        )
    return T_BARS[n - 1]


# distinct-from: instruments/taught_campaign.py::preflight -- G2's guard is hard-wired to seeds 8000-8999,
#   G2's blocks and a repo-clean check; this one is G3's block 9000-9999 and its six registered families.
# distinct-from: instruments/carried_state_campaign.py::validate_seed_set -- G1(c)'s live/reserve bundles.
#   Each row owns its pre-registered seed families; the shared pieces (statistic, live-home guard) are imported.
def preflight(seeds, *, go=None):
    """Refuses a seed outside G3's block or in none of its registered blocks, a duplicate, a confirmatory family that is not the exact registered
    block, and a confirmatory read without the written go."""
    seeds = tuple(seeds)
    if not seeds or len(set(seeds)) != len(seeds):
        raise PermissionError(f"seeds must be non-empty and distinct: {seeds}")
    outside = [s for s in seeds if not BLOCK[0] <= s < BLOCK[1]]
    if outside:
        raise PermissionError(f"seeds outside G3's block 9000-9999: {outside}")
    moved = [s for s in seeds if s in EXPOSED_F32 or s in WITHDRAWN]
    if moved:
        raise PermissionError(
            f"seeds of the old block 9100-9115 are not G3's any more (9100-9105 exposed to F32, "
            f"9106-9115 withdrawn; amendment 2026-12-05 (b)): {moved}"
        )
    claimed = [s for s in seeds if s in CONFIRMATORY_SEEDS or s in RESERVE_SEEDS]
    if claimed and G3_BOARD_CLAIM is None:
        raise PermissionError(
            f"seeds of 9400-9415 are refused until the board claim is recorded (G3_BOARD_CLAIM): {claimed}"
        )
    unregistered = [s for s in seeds if s not in REGISTERED]
    if unregistered:
        raise PermissionError(f"seeds in no registered block of G3's 9000-9999: {unregistered}")
    for family in FAMILIES:
        if set(seeds) & set(family):
            if sorted(seeds) != list(family):
                raise PermissionError(
                    f"seeds touch {family[0]}-{family[-1]} but are not that exact block"
                )
            written = go if go is not None else GO
            if not isinstance(written, str) or not written.strip():
                raise PermissionError(
                    "confirmatory read refused: the lead's written go is not entered "
                    f"as a non-blank string, got {written!r}"
                )


def failure_penalty(budget, batch):
    """The next admissible size-grid value above the budget (54 for batch 9, 53 for batch 1 at 52): an assigned
    score, never an observed size."""
    if budget < 1 or batch < 1:
        raise ValueError(f"budget and batch must be positive, got {budget!r}, {batch!r}")
    return (budget // batch + 1) * batch


def _solved(o):
    return bool(o["solved"] and o["future_solved"])


def restricted_score(outcome, budget, batch):
    """R(arm, s): the hidden-unit count at which an attempt first SOLVED AND the following future read solved;
    anything else (unsolved within budget, a no-growth terminal state, a validation solve whose future read
    fails) scores the failure penalty. outcome = {"solved": bool, "future_solved": bool, "size": int | None}."""
    if _solved(outcome):
        size = outcome["size"]
        if size is None or size < 0:
            raise ValueError(f"a solved outcome needs a size >= 0, got {size!r}")
        return size
    return failure_penalty(budget, batch)


def superiority(name, diffs, bar=pc.T_BAR):
    """Ruling 9: a degenerate (zero-variance) paired sample reads NOT MET, stricter than `contrast`."""
    c = pc.contrast(name, diffs, bar)
    return c._replace(met=False) if c.degenerate else c


def non_inferiority(name, diffs, bar=pc.T_BAR):
    """Ruling 9a: a non-inferiority bar reads a degenerate sample by its common value (> 0 MET)."""
    return pc.contrast(name, diffs, bar)


def primary(outcomes, budget, batch):
    """G-R3 clause 1 over paired seeds. `outcomes[arm]` is the per-seed list for TARGETED, PRESIZED_SELECTED and
    RANDOM. PASS needs t > the (S - 1)-d.f. bar (1.895 at the registered S = 8) on BOTH D_sel and D_rand AND
    mean D >= one batch (L4: the grid's resolution). 'fewer neurons' is licensed only when both arms of a
    contrast solve on >= 3/4 of the S seeds (6 of 8) and the paired size
    difference on the seeds where both solve is itself >= the floor; otherwise the verdict is a solve-rate
    difference, never a neuron saving."""
    arms = ("TARGETED", "PRESIZED_SELECTED", "RANDOM")
    scores = {a: [restricted_score(o, budget, batch) for o in outcomes[a]] for a in arms}
    n = len(scores["TARGETED"])
    if n != len(CONFIRMATORY_SEEDS):
        raise ValueError(
            f"primary needs exactly {len(CONFIRMATORY_SEEDS)} paired seeds (the registered family; "
            f"the contrast reads the {len(CONFIRMATORY_SEEDS) - 1}-d.f. bar), got {n}"
        )
    if any(len(outcomes[a]) != n for a in arms):
        raise ValueError("every arm needs the same paired seeds")
    bar, need = t_bar(n), min_solving_seeds(n)
    out = {"penalty": failure_penalty(budget, batch), "floor": batch}
    passed = fewer = True
    for name, ctl in (("D_sel", "PRESIZED_SELECTED"), ("D_rand", "RANDOM")):
        diffs = [c - t for c, t in zip(scores[ctl], scores["TARGETED"], strict=True)]
        c = superiority(name, diffs, bar)
        mean = sum(diffs) / n
        met = c.met and mean >= batch
        both = [
            co["size"] - to["size"]
            for co, to in zip(outcomes[ctl], outcomes["TARGETED"], strict=True)
            if _solved(co) and _solved(to)
        ]
        licensed = (
            sum(map(_solved, outcomes[ctl])) >= need
            and sum(map(_solved, outcomes["TARGETED"])) >= need
            and bool(both)
            and sum(both) / len(both) >= batch
        )
        out[name] = {"contrast": c, "mean": mean, "met": met, "fewer_neurons": licensed}
        passed, fewer = passed and met, fewer and licensed
        # g3-growth-loop.md addendum (g) r2 (A): DISCLOSURE ONLY, no statistic reads it. Each arm's
        # admitted-unit count per seed beside the contrast, and whether the comparison arm (the
        # loser of a MET contrast) admitted more units in total than TARGETED: a comparator can
        # fail by dilution, so such a MET is worded "better than that arm". None where an outcome
        # carries no count.
        counts = {a: [o.get("admitted") for o in outcomes[a]] for a in (ctl, "TARGETED")}
        known = all(x is not None for xs in counts.values() for x in xs)
        out[name]["admitted"] = counts
        out[name]["comparator_admitted_more"] = (
            sum(counts[ctl]) > sum(counts["TARGETED"]) if known else None
        )
    out["pass"], out["fewer_neurons"] = passed, passed and fewer
    out["solve_rates"] = {a: sum(map(_solved, outcomes[a])) for a in arms}
    return out


# ---- campaign isolation (2.12a) ------------------------------------------------------------------------------
def arm_home(root, family, seed, arm):
    """A fresh home for one (seed, arm) under the campaign's scratch root. NOTHING is created before every
    check has passed: the root must already exist and pass the live-home guard (equal / inside / containing
    the live lake is refused, a missing root is refused, parents are never made), the family must be a plain
    name, the seed inside G3's block and the arm registered. Only then is the single leaf made, which cannot
    be the live lake because its parent is not it, inside it or a link to it."""
    if arm not in ARMS:
        raise ValueError(f"unknown arm {arm!r}")
    if not BLOCK[0] <= seed < BLOCK[1]:
        raise PermissionError(f"seed {seed!r} is outside G3's block 9000-9999")
    if not family or family in (".", "..") or any(c in family for c in _SEPARATORS):
        raise ValueError(f"family must be a plain name, got {family!r}")
    parent = Path(home_mod.assert_not_live_home(str(root)))  # strict: a missing root is refused
    path = parent / f"{family}-{seed}-{arm}"
    path.mkdir(parents=False, exist_ok=False)
    return path


def snapshot_digest(path):
    """sha256 of one frozen ledger snapshot file."""
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while block := fh.read(1 << 20):
            h.update(block)
    return h.hexdigest()


def pair_snapshots(digests):
    """Paired arms start from the SAME frozen ledger state: two different digests refuse to pair."""
    digests = list(digests)
    if not digests or len(set(digests)) != 1:
        raise PermissionError(
            f"arms of one seed carry different ledger snapshots: {sorted(set(digests))}"
        )
    return digests[0]


def child_home(argv, env=None):
    """The home a child process was launched with: `--home` AND NORD_HOME must both name it. A child that was
    not handed its home refuses to start rather than falling back to a default (2.12a). The shared harness guard
    then refuses the live lake, a home inside or containing it, and a home holding an alias to it."""
    env = os.environ if env is None else env
    if "--home" not in argv or argv.index("--home") + 1 >= len(argv):
        raise PermissionError("child refused: no --home argument (no fallback to a default home)")
    arg = argv[argv.index("--home") + 1]
    if not env.get("NORD_HOME"):
        raise PermissionError("child refused: NORD_HOME is not set")
    if Path(arg).resolve() != Path(env["NORD_HOME"]).resolve():
        raise PermissionError(
            f"child refused: --home {arg!r} and NORD_HOME {env['NORD_HOME']!r} differ"
        )
    # require_isolated_home(live_home) takes the LIVE lake, not the home: it reads the home from os.environ, so
    # the swap stays (it cannot be passed as an argument without editing the shared guard, home.py:542)
    with mock.patch.dict(os.environ, {"NORD_HOME": env["NORD_HOME"]}):
        return Path(home_mod.require_isolated_home())


def launch(argv_prefix, home, **extra):
    """Run one arm in its own process with the home passed as environment AND argument; returns the process."""
    env = dict(os.environ, NORD_HOME=str(home))
    args = [*argv_prefix, "--home", str(home)]
    for k, v in extra.items():
        args += [f"--{k}", str(v)]
    return subprocess.run(args, env=env, capture_output=True, text=True, check=False)


# ---- the arm runners (2.6, 2.8; the 2026-12-05 amendment's V1-V6) ------------------------------------------
EPOCHS = 400  # E: G2's one attempt length for every problem and arm (2.6, D-G2-7)
T_POST_G = 13.0  # V5: one step after the 12-step window
#: V5: the G9 source's candidate-training values, shared (P2)
TRAIN = {"init": 0.1, "threshold": 1.0, "window": 12, "tau": 8.0, "eta": 0.05, "epochs": 20}
K_CANDIDATES = 4  # V3: trace-trained candidates drawn per batch slot


def _unit_stream(role, seed, uid):
    """V7: one unit's stream key, "g3:<role>:<seed>:<unit_id>". A string shares no integer with any registered
    seed family, and no two (role, seed, unit) triples share a stream (an integer seed + unit_id rule made
    consecutive seeds near-copies shifted by one unit)."""
    return f"g3:{role}:{seed}:{uid}"


def _stable_run(reads, stable=tp.STABLE):
    """True iff `reads` holds `stable` consecutive solved reads anywhere (G2's solve definition)."""
    run = 0
    for ok in reads:
        run = run + 1 if ok else 0
        if run >= stable:
            return True
    return False


#: the learner attributes its checkpoint codec leaves out and its snapshot cache does not carry. A CLOSED
#: list (B, 2026-12-05 18:08Z): a trial may not change one, on either side of the fork, and a learner
#: with an attribute that is neither in the codec, in the cache, a sink, nor here is refused at the pose
FORK_FIXED = ("unit_roles", "_effect_depth", "_hydrated", "_hydration_count", "_hydration_refusals")
_FORK_CACHE = ("_replay", "_replay_ids", "_authority")  # carried by `_snapshot`'s cache member


class TrialFork:
    """The trial fork of one taught learner on the ARM PATH (one-grower record sections 32 and 34):
    `committed` is the learner every caller holds; `open` makes `trial`, a detached whole copy checked
    equal under the learner's own codec; teaching and admission write the trial only; `commit` puts the
    trial's state into the committed learner through the codec (`_restore_snapshot`), `discard` drops
    it. What a trial may write is exactly what the codec and its cache carry; `fault` names any other
    write, on either side. The random stream is in the codec: a commit carries the trial's stream
    position into the committed learner, a discard leaves the committed one where it was.
    NO PORT OR BRAIN USE on this whole-copy form (dated 2026-12-05; the scale row is owed first), and
    no caller may depend on the copy being whole."""

    def __init__(self, learner):
        self.committed, self.trial = learner, None
        self._made = self._digest = self._fixed = None

    @staticmethod
    def digest(learner):
        return hashlib.sha256(json.dumps(learner._snapshot(), sort_keys=True).encode()).hexdigest()

    @staticmethod
    def _fixed_of(learner):
        return {name: copy.deepcopy(getattr(learner, name)) for name in FORK_FIXED}

    def probe(self):
        """A fresh copy, or ValueError naming why this learner cannot be forked. Run at the pose,
        before any row, and again at every open."""
        from snn_data_lake.readout.interaction_learning import _state_attrs

        learner = self.committed
        wired = [n for n in capacity_certificate._SINKS if getattr(learner, n, None) is not None]
        if wired:
            raise ValueError(f"the learner has sinks {wired}: a trial on a copy would bypass them")
        known = {*_state_attrs(learner), *FORK_FIXED, *_FORK_CACHE, *capacity_certificate._SINKS}
        extra = sorted(set(vars(learner)) - known)
        if extra:
            raise ValueError(
                f"attributes {extra} are in neither the codec nor the fork's closed list"
            )
        made = capacity_certificate._detached_copy(learner)
        if self.digest(made) != self.digest(learner) or self._fixed_of(made) != self._fixed_of(
            learner
        ):
            raise ValueError("the copy is not equal to the learner under its own codec")
        if type(made) is not type(learner) or set(vars(made)) != set(vars(learner)):
            raise ValueError("the copy is not the learner's class with the learner's attributes")
        return made

    def open(self):
        """Idempotent: one trial from the first admit or attempt after a commit until the next."""
        if self.trial is None:
            self.trial = self.probe()
            self._digest, self._fixed = self.digest(self.committed), self._fixed_of(self.committed)
        return self.trial

    def fault(self):
        """None, or (side, why): a write outside what a trial may write. Read BEFORE the commit row
        and before any write to the committed learner (B: a difference is a refused commit with
        nothing changed, never a partial fault)."""
        if self.trial is None:
            return None
        committed, trial = self.committed, self.trial
        if self.digest(committed) != self._digest:
            return "committed", "the committed learner's coded state changed during the trial"
        if self._fixed_of(committed) != self._fixed or set(vars(committed)) != set(vars(trial)):
            return (
                "committed",
                "the committed learner's uncoded attributes changed during the trial",
            )
        if self._fixed_of(trial) != self._fixed:
            changed = [n for n in FORK_FIXED if getattr(trial, n) != self._fixed[n]]
            return "trial", f"the trial changed uncoded attributes {changed}"
        if any(getattr(trial, n, None) is not None for n in capacity_certificate._SINKS):
            return "trial", "the trial gained a sink"
        return None

    def commit(self):
        """The trial's coded state goes into the committed learner IN PLACE (every caller keeps its
        object). Not atomic: a fault partway is the grower's VOID. Before any port or Brain use: an
        atomic commit and a written crash rule (dated line, section 34)."""
        self.committed._restore_snapshot(self.trial._snapshot())
        if self.digest(self.committed) != self.digest(self.trial):
            raise RuntimeError(
                "the committed learner does not equal the trial after the commit pass"
            )
        self.trial = None

    def discard(self):
        self.trial = None

    @property
    def current(self):
        return self.committed if self.trial is None else self.trial


class ArmLearner:
    """GrowthLoop's adapter (diagnose / segment / admit / attempt) over one taught learner, reading grown units
    through the learner's own port: the segment lives in `learner._g9_context`, so `_argmax_label` adds
    `chat_grown_drives` and `_deposit` runs `chat_grown_deposit` (learned output weights live there too).
    `hold_outputs` is SHAM's bookkeeping: every grown output synapse of this arm is ineligible and stays at zero.

    BUILT 2026-12-21 (g3-arm-port-DESIGN-1221.md; amendment (h) point 12): the port holds several problems'
    units. `held_arms` names the arms (same committed learner, other problems) whose units are already in the
    port; their units are kept, drive every read and are FROZEN (output synapses ineligible) while this arm
    teaches. Ownership is bookkeeping (point 6): `segment` is the units this arm wrote (guard 2, the loop's
    admit check, the size columns); the reader and the certificate read the whole port. A port unit no
    named arm owns refuses, never dropped; an arm naming no held arm keeps the one-problem rule (a port of
    the SAME problem is still dropped at construction, R9). r2 (lenses A+B): once a later arm names it, a
    held arm never writes the port again (`held_by`; every runner refuses it before any row), and a
    problem id never carries "+", the port's provenance separator."""

    def __init__(
        self,
        learner,
        problem,
        seed,
        *,
        t_post_g=T_POST_G,
        hold_outputs=False,
        allowed_block=BLOCK,
        held_arms=(),
    ):
        # `allowed_block` (2026-12-05, asked by G4 Part D for its board-claimed block 10400-10599): another
        # instrument's own [lo, hi) block; the default stays G3's and every G3 runner passes none
        lo, hi = allowed_block
        if type(seed) is not int or not lo <= seed < hi:
            raise ValueError(f"seed {seed!r} is outside the allowed block {lo}-{hi - 1}")
        if "+" in problem.id:  # lens A (r2): "+" joins the port's provenance (design decision 4)
            raise ValueError(
                f"problem id {problem.id!r} carries '+', the port's provenance separator"
            )
        self.learner, self.problem, self.seed = learner, problem, seed
        self.t_post_g, self.hold_outputs = float(t_post_g), bool(hold_outputs)
        self.reader = tp.Reader(learner)
        self.fork = TrialFork(learner)
        self.texts, self.labels = taught_items(problem, seed, self.reader)
        self._schedule = problem.teach_epochs(seed, sys.maxsize)  # ONE stream; attempts continue it
        self.epochs_taught = 0
        self.attempts = []  # per attempt: size, epochs actually taught, epoch-end validation reads, solved
        self.last_diagnosis = None
        self.readings = []  # every diagnosis kind with its reader log, in order
        self.terminal_readings = (
            None  # run_arm's snapshot at the terminal turn (the disposition reads it)
        )
        self._future = None  # the ONE future read (2.8), kept so C10's score re-reads nothing
        self.held_arms, self._own = tuple(held_arms), frozenset()  # _own: every id it ever wrote
        self.held_by = None  # the problem of the latest arm that named this one in its held_arms
        self._carry_refusal = None  # set by sequence_outcome around make_arm while H5 is blocked
        for arm in self.held_arms:  # r3 (lens B B3): H5 refuses before this arm joins the port
            if getattr(arm, "_carry_refusal", None) is not None:
                raise HRunnerRefused(arm._carry_refusal)
        for arm in self.held_arms:
            if (
                not isinstance(arm, ArmLearner)
                or arm.fork.committed is not learner
                or arm.fork.trial is not None
            ):
                raise ValueError(
                    "a held arm is an ArmLearner on this same learner with no trial open"
                )
        pids = [arm.problem.id for arm in self.held_arms]
        if problem.id in pids or len(set(pids)) < len(pids):
            raise ValueError(f"held arms name each other problem once: {pids} for {problem.id!r}")
        # decided 2026-12-05 (record section 18, line 2), kept for an arm naming no held arm: a port
        # holding ANOTHER problem's units refuses; one of the SAME problem is free and its units drop
        port = getattr(learner, "_g9_context", None)
        rows = port["units"] if port else []
        owned = {uid for arm in self.held_arms for uid in arm._own}
        rest = sorted(r["unit_id"] for r in rows if r["unit_id"] not in owned)
        if rest and (self.held_arms or port["problem_id"] != problem.id):
            raise ValueError(
                f"the learner's grown port holds problem {port['problem_id']!r}'s {len(rest)} unit(s) "
                f"{rest} that no named held arm owns: a new arm for {problem.id!r} names their arms "
                "(held_arms=) or would drop them"
            )
        if rest:
            learner._g9_context = None
        self._install(())  # refuses a held read time this arm would move, before any write
        for arm in self.held_arms:  # lenses A+B (r2): from here on a held arm never writes the port
            arm.held_by = problem.id

    def _install(self, units):
        """The one port write: this arm's units become `units`; every unit a named held arm owns is kept
        unchanged but frozen; one unit_id order. A port unit no arm here owns refuses (never dropped).
        A held arm (named by a later arm) refuses, and so does a write that would move the read time
        (t_post_g) of the held units it keeps (lenses A+B, r2)."""
        if self.held_by is not None:
            raise ValueError(
                f"the arm for {self.problem.id!r} is held by the arm for {self.held_by!r}: a held "
                "arm never writes the port (its units stay, its outputs stay frozen)"
            )
        units = tuple(sorted(units, key=lambda u: u.unit_id))
        if any(self.t_post_g <= u.window for u in units):
            raise ValueError(f"t_post_g {self.t_post_g} must follow every grown unit's window")
        owner = {uid: arm.problem.id for arm in self.held_arms for uid in arm._own}
        taken = sorted(u.unit_id for u in units if u.unit_id in owner)
        if taken:
            raise ValueError(f"unit id(s) {taken} belong to a held arm: ids are lake-unique")
        port, n = self.learner._g9_context, len(self.learner.responses)
        entries = []
        for row, queue in zip(
            *((port["units"], port["afferents"]) if port else ((), ())), strict=True
        ):
            uid = row["unit_id"]
            if uid in owner:
                entries.append((uid, copy.deepcopy(row), copy.deepcopy(queue), False))
            elif uid not in self._own:
                raise ValueError(
                    f"unit {uid} in the port is owned by neither this arm nor a named held arm"
                )
        if entries and port["t_post_g"] != self.t_post_g:  # the entries so far: the kept held units
            raise ValueError(
                f"held units are read at t_post_g {port['t_post_g']}: t_post_g {self.t_post_g} moves them"
            )
        rows = unit_rows(units)
        entries += [
            (u.unit_id, row, [u.unit_id, []], not self.hold_outputs)
            for u, row in zip(units, rows, strict=True)
        ]
        entries.sort(key=lambda e: e[0])
        pids = {self.problem.id, *(owner[e[0]] for e in entries if e[0] in owner)}
        self.learner._g9_context = {
            "problem_id": "+".join(sorted(pids)),  # provenance only: nothing selects by it
            "units": [e[1] for e in entries],
            "afferents": [e[2] for e in entries],
            "t_post_g": self.t_post_g,
            "out_eligible": [[e[3]] * n for e in entries],
        }
        self._own = self._own | {u.unit_id for u in units}

    @property
    def segment(self):
        """This arm's own units in the port, in id order (bookkeeping; every port unit drives reads).
        The WHOLE port is parsed first, so an own unit linking a held unit reads (lens B, r2)."""
        context = self.learner._g9_context  # None = the port absent (C16's NONE cell): no segment
        rows = context["units"] if context is not None else []
        units = units_from_rows(rows, len(self.learner.responses))
        return tuple(u for u in units if u.unit_id in self._own)

    def diagnose(self, band_margin=False):
        """2.4 on the CURRENT code (frozen + grown segment); no history form (probe-only reader).
        `band_margin`: the band stop's read (band-keyed-stop DESIGN section 2), passed through."""
        units, afferents = (), None  # the reader's own queue, parsed by the reader's own check
        if self.learner._g9_context is not None:  # the WHOLE port: every unit drives every read
            _, units, afferents = _chat_context(self.learner)
        self.last_diagnosis = capacity_certificate.diagnose(
            self.learner,
            self.texts,
            self.labels,
            units=tuple(units),
            afferents=afferents,
            taught=(self.texts, self.labels),  # the teach split the arm teaches (reader note 8)
            **({"band_margin": True} if band_margin else {}),
        )
        self.readings.append(
            {
                "kind": self.last_diagnosis.kind,
                "size": len(self.segment),
                "port_size": len(units),  # every unit the certificate read, held units too (r2)
                "log": dict(self.last_diagnosis.log or {}),
            }
        )
        return self.last_diagnosis.kind

    def diagnosis_reason(self):
        """The last diagnosis's own reason (its log's `why`), or None: the terminal row carries it."""
        d = self.last_diagnosis
        return None if d is None else (d.log or {}).get("why")

    def admit(self, units, labels, ticket):
        self._install(admit_rows(self.segment, units, labels, ticket))

    def _validation_solved(self):
        reads = tp.read_split(self.problem, self.seed, "validation", self.reader.route)
        return tp.solved(self.problem, self.seed, "validation", reads)

    def attempt(self, epochs, *, stop_early=True):
        """Teach up to `epochs` epochs of the one schedule, learning ON, reading validation learning OFF at every
        epoch end; with `stop_early`, end at the first STABLE consecutive solved reads. Returns whether the
        reads hold such a run."""
        if type(epochs) is not int or epochs <= 0:
            raise ValueError(f"an attempt needs a positive int epoch count, got {epochs!r}")
        reads = []
        for _ in range(epochs):
            for episode in next(self._schedule):
                self.reader.teach(episode, episode[-1].label)
            self.epochs_taught += 1
            reads.append(self._validation_solved())
            if stop_early and tp.solves_stably(reads):
                break
        solved = _stable_run(reads)
        record = {"size": len(self.segment), "epochs": len(reads), "reads": reads, "solved": solved}
        digest = getattr(self, "held_digest", None)  # a fixture subclass may offer none
        if solved and digest is not None:  # A+B 2026-12-06: the digest at the end of the solving
            record["digest"] = digest()  # attempt binds an off-loop solve snapshot to that state
        self.attempts.append(record)
        return solved

    def future_solved(self):
        """The once-only judgement after a validation solve (2.8), learning OFF."""
        return tp.solved(self.problem, self.seed, "future", self.future_reads())

    # ---- the trial fork, as the grower drives it (record section 34) ----
    def _point(self, learner):
        self.learner = self.reader.unit = learner

    def trial_probe(self):
        self.fork.probe()

    def trial_open(self):
        self._point(self.fork.open())

    def trial_fault(self):
        return self.fork.fault()

    def trial_commit(self):
        try:
            self.fork.commit()
        finally:
            self._point(self.fork.committed)

    def trial_discard(self):
        self.fork.discard()
        self._point(self.fork.committed)

    def crosses(self, unit, text):
        """THE crossing test of the admission assertion: does `unit` fire on `text` under this
        learner's reader. `silent_source` and the grower's backstop both call this one."""
        from snn_data_lake.growth.grown_code import latency

        learner = self.fork.committed
        ranks = tuple(learner.encode(text_features(text, learner.n_in)))
        return latency(unit, ranks, learner.tau) is not None

    def commit_report(self):
        """REPORT ONLY, for the grower's commit row (one-grower record section 24): this arm's taught
        items right, the length of the solved run ending its last attempt's validation reads, and
        the smallest margin over its taught items (taught label's drive minus the best other label's,
        frozen + grown). Nothing gates on these."""
        reads = self.attempts[-1]["reads"] if self.attempts else []
        run = next((k for k, ok in enumerate(reversed(reads)) if not ok), len(reads))
        learner, margins = self.learner, []
        for text, label in zip(self.texts, self.labels, strict=True):
            code = list(learner.encode(text_features(text, learner.n_in)))
            drives = [learner._drive(n, code) for n in learner.neurons]
            drives = [a + b for a, b in zip(drives, chat_grown_drives(learner, code), strict=True)]
            own = learner.responses.index(label)
            margins.append(drives[own] - max(d for k, d in enumerate(drives) if k != own))
        return {
            "right": self.retention_read(),
            "stable_run": run,
            "margin": round(min(margins), 6),
        }

    def held_read(self, state=None):
        """Item by item, learning OFF: which of this arm's taught items `state` (default: this arm's
        learner, the committed one outside a trial of its own) reads right. The grower hands the
        fork's current state, so a commit is judged on the trial."""
        learner = self.learner if state is None else state
        return tuple(
            learner.route_text(text) == label
            for text, label in zip(self.texts, self.labels, strict=True)
        )

    def held_digest(self):
        """The digest of this arm's learner under the trial fork's codec (the solve snapshot binds it)."""
        return self.fork.digest(self.learner)

    def retention_read(self):
        """REPORT ONLY (one-grower record section 16, A+B round 1): how many of the arm's own taught items
        the current code (frozen + grown segment) reads right, learning OFF; the learner is byte-identical
        after. It binds nothing and satisfies nothing toward lifting the live-home taught-growth refusal.
        A newly admitted unit's output weights start at zero, so this read cannot move across an admit
        alone; it moves only after teaching."""
        return sum(
            self.learner.route_text(text) == label
            for text, label in zip(self.texts, self.labels, strict=True)
        )

    def future_reads(self):
        """The future split's [(answer, label)], read ONCE per arm, learning OFF; later calls return that read."""
        if self._future is None:
            self._future = tp.read_split(self.problem, self.seed, "future", self.reader.route)
        return self._future

    def _rows(self, probes):
        """[(ranks, y one-hot, p)] for (text, label) pairs, p = softmax of the CURRENT drives (D4)."""
        learner, rows = self.learner, []
        for text, label in probes:
            ranks = list(learner.encode(text_features(text, learner.n_in)))
            drives = [learner._drive(n, ranks) for n in learner.neurons]
            drives = [a + b for a, b in zip(drives, chat_grown_drives(learner, ranks), strict=True)]
            onehot = [1.0 if c == label else 0.0 for c in learner.responses]
            rows.append((tuple(ranks), onehot, label_probabilities(drives)))
        return rows

    def trace_items(self):
        """The taught items' trace-training rows."""
        return self._rows(zip(self.texts, self.labels, strict=True))

    def validation_rows(self):
        """V3's selection rows: every validation presentation's probe, with its label."""
        episodes = self.problem.episodes(self.seed, "validation")
        return self._rows((self.reader.text(e), e[-1].label) for e in episodes)


def taught_items(problem, seed, reader):
    """(texts, labels) of `problem`'s taught split for `seed`, in teach order: ArmLearner's own construction
    (one epoch of `teach_epochs`, each probe text as `reader` reads it)."""
    (epoch,) = problem.teach_epochs(seed, 1)
    return tuple(reader.text(e) for e in epoch), tuple(e[-1].label for e in epoch)


class RetentionMatrix:
    """REPORT ONLY (Dec 21 research item 2; g3-tost-retention-matrix-DESIGN-1221.md D5-D7, r1 folds): the GEM
    accuracy matrix of ONE learner over a sequence's problems (one column per problem id, G3's seed block
    only, as the arm). Every read is THE held read (`ArmLearner.held_read`: the taught split, item by item,
    `route_text`, learning OFF) of EVERY column, digest-checked: a start row b before the first run, a row
    after each problem's run on the committed learner (both keep their item lists), and a probe at every epoch
    end of a watched run (per-column right-counts; `trial` when the arm reads a trial copy). It gates nothing,
    writes no ledger row, rides no claimed run and counts toward no claim (C11 reads the future split; this
    never does)."""

    def __init__(self, problems, seed):
        lo, hi = BLOCK  # ArmLearner's own seed refusal (r1, lens B F11)
        if type(seed) is not int or not lo <= seed < hi:
            raise ValueError(f"seed {seed!r} is outside the allowed block {lo}-{hi - 1}")
        reader, self.columns = tp.Reader(None), {}
        for problem in problems:
            if problem.id in self.columns:
                raise ValueError(f"problem {problem.id!r} is given twice: one column per problem")
            texts, labels = taught_items(problem, seed, reader)
            if not texts:
                raise ValueError(f"problem {problem.id!r} has no taught items to read")
            self.columns[problem.id] = SimpleNamespace(texts=texts, labels=labels)
        self.learner, self.events = None, []

    def _bind(self, learner):
        if self.learner is None:
            self.learner = learner
        elif learner is not self.learner:
            raise ValueError("one matrix reads one learner: another learner object is refused")

    def _read(self, state):
        before = TrialFork.digest(state)
        # ArmLearner.held_read, unbound, over a column: the one read (P2), never a second copy of it
        items = {pid: ArmLearner.held_read(col, state) for pid, col in self.columns.items()}
        if TrialFork.digest(state) != before:
            raise RuntimeError("the retention matrix's read changed the learner")
        return {pid: list(v) for pid, v in items.items()}

    def read(self, learner, after=None):
        """The start row (`after` None: once, before any other read) or the row after `after`'s run (once).
        Refused before the learner is bound, as in `watching` (r1 self-review)."""
        if after is None:
            if self.events:
                raise ValueError("the start row is read once, before any other read")
        elif after not in self.columns:
            raise ValueError(f"{after!r} is not a column of this matrix: {sorted(self.columns)}")
        elif any(e["kind"] == "row" and e["after"] == after for e in self.events):
            raise ValueError(f"the row after {after!r} is already read")
        self._bind(learner)
        row = {"kind": "start"} if after is None else {"kind": "row", "after": after}
        self.events.append({**row, "items": self._read(learner)})

    def watching(self, arm, held=()):
        """A context in which every epoch end of `arm`'s attempts (its `_validation_solved`) first probes
        every column on `arm.learner` (the trial copy while one is open), then returns the arm's own read.
        The columns are checked before the learner is bound: a refused arm binds nothing (r1, lens B F11)."""
        for a in (arm, *held):
            col = self.columns.get(a.problem.id)
            if col is None or (col.texts, col.labels) != (tuple(a.texts), tuple(a.labels)):
                raise ValueError(f"arm {a.problem.id!r}: its taught items are not a column here")
        self._bind(arm.fork.committed)
        inner = arm._validation_solved

        def epoch_end():
            right = {pid: sum(v) for pid, v in self._read(arm.learner).items()}
            self.events.append(
                {
                    "kind": "probe",
                    "during": arm.problem.id,
                    "trial": arm.learner is not self.learner,
                    "right": right,
                }
            )
            return inner()

        return mock.patch.object(arm, "_validation_solved", epoch_end)

    def report(self):
        """Fractions of each column's items. tasks: run order (rows of R). ACC: mean over tasks of the last
        row; BWT, FWT: GEM's (Lopez-Paz & Ranzato 2017), b = the start row; min_after[task]: the lowest
        accuracy on its column over the COMMITTED reads after its own row (after-run rows, probes with trial
        False; r1 lens A F10); min_acc: their mean (De Lange et al. 2023); trial_min_after / trial_min_acc: the
        same over the trial probes alone (states that may never commit), beside it. Nothing to average: None.
        `note` says what BWT on a held column is and what this matrix is not (r1 lens A F5)."""
        cols = list(self.columns)
        size = {p: len(c.texts) for p, c in self.columns.items()}
        right = [
            e["right"] if e["kind"] == "probe" else {p: sum(v) for p, v in e["items"].items()}
            for e in self.events
        ]
        acc = [{p: r[p] / size[p] for p in cols} for r in right]
        start = next((a for a, e in zip(acc, self.events) if e["kind"] == "start"), None)
        rows = [(e["after"], k) for k, e in enumerate(self.events) if e["kind"] == "row"]
        tasks, rr = [p for p, _ in rows], [acc[k] for _, k in rows]
        n = len(rows)
        final = rr[-1] if rr else None
        bwt = fwt = None
        if n > 1:
            bwt = sum(final[p] - rr[i][p] for i, p in enumerate(tasks[:-1])) / (n - 1)
            if start is not None:
                fwt = sum(rr[i - 1][p] - start[p] for i, p in enumerate(tasks) if i) / (n - 1)
        trial = [e.get("trial", False) for e in self.events]  # only a probe of a trial copy is True

        def lowest(kind):
            """Per task: its column's lowest read after its own row, over the reads whose trial is `kind`."""
            seen = {
                p: [acc[j][p] for j in range(k + 1, len(acc)) if trial[j] is kind] for p, k in rows
            }
            return {p: min(v) for p, v in seen.items() if v}

        after, trial_after = lowest(False), lowest(True)
        return {
            "counts_toward_claim": False,
            "reader": SOLVE_SNAPSHOT_READER,
            "columns": cols,
            "tasks": tasks,
            "b": None if start is None else [start[p] for p in cols],
            "R": [[r[p] for p in cols] for r in rr],
            "ACC": sum(final[p] for p in tasks) / n if n else None,
            "BWT": bwt,
            "FWT": fwt,
            "min_after": after,
            "min_acc": sum(after.values()) / len(after) if after else None,
            "trial_min_after": trial_after,
            "trial_min_acc": sum(trial_after.values()) / len(trial_after) if trial_after else None,
            "note": (
                "BWT on a held column is >= 0 by construction: each after-run row re-reads the retention "
                "commit's own criterion (held_read) with the same reader, and that commit refuses any held "
                "loss. min_after and min_acc on a held column are bounded by construction too (every "
                "committed read after its row is a state that commit kept); trial_min_after and "
                "trial_min_acc are the informative read. This matrix is NOT the retention read owed by "
                "amendment (h) point 4 (the beta rule r3, g3-beta-dev-amendment-DRAFT-1205.md section 6 "
                "and section 12 item 3) and must not be cited as closing it."
            ),
            "events": [dict(e) for e in self.events],
        }


def _watched(matrix, arm, run, held=()):
    """`run()`; with a matrix, every epoch end of `arm` probed, then the row after its run read."""
    if matrix is None:
        return run()
    with matrix.watching(arm, held):
        out = run()
    matrix.read(arm.fork.committed, arm.problem.id)
    return out


def _with(matrix, out):
    """The outcome unchanged without a matrix; with one, plus its report under "retention_matrix"."""
    return out if matrix is None else {**out, "retention_matrix": matrix.report()}


def _sign(i, count):
    return 1 if i < count - 1 else -1  # a batch's LAST unit is its one inhibitory unit (2.7)


def _held_codes(arm, held_arms):
    """[(features, rank code)] of every taught text of every held arm, in the list's order. Texts only:
    a held arm's labels are never read here."""
    learner, out = arm.learner, []
    for held in held_arms:
        for text in held.texts:
            x = text_features(text, learner.n_in)
            out.append((x, tuple(learner.encode(x))))
    return out


def held_early_lines(arm, held_arms, window=TRAIN["window"]):
    """Every input line that spikes inside a grown unit's window on ANY taught text of ANY held problem:
    the held texts' own word lines and the lowest-index silent lines every text carries (the reader's
    tie rule). A unit whose input weights are zero on all of them cannot cross on a held text (cell L)."""
    return frozenset(
        k for _, code in _held_codes(arm, held_arms) for k, rank in enumerate(code) if rank < window
    )


def held_filler_lines(arm, held_arms, window=TRAIN["window"]):
    """Cell (a)'s mask (A+B 2026-12-05 17:50Z): the always-on silent TIE lines only, i.e. lines that are
    silent in a held text yet spike inside a unit's window there by the tie rule. No held problem's own
    word line is in it (reuse of a held word stays possible; the assertion still has work to do)."""
    codes = _held_codes(arm, held_arms)
    words = {k for x, _ in codes for k, v in enumerate(x) if v}
    return (
        frozenset(
            k for x, code in codes for k, rank in enumerate(code) if rank < window and not x[k]
        )
        - words
    )


def _clone_starts(arm, clone, count, val, residual, tau):
    """One draw's challenger starts (g3-growth-challengers-DESIGN-1221.md D2.2-D2.3): per slot, (parent,
    start row, the parent's validation feature), or (None, None, None) for V5's flat start; and the number
    of units scored. The parents are the segment's active unlinked units (a linked unit is evaluated only
    by the cascade) whose Eq. 6 contribution on this draw's validation residual is > 0, best first, ties
    to the lowest unit_id. The j-th slot of a Dale sign takes that sign's j-th parent, cycling, so a clone
    keeps its parent's sign and the batch keeps 2.7's layout (one eligible parent of a sign starts every
    slot of that sign). "perm" permutes the parent's row over the input lines by the parent's own stream
    (one fixed twin per parent). A parent is read, never written."""
    from snn_data_lake.growth.candidate_lifecycle import contribution
    from snn_data_lake.growth.grown_code import segment_psp

    pool = [u for u in arm.segment if u.active and not u.pre]
    features = [[segment_psp((u,), r[0], tau, arm.t_post_g)[0] for r in val] for u in pool]
    scores = [contribution(f, residual) for f in features]
    ranked = [
        (u, f)
        for s, u, f in sorted(
            zip(scores, pool, features), key=lambda suf: (-suf[0], suf[1].unit_id)
        )
        if s > 0.0
    ]
    seen, starts = {1: 0, -1: 0}, []
    for i in range(count):
        sign = _sign(i, count)
        same = [uf for uf in ranked if uf[0].sign == sign]
        parent, feature = same[seen[sign] % len(same)] if same else (None, None)
        seen[sign] += 1
        row = None if parent is None else list(parent.w_in)
        if row is not None and clone == "perm":
            random.Random(_unit_stream("clone-perm", arm.seed, parent.unit_id)).shuffle(row)
        starts.append((parent, row, feature))
    return starts, len(pool)


def targeted_source(
    arm,
    *,
    train=TRAIN,
    k=K_CANDIDATES,
    shuffle=False,
    masked=(),
    negatives=(),
    first_id=0,
    clone=None,
):
    """2.5 + V3: per batch slot, `k` candidates trace-trained against the learner's CURRENT residual (re-read
    at every draw), the one with the largest Eq. 6 contribution on the validation presentations kept (ties to
    the lowest unit_id); losers are never admitted. Returns source(count) -> (units, evaluations).
    `shuffle` is C10's control: at every draw the taught items' label vectors are permuted across the items
    before trace-training (the draw's own stream); selection still reads the TRUE validation labels.
    `masked` (the retention plan's cell (a)) and `negatives` (cell (b): rank codes of held TEXTS, never
    labels) are `trace_train`'s two optional arguments; default none, nothing changes. Every negative
    pass of every candidate is counted in the returned evaluations.
    `first_id`: the first candidate id (run_held_arm starts past the ledger's births: ids lake-unique).

    `clone` (the CHALLENGER arms only, `CHALLENGERS`; None = V5's flat start, byte for byte): "best"
    starts each slot's candidates from an existing unit's input row, "perm" from that row permuted
    (`_clone_starts`); a slot with no parent of its sign starts flat. Every unit scored for parenthood
    is counted in the evaluations, one per validation presentation. `source.parents` holds each
    clone draw's parent id per slot (None = flat), and `source.same_as_parent` whether the slot's
    kept unit has its parent's validation feature (None = flat). Refused with C10's shuffle and the
    retention cells (no such combination is registered), and refused unless the challenger is
    registered for this arm's seed (`_challenger_record`), before any draw."""
    from snn_data_lake.growth.candidate_lifecycle import contribution
    from snn_data_lake.growth.grown_code import segment_psp

    if clone not in (None, "best", "perm"):
        raise ValueError(f"clone must be None, 'best' or 'perm', got {clone!r}")
    if clone is not None and (shuffle or masked or negatives):
        raise ValueError("a clone start is registered with no C10 shuffle and no retention cell")
    if clone is not None:  # r1: the mechanism is registered, not only the name
        _challenger_record(next(n for n, c in CHALLENGERS.items() if c == clone), arm.seed)
    ids, draws = itertools.count(first_id), itertools.count()
    n_in, n_labels = arm.learner.n_in, len(arm.learner.responses)
    t = train

    def source(count):
        items, val = arm.trace_items(), arm.validation_rows()
        if shuffle:
            ys = [row[1] for row in items]
            true = list(ys)
            random.Random(_unit_stream("c10-shuffle", arm.seed, next(draws))).shuffle(ys)
            # reported per draw (addendum (f)): the share of items left on their own label
            source.agreement.append(sum(a == b for a, b in zip(ys, true, strict=True)) / len(ys))
            items = [(row[0], y, row[2]) for row, y in zip(items, ys, strict=True)]
        residual = [[y - p for y, p in zip(row[1], row[2], strict=True)] for row in val]
        starts, scored = [(None, None, None)] * count, 0
        if clone is not None:
            starts, scored = _clone_starts(arm, clone, count, val, residual, t["tau"])
            source.parents.append([None if p is None else p.unit_id for p, _, _ in starts])
        units, same = [], []
        for i in range(count):
            best = None
            for _ in range(k):
                uid = next(ids)
                row = trace_train(
                    [t["init"]] * n_in if starts[i][1] is None else starts[i][1],
                    t["threshold"],
                    t["window"],
                    t["tau"],
                    items,
                    t["eta"],
                    t["epochs"],
                    seed=_unit_stream("candidate", arm.seed, uid),
                    masked=masked,
                    negatives=negatives,
                )
                unit = GrownUnit(
                    uid, row, t["threshold"], t["window"], _sign(i, count), (0.0,) * n_labels
                )
                feature = [segment_psp((unit,), r[0], t["tau"], arm.t_post_g)[0] for r in val]
                score = contribution(feature, residual)
                if best is None or score > best[0]:
                    best = (score, unit, feature)
            units.append(best[1])
            same.append(None if starts[i][0] is None else best[2] == starts[i][2])
        if clone is not None:
            source.same_as_parent.append(same)
        evals = count * k * ((len(items) + len(negatives)) * t["epochs"] + len(val))
        return units, evals + scored * len(val)

    source.agreement, source.parents, source.same_as_parent = [], [], []
    return source


#: Draws of one batch size the admission assertion may take to fill a batch: a DECLARED, dated
#: (2026-12-05), PROVISIONAL value (four draws of nine = 36 candidates; one-grower-t6-fold-1205.md
#: section 25 point 5). Not fitted on any seed; it does not move after the fresh block is read.
SILENT_DRAWS = 4


def held_reads(held_arms, *, silent=True):
    """`pose_arm(held=)` for the arms of the problems already solved on this learner: each one's
    item-by-item read and its texts. The grower's retention read, its backstop and `silent_source`'s
    texts are built from this ONE list, so the assertion covers every item of every held problem by
    construction (A+B 2026-12-05 17:38Z). `silent=False` is `Held`'s named switch-off: the retention
    read still binds and no unit is checked for silence (cell C1 ONLY, the plan's route control,
    whose units are meant to cross); the pose row records it."""
    return {arm.problem.id: Held(arm.held_read, arm.texts, silent) for arm in held_arms}


def silent_source(source, arm, held_arms, *, draws=SILENT_DRAWS):
    """The admission assertion (A+B 2026-12-05, required, provisional, necessary and never sufficient):
    EVERY NEW UNIT IS SILENT ON EVERY HELD TEXT WHEN ADMITTED, the batch's inhibitory unit included.
    `held_arms` is the list `held_reads` takes: every taught text of every held problem is checked.
    Wraps a source; runs before any birth row (the loop writes none for a candidate this refuses). A
    batch is still exactly `count` PASSING units with the batch's one inhibitory unit last (2.7): the
    first count - 1 passing excitatory candidates and the first passing inhibitory one, over at most
    `draws` draws of the inner source. Every candidate drawn pays its search plus one evaluation per
    held text. A batch that cannot be filled inside the cap admits NOTHING and still pays. Returns
    source(count) -> (units, evaluations, report); the report (on the spend row) gives draws used and,
    BY SIGN, candidates drawn and refused, and on a miss `exhausted` and `short` = the slot(s) that ran
    short, so a source limit is not read as the candidate rule failing."""
    texts = [text for held in held_arms for text in held.texts]

    def wrapped(count):
        kept, drawn, evals, used = {1: [], -1: []}, {1: 0, -1: 0}, 0, 0
        while used < draws and (len(kept[1]) < count - 1 or not kept[-1]):
            out = source(count)
            units, cost = out if isinstance(out, tuple) else (out, 0)
            if not units:
                break  # the inner source itself ran dry
            used, evals = used + 1, evals + cost + len(units) * len(texts)
            for unit in units:
                sign = -1 if unit.sign < 0 else 1
                drawn[sign] += 1
                if not any(arm.crosses(unit, text) for text in texts):
                    kept[sign].append(unit)
        report = {
            "draws": used,
            "candidates": drawn[1] + drawn[-1],
            "refused": drawn[1] + drawn[-1] - len(kept[1]) - len(kept[-1]),
            "excitatory": {"drawn": drawn[1], "refused": drawn[1] - len(kept[1])},
            "inhibitory": {"drawn": drawn[-1], "refused": drawn[-1] - len(kept[-1])},
        }
        short = [
            name
            for name, missing in (
                ("excitatory", len(kept[1]) < count - 1),
                ("inhibitory", not kept[-1]),
            )
            if missing
        ]
        if short:
            return [], evals, {**report, "exhausted": True, "short": short}
        return kept[1][: count - 1] + kept[-1][:1], evals, report

    return wrapped


def random_source(arm, *, window=TRAIN["window"]):
    """V1: G2/G4's random-unit rule as grown units -- N(0, 1) input weights from the unit's own stream, the
    threshold the median over the taught items of the unit's peak drive inside its window; untrained,
    unselected, label-free. Returns source(count) -> units."""
    import random
    import statistics

    from snn_data_lake.growth.grown_code import _drive

    ids = itertools.count()
    learner = arm.learner
    codes = [list(learner.encode(text_features(text, learner.n_in))) for text in arm.texts]
    n_labels = len(learner.responses)

    def source(count):
        units = []
        for i in range(count):
            uid = next(ids)
            rng = random.Random(_unit_stream("random", arm.seed, uid))
            w = tuple(rng.gauss(0.0, 1.0) for _ in range(learner.n_in))
            probe = GrownUnit(uid, w, 0.0, window, 1, (0.0,) * n_labels)
            peaks = [
                max(_drive(probe, ranks, learner.tau, step) for step in range(1, window + 1))
                for ranks in codes
            ]
            units.append(
                GrownUnit(
                    uid, w, statistics.median(peaks), window, _sign(i, count), (0.0,) * n_labels
                )
            )
        return units

    return source


#: the loop arms: each runs the certificate-gated GrowthLoop on its own source
_LOOP_SOURCES = {"TARGETED": targeted_source, "RANDOM": random_source, "SHAM": targeted_source}


def _solo_refusal(arm_name, arm):
    """A solo runner's two refusals, before any row (r2; r3 puts c10_pair's two arms through them):
    an arm naming held arms runs through `run_held_arm`, and a held arm is never grown."""
    held = [a.problem.id for a in getattr(arm, "held_arms", ())]
    if held:  # INCUMBENT would teach the committed learner directly, TARGETED commit unread
        raise ValueError(
            f"{arm_name}: the arm names held arms {held}: a carried arm runs through run_held_arm, "
            "whose every commit reads them"
        )
    if getattr(arm, "held_by", None) is not None:  # its port write would refuse after the births
        raise ValueError(
            f"{arm_name}: the arm for {arm.problem.id!r} is held by the arm for {arm.held_by!r}"
        )


def run_arm(
    arm_name,
    arm,
    ledger,
    *,
    unit_arm="BATCH9",
    unit_k=K_PRIMARY,
    admission=None,
    epochs=EPOCHS,
    incumbent_epochs=None,
    source=None,
):
    """One (seed, arm) run of a growth or no-growth arm on a fresh `arm` and `ledger`; returns 2.8's outcome
    {solved, future_solved, size, state}. INCUMBENT is taught `incumbent_epochs` (V6: the targeted arm's total)
    as attempts of up to `epochs`; TARGETED, RANDOM and SHAM (held outputs) run the certificate-gated loop.
    `source` overrides the arm's registered source: fixtures, `run_challenger` for a registered
    challenger, and `sequence_outcome`'s uncarried second arm, whose TARGETED source it builds
    through `_LOOP_SOURCES` with ids past the shared ledger's births (lens B r2, r3). PRESIZED arms
    run through `presized_outcome`. r2 (lenses A+B): no held problem is read at any commit here, so
    an arm that names held arms runs through `run_held_arm`, and a held arm is never grown; both
    are refused before any row."""
    if arm_name not in ARMS:
        raise ValueError(f"unknown arm {arm_name!r}")
    if arm_name.startswith("PRESIZED"):
        raise ValueError(f"{arm_name} is a constructed network: run it through presized_outcome")
    _solo_refusal(arm_name, arm)
    if arm.hold_outputs != (arm_name == "SHAM"):
        raise ValueError(f"{arm_name} needs hold_outputs={arm_name == 'SHAM'}")
    if arm_name == "INCUMBENT":
        if type(incumbent_epochs) is not int or incumbent_epochs <= 0:
            raise ValueError("INCUMBENT needs a positive int incumbent_epochs (V6)")
        left = incumbent_epochs
        while left > 0 and not arm.attempt(min(epochs, left)):
            left -= arm.attempts[-1]["epochs"]
        state = "SOLVED" if arm.attempts[-1]["solved"] else "UNSOLVED"
    else:
        problem = arm.problem
        state = (
            Grower.over_ledger(ledger)
            .pose_arm(
                arm,
                problem.id,
                source if source is not None else _LOOP_SOURCES[arm_name](arm),
                unit_arm=unit_arm,
                k=unit_k,
                gated=True,
                epochs=epochs,
                n_codes=problem.n_teach_codes(arm.seed),
                admission=admission,
                resolve_problem=lambda pid: pid == problem.id,
            )
            .run()
            .state
        )
    arm.terminal_readings = tuple(
        arm.readings
    )  # the disposition's snapshot, taken at the terminal turn
    solved = state == "SOLVED"
    return {
        "solved": solved,
        "future_solved": solved and arm.future_solved(),
        "size": len(arm.segment) if solved else None,
        "state": state,
        "admitted": len(arm.segment),  # addendum (g) r2: reported for unsolved arms too
    }


#: CHALLENGER ARMS (g3-growth-challengers-DESIGN-1221.md D2): TARGETED's certificate-gated loop with a named
#: start for its candidates (`targeted_source(clone=)`). Not in ARMS, so `run_arm` and `arm_home` refuse
#: the names, and the clone source refuses an unregistered one (`_challenger_record`). DATED P3 ROW: dormant
#: by design, owner G3, reason "awaiting a dated pre-registration (seeds, contrasts, the gates owed)", dated
#: 2026-12-21, expires 2027-03-31 (registered, or deleted).
CHALLENGERS = {"CLONE": "best", "CLONE_PERM": "perm"}
#: each challenger's registration, entered only by the dated pre-registration that registers it, never by
#: hand here: {"prereg": that pre-registration's path, "seeds": the seed block it registers, a non-empty
#: tuple of int seeds inside G3's block}. None, or any other shape, is unregistered and refused
CHALLENGER_RECORDS = {"CLONE": None, "CLONE_PERM": None}
CHALLENGER_P3_EXPIRES = "2027-03-31"
#: seeds no challenger record may hold (r3, lens A A6): (h)'s setting and check halves 9000-9015, every
#: registered family (the confirmatory block and its reserve 9400-9415 included) and the old block 9100-9115
CHALLENGER_REFUSED_SEEDS = frozenset(range(9000, 9016)).union(*FAMILIES, EXPOSED_F32, WITHDRAWN)


def _challenger_record(name, seed):
    """`CHALLENGER_RECORDS[name]` when it registers challenger `name` for `seed`. Refuses (PermissionError)
    an unregistered challenger, a record of any other shape than {"prereg": a non-empty path string,
    "seeds": a non-empty tuple of int seeds inside G3's block}, a block touching
    `CHALLENGER_REFUSED_SEEDS` ((h)'s 9000-9015, a registered family, or the exposed/withdrawn
    9100-9115), and a seed outside the record's block."""
    record = CHALLENGER_RECORDS[name]
    if record is None:
        raise PermissionError(
            f"challenger {name} is not registered: CHALLENGER_RECORDS is entered only by a dated "
            "pre-registration"
        )
    if not (
        type(record) is dict
        and set(record) == {"prereg", "seeds"}
        and isinstance(record["prereg"], str)
        and record["prereg"].strip()
        and type(record["seeds"]) is tuple
        and record["seeds"]
        and all(type(s) is int and BLOCK[0] <= s < BLOCK[1] for s in record["seeds"])
    ):
        raise PermissionError(
            f"challenger {name}'s record is not a registration (it names a pre-registration and a "
            f"seed block of G3 seeds): {record!r}"
        )
    refused = sorted(set(record["seeds"]) & CHALLENGER_REFUSED_SEEDS)
    if refused:
        raise PermissionError(
            f"challenger {name}'s record holds seeds of (h)'s 9000-9015, a registered family or "
            f"the exposed/withdrawn 9100-9115: {refused}"
        )
    if seed not in record["seeds"]:
        raise PermissionError(f"seed {seed!r} is outside challenger {name}'s registered block")
    return record


def run_challenger(
    name,
    arm,
    ledger,
    *,
    unit_arm="BATCH9",
    unit_k=K_PRIMARY,
    admission=None,
    epochs=EPOCHS,
    train=TRAIN,
    k=K_CANDIDATES,
):
    """One (seed, challenger) run: `run_arm("TARGETED")` on `targeted_source(clone=CHALLENGERS[name])`,
    every door and guard TARGETED's. Refuses an unknown name (ValueError), and through the clone source an
    unregistered one, a record touching a refused seed or a seed outside its registered block
    (PermissionError), before any draw, row or write (the check reads only the record and `arm.seed`). Every spend row carries fields no rule reads: the challenger's name, each slot's parent id
    (`clone_parents`, None = flat start), the batch's count of slots that took a parent (`cloned`), each
    slot's `same_as_parent` (its kept unit has its parent's validation feature; None = flat start), and
    `overrides`: the `train` and `k` values that differ from V5's and V3's ({} when none does; fixtures
    pass smaller ones). Returns run_arm's outcome."""
    if name not in CHALLENGERS:
        raise ValueError(f"unknown challenger {name!r}")
    inner = targeted_source(arm, train=train, k=k, clone=CHALLENGERS[name])
    used, registered = {**train, "k": k}, {**TRAIN, "k": K_CANDIDATES}
    overrides = {key: used[key] for key in used if registered.get(key) != used[key]}

    def source(count):
        units, evals = inner(count)
        parents = inner.parents[-1]
        return (
            units,
            evals,
            {
                "challenger": name,
                "clone_parents": parents,
                "cloned": sum(p is not None for p in parents),
                "same_as_parent": inner.same_as_parent[-1],
                "overrides": overrides,
            },
        )

    return run_arm(
        "TARGETED",
        arm,
        ledger,
        unit_arm=unit_arm,
        unit_k=unit_k,
        admission=admission,
        epochs=epochs,
        source=source,
    )


#: the retention plan's loop cells that hold solved problems: candidate rule -> how its source is built
HELD_CELLS = ("C1", "F", "a", "b", "L")
#: the cells that are only themselves with the paired own-lines readout switch ON. The switch is
#: fixture-side: a subclass put on ONE learner object, with this attribute on the subclass, so the
#: fork's copy carries it and the base class never does; nothing in the incumbent learner changes. The runner refuses those cells without it and C1 with it (B, 2026-12-05 17:50Z).
OWN_LINES_CELLS = ("F", "a", "b", "L")
OWN_LINES_ATTR = "fixture_own_lines"


def run_held_arm(
    cell,
    arm,
    ledger,
    held_arms,
    *,
    unit_arm="BATCH9",
    unit_k=K_PRIMARY,
    admission=None,
    claimed=False,
    source=None,
    matrix=None,
    **loop,
):
    """One (seed, cell) run of the retention fresh-block plan's held cells: the TARGETED arm grown on a
    learner that already holds the solved problems of `held_arms`. BY CONSTRUCTION `held=` and the
    admission assertion's texts come from that one list, and the loop runs through `Grower.run` (the
    per-run stop count and the disposition rows live there). Cells: C1 no candidate rule; every other
    cell is the admission assertion over a source: F the plain trace-trained one; (a) trained with a
    fixed input mask on `held_filler_lines`; (b) trained with the held texts as negatives; L confined
    to the second problem's own word lines outside `held_early_lines`. F, (a), (b) and L are refused
    unless the fixture-side own-lines readout switch is on for this learner, and C1 is refused with
    it; the switch state is in the outcome. Returns run_arm's outcome plus the dispositions, held
    items lost at the end, and what the cell masked. The built source's ids start past the ledger's births
    (a carried ledger). `held_arms` must hold every arm the grown arm named at its construction (their
    units drive every read). `source` overrides C1's source (fixtures only; refused for every other cell,
    whose source is its rule). r2 (lenses A+B): a held arm is never grown, and before any row taught
    guard 2 runs over every held arm's units against its births (the pose runs it over the arm's own),
    so every port unit is a birth of this ledger and the source's first id is past each of them (the
    loop's pre-birth dry run reads only the arm's own units). `matrix`: an optional report-only RetentionMatrix
    (watches this run; its report is the one added key "retention_matrix"; None changes nothing; refused
    on a claimed run, as `source=` is)."""
    if claimed and matrix is not None:  # r1 (lens A F8): before any row or read
        raise ValueError(
            "a claimed run carries no retention matrix: it is report-only, and its reads are not registered"
        )
    if claimed and source is not None:  # r3 (lens B B5): before any row or read
        raise ValueError("a claimed run takes no source= (fixtures only): its source is its rule")
    if cell not in HELD_CELLS:
        raise ValueError(f"unknown held cell {cell!r}: {HELD_CELLS}")
    if source is not None and cell != "C1":
        raise ValueError(f"source= (fixtures only) replaces cell C1's source only, not {cell!r}'s")
    if not held_arms or any(held.fork.committed is not arm.fork.committed for held in held_arms):
        raise ValueError("a held cell needs held arms on the SAME learner as the grown arm")
    missing = [a.problem.id for a in arm.held_arms if not any(a is h for h in held_arms)]
    if missing:
        raise ValueError(
            f"the grown arm named held arm(s) {missing} at construction: held_arms must hold them"
        )
    if arm.held_by is not None:  # its port write would refuse after the birth rows
        raise ValueError(
            f"the arm for {arm.problem.id!r} is held by the arm for {arm.held_by!r}: not grown"
        )
    if arm.hold_outputs:
        raise ValueError("a held cell grows the TARGETED arm (outputs not held)")
    switch = bool(getattr(arm.learner, OWN_LINES_ATTR, False))
    if switch != (cell in OWN_LINES_CELLS):
        raise ValueError(
            f"cell {cell!r} runs with the own-lines readout switch "
            f"{'ON' if cell in OWN_LINES_CELLS else 'OFF'}; this learner has it {'on' if switch else 'off'}"
        )
    problem, n_in = arm.problem, arm.learner.n_in
    own = {k for text in arm.texts for k, x in enumerate(text_features(text, n_in)) if x}
    masked = frozenset()
    if cell == "a":
        masked = held_filler_lines(arm, held_arms)
    elif cell == "L":
        masked = frozenset(range(n_in)) - (own - held_early_lines(arm, held_arms))
    negatives = [code for _, code in _held_codes(arm, held_arms)] if cell == "b" else ()
    grower = Grower.over_ledger(ledger)
    for held in held_arms:  # A+B (r2): guard 2 at the carried pose, over each held arm's units
        why = grower._taught_mismatch(held.problem.id, held.segment)
        if why is not None:
            raise TaughtRefused(f"taught guard 2, held problem {held.problem.id!r}: {why}")
    if source is None:
        source = targeted_source(
            arm, masked=masked, negatives=negatives, first_id=ledger.next_unit_id()
        )
        if cell != "C1":
            source = silent_source(source, arm, held_arms)
    loop.setdefault("epochs", EPOCHS)
    grower.pose_arm(
        arm,
        problem.id,
        source,
        unit_arm=unit_arm,
        k=unit_k,
        gated=True,
        admission=admission,
        n_codes=problem.n_teach_codes(arm.seed),
        resolve_problem=lambda pid: pid == problem.id,
        held=held_reads(held_arms, silent=cell != "C1"),
        report=arm.commit_report,
        claimed=claimed,
        **loop,
    )
    state = _watched(matrix, arm, lambda: grower.run(problem.id), held_arms).state
    arm.terminal_readings = tuple(arm.readings)
    solved = state == "SOLVED"
    codes = _held_codes(arm, held_arms)
    return _with(
        matrix,
        {
            "solved": solved,
            "future_solved": solved and arm.future_solved(),
            "size": len(arm.segment) if solved else None,
            "state": state,
            "admitted": len(arm.segment),  # addendum (g) r2: reported for unsolved arms too
            "blocked_by_retention": grower.blocked_by_retention(problem.id),
            "source_exhausted": any(
                r.get("kind") == "taught_source_exhausted" and r.get("problem_id") == problem.id
                for r in ledger.events()
            ),
            "held_lost": {held.problem.id: held.held_read().count(False) for held in held_arms},
            # A (2026-12-06): held problems read against the marked pose-read fallback, named
            "held_no_snapshot": next(
                r["held_no_snapshot"]
                for r in ledger.events()
                if r.get("kind") == "taught_pose" and r.get("problem_id") == problem.id
            ),
            "own_lines_switch": switch,
            "masked_lines": len(masked),
            "own_word_lines_masked": len(masked & own),
            "held_word_lines_in_window": len(
                {k for x, code in codes for k, v in enumerate(x) if v and code[k] < TRAIN["window"]}
            ),
        },
    )


#: 2.8's baseline rule, the SEQUENCE family (D-G2-10): (ii) first, then (i) S0C1 on the SAME ledger chain
SEQUENCE = ("ii.xor", "i.S0C1")
#: (h) point 12 r2 (lenses A+B): the dated A+B line that opens amendment (h)'s check half on the carried
#: route; None = point 5 OPEN and the check half BLOCKED, so `sequence_outcome`'s carried branch refuses.
#: Owed before any check-half read: point 4's items and the candidate-rule amendment (arm-port design
#: decision 8). A static red keeps the source at None; tests that run the route monkeypatch it.
CARRIED_CHECK_OPENED = None
_BASELINE_READ = (
    "import sys;"
    "from snn_data_lake.growth.growth_loop import BudgetValues, Ledger;"
    "print(repr(Ledger(sys.argv[1], BudgetValues(first=0, beta=None)).baseline()))"
)


def fresh_baseline(ledger_path):
    """The positive-spend baseline as a FRESH PROCESS folds it from the ledger file (2.8: 'as read from the
    rebuilt ledger in a fresh process'). Reads only; the values it is opened with are never used."""
    env = {**os.environ, "PYTHONPATH": os.pathsep.join(p for p in sys.path if p)}
    out = subprocess.run(
        [sys.executable, "-c", _BASELINE_READ, str(ledger_path)],
        capture_output=True,
        text=True,
        check=True,
        env=env,
    ).stdout.strip()
    return None if out == "None" else float(out)


class HRunnerRefused(RuntimeError):
    pass


def h_ledger_refusal(ledger):
    """Amendment (h) point 10 + amendment (n): every runner of (h)'s setting or check half calls this first.
    Refused (HRunnerRefused, nothing run, no row): a ledger holding a composite row (a composite's summed
    baseline entry is never (h)'s m) or the flat_first marker (no baseline is read there). The setting half
    has no runner yet; when it is built it calls this first too. Amendment (o): a growth confirmation's
    ledger, by its marker row, is refused too (its budgets are never a reading of beta)."""
    from snn_data_lake.growth.growth_loop import LedgerError
    from snn_data_lake.instruments.growth_confirm import BUDGET_KIND

    try:
        composite, flat = ledger.composite_groups(), ledger.flat_first()
    except LedgerError as exc:  # torn composite / late marker: fail closed, by the runner's name
        raise HRunnerRefused(f"H10_CORRUPT_LEDGER: {exc}") from exc
    if composite:
        raise HRunnerRefused(
            "H10_COMPOSITE_LEDGER: an (h) runner refuses a ledger with a composite row"
        )
    if flat:
        raise HRunnerRefused("H_FLAT_FIRST_LEDGER: an (h) runner refuses a flat_first ledger")
    if any(r.get("kind") == BUDGET_KIND for r in ledger.events()):
        raise HRunnerRefused("H_CONFIRM_LEDGER: an (h) runner refuses a growth confirmation ledger")


def sequence_outcome(make_arm, make_ledger, ledger_path, *, matrix=None, **run):
    """One (seed, arm) SEQUENCE reading on its OWN ledger chain (never the primary family's home):
    TARGETED on (ii), then, if (ii) solved with positive spend s_B, TARGETED on (i) S0C1, whose budget at
    open must equal beta x s_B with s_B as a fresh process reads it from the ledger file. `make_arm(problem
    id, first arm or None)` builds each problem's arm (whether the second arm carries the first one's learner
    is the caller's registered choice; one that does names it, `held_arms=(first_arm,)`); `make_ledger()` returns a new Ledger object over `ledger_path` each
    time (a rebuilt fold). `run` goes to `run_arm`. States: NO_BASELINE ((ii) unsolved or solved with zero
    spend: the rule is not exercised on this seed), BETA_UNSET (the dated amendment has not set beta: nothing
    is opened for the second problem), READ.

    HELD BY CONSTRUCTION (one-grower record section 25 point 3): when the second arm carries the first
    arm's learner, the first problem is solved on that learner, so the second run goes through
    `run_held_arm` with the first arm held (cell C1: no candidate rule; retention commit, early stop and
    disposition rows in force). The caller cannot leave it out. A second arm on its own learner holds
    nothing and runs through `run_arm`; on the SHARED ledger its built source starts past the first
    problem's births (lens B r2; before, its first batch repeated born ids and was refused). BUILT
    2026-12-21 ((h) point 12): the arm path's port holds several problems' units, so the carried second
    arm can be constructed (C1; the first problem's units kept and frozen). Point 5 OPEN; check half
    BLOCKED until A+B's dated line; owed before any check-half read: point 4's items and decision 8's
    candidate-rule amendment. So the carried branch refuses (H5_CARRIED_CHECK_BLOCKED, after the first
    problem's rows and before the second problem is opened; r3: at the second arm's construction, before
    it joins the port, so the first arm is untouched) while CARRIED_CHECK_OPENED is None. BETA
    stays None: no reading is taken here.

    `matrix` (2026-12-21, REPORT ONLY): an optional RetentionMatrix over the sequence's problems; its start row
    is read before the first run, the first run and a carried second are watched, and every outcome gains the
    one key "retention_matrix". A second arm on its own learner is not read. None changes nothing."""
    first_id, second_id = SEQUENCE
    h_ledger_refusal(make_ledger())  # (h) point 10 + (n): before any arm or row
    first_arm = make_arm(first_id, None)
    if matrix is not None:
        matrix.read(first_arm.fork.committed)  # the start row b, before the first run
    first = _watched(
        matrix, first_arm, lambda: run_arm("TARGETED", first_arm, make_ledger(), **run)
    )
    s_b = make_ledger().ledger(first_id).spend_units
    if not first["solved"] or s_b <= 0:
        return _with(matrix, {"state": "NO_BASELINE", "first": first, "s_b": s_b})
    ledger = make_ledger()
    if ledger.values.beta is None:
        return _with(matrix, {"state": "BETA_UNSET", "first": first, "s_b": s_b})
    read = fresh_baseline(ledger_path)
    blocked = (
        "H5_CARRIED_CHECK_BLOCKED: the carried route of (h)'s check half opens only by A+B's "
        "dated line (growth_campaign.CARRIED_CHECK_OPENED is None); nothing opened for "
        f"{second_id!r}"
    )
    # r3 (lens B B3): while blocked, a second arm naming the first refuses at construction, before the join
    mark = CARRIED_CHECK_OPENED is None and isinstance(first_arm, ArmLearner)
    if mark:
        first_arm._carry_refusal = blocked
    try:
        second_arm = make_arm(second_id, first_arm)
    finally:
        if mark:
            first_arm._carry_refusal = None
    # a scripted fixture arm carries no learner, so it is never carried: it takes the uncarried branch
    if getattr(second_arm, "learner", None) is not None and second_arm.learner is first_arm.learner:
        if CARRIED_CHECK_OPENED is None:  # (h) point 5 OPEN: the check half stays BLOCKED
            raise HRunnerRefused(blocked)
        second = _watched(
            matrix,
            second_arm,
            lambda: run_held_arm("C1", second_arm, ledger, [first_arm], **run),
            [first_arm],
        )
    else:
        if run.get("source") is None:  # on the SHARED ledger: ids past the births, its loop source
            run = {
                **run,
                "source": _LOOP_SOURCES["TARGETED"](second_arm, first_id=ledger.next_unit_id()),
            }
        second = run_arm("TARGETED", second_arm, ledger, **run)
    budget = make_ledger().ledger(second_id).budget
    return _with(
        matrix,
        {
            "state": "READ",
            "first": first,
            "second": second,
            "s_b": s_b,
            "fresh_baseline": read,
            "budget": budget,
            "budget_is_beta_x_s_b": read == s_b and budget == ledger.values.beta * s_b,
            "second_spend": make_ledger().ledger(second_id).spend_units,
        },
    )


#: Reader note 7.7: every reading is bound to the configuration it ran on and counts toward no G3 claim or rule
#: decision until the stack-ON constraint list is re-derived by a dated amendment.
READER_CONFIG = {"stack": "OFF"}


def disposition(outcome, arm):
    """Reader note 7.8: a LEARNING_RULE_DEFICIT counts only if EVERY idle turn (the A_MAX idle readings and the
    terminal one) read SEPARABLE, else it is disposed UNRESOLVED. A deficit read on the frozen code alone (no
    grown segment) is labelled interim: its witness is the frozen-only program, replaced by a later amendment
    (A+B round 3). The loop's state and 2.8's outcome are never rewritten (R7): this is a label beside them,
    read from `run_arm`'s outcome and the snapshot of the arm's readings `run_arm` took at the terminal turn
    (a diagnosis called after the run, by a report or C9, cannot shift the window; reviewer B).
    "Frozen-only" reads a reading's `port_size`, every grown unit its certificate read (a carried arm's
    held units too; lenses A+B r2); a reading with none (a fixture's, or taken before 2026-12-21) is a
    one-problem port's, whose `size` is the port's."""
    state, readings = outcome["state"], arm.terminal_readings
    if readings is None:
        raise ValueError("no terminal snapshot: dispose only an arm run through run_arm")
    label = state
    if state == "LEARNING_RULE_DEFICIT":
        idle = readings[-(A_MAX + 1) :]
        if len(idle) < A_MAX + 1 or any(r["kind"] != "SEPARABLE" for r in idle):
            label = "UNRESOLVED"
        elif all(r.get("port_size", r["size"]) == 0 for r in idle):
            label = "LEARNING_RULE_DEFICIT (frozen-only witness, interim)"
    return {
        "disposition": label,
        "reader_config": dict(READER_CONFIG),
        "counts_toward_claim": False,
    }


def matched_epochs(attempts, size):
    """V2: the epochs a presized network of `size` is taught -- every epoch the targeted arm taught while its
    segment held <= `size` units; above its last size, its whole recorded sequence and nothing more (2.8:
    m x E is not used)."""
    return sum(a["epochs"] for a in attempts if a["size"] <= size)


def presized_outcome(arm_name, make_arm, targeted, *, budget, batch=9, source=None):
    """V2: R(presized, s) over the growth grid (multiples of `batch` up to `budget`), each size a FRESH network
    from `make_arm()` carrying that many units (FROZEN: V1's draw; SELECTED: V3's source against the bare
    learner, chosen all at once, whole batches of `batch` in the growth arm's layout), taught `matched_epochs`
    of the targeted arm `targeted` without an early
    end; it solves at the first size whose reads hold a stable-10 run and whose future read solves.
    Presized networks are constructed, never admitted, so nothing is labelled, gated or journaled (2.7).
    No held problem is read here, so a network that names held arms is refused (lens A r2)."""
    if arm_name not in ("PRESIZED_FROZEN", "PRESIZED_SELECTED"):
        raise ValueError(f"{arm_name!r} is not a presized arm")
    if int(budget) < batch:  # an empty size grid: no network is built, nothing to count or score
        raise ValueError(f"{arm_name}: budget {budget} is below one batch of {batch} (empty grid)")
    for size in range(batch, int(budget) + 1, batch):
        arm = make_arm()
        held = [a.problem.id for a in getattr(arm, "held_arms", ())]
        if held:
            raise ValueError(f"{arm_name}: the network names held arms {held}: none is read here")
        draw = (
            source(arm)
            if source is not None
            else (random_source(arm) if arm_name == "PRESIZED_FROZEN" else targeted_source(arm))
        )
        units = []
        for _ in range(size // batch):  # the growth arm's batch layout: 8 E + 1 I per batch
            out = draw(batch)
            units += out[0] if isinstance(out, tuple) else out
        arm._install(units)
        taught = matched_epochs(targeted.attempts, size)
        if taught and arm.attempt(taught, stop_early=False) and arm.future_solved():
            return {
                "solved": True,
                "future_solved": True,
                "size": size,
                "state": "SOLVED",
                "admitted": size,
            }
    # addendum (g) r2: the units the LAST (largest) constructed network carried, solved or not
    return {
        "solved": False,
        "future_solved": False,
        "size": None,
        "state": "UNSOLVED",
        "admitted": size,
    }


# ---- C9: the gain needs the new units (2.9 row C9 and "C9's comparison population") -------------------------
def _future_hits(arm):
    """A fresh learning-OFF future read: one bool per presentation (C9's per-item unit)."""
    reads = tp.read_split(arm.problem, arm.seed, "future", arm.reader.route)
    return [answer == label for answer, label in reads]


def c9_read(arm):
    """C9 on one SOLVED arm (a missing solve is REFUSED: it is no silencing result). Reads the future split
    with every grown unit silenced (must fail) and, on a combo family, with the k matched grown units and,
    separately, the k matched DISTRACTOR input sources silenced (the sources must not fail it); elsewhere the
    row is labelled "no matched control". The learner is restored after every read; nothing is taught.
    A carried port (the arm names held arms, or a later arm holds it) is REFUSED before any read: its
    silencing would leave the other problems' units active (lenses A+B r2; its own dated design)."""
    from snn_data_lake.growth.candidate_lifecycle import match_sources, silence_units
    from snn_data_lake.growth.grown_code import latency

    if arm.held_arms or arm.held_by is not None:
        return {
            "state": "REFUSED",
            "why": "a carried port: silencing the arm's own units leaves other problems' active",
        }
    if not (arm.attempts and arm.attempts[-1]["solved"] and arm.future_solved()):
        return {"state": "REFUSED", "why": "the arm did not solve validation and future"}
    learner, segment, context = arm.learner, arm.segment, arm.learner._g9_context
    texts = [arm.reader.text(e) for e in arm.problem.episodes(arm.seed, "future")]

    def silenced(ids):
        arm._install(silence_units(segment, ids))
        try:
            return _future_hits(arm)
        finally:
            learner._g9_context = context

    out = {
        "state": "READ",
        "grown": len(segment),
        "items": texts,
        "hits": [answer == label for answer, label in arm.future_reads()],
        "all_silenced": silenced([u.unit_id for u in segment]),
    }
    family = tp.COMBO_FAMILIES.get(getattr(arm.problem, "family", None))
    if family is None:
        return {**out, "control": "no matched control"}
    ranks = [list(learner.encode(text_features(t, learner.n_in))) for t in texts]
    grown = [
        (
            u.unit_id,
            sum(x * x for x in u.out) ** 0.5,
            sum(latency(u, r, learner.tau) is not None for r in ranks) / len(ranks),
        )
        for u in segment
        if u.active
    ]
    buckets = {dc.bucket(w): w for w in family["R1"] + family["R2"]}
    sources = [
        (
            b,
            sum(n.w[b] ** 2 for n in learner.neurons) ** 0.5,
            sum(word in t.split() for t in texts) / len(texts),
        )
        for b, word in sorted(buckets.items())
    ]
    pairs = match_sources(sources, grown)
    out.update(k=len(pairs), pairs=pairs)
    if not pairs:
        return {**out, "control": "no matched pair"}
    out["matched_grown_silenced"] = silenced([uid for _, uid in pairs])
    kept = [[n.w[b] for b, _ in pairs] for n in learner.neurons]
    try:
        for n in learner.neurons:
            for b, _ in pairs:
                n.w[b] = 0.0
        out["matched_sources_silenced"] = _future_hits(arm)
    finally:
        for n, row in zip(learner.neurons, kept, strict=True):
            for (b, _), value in zip(pairs, row, strict=True):
                n.w[b] = value
    return {**out, "control": "matched"}


def c9_verdict(row):
    """PASS iff silencing every grown unit fails future AND (matched control) silencing the matched
    distractor sources does not; REFUSED on an unsolved arm; UNCONTROLLED where no matched control exists
    (the all-silenced reading is reported, never called a pass)."""
    if row["state"] == "REFUSED":
        return "REFUSED"
    if all(row["all_silenced"]):
        return "RED"
    if row["control"] != "matched":
        return "UNCONTROLLED"
    return "PASS" if all(row["matched_sources_silenced"]) else "RED"


# ---- C10: the candidates' training signal matters (2.9 row C10; record g3-c10-shuffled-labels-1205.md) -----
def future_score(arm):
    """C10's endpoint: the fraction of the arm's one future read answered correctly."""
    reads = arm.future_reads()
    return sum(answer == label for answer, label in reads) / len(reads)


def c10_pair(
    true_arm,
    shuffled_arm,
    true_ledger,
    shuffled_ledger,
    *,
    unit_arm="BATCH9",
    unit_k=K_PRIMARY,
    admission=None,
    epochs=EPOCHS,
    train=TRAIN,
    k=K_CANDIDATES,
):
    """One seed's C10 pair on two fresh arms and ledgers. The true-label arm is TARGETED as registered. The
    shuffled arm trace-trains its candidates on shuffled teaching labels and holds the rest constant: the
    diagnosis is not re-read (the true arm's licence stands for every batch), the candidate budget is `k`,
    selection reads the true validation labels, and it admits exactly the true arm's batch count. A true arm
    that admitted nothing gives no pair (REFUSED). Returns both outcomes, both future scores and d = true -
    shuffled (superiority, ruling 9a). r3 (lenses A+B): both arms go through run_arm's two refusals (one
    naming held arms, one held) before any source is built or any row written."""
    for arm in (true_arm, shuffled_arm):
        _solo_refusal("C10", arm)
    out = run_arm(
        "TARGETED",
        true_arm,
        true_ledger,
        unit_arm=unit_arm,
        unit_k=unit_k,
        admission=admission,
        epochs=epochs,
        source=targeted_source(true_arm, train=train, k=k),
    )
    batches = len(true_arm.segment) // unit_batch(unit_arm, unit_k)
    if batches == 0:
        return {"state": "REFUSED", "why": "the true-label arm admitted no batch", "true": out}
    draw, given = targeted_source(shuffled_arm, train=train, k=k, shuffle=True), itertools.count()
    problem = shuffled_arm.problem
    state = (
        Grower.over_ledger(shuffled_ledger)
        .pose_arm(
            shuffled_arm,
            problem.id,
            lambda count: draw(count) if next(given) < batches else [],
            unit_arm=unit_arm,
            k=unit_k,
            gated=False,
            epochs=epochs,
            n_codes=problem.n_teach_codes(shuffled_arm.seed),
            admission=admission,
            resolve_problem=lambda pid: pid == problem.id,
        )
        .run()
        .state
    )
    scores = {"true": future_score(true_arm), "shuffled": future_score(shuffled_arm)}
    taught = {"true": true_arm.epochs_taught, "shuffled": shuffled_arm.epochs_taught}
    return {
        "state": "READ",
        "batches": batches,
        "epochs": taught,
        "shuffled_trained_less": taught["shuffled"] < taught["true"],  # flagged, never dropped
        "agreement": list(draw.agreement),
        "true": {**out, "score": scores["true"]},
        "shuffled": {
            "state": state,
            "size": len(shuffled_arm.segment),
            "score": scores["shuffled"],
        },
        "d": scores["true"] - scores["shuffled"],
    }


# ---- C16: the grown-segment port's positive control (2.9 row C16; record g3-c16-port-control-1205.md) ------
C16_SEEDS = tuple(range(9900, 9908))  # the row's fixture seeds
#: problem id -> `delayed_cue.witness_units` name
C16_PROBLEMS = {"c1d": "c1d", "i.S0C1": "S0C1", "ii.xor": "ii"}
C16_CELLS = ("WITNESS", "MASKED", "INCAPABLE", "NONE", "DECOY", "WITNESS_STACK")
C16_REDS = (
    "MASKED",
    "INCAPABLE",
    "NONE",
)  # must stay unsolved; DECOY and WITNESS_STACK are reported only


#: fold 3 (reviewer A): the longest exposure one confirmatory loop run can teach -- 5 whole batches inside the
#: 52-unit budget, each followed by one attempt, plus A_MAX no-growth attempts in each of the 6 stretches around
#: them (growth_loop.run) -- so the reds are also read unsolved at this horizon
C16_HORIZON = (5 + 6 * A_MAX) * EPOCHS


class C16Refused(ValueError):
    """A planted unit cannot be expressed as a first-crossing grown unit on this problem's taught texts."""


def c16_embed(arm, uid, w, fires):
    """The grown unit with input weights `w` that spikes on exactly the taught texts where `fires(phi)` holds.
    A grown unit fires at the FIRST step in its window whose drive reaches threshold, so its threshold is the
    midpoint between the lowest peak drive of a firing text and the highest of a non-firing one (label-free);
    no such gap -> C16Refused. Window = the learner's t_post, the step the witness's static code is read at."""
    learner = arm.learner
    window, zero = int(learner.t_post), (0.0,) * len(learner.responses)
    probe = GrownUnit(uid, tuple(w), 0.0, window, 1, zero)
    on, off = [], []
    for text in sorted(set(arm.texts)):
        ranks = list(learner.encode(text_features(text, learner.n_in)))
        peak = max(_drive(probe, ranks, learner.tau, t) for t in range(1, window + 1))
        (on if fires(dc.code(text)) else off).append(peak)
    if not on or not off or min(on) <= max(off):
        raise C16Refused(f"unit {uid}: no threshold separates firing from non-firing taught texts")
    return GrownUnit(uid, tuple(w), (min(on) + max(off)) / 2, window, 1, zero)


def c16_units(arm, cell, witness_name):
    """The planted segment of one cell. WITNESS: G2's two hand units. MASKED: the same units silenced.
    INCAPABLE: equal count and norm, unit i reading ONE word slot (the i-th synapse the witness reads).
    DECOY: G2's random units from the arm's seed. NONE: no segment."""
    if cell == "NONE":
        return ()
    witness = dc.witness_units(witness_name)
    if cell == "DECOY":
        planted = dc.decoy_units(sorted(set(arm.texts)), len(witness), arm.seed)
    elif cell == "INCAPABLE":
        planted = []
        for i, unit in enumerate(witness):
            slots = [j for j, x in enumerate(unit.w) if x != 0.0]
            w = [0.0] * len(unit.w)
            w[slots[i % len(slots)]] = sum(x * x for x in unit.w) ** 0.5
            planted.append(dc.ThresholdUnit(w, 0.0))
    else:
        planted = witness
    units = tuple(c16_embed(arm, i, u.w, u.fires) for i, u in enumerate(planted))
    if cell != "MASKED":
        return units
    from snn_data_lake.growth.candidate_lifecycle import silence_units

    return silence_units(
        units, [u.unit_id for u in units]
    )  # the shared, closed-mask-checked silencer


def c16_agreement(problem_id, seed):
    """Fold 4 (reviewer A): how often each embedded witness unit spikes exactly where the static witness
    fires, on the validation and future probe texts (label-free; no learner output is read). Returns
    {split: [agreeing texts, texts]} summed over the two units."""
    from snn_data_lake.growth.grown_code import latency

    learner = tp.canonical_incumbent(seed)
    arm = ArmLearner(learner, tp.PROBLEMS[problem_id], seed)
    name = C16_PROBLEMS[problem_id]
    pairs = list(zip(c16_units(arm, "WITNESS", name), dc.witness_units(name), strict=True))
    out = {}
    for split in ("validation", "future"):
        texts = [arm.reader.text(e) for e in arm.problem.episodes(seed, split)]
        agree = 0
        for text in texts:
            ranks = list(learner.encode(text_features(text, learner.n_in)))
            agree += sum(
                (latency(unit, ranks, learner.tau) is not None) == hand.fires(dc.code(text))
                for unit, hand in pairs
            )
        out[split] = [agree, len(texts) * len(pairs)]
    return out


def c16_cell(problem_id, seed, cell, *, epochs=EPOCHS):
    """One (problem, seed, cell) run: the bare learner (canonical incumbent, plasticity stack off; WITNESS_STACK
    keeps the stack) reads the planted units through the port and is taught one attempt of `epochs`; future is
    read once, only after a validation solve. INCAPABLE's certificate is read BEFORE teaching."""
    if cell not in C16_CELLS:
        raise ValueError(f"unknown C16 cell {cell!r}")
    if seed not in C16_SEEDS:
        raise PermissionError(f"C16 runs on fixture seeds {C16_SEEDS[0]}-{C16_SEEDS[-1]} only")
    learner = tp.canonical_incumbent(seed)
    if cell != "WITNESS_STACK":
        learner.stack = None
    arm = ArmLearner(learner, tp.PROBLEMS[problem_id], seed)
    row = {"problem": problem_id, "seed": seed, "cell": cell}
    try:
        name = C16_PROBLEMS[problem_id]
        units = c16_units(arm, "WITNESS" if cell == "WITNESS_STACK" else cell, name)
    except C16Refused as refused:
        return {**row, "state": "REFUSED", "why": str(refused)}
    arm._install(units)
    if cell == "NONE":
        learner._g9_context = None  # the port None: the incumbent itself
    else:
        row["diagnosis"] = arm.diagnose()
    solved = arm.attempt(epochs)
    return {
        **row,
        "state": "SOLVED" if solved else "UNSOLVED",
        "epochs": arm.attempts[-1]["epochs"],
        "future_solved": solved and arm.future_solved(),
    }


def c16_verdict(rows):
    """Per problem: PASS iff WITNESS solves validation and future on every C16 seed, every red cell is UNSOLVED
    on every seed and every INCAPABLE certificate read CAPACITY; REFUSED iff a WITNESS embedding was refused;
    INCOMPLETE on a missing cell; else RED."""
    out = {}
    for pid in sorted({r["problem"] for r in rows}):
        got = {(r["seed"], r["cell"]): r for r in rows if r["problem"] == pid}
        need = [(s, c) for s in C16_SEEDS for c in ("WITNESS", *C16_REDS)]
        if any(k not in got for k in need):
            out[pid] = "INCOMPLETE"
        elif any(got[s, "WITNESS"]["state"] == "REFUSED" for s in C16_SEEDS):
            out[pid] = "REFUSED"
        else:
            ok = all(
                got[s, "WITNESS"]["state"] == "SOLVED" and got[s, "WITNESS"]["future_solved"]
                for s in C16_SEEDS
            )
            ok = ok and all(got[s, c]["state"] == "UNSOLVED" for s in C16_SEEDS for c in C16_REDS)
            ok = ok and all(got[s, "INCAPABLE"]["diagnosis"] == "CAPACITY" for s in C16_SEEDS)
            out[pid] = "PASS" if ok else "RED"
    return out


def c16_campaign(out_path, *, problems=tuple(C16_PROBLEMS), seeds=C16_SEEDS):
    """Run every (problem, seed, cell) and append one JSON row each to `out_path`; returns the verdicts."""
    import json

    rows = []
    with open(out_path, "a", encoding="utf-8") as fh:
        for pid, seed, cell in itertools.product(problems, seeds, C16_CELLS):
            rows.append(c16_cell(pid, seed, cell))
            fh.write(json.dumps(rows[-1], sort_keys=True) + "\n")
            fh.flush()
    return c16_verdict(rows)


# ---- C16g: the cap4d port control (G3 amendment (l), 2026-12-15; A+B, draft (l) L1-L5, L11, L12) ---------------
# C16's row carried to a generated capacity family. Each of 8 served cap4d ids (worlds 0 and 1, the committed
# table's exposed dev worlds) is paired with ONE fixture seed (id i on 9900 + i). The witness is recomputed on
# that seed's own canonical learner (stack OFF) against every other served id of its world, checked AS BUILT
# (planted outputs), then installed as built (GrownUnits, window 12) with its outputs ZEROED and learned.
# PASS = WITNESS solves on 8 of 8 and every red (MASKED, INCAPABLE, NONE) is unsolved on 8 of 8, each INCAPABLE
# certified CAPACITY. Acceptance is not solvability; for gen ids the splits reuse the 4 taught texts (no
# generalisation is read).
C16G_FAMILY = "cap4d"
C16G_WORLDS = (0, 1)
C16G_N = 8
C16G_CELLS = ("WITNESS", "MASKED", "INCAPABLE", "NONE")
C16G_REDS = ("MASKED", "INCAPABLE", "NONE")


def c16g_pairs():
    """((id, seed), ...): the pinned sample, a string-keyed draw of C16G_N served ids from C16G_WORLDS."""
    from snn_data_lake.readout import problem_generator_pure as pg

    table = pg.cap_table()[C16G_FAMILY]
    ids = sorted(
        f"gen.{C16G_FAMILY}.{pg.VERSION}.w{w}.i{10 * p}"
        for w in C16G_WORLDS
        for p, quad in enumerate(table[w])
        if quad is not None and 10 * p <= pg.MAX_INDEX  # an id must parse (index at most 999)
    )
    picked = random.Random(f"g3.c16g.{C16G_FAMILY}.v1").sample(ids, C16G_N)
    return tuple((pid, C16_SEEDS[i]) for i, pid in enumerate(picked))


def _c16g_check(pid, seed):
    if (pid, seed) not in c16g_pairs():
        raise PermissionError(f"C16g runs only its pinned pairs; ({pid}, {seed}) is not one")


def _c16g_learner(seed):
    learner = tp.canonical_incumbent(seed)
    learner.stack = None  # Fold 2 as C16: the verdict binds to the stack-OFF configuration
    return learner


def c16g_units(pid, seed, cell):
    """The planted segment of one C16g cell, or a str naming why the cell is REFUSED."""
    from dataclasses import replace

    from snn_data_lake.instruments import capacity_family as cf
    from snn_data_lake.readout import problem_generator_pure as pg

    _c16g_check(pid, seed)
    if cell not in C16G_CELLS:
        raise ValueError(f"unknown C16g cell {cell!r}")
    quad = pg.cap_quad(pid)
    world = pg.parse(pid)[1]
    items = cf.quad_items(quad)
    others = [
        t
        for q in pg.cap_table()[C16G_FAMILY][world]
        if q is not None and tuple(q) != tuple(quad)
        for t, _ in cf.quad_items(q)
    ]
    learner = _c16g_learner(seed)
    units, report = cf.witness(learner, items, others)
    if units is None:
        return f"no witness: {report}"
    if not units:  # L11: nothing to plant
        return "the fixture learner already reads every item right"
    if not cf.check_witness(learner, items, units, others):  # L12: as built, planted outputs
        return "the witness fails its exact read on this seed"
    # L2: every cell, NONE too, first refuses without a checked witness on its seed
    if cell == "NONE":
        return ()
    zero = (0.0,) * len(units[0].out)
    if cell == "INCAPABLE":  # L4: one of the id's own word buckets per unit, the witness's norm
        planted = []
        for i, unit in enumerate(units):
            w = [0.0] * len(unit.w_in)
            w[quad[i % len(quad)]] = sum(x * x for x in unit.w_in) ** 0.5
            planted.append(replace(unit, w_in=tuple(w), out=zero))
        return tuple(planted)
    learned = tuple(
        replace(u, out=zero) for u in units
    )  # L2: outputs start at zero and are learned
    return tuple(u.silenced() for u in learned) if cell == "MASKED" else learned


def c16g_cell(pid, seed, cell, *, epochs=EPOCHS):
    """One C16g cell: the bare stack-OFF learner reads the planted units through the port and is taught one
    attempt of `epochs`. INCAPABLE's certificate is read BEFORE teaching; MASKED is measured (L3)."""
    from snn_data_lake.readout import problem_generator_pure as pg

    _c16g_check(pid, seed)
    if cell not in C16G_CELLS:
        raise ValueError(f"unknown C16g cell {cell!r}")
    row = {"problem": pid, "seed": seed, "cell": cell, "epochs_asked": int(epochs)}
    units = c16g_units(pid, seed, cell)
    if isinstance(units, str):
        return {**row, "state": "REFUSED", "why": units}
    learner = _c16g_learner(seed)
    arm = ArmLearner(learner, pg.problem(pid), seed)
    arm._install(units)
    # Fold 4: the installed segment IS the planted units (the checked witness, outputs zeroed), every field
    from dataclasses import fields

    if cell in ("WITNESS", "MASKED"):

        def shape(us):
            return [  # every GrownUnit field (lens A round 3), sequences as tuples
                tuple(
                    tuple(v) if isinstance(v, list | tuple) else v
                    for v in (getattr(u, f.name) for f in fields(u))
                )
                for u in us
            ]

        installed = sorted(arm.segment, key=lambda u: u.unit_id)
        planted = sorted(units, key=lambda u: u.unit_id)
        if shape(installed) != shape(planted):
            raise AssertionError(f"FOLD4: {pid} seed {seed} {cell} install moved a unit")
        row["fold4"] = True
    if cell == "NONE":
        learner._g9_context = None  # the port None: the incumbent itself
    else:
        row["diagnosis"] = arm.diagnose()
    solved = arm.attempt(epochs)
    return {
        **row,
        "state": "SOLVED" if solved else "UNSOLVED",
        "epochs": arm.attempts[-1]["epochs"],
    }


def c16g_verdict(rows):
    """PASS iff WITNESS solves on every pinned pair, every red cell is UNSOLVED on every pair and every
    INCAPABLE certificate read CAPACITY; REFUSED iff any WITNESS cell was refused; INCOMPLETE on a missing
    cell; else RED. Every cell, never 7 of 8 (L1)."""
    got = {(r["problem"], r["seed"], r["cell"]): r for r in rows}
    pairs = c16g_pairs()
    if any(
        (p, s, c) not in got for p, s in pairs for c in C16G_CELLS if c in ("WITNESS", *C16G_REDS)
    ):
        return "INCOMPLETE"
    if any(got[p, s, "WITNESS"]["state"] == "REFUSED" for p, s in pairs):
        return "REFUSED"
    ok = all(got[p, s, "WITNESS"]["state"] == "SOLVED" for p, s in pairs)
    ok = ok and all(got[p, s, c]["state"] == "UNSOLVED" for p, s in pairs for c in C16G_REDS)
    ok = ok and all(got[p, s, "INCAPABLE"].get("diagnosis") == "CAPACITY" for p, s in pairs)
    return "PASS" if ok else "RED"


def c16g_campaign(out_path, *, red_epochs):
    """Every pinned (id, seed) x cell, one JSON row each appended to `out_path`; the reds are also taught to
    `red_epochs` (Fold 3: the horizon a sitting can teach, owed from G10's N36.2 cost line, so no default).
    Returns the verdict with the table digest, the red horizon and the stack-OFF binding it holds for."""
    if type(red_epochs) is not int or red_epochs < EPOCHS:
        raise ValueError(
            f"red_epochs: an int horizon of at least EPOCHS ({EPOCHS}), got {red_epochs!r}"
        )
    rows = []
    with open(out_path, "a", encoding="utf-8") as fh:
        for (pid, seed), cell in itertools.product(c16g_pairs(), C16G_CELLS):
            epochs = EPOCHS if cell == "WITNESS" else red_epochs
            rows.append(c16g_cell(pid, seed, cell, epochs=epochs))
            fh.write(json.dumps(rows[-1], sort_keys=True) + "\n")
            fh.flush()
    return {
        "verdict": c16g_verdict(rows),
        "table": tp.capacity_table_digest(),
        "red_epochs": red_epochs,
        "stack": "OFF",
    }


def harness_sha():
    """The campaign's own code identity: this driver and the growth loop it runs, one sha256."""
    from snn_data_lake.growth import growth_loop

    digest = hashlib.sha256()
    for path in (Path(__file__), Path(growth_loop.__file__)):
        digest.update(path.read_bytes())
    return digest.hexdigest()


def void_on_crossing(owner, saved_harness):
    """Posed carrier binding rule D. A restart inside a campaign run is VOID when the code moved
    under it: the harness sha recorded at the run's start differs from now, a posed actor was
    refused at restore (the default for a changed receipt file), a kept actor's carrier counts a
    code crossing (a boot that opted in kept it across a changed file; the count is saved, so it
    survives later flushes), or its digest is from another host. The ONE shared check: every
    caller of a persisting Brain that reads campaign numbers calls it after every boot of a run
    it resumes (a static test lists those callers). It reads, it changes nothing."""
    why = []
    now = harness_sha()
    if saved_harness != now:
        why.append(f"harness sha at start {saved_harness!r} is now {now}")
    for pid, entry in sorted(owner._g9_refused.items()):
        why.append(f"posed actor {pid} was refused at restore ({entry['reason']})")
    for pid, actor in sorted(owner._g9_actors.items()):
        reader = actor.reader
        if reader.code_crossings:
            why.append(
                f"posed actor {pid}: kept across {reader.code_crossings} code crossing(s)"
                + (f" ({', '.join(reader.code_changed)})" if reader.code_changed else "")
            )
        if reader.probe == "host changed":
            why.append(f"posed actor {pid}: saved on another host")
    if why:
        raise PermissionError("campaign run VOID: " + "; ".join(why))


def main():
    """Self-check: the penalty grid, the restricted score, ruling 9 vs 9a on a degenerate sample, the verdict
    on a planted pass, preflight's refusals and the child's refusal without a home."""
    import tempfile

    assert failure_penalty(52, 9) == 54 and failure_penalty(52, 1) == 53
    ok = {"solved": True, "future_solved": True, "size": 18}
    assert restricted_score(ok, 52, 9) == 18
    assert restricted_score({**ok, "future_solved": False}, 52, 9) == 54
    assert not superiority("d", [9.0] * 8).met and non_inferiority("e", [9.0] * 8).met
    fail = {"solved": False, "future_solved": False, "size": None}
    sizes = (18, 27, 18, 27, 18, 27, 18, 27)

    def arm(extra):
        return [{**ok, "size": s + extra * (i % 3)} for i, s in enumerate(sizes)]

    got = primary({"TARGETED": arm(0), "PRESIZED_SELECTED": arm(18), "RANDOM": [fail] * 8}, 52, 9)
    assert got["pass"] and not got["fewer_neurons"], (
        got
    )  # RANDOM never solves: a solve-rate result only
    for bad in ([9100], [9100, 9101], [123]):
        try:
            preflight(bad)
            raise AssertionError(f"red: preflight must refuse {bad}")
        except PermissionError:
            pass
    preflight(list(DEV_SEEDS[:2]))
    try:
        child_home([sys.executable], {})
        raise AssertionError("red: a child without --home must refuse")
    except PermissionError:
        pass
    with tempfile.TemporaryDirectory() as d:
        home = Path(d) / "h"
        home.mkdir()
        assert child_home(["x", "--home", str(home)], {"NORD_HOME": str(home)}) == home.resolve()
    print(
        "growth_campaign: penalty 54/53, ruling 9 vs 9a, verdict, preflight and child refusals fire"
    )


if __name__ == "__main__":
    if sys.argv[1:2] == ["c16"]:
        print(c16_campaign(sys.argv[2]))
    else:
        main()
