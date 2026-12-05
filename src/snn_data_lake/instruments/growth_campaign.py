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

NOT built, each waiting on a value the frozen plan does not fix (reported to the owner 2026-12-05): RANDOM and
PRESIZED FROZEN (no random source of grown units is registered: the lifecycle's draws are NGSNN units),
PRESIZED SELECTED (where its matched exposure ends, and the candidate pool and validation selection rule),
COL (Q-COL's gamma), and the registered t_post_g, candidate-training values and INCUMBENT's attempt count,
which are therefore REQUIRED arguments here with no default. C16, C9-C11 and the T1 / Astra / feed runners
are not built either.

The statistic is `paired_contrast`'s and the live-home guard `substrate/home.py`'s (P2: no second copy).
"""

import hashlib
import itertools
import os
import subprocess
import sys
from pathlib import Path
from unittest import mock

from snn_data_lake.growth import capacity_certificate
from snn_data_lake.growth.grown_code import GrownUnit, admit_rows
from snn_data_lake.growth.growth_loop import GrowthLoop, label_probabilities, trace_train
from snn_data_lake.infra import paired_statistic as pc
from snn_data_lake.readout import taught_problems as tp
from snn_data_lake.readout.interaction_learning import text_features
from snn_data_lake.readout.posed_problem import chat_grown_drives, unit_rows, units_from_rows
from snn_data_lake.substrate import home as home_mod

DEV_SEEDS = tuple(
    range(9000, 9100)
)  # exposed: design measurements, smoke runs (9040-9047 the T1 pilot)
CONFIRMATORY_SEEDS = tuple(range(9100, 9108))  # S = 8, the primary family, read once
RESERVE_SEEDS = tuple(range(9108, 9116))
FEED_SEEDS = tuple(range(9200, 9208))
FEED_RESERVE_SEEDS = tuple(range(9208, 9216))
T1_SEEDS = tuple(range(9300, 9308))  # T1 + Astra, PRESIZED included
T1_RESERVE_SEEDS = tuple(range(9308, 9316))
RED_SEEDS = tuple(range(9900, 10000))  # constructed reds and fixtures
FAMILIES = (
    CONFIRMATORY_SEEDS,
    RESERVE_SEEDS,
    FEED_SEEDS,
    FEED_RESERVE_SEEDS,
    T1_SEEDS,
    T1_RESERVE_SEEDS,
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


# ---- the arm runners (2.6, 2.8) --------------------------------------------------------------------------------
EPOCHS = 400  # E: G2's one attempt length for every problem and arm (2.6, D-G2-7)
#: arms whose runner is built; every other registered arm waits on a value the frozen plan does not fix
BUILT_ARMS = ("INCUMBENT", "TARGETED", "SHAM")


class ArmLearner:
    """GrowthLoop's adapter (diagnose / segment / admit / attempt) over one taught learner, reading grown units
    through the learner's own port: the segment lives in `learner._g9_context`, so `_argmax_label` adds
    `chat_grown_drives` and `_deposit` runs `chat_grown_deposit` (learned output weights live there too).
    `hold_outputs` is SHAM's bookkeeping: every grown output synapse is ineligible and stays at zero.
    `t_post_g` (the grown read time) has no registered value, so it has no default."""

    def __init__(self, learner, problem, seed, *, t_post_g, hold_outputs=False):
        lo, hi = BLOCK
        if type(seed) is not int or not lo <= seed < hi:
            raise ValueError(f"seed {seed!r} is outside G3's block {lo}-{hi - 1}")
        self.learner, self.problem, self.seed = learner, problem, seed
        self.t_post_g, self.hold_outputs = float(t_post_g), bool(hold_outputs)
        self.reader = tp.Reader(learner)
        (epoch,) = problem.teach_epochs(seed, 1)
        self.texts = tuple(self.reader.text(episode) for episode in epoch)
        self.labels = tuple(episode[-1].label for episode in epoch)
        self._schedule = problem.teach_epochs(seed, sys.maxsize)  # ONE stream; attempts continue it
        self.epochs_taught = 0
        self.attempts = []  # per attempt: size, epochs actually taught, epoch-end validation reads, solved
        self.last_diagnosis = None
        self._install(())

    def _install(self, units):
        units = tuple(sorted(units, key=lambda u: u.unit_id))
        if any(self.t_post_g <= u.window for u in units):
            raise ValueError(f"t_post_g {self.t_post_g} must follow every grown unit's window")
        self.learner._g9_context = {
            "problem_id": self.problem.id,
            "units": unit_rows(units),
            "afferents": [[u.unit_id, []] for u in units],
            "t_post_g": self.t_post_g,
            "out_eligible": [[not self.hold_outputs] * len(self.learner.responses) for _ in units],
        }

    @property
    def segment(self):
        return tuple(
            units_from_rows(self.learner._g9_context["units"], len(self.learner.responses))
        )

    def diagnose(self):
        """2.4 on the CURRENT code (frozen + grown segment); no history form (probe-only reader)."""
        self.last_diagnosis = capacity_certificate.diagnose(
            self.learner, self.texts, self.labels, units=self.segment
        )
        return self.last_diagnosis.kind

    def admit(self, units, labels, ticket):
        self._install(admit_rows(self.segment, units, labels, ticket))

    def _validation_solved(self):
        reads = tp.read_split(self.problem, self.seed, "validation", self.reader.route)
        return tp.solved(self.problem, self.seed, "validation", reads)

    def attempt(self, epochs):
        """Teach up to `epochs` epochs of the one schedule, learning ON, reading validation learning OFF at every
        epoch end; end early at the first STABLE consecutive solved reads. Returns whether it solved."""
        if type(epochs) is not int or epochs <= 0:
            raise ValueError(f"an attempt needs a positive int epoch count, got {epochs!r}")
        reads = []
        for _ in range(epochs):
            for episode in next(self._schedule):
                self.reader.teach(episode, episode[-1].label)
            self.epochs_taught += 1
            reads.append(self._validation_solved())
            if tp.solves_stably(reads):
                break
        solved = tp.solves_stably(reads)
        self.attempts.append(
            {"size": len(self.segment), "epochs": len(reads), "reads": reads, "solved": solved}
        )
        return solved

    def future_solved(self):
        """The once-only judgement after a validation solve (2.8), learning OFF."""
        reads = tp.read_split(self.problem, self.seed, "future", self.reader.route)
        return tp.solved(self.problem, self.seed, "future", reads)

    def trace_items(self):
        """[(ranks, y one-hot, p)] over the taught items, p = softmax of the CURRENT drives (D4)."""
        learner, items = self.learner, []
        for text, label in zip(self.texts, self.labels, strict=True):
            ranks = list(learner.encode(text_features(text, learner.n_in)))
            drives = [learner._drive(n, ranks) for n in learner.neurons]
            drives = [a + b for a, b in zip(drives, chat_grown_drives(learner, ranks), strict=True)]
            onehot = [1.0 if c == label else 0.0 for c in learner.responses]
            items.append((tuple(ranks), onehot, label_probabilities(drives)))
        return items


def targeted_source(arm, *, init, threshold, window, tau, eta, epochs):
    """2.5's trace-trained candidates against the learner's CURRENT residual, re-read at every draw. A batch's
    LAST unit is its one inhibitory unit (2.7). Candidate seeds stay inside G3's block. Validation SELECTION is
    not built (its pool size and rule are unregistered): every candidate drawn is returned. Returns
    source(count) -> (units, evaluations), evaluations = candidates x items x epochs."""
    lo, hi = BLOCK
    ids = itertools.count()
    n_in, n_labels = arm.learner.n_in, len(arm.learner.responses)

    def source(count):
        items = arm.trace_items()
        units = []
        for i in range(count):
            uid = next(ids)
            seed = lo + (arm.seed - lo + uid) % (hi - lo)
            row = trace_train([init] * n_in, threshold, window, tau, items, eta, epochs, seed=seed)
            sign = 1 if i < count - 1 else -1
            units.append(GrownUnit(uid, row, threshold, window, sign, (0.0,) * n_labels))
        return units, len(units) * len(items) * epochs

    return source


def run_arm(
    arm_name,
    arm,
    ledger,
    *,
    source=None,
    batch=None,
    admission=None,
    epochs=EPOCHS,
    incumbent_attempts=None,
):
    """One (seed, arm) run on a fresh `arm` and `ledger`; returns 2.8's outcome {solved, future_solved, size,
    state}. INCUMBENT attempts without growth `incumbent_attempts` times (no registered count, no default);
    TARGETED and SHAM run the certificate-gated GrowthLoop, SHAM on held outputs. Every other arm is refused."""
    if arm_name not in ARMS:
        raise ValueError(f"unknown arm {arm_name!r}")
    if arm_name not in BUILT_ARMS:
        raise NotImplementedError(
            f"{arm_name}: its runner waits on a value the frozen plan does not fix"
        )
    if arm.hold_outputs != (arm_name == "SHAM"):
        raise ValueError(f"{arm_name} needs hold_outputs={arm_name == 'SHAM'}")
    if arm_name == "INCUMBENT":
        if type(incumbent_attempts) is not int or incumbent_attempts <= 0:
            raise ValueError("INCUMBENT needs a positive int incumbent_attempts")
        for _ in range(incumbent_attempts):
            if arm.attempt(epochs):
                break
        state = "SOLVED" if arm.attempts[-1]["solved"] else "UNSOLVED"
    else:
        problem = arm.problem
        state = (
            GrowthLoop(
                arm,
                problem.id,
                ledger,
                source,
                batch,
                gated=True,
                epochs=epochs,
                n_codes=problem.n_teach_codes(arm.seed),
                admission=admission,
                resolve_problem=lambda pid: pid == problem.id,
            )
            .run()
            .state
        )
    solved = state == "SOLVED"
    return {
        "solved": solved,
        "future_solved": solved and arm.future_solved(),
        "size": len(arm.segment) if solved else None,
        "state": state,
    }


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
    main()
