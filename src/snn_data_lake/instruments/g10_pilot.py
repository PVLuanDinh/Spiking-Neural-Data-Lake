r"""G10 stream pilot runner (design `g10-pilot-runner-DESIGN-1215.md` r2; 8e E5.11; UNCERTIFIED).

Slice 1 is the RUN half: the pinned SPECs, the refusals checked before anything runs, the binder wrapper that
reads the A/A pair and the redraw at every LOOP decision, and one seed's arms with VOID handling.
Slice 2 is the READ half (`read`): E6's nine steps in order, each with its encoded stop scope. Real rows refuse
until E5 is shown and every instrument exists; E8 (E6.3) and LIVENESS (E6.4) are still OWED, so a fixture
read ends at E6.3. No mean of LOOP minus FROZEN is computed: one helper returns only paired SDs and their
correlation.

Arms (E3): FROZEN, LOOP, SHAM-SELECT, SHAM-RANDOM (shadow keep, `judged=False`), each `g10_arms.run_arm` on its
own binder. At every LOOP decision MADE, the wrapper asks `aa_read(before, g)` and then `redraw_read(before,
after, g)`. It asks them at the START of `begin(g + 1)`, before delegating: the inner binder is still at
generation g, the decision's revert is already written, so no crash leaves an unreverted candidate on disk
(design 7, B1). `run_arm` makes no decision on the last generation, so nothing is pending after a run (red).

Pins (8a, E5.5, E10): `readout.learning_rate` ranges over exactly (0.02, 0.20) and starts at 0.06. The tree pins
None (`brain_native_selfbuild._SETTINGS`); the runner sets that one range for its own process only and puts it
back after. The chooser's own values (`selfbuild.step_size`, `selfbuild.select_lr`) and the step factor are
pinned by amendment N34 (1/6, 0.1, factor 2.0 inert). A real seed refuses until 8e E5 is shown (`E5_SHOWN`).

Bare invocation: the refusals and the wrapper's order on a fixture binder. Deterministic, ASCII-only.
"""

from __future__ import annotations

import contextlib
import hashlib
import math
import re
import sys
from pathlib import Path

from snn_data_lake.infra import brain_native_selfbuild as sb
from snn_data_lake.instruments import g10_arms as ga

RATE = "readout.learning_rate"
PILOT_RANGE = (0.02, 0.20)
PILOT_START = 0.06
ARMS = ("FROZEN", "LOOP", "SHAM-SELECT", "SHAM-RANDOM")  # E3, in this order
CHOOSER = ("selfbuild.step_size", "selfbuild.select_lr")
# N34 (prereg section 22, A and B): the pilots' fixed chooser values; factor is inert (no pilot arm moves the step)
N34 = {"selfbuild.step_size": 0.1, "selfbuild.select_lr": 1 / 6, "factor": 2.0}
# 8e E5 / design 8 A1: a real seed runs only once every E5 item except E5.10 and E5.11 has its dated shown
# line. Set True only by the dated commit that records them; the reds run on the fixture block instead.
E5_SHOWN = False

# One SPEC per pilot. `block` = the dated board line's run seeds; `reserve` its reserve (refused here: a
# reserve seed runs only by a dated amendment naming it, E2/E9). `chooser` None = OWED (design 8, B2).
SPECS = {
    "cap4r": {
        "family": "cap4r",
        "world_base": 100,
        "G": 3,
        "K": 3,
        "shift": None,
        "w_decisions": None,  # per generation on cap4r (design 7, A10)
        "block": tuple(range(53000, 53016)),
        "reserve": tuple(range(53016, 53024)),
        "range": PILOT_RANGE,
        "start": PILOT_START,
        "chooser": dict(N34),
        "label": "stream pilot; cap4r, G = 3, not for rung 2 sizing",
    },
    "cap4d": {
        "family": "cap4d",
        "world_base": 200,
        "G": 20,
        "K": 3,
        "shift": 6,
        "w_decisions": tuple(range(7, 13)),
        # N31 E2' / E5.7' (dated 2026-12-21): PC board SEEDS.md line 192, claimed through the coordinator.
        "block": tuple(range(51200, 51216)),
        "reserve": tuple(range(51216, 51224)),
        "range": PILOT_RANGE,
        "start": PILOT_START,
        "chooser": dict(N34),
        "label": "stream pilot; cap4d, G = 20, s = 6, pilot; rung 2 sizing at the claim stream's G by N32",
    },
}


class PilotRefused(RuntimeError):
    """The runner will not start (or a seed will not run): the reason names the pre-registration line."""


def check_spec(spec):
    """Every refusal that needs no seed: the rate's range and start, the chooser values, the worlds."""
    from snn_data_lake.instruments import capacity_family as cf

    if tuple(spec["range"]) != PILOT_RANGE or spec["start"] != PILOT_START:
        raise PilotRefused(
            f"{RATE}: the pilot's range is {PILOT_RANGE} from {PILOT_START} (8a, E5.5, E10), "
            f"not {tuple(spec['range'])} from {spec['start']}"
        )
    if spec["chooser"] != N34:
        raise PilotRefused(f"the chooser values are N34's {N34}, not {spec['chooser']}")
    pinned_keys = ("G", "K", "shift", "world_base", "w_decisions", "label")
    moved = [k for k in pinned_keys if spec[k] != SPECS[spec["family"]][k]]
    if moved:
        raise PilotRefused(f"{spec['family']}: {moved} differ from the amendment's SPEC")
    served = cf.STREAM_WORLDS[spec["family"]]
    want = tuple(range(spec["world_base"], spec["world_base"] + 16))
    if served[:16] != want:
        raise PilotRefused(
            f"{spec['family']}: the first 16 stream worlds are not {want[0]}-{want[-1]}"
        )


def world_of(spec, seed):
    """world = base + the seed's position in the run block (E1/E1'); a reserve or foreign seed refuses. A
    seed of a real block refuses until E5 is shown (`E5_SHOWN`): a seed run early is burned (E2)."""
    if spec["block"] != FIXTURE_BLOCK and not E5_SHOWN:
        raise PilotRefused(
            "the pilot's start conditions (8e E5) are not all shown: no real seed runs"
        )
    if spec["block"] is None:
        raise PilotRefused(f"{spec['family']}: no dated board line for the seed block yet (E2')")
    if seed in (spec["reserve"] or ()):
        raise PilotRefused(
            f"seed {seed} is a reserve seed: only a dated amendment naming it runs it (E2)"
        )
    if seed not in spec["block"]:
        raise PilotRefused(f"seed {seed} is not in the pilot's run block")
    return spec["world_base"] + spec["block"].index(seed)


def initial_values(spec):
    """Generation-0 values of every arm, FROZEN included: the pinned start and the authored chooser values."""
    return {RATE: spec["start"], **{k: spec["chooser"][k] for k in CHOOSER}}


@contextlib.contextmanager
def pinned(spec):
    """The pilot's range for `readout.learning_rate`, in this process only; the tree's pin is put back."""
    saved = sb._SETTINGS[RATE]
    if saved is not None and tuple(saved) != PILOT_RANGE:
        raise PilotRefused(f"the tree pins {RATE} to {saved}, not the pilot's {PILOT_RANGE}")
    sb._SETTINGS[RATE] = PILOT_RANGE
    try:
        yield
    finally:
        sb._SETTINGS[RATE] = saved


class LoopReads:
    """Wraps LOOP's binder. Forwards `begin` and `cost`; at `keep` holds (before, after, g); at the start of
    `begin(g + 1)` checks VOID, then asks `aa_read(before, g)` and `redraw_read(before, after, g)`."""

    def __init__(self, inner):
        self.inner, self.pending, self.reads = inner, None, []

    def __getattr__(
        self, name
    ):  # everything else is the inner binder's (name, decisions, forks, ...)
        return getattr(self.inner, name)

    def _void(self):
        """The inner `begin`'s two VOID checks, made BEFORE the forks (design 8, B4)."""
        engine = getattr(self.inner, "engine", None)
        if engine is not None and getattr(engine, "void", None):
            raise seed_void(f"taught_refusal not rolled back: {engine.void}")
        if hasattr(self.inner, "archive") and getattr(self.inner, "judged", False):
            from snn_data_lake.instruments import g10_engine_binder as eb

            bad = eb.unjudged(sb.fold_settings(str(self.inner.archive))[1], self.inner.verdicts())
            if bad:
                raise seed_void(f"an unjudged or unreverted candidate is in the record: {bad}")

    def keep(self, before, after, generation):
        kept = self.inner.keep(before, after, generation)
        self.pending = (dict(before), dict(after), generation)
        return kept

    def begin(self, values, generation):
        if self.pending is not None:
            self._void()
            before, after, g = self.pending
            if generation != g + 1:
                raise PilotRefused(f"decision {g} still pending at generation {generation}")
            aa = self.inner.aa_read(before, g)
            reversed_ = self.inner.redraw_read(before, after, g)
            self.reads.append({"generation": g, "aa": aa, "redraw_reverses": reversed_})
            self.pending = None
        if hasattr(self.inner, "begin"):
            self.inner.begin(values, generation)

    def cost(self, values, generation):
        return self.inner.cost(values, generation)

    def finish(self):
        if self.pending is not None:
            raise PilotRefused(
                f"decision {self.pending[2]} was never read: a run ended mid-decision"
            )


NO_CARRY = "NO CARRY SUBSTRATE"  # N40.6 item 2: a seed-level outcome


def seed_void(why):
    return PilotRefused(f"SEED VOID: {why}")


SRC_ROOT = Path(sb.__file__).resolve().parents[1]  # the package every arm runs (src/snn_data_lake)


def source_digest():
    """sha256 over every .py file under the package and the `_native` extension module's bytes
    (`_native*.so` / `_native*.pyd`, when built), by relative path and bytes (red 8). Compared only
    within one run, never pinned, so the platform-tagged extension name is harmless."""
    root, h = Path(SRC_ROOT), hashlib.sha256()
    native = [*root.glob("_native*.so"), *root.glob("_native*.pyd")]
    for f in sorted([*root.rglob("*.py"), *native]):
        h.update(f.relative_to(root).as_posix().encode() + b"\0" + f.read_bytes() + b"\0")
    return h.hexdigest()


def _no_source_change(arm, before):
    """Red 8, NO SOURCE CHANGE (prereg section 7): no source file changes during any arm's run."""
    if source_digest() != before:
        raise PilotRefused(f"{arm}: a source file changed during the arm's run (red 8)")


def no_carry_first4(spec, results):
    """N40.7 item 10: the NO CARRY seeds among the run block's first 4 (block order; VOID seeds keep their
    places). Two of them stop the stream BLOCKED (NOT READABLE, never FAIL)."""
    return [r["seed"] for r in results if r["seed"] in spec["block"][:4] and r.get("outcome")]


def check_may_run(spec, seed, done):
    """N40.7 item 10: the 2-of-4 stop, enforced before seed 5 starts. A seed past the block's first 4 runs only
    with every one of those 4 seeds' results in `done`, and only if fewer than 2 of them are NO CARRY."""
    if seed not in spec["block"] or spec["block"].index(seed) < 4:
        return
    missing = set(spec["block"][:4]) - {r["seed"] for r in done}
    if missing:
        raise PilotRefused(
            f"seed {seed}: the 2-of-4 stop needs the first 4 run seeds' results: {sorted(missing)}"
        )
    if len(no_carry_first4(spec, done)) >= 2:
        raise PilotRefused(f"seed {seed}: {NO_CARRY} on 2 of the first 4 run seeds: {BLOCKED}")


def run_seed(spec, seed, make_binder, lake_of, factor=None, done=()):
    """One seed's arms (E3), in order. `make_binder(arm, world)` builds each arm's binder (SHAM-RANDOM's with
    `judged=False`); `lake_of(arm)` its own archive. Returns {"seed", "world", "arms": {arm: rows}, "loop_reads",
    "void", "outcome"}. A SEED VOID from any binder ends the seed for every arm; it is recorded, never retaken (E2).
    NO CARRY SUBSTRATE (N40.6 item 2) also ends the seed, as a seed outcome, never a VOID: `outcome` is {"arm",
    "what", "why", "gen0_train"} (FROZEN's generation-0 TRAIN rows) and no arm's rows are kept. It is decided on
    FROZEN; on a later arm, after an earlier arm carried, it is a SEED VOID, and so are generation-0 population
    digests that differ across the arms (N40.7 item 10). `done` holds the run block's results so far, for the
    2-of-4 stop (`check_may_run`). A source file changed during an arm's run refuses (red 8)."""
    check_spec(spec)
    world = world_of(spec, seed)
    check_may_run(spec, seed, done)
    initial = initial_values(spec)
    factor = spec["chooser"]["factor"] if factor is None else factor
    out = {"seed": seed, "world": world, "arms": {}, "loop_reads": [], "records": {}, "void": None}
    out["outcome"], digests, paths = None, {}, {}
    with pinned(spec):
        for arm in ARMS:
            src = source_digest()
            inner = make_binder(arm, world)
            if getattr(inner, "margin", 0.0) != 0.0:  # E3 (r24, A4): margin 0, strict "lower"
                raise PilotRefused(f"{arm}: the pilot decides with margin 0, not {inner.margin}")
            lake = lake_of(arm)
            if hasattr(inner, "archive") and str(inner.archive) != str(lake):
                raise PilotRefused(
                    f"{arm}: the arm's archive is not its binder's ({inner.archive})"
                )
            binder = LoopReads(inner) if arm == "LOOP" else inner
            try:
                rows = ga.run_arm(
                    arm,
                    spec["G"],
                    binder,
                    lake,
                    initial,
                    factor,
                    seed,
                    shadow_keep=arm == "SHAM-RANDOM",
                )
            except Exception as exc:  # the binders' own SEED VOID refusals, whatever their class
                from snn_data_lake.instruments.g10_engine_binder import NoCarrySubstrate

                if isinstance(exc, NoCarrySubstrate) and arm == ARMS[0]:  # N40.7 item 2: an outcome
                    _no_source_change(arm, src)
                    out.update(arms={}, loop_reads=[], records={})
                    # FROZEN's generation-0 TRAIN rows are kept in the outcome (N40.7 item 10)
                    gen0 = list(getattr(inner, "training", ()))
                    out["outcome"] = {
                        "arm": arm,
                        "what": NO_CARRY,
                        "why": str(exc),
                        "gen0_train": gen0,
                    }
                    return out
                # N40.7 item 10: on a later arm, after FROZEN carried, generation 0 differed: a SEED VOID
                if isinstance(exc, NoCarrySubstrate):
                    exc = seed_void(f"{NO_CARRY} on {arm} after {ARMS[0]} carried: {exc}")
                if not str(exc).startswith("SEED VOID"):
                    raise
                _no_source_change(arm, src)
                # the whole seed is VOID, every arm: no row of it is kept for any reading (E2, design 7)
                out.update(arms={}, loop_reads=[], records={}, void={"arm": arm, "why": str(exc)})
                return out
            _no_source_change(arm, src)
            digests[arm] = getattr(inner, "gen0_population_digest", None)
            # PR 103 final: the binder's n40_path (set at generation 0) tells a None digest off the N40 path
            # apart from a missing one; every arm of a seed runs the same path
            paths[arm] = getattr(inner, "n40_path", None)
            vals = set(digests.values())
            why = None
            if len(set(paths.values())) > 1:
                why = f"SEED VOID: the arms disagree on the N40 path: {paths}"
            elif paths[arm] and digests[arm] is None:  # an N40 arm with no digest: never vacuous
                why = f"SEED VOID: no gen-0 digest on {arm}, an N40 arm: {digests}"
            elif len(vals) > 1:  # N40.7 item 10: equal generation 0 across the arms
                # reviewer D: a None beside a real digest is "no gen-0 digest", never a vacuous pass
                what = (
                    "no gen-0 digest" if None in vals else "generation-0 population digests differ"
                )
                why = f"SEED VOID: {what} across the arms: {digests}"
            if why is not None:
                out.update(arms={}, loop_reads=[], records={}, void={"arm": arm, "why": why})
                return out
            if arm == "SHAM-RANDOM":  # design 8 B5: every candidate has its own shadow verdict
                missing = [r["generation"] for r in rows if r["id"] and "verdict" not in r]
                if missing:
                    raise PilotRefused(f"SHAM-RANDOM candidates with no shadow verdict: {missing}")
            if arm == "LOOP":
                binder.finish()
                out["loop_reads"] = binder.reads
            out["arms"][arm] = rows
            # the binder's own rows, whole (signed A/A costs and solved counts for E6.6; forks and
            # sittings for PRICE); a fixture binder has none
            out["records"][arm] = {
                k: list(getattr(inner, k, ()))
                for k in ("decisions", "forks", "sittings", "training")
            }
    return out


# ---------------------------------------------------------------------------------------------------------------
# Slice 2: the READ half (design sections 4, 7 and 8). E6's nine steps in order; each step returns its printed
# lines and one status, and the status carries the step's encoded stop scope (design 7, A1).

E8_BUILT = False  # E5.11: the crossed-check instrument with its plants (its own piece, next)
LIVENESS_BUILT = False  # design 7 A4: part of the runner; E5.11 is not shown while it is OWED
PRICE_BUILT = False  # design 7 B3: wall and CPU per generation, home copy time, home size, peak RSS
PREREG = "specs/022-unified-brain-arc/evidence/g10-prereg-DRAFT.md"
# --priced / --effect (design 8 A3; lens A+B round 1): the named commit is an ancestor of HEAD and its own diff
# ADDS a prereg line opening with this fixed, dated form. Protocol prose that merely mentions affordability or a
# claimed effect does not match. The forms are proposed in the prereg's runner line, for A and B.
LINE_FORM = {  # every pattern must be ADDED by the one named commit (prereg section 23)
    "priced": (re.compile(r"^AFFORDABILITY RULING \(dated \d{4}-\d{2}-\d{2}\): AFFORDABLE\b"),),
    "effect": tuple(
        re.compile(rf"^\| 14b CLAIMED EFFECT, {c} \(dated \d{{4}}-\d{{2}}-\d{{2}}\) \|")
        for c in ("presentations", "solved rate")
    ),
}
REPORT, SUPPRESS, HALT, OWED, BLOCKED = "REPORT", "SUPPRESS", "HALT", "OWED", "BLOCKED"
NOT_READABLE = "NOT READABLE"  # N36.3: a capacity-family control on which nothing could grow
KEEP_ROLES = (
    "keep-before",
    "keep-after",
)  # the matched selection sittings; A/A and redraw are priced apart


def named_commit(repo, sha, what):
    """True iff `sha` names a commit that is an ancestor of `repo`'s HEAD and whose diff against its own parent
    ADDS a prereg line in LINE_FORM[what] (design 8 A3). Anything else refuses, a shallow clone included (its
    boundary commit diffs against an empty tree, so every prereg line would count as added)."""
    import subprocess

    def git(*args):
        return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)

    if git("rev-parse", "--is-shallow-repository").stdout.strip() != "false":
        raise PilotRefused(f"--{what} {sha}: {repo} is shallow or not a git repository")
    if git("rev-parse", "--verify", "--quiet", "--end-of-options", f"{sha}^{{commit}}").returncode:
        raise PilotRefused(f"--{what} {sha}: no such commit in {repo}")
    if git("merge-base", "--is-ancestor", "--end-of-options", sha, "HEAD").returncode != 0:
        raise PilotRefused(f"--{what} {sha}: not an ancestor of HEAD in {repo}")
    parents = git("rev-list", "--parents", "-n", "1", "--end-of-options", sha).stdout.split()[1:]
    if len(parents) != 1:
        raise PilotRefused(f"--{what} {sha}: a root or merge commit adds no line of its own")
    got = git("diff", "-U0", f"{sha}^", sha, "--", PREREG)
    if got.returncode:
        raise PilotRefused(f"--{what} {sha}: git diff failed: {got.stderr.strip()}")
    added = [
        x[1:] for x in got.stdout.splitlines() if x.startswith("+") and not x.startswith("+++")
    ]
    for form in LINE_FORM[what]:
        if not any(form.match(x) for x in added):
            raise PilotRefused(f"--{what} {sha}: adds no prereg line of the form {form.pattern}")
    return True


def _q90(xs):
    xs = sorted(xs)
    return xs[math.ceil(0.9 * len(xs)) - 1]


def _pair_sum(xs, ys):
    """sum over i < j of (x_i - x_j)(y_i - y_j): the cross-product form, which takes no mean of anything."""
    n = len(xs)
    return sum((xs[i] - xs[j]) * (ys[i] - ys[j]) for i in range(n) for j in range(i + 1, n))


def _sd(xs):
    """Sample SD (n - 1) in the pairwise form: var = sum_{i<j} (x_i - x_j)^2 / (n (n - 1))."""
    if len(xs) < 2:
        return None
    return math.sqrt(_pair_sum(xs, xs) / (len(xs) * (len(xs) - 1)))


def _paired_sd_corr(pairs_a, pairs_b):
    """The ONE helper that touches co-primary arrays (design 7 A5): per seed (loop, frozen) for each
    co-primary. Returns only the SD of each paired difference and their correlation. It computes no mean
    (E6.8: "the script does not compute one"): both use the pairwise forms."""
    da = [lo - fr for lo, fr in pairs_a]
    db = [lo - fr for lo, fr in pairs_b]
    sa, sb_ = _sd(da), _sd(db)
    corr = None
    if sa is not None and sb_ is not None and sa > 1e-12 and sb_ > 1e-12:  # not rounding noise
        corr = _pair_sum(da, db) / math.sqrt(_pair_sum(da, da) * _pair_sum(db, db))
    return sa, sb_, corr


def _f(x):
    return "n/a" if x is None else f"{x:.4f}"


def _sittings(ctx, arms, roles=None):
    for res in ctx["seeds"]:
        for arm in arms:
            for s in res["records"].get(arm, {}).get("sittings", ()):
                if roles is None or s["role"] in roles:
                    yield res, arm, s


def step_price(ctx):
    """E6.1. HALT until the coordinator's dated affordability line is named (--priced)."""
    lines = []
    for arm in ARMS:
        cpu, apart, fork = {}, {}, {}
        for _, _, s in _sittings(ctx, (arm,)):
            into = (
                cpu if s["role"] in ("exam", *KEEP_ROLES) else apart
            )  # A/A, redraw, live: apart (B3)
            into[s["generation"]] = into.get(s["generation"], 0.0) + s.get("cpu_s", 0.0)
        for res in ctx["seeds"]:
            for k in res["records"].get(arm, {}).get("forks", ()):
                fork[k["kind"]] = fork.get(k["kind"], 0) + k["ticks"]
        n = len(ctx["seeds"]) or 1
        per = ", ".join(f"g{g} {c / n:.3f}" for g, c in sorted(cpu.items())) or "none"
        lines.append(f"{arm}: examinee CPU s per seed by generation, EXAM and KEEP sittings: {per}")
        if apart:
            per = ", ".join(f"g{g} {c / n:.3f}" for g, c in sorted(apart.items()))
            lines.append(f"{arm}: examinee CPU s per seed, A/A and redraw sittings (apart): {per}")
        kinds = ", ".join(f"{k} {t / n:.1f}" for k, t in sorted(fork.items())) or "none"
        lines.append(
            f"{arm}: fork ticks per seed by kind (A/A, redraw, live priced apart): {kinds}"
        )
    for field in (
        "wall and CPU per generation",
        "home copy time",
        "hashing time",
        "home size",
        "peak memory",
        "CPU per tick and per replay step",
        "13c's two prices",
        "campaign price at the design instrument's cap",
    ):
        lines.append(f"{field}: NOT RECORDED (design 7 B3)")
    if not ctx["priced"]:
        lines.append("STOP: no dated affordability line named (--priced)")
        return lines, HALT
    return lines, REPORT


def _admitted(s):
    """N36.3: a sitting's units_admitted, a non-negative int (not a bool); None when not recorded."""
    if "units_admitted" not in s:
        return None
    v = s["units_admitted"]
    if type(v) is not int or v < 0:
        raise PilotRefused(f"units_admitted must be a non-negative int, got {v!r}")
    return v


def step_positive(ctx):
    """E6.2. Pooled over arms (never per arm), KEEP and EXAM sittings; HALT below 7 of 8.

    N36.3 (prereg section 25): first NOT READABLE, never HALT, when any sitting lacks a units_admitted
    record, or when any arm or any seed admitted no unit across its KEEP and EXAM sittings: every pilot
    family is a capacity family, so a control on which nothing grew cannot be solved by construction."""
    roles = ("exam", *KEEP_ROLES)
    every = list(_sittings(ctx, ARMS, roles))
    if not every:
        return ["no KEEP or EXAM sitting"], HALT
    counts = [(res["seed"], arm, _admitted(s)) for res, arm, s in every]
    missing = sum(c is None for _, _, c in counts)
    if missing:
        return [
            f"units admitted NOT RECORDED on {missing} of {len(every)} sittings (N36.3)"
        ], NOT_READABLE
    zero = []
    for key, label in ((1, "arm"), (0, "seed")):
        for v in sorted({c[key] for c in counts}, key=str):
            if not sum(c[2] for c in counts if c[key] == v):
                zero.append(f"{label} {v}")
    if zero:
        return [
            f"no unit admitted on {', '.join(zero)}: a capacity family cannot be solved without growth"
            " (E5.2, T6b)"
        ], NOT_READABLE
    share = sum(bool(s["solved"]) for _, _, s in every) / len(every)
    lines = [f"pooled solved share {share:.4f} over {len(every)} sittings (pass at 7 of 8)"]
    for res in ctx["seeds"]:
        own = [s for r, _, s in every if r is res]
        if own:
            got = sum(bool(s["solved"]) for s in own) / len(own)
            lines.append(f"seed {res['seed']}: share {got:.4f} over {len(own)}")
    if share < 7 / 8:
        lines.append("STOP: the family returns to A and B; no SD is used")
        return lines, HALT
    return lines, REPORT


# ---- E8: the crossed check's statistic, null and plants (prereg 8e E8 as amended by N35, section 24) ------------
# The pure half: rows in, verdict out. The run half: `e8_read` (N36.3 site 2's guard) is built; the fresh sittings that
# produce its rows are owed.
# N35: k = 4 cyclic worlds per seed, a uniform within-seed permutation null, plants on every world, outcomes read
# REFUSED, FAIL, VOID, PASS in that order.
E8_DRAWS = 2000
E8_LINE = 0.95
E8_K = 4
E8_PLANTS = (1.25, 1.5, 2.0, 3.0)


def e8_layout(world_base, n=16, k=E8_K):
    """N35.1: the run seed at position i (seeds ascending) sits worlds base + ((i + j) mod n), j = 0..k-1: each
    seed k worlds, each world k seeds, each world once at each position j. Returns [(position, worlds)]."""
    return [(i, tuple(world_base + (i + j) % n for j in range(k))) for i in range(n)]


def _e8_worlds(rows, k=E8_K, problems=None, layout=None):
    """{seed: sorted worlds}; every seed sits exactly k worlds and every (seed, world) cell holds the same
    number of sittings (N35.7: a missing cell refuses). With `problems` ({world: served problem ids}) the rows'
    third field is the problem and every (seed, world, problem) cell is sat exactly once; with `layout`
    (`e8_layout`'s) the seed at position i (seeds ascending) sits exactly layout[i]'s worlds (N43.1 item 2)."""
    worlds, cells = {}, {}
    for seed, world, _ in rows:
        worlds.setdefault(seed, set()).add(world)
        cells[(seed, world)] = cells.get((seed, world), 0) + 1
    bad = {s: sorted(w) for s, w in worlds.items() if len(w) != k}
    if bad:
        raise PilotRefused(f"E8: every seed sits exactly {k} worlds, not {bad}")
    if problems is not None:
        sat = {}
        for cell in rows:
            sat[cell] = sat.get(cell, 0) + 1
        dup = sorted(c for c, n in sat.items() if n > 1)
        if dup:
            raise PilotRefused(f"E8: a duplicate sitting {dup[0]}")
        for s, w in sorted(cells):
            got = {p for x, y, p in sat if (x, y) == (s, w)}
            if got != set(problems.get(w, ())):
                raise PilotRefused(f"E8: a missing sitting: seed {s} world {w} sat {sorted(got)}")
    elif len(set(cells.values())) > 1:
        raise PilotRefused(f"E8: a missing sitting: cell sizes {sorted(set(cells.values()))}")
    if layout is not None:
        want = [set(ws) for _, ws in layout]
        have = [worlds[s] for s in sorted(worlds)]
        if have != want:
            raise PilotRefused(f"E8: the world layout is not e8_layout's: {len(have)} seeds")
    return {s: tuple(sorted(w)) for s, w in sorted(worlds.items())}


def _e8_cells(rows):
    """{(seed, world): (sum of cost minus the seed's mean, n)}: the statistic needs only these."""
    by_seed = {}
    for seed, _, cost in rows:
        by_seed.setdefault(seed, []).append(cost)
    mean = {s: math.fsum(c) / len(c) for s, c in by_seed.items()}
    cells = {}
    for seed, world, cost in rows:
        r, n = cells.get((seed, world), (0.0, 0))
        cells[(seed, world)] = (r + (cost - mean[seed]), n + 1)
    return cells


def _e8_ss_cells(cells, relabel=None):
    tot = {}
    for (s, w), (r, n) in cells.items():
        w2 = relabel[s][w] if relabel else w
        tr, tn = tot.get(w2, (0.0, 0))
        tot[w2] = (tr + r, tn + n)
    return math.fsum(r * r / n for r, n in tot.values())


def e8_ss(rows):
    """Between-world sum of squares of cost after each seed's own mean is subtracted: sum over worlds of
    n_w x (mean residual of w)^2. `rows` = [(seed, world, cost)]."""
    return _e8_ss_cells(_e8_cells(rows))


def e8_relabels(worlds, key):
    """N35.3: `E8_DRAWS` relabellings from ONE `random.Random(f"g10.e8.null:{key}")`. Per draw, seeds ascending;
    each seed's sorted world list is copied and `rng.shuffle`d, and sorted[j] is relabelled shuffled[j]."""
    import random

    rng, out = random.Random(f"g10.e8.null:{key}"), []
    for _ in range(E8_DRAWS):
        draw = {}
        for s in sorted(worlds):
            src = list(worlds[s])
            dst = list(src)
            rng.shuffle(dst)
            draw[s] = dict(zip(src, dst))
        out.append(draw)
    return out


def e8_null(rows, key, k=E8_K):
    """E8's null (N35.3), sorted."""
    worlds = _e8_worlds(rows, k)
    cells = _e8_cells(rows)
    return sorted(_e8_ss_cells(cells, d) for d in e8_relabels(worlds, key))


def _e8_fails(rows, key, k=E8_K, relabels=None):
    if relabels is None:
        relabels = e8_relabels(_e8_worlds(rows, k), key)
    cells = _e8_cells(rows)
    null = sorted(_e8_ss_cells(cells, d) for d in relabels)
    q = null[math.ceil(E8_LINE * len(null)) - 1]
    observed = _e8_ss_cells(cells)
    return observed > q, observed, q


def e8_check(rows, key, cap, k=E8_K):
    """One E8 read (N35). `rows` = [(seed, world, cost)], cost in presentations censored at `cap` (the scorer's
    loose presentation cap, N35.5), or None for a sitting that ended in a fault.

    Order of reading (N35.7): REFUSED (a fault, a missing cell, a seed not on k worlds), then FAIL (observed
    above the null's 0.95 quantile, whatever the plants show), then VOID (the cap plant not caught on every
    world), then PASS. Plants go on every world in turn; the realistic plants and "hard for every seed" are
    report-only. Seed differences are reported, never tested."""
    faults = [(s, w) for s, w, c in rows if c is None]
    if faults:
        return {"status": "REFUSED", "reason": f"fault on sittings {sorted(set(faults))}"}
    rows = [(s, w, float(c)) for s, w, c in rows]
    try:
        worlds = _e8_worlds(rows, k)
    except PilotRefused as e:
        return {"status": "REFUSED", "reason": str(e)}
    relabels = e8_relabels(worlds, key)
    fail, observed, q = _e8_fails(rows, key, k, relabels)
    all_worlds = sorted({w for ws in worlds.values() for w in ws})

    def caught(f, pw):
        return _e8_fails([(s, w, f(c) if w == pw else c) for s, w, c in rows], key, k, relabels)[0]

    cap_caught = {w: caught(lambda c: float(cap), w) for w in all_worlds}
    plant_caught = {
        m: {w: caught(lambda c, m=m: min(c * m, cap), w) for w in all_worlds} for m in E8_PLANTS
    }
    every = [m for m in E8_PLANTS if all(plant_caught[m].values())]
    by_seed = {}
    for seed, world, cost in rows:
        by_seed.setdefault(seed, {}).setdefault(world, []).append(cost)
    seed_means = {
        s: math.fsum(c for ws in d.values() for c in ws) / sum(map(len, d.values()))
        for s, d in sorted(by_seed.items())
    }
    above = {}
    for s, d in by_seed.items():
        for w, cs in d.items():
            above.setdefault(w, []).append(math.fsum(cs) / len(cs) > seed_means[s])
    status = "FAIL" if fail else ("VOID" if not all(cap_caught.values()) else "PASS")
    return {
        "status": status,
        "observed": observed,
        "q95": q,
        "cap_plant_caught": cap_caught,
        "plant_catch_fraction": {m: sum(v.values()) / len(v) for m, v in plant_caught.items()},
        "smallest_plant_caught_every_world": every[0] if every else None,
        "censored_fraction": sum(c >= cap for _, _, c in rows) / len(rows),
        "hard_for_every_seed": sorted(w for w, a in above.items() if all(a)),
        "seed_means": seed_means,
    }


def e8_read(sittings, key, cap, problems, layout, k=E8_K):
    """E8's run half, read side (N36.3 site 2). `sittings` = one key's fresh E8 sitting rows, each a dict with
    `seed`, `world`, `problem`, `presentations` (None for a sitting that ended in a fault), `solved` and
    `units_admitted` (N43.1 item 1); `problems` = {world: its served problem ids}; `layout` = `e8_layout`'s.

    Every REFUSED is read first (N43.1 item 2): a row lacking a field or with a non-bool `solved`, a fault
    (N35.7), a malformed `units_admitted` (N36.3's field contract), a missing or duplicate (seed, world,
    problem) cell, a seed not on k worlds or not on `layout`'s worlds at its position. Then NOT READABLE,
    never a FAIL or a VOID, when any sitting lacks the record ("NOT RECORDED") or any seed admitted zero
    across its sittings: a capacity family cannot be solved without growth. Otherwise `e8_check` on cost =
    presentations, an unsolved sitting censored at `cap` (N35.2, N35.5)."""
    need = ("seed", "world", "problem", "presentations", "solved")
    bad = [s for s in sittings if any(f not in s for f in need) or type(s["solved"]) is not bool]
    if bad:
        return {"status": "REFUSED", "reason": f"malformed E8 row {bad[0]!r}: needs {need}"}
    faults = sorted({(s["seed"], s["world"]) for s in sittings if s["presentations"] is None})
    if faults:
        return {"status": "REFUSED", "reason": f"fault on sittings {faults}"}
    try:
        counts = [(s["seed"], _admitted(s)) for s in sittings]
        _e8_worlds([(s["seed"], s["world"], s["problem"]) for s in sittings], k, problems, layout)
    except PilotRefused as e:
        return {"status": "REFUSED", "reason": str(e)}
    missing = sum(c is None for _, c in counts)
    if missing:
        return {
            "status": NOT_READABLE,
            "reason": f"units admitted NOT RECORDED on {missing} of {len(counts)} sittings (N36.3)",
        }
    zero = [s for s in sorted({s for s, _ in counts}) if not sum(c for x, c in counts if x == s)]
    if zero:
        return {
            "status": NOT_READABLE,
            "reason": f"no unit admitted on seed {', '.join(map(str, zero))}: a capacity family cannot"
            " be solved without growth (E5.2, T6b)",
        }
    rows = [
        (s["seed"], s["world"], min(s["presentations"], cap) if s["solved"] else cap)
        for s in sittings
    ]
    return e8_check(rows, key, cap, k)


def step_crossed(ctx):
    """E6.3. On fail: SUPPRESS every EXAM-based SD and continue (on cap4d, per phase)."""
    if not E8_BUILT:
        return ["the E8 crossed-check instrument with its plants is not built (E5.11)"], OWED
    raise AssertionError("E8 is wired by its own piece")


def step_liveness(ctx):
    """E6.4. Reports; rung 2 reads INCONCLUSIVE on no live setting; continues."""
    if not LIVENESS_BUILT:
        return ["the LIVENESS forks are not built (design 7 A4)"], OWED
    raise AssertionError("LIVENESS is wired by its own piece")


def step_aa(ctx):
    """E6.5. The A/A margin and the reversal rate at K = 3; above 0.2 is a question, not a stop."""
    reads = [x for res in ctx["seeds"] for x in res["loop_reads"]]
    if not reads:
        return ["no LOOP decision was read: no A/A row to read"], OWED
    diffs = [x["aa"] for x in reads]
    rev = sum(bool(x["redraw_reverses"]) for x in reads) / len(reads)
    lines = [
        f"A/A pairs {len(diffs)}, tied {sum(d == 0 for d in diffs)}, margin {ctx['margin']:.4f}",
        f"keep-reversal rate under redrawn KEEP problems, K = {ctx['spec']['K']}: {rev:.4f}",
    ]
    if rev > 0.2:
        lines.append("QUESTION to A and B: the KEEP count (E6.5 rider; not raised by rule)")
    return lines, REPORT


def _kept(d, margin):
    return d["cost"]["before"] - d["cost"]["after"] > margin and (
        d["solved"]["after"] >= d["solved"]["before"]
    )


def step_keep(ctx):
    """E6.6. Keep rates recomputed under E6.5's margin from the logged raw costs; r11 triggers are questions."""
    m, lines = ctx["margin"], []
    for name, arm, kind, trigger in (
        ("LOOP", "LOOP", "keep", None),
        ("SHAM-SELECT", "SHAM-SELECT", "keep", 0.25),
        ("SHAM-RANDOM shadow", "SHAM-RANDOM", "keep", 0.25),
        ("A/A", "LOOP", "aa", 0.10),
    ):
        ds = [
            d
            for res in ctx["seeds"]
            for d in res["records"].get(arm, {}).get("decisions", ())
            if d["kind"] == kind
        ]
        if not ds:
            lines.append(f"{name}: no decision logged")
            continue
        rate = sum(_kept(d, m) for d in ds) / len(ds)
        lines.append(f"{name}: keep rate {rate:.4f} over {len(ds)}")
        if trigger is not None and rate > trigger:
            lines.append(f"QUESTION to A and B: {name} above {trigger} (r11)")
        if name == "LOOP" and rate < 0.05:
            lines.append("LOOP keep rate below 0.05 (reported, r11)")
    return lines, REPORT


def step_bg(ctx):
    """E6.7. B's 0.90 quantile, HALT at its loose cap (rerun on the reserve only by dated amendment). G is OWED:
    no producer records the replay ticks asked per generation (design 7 B3), and the "trends up" test and the
    reserved base ticks have no dated rule yet (lens A round 1)."""
    loose = ctx["spec"].get("loose")
    if not loose:
        return ["loose B, loose G and teach_ticks have no dated line (E5.12)"], OWED
    ticks = [  # "all pilot sittings" of FROZEN and LOOP, live-knob sittings excepted (lens A round 2)
        s["ticks"] if s["solved"] else loose["B"]
        for _, _, s in _sittings(ctx, ("FROZEN", "LOOP"))
        if not s["role"].startswith("live")
    ]
    if not ticks:
        return ["no FROZEN or LOOP sitting"], OWED
    b = _q90(ticks)
    lines = [
        f"B {b} ticks (loose cap {loose['B']}), {len(ticks)} sittings, teach_ticks {loose['teach_ticks']}"
    ]
    ctx["B"] = b  # E6.8's solved rate is "within the tick budget B" (section 4)
    if b >= loose["B"]:
        lines.append("STOP: B at its loose cap (rerun looser once, on the reserve, by amendment)")
        return lines, HALT
    lines.append("G: replay ticks asked per generation are not recorded, and its rule is not dated")
    return lines, OWED


def step_sd(ctx):
    """E6.8. Refused without --effect. The paired SD per co-primary and their correlation; never a mean."""
    if not ctx["effect"]:
        return ["REFUSED: no 14b claimed-effect commit named (--effect)"], HALT
    budget = ctx.get("B")
    if budget is None:
        return ["the solved rate is read within B, and B was not read (E6.7)"], OWED
    n_gen = ctx["spec"]["G"]
    window = range(n_gen - math.ceil(n_gen / 2), n_gen)  # section 4's summary window
    pres, solv, lines = [], [], []
    for res in ctx["seeds"]:
        per = {}
        for arm in ("LOOP", "FROZEN"):
            every = [
                s for s in res["records"].get(arm, {}).get("sittings", ()) if s["role"] == "exam"
            ]
            if any(not 0 <= s["generation"] < n_gen for s in every):
                raise PilotRefused(f"seed {res['seed']}: an EXAM generation outside 0..{n_gen - 1}")
            ex = [s for s in every if s["generation"] in window]
            if not ex:
                break
            per[arm] = (
                sum(s["presentations"] for s in ex) / len(ex),
                sum(bool(s["solved"]) and s["ticks"] <= budget for s in ex) / len(ex),
            )
        if len(per) == 2:
            pres.append((per["LOOP"][0], per["FROZEN"][0]))
            solv.append((per["LOOP"][1], per["FROZEN"][1]))
    if ctx["suppress"]:
        lines.append("EXAM-based SDs SUPPRESSED (E6.3 failed)")
    else:
        sa, sb_, corr = _paired_sd_corr(pres, solv)
        lines.append(f"paired SD LOOP vs FROZEN, presentations: {_f(sa)} over {len(pres)} seeds")
        lines.append(
            f"paired SD LOOP vs FROZEN, solved rate within B = {budget} ticks: {_f(sb_)}; "
            f"their correlation {_f(corr)}"
        )
    for arm in (
        "LOOP",
        "SHAM-SELECT",
        "SHAM-RANDOM",
    ):  # every arm with KEEP sittings (lens A round 2)
        sel = []
        for res in ctx["seeds"]:
            ss = res["records"].get(arm, {}).get("sittings", ())
            sel.append(sum(s.get("cpu_s", 0.0) for s in ss if s["role"] in KEEP_ROLES))
        lines.append(
            f"{arm}: seed-to-seed SD of examinee-side CPU s on KEEP sittings {_f(_sd(sel))}"
        )
    lines.append(
        "SELECTION CPU with fork cpu_s, units admitted per sitting, TRAINING CPU: NOT RECORDED (B3)"
    )
    return lines, REPORT


def step_counts(ctx):
    """E6.9. Reported only."""
    spec, lines = ctx["spec"], []
    decisions = spec["w_decisions"] or tuple(range(spec["G"] - 1))
    for res in ctx["seeds"]:
        w = ga.weight_spread(res["arms"].get("LOOP", []), decisions)
        per = (
            "n/a" if w is None else ", ".join(f"d{g} {v:.4f}" for g, v in w["per_decision"].items())
        )
        lines.append(
            f"seed {res['seed']}: weight spread per decision {per}; max {_f(w and w['max'])}"
        )
    tried, runs = set(), []
    for res in ctx["seeds"]:
        ids = [r["id"] for r in res["arms"].get("LOOP", []) if r["id"]]
        tried.update(ids)
        for i, x in enumerate(ids):
            if i == 0 or ids[i - 1] != x:
                runs.append(1)
            else:
                runs[-1] += 1
    menu = {f"{RATE}:up", f"{RATE}:down"}
    lines.append(
        f"LOOP menu coverage {len(tried & menu)} of {len(menu)}; distinct candidates {len(tried)}"
    )
    lines.append(f"LOOP run lengths per candidate: {sorted(runs)}")
    lines.append("13c reused / not-reused grown-unit counts: NOT MEASURABLE (E5.10)")
    if spec["shift"] is not None:
        lines.append("lock_in fixture reads at 1/6, 0.15, 0.2: OWED (E6'(9), not a stop)")
    lines.append(f"VOID seeds {len(ctx['void'])}")
    lines += [f"VOID seed {v['seed']}: {v['void']['why']}" for v in ctx["void"]]
    return lines, REPORT


STEPS = (
    ("PRICE", step_price),
    ("POSITIVE CONTROL", step_positive),
    ("CROSSED CHECK", step_crossed),
    ("LIVENESS", step_liveness),
    ("A/A MARGIN, K", step_aa),
    ("KEEP RATES", step_keep),
    ("B and G", step_bg),
    ("SDs", step_sd),
    ("COUNTS", step_counts),
)


def read(spec, results, *, priced=None, effect=None, repo=".", steps=STEPS):
    """E6.1 to E6.9 in order. Returns (lines, stop): every line carries the SPEC's label; `stop` is the step
    that ended the read (None if all nine ran; BLOCKED at NO CARRY SUBSTRATE's 2-of-4 stop). Real rows refuse
    until E5 is shown and every instrument exists (design 7 Q2); fixture rows read up to the first OWED or HALT.
    VOID and NO CARRY SUBSTRATE seeds enter no SD, quantile or price."""
    check_spec(spec)
    if spec["block"] != FIXTURE_BLOCK and not (
        E5_SHOWN and E8_BUILT and LIVENESS_BUILT and PRICE_BUILT
    ):
        raise PilotRefused(
            "real rows are read only once E5 is shown and every E6 instrument exists"
        )
    seen = set()
    for res in results:
        foreign = set(res["arms"]) - set(ARMS)
        if foreign:  # the planted forgetting arm's rows live in their own file (design 7 A8)
            raise PilotRefused(f"seed {res['seed']}: rows of {sorted(foreign)} are not pilot arms")
        # N40.7 item 10: a NO CARRY seed is never replaced by a reserve seed
        if res["seed"] in (spec["reserve"] or ()):
            raise PilotRefused(
                f"seed {res['seed']}: outside the run block (a reserve seed never stands in for a run seed)"
            )
        if res["seed"] not in spec["block"] or res["seed"] in seen:
            raise PilotRefused(f"seed {res['seed']}: outside the run block, or read twice")
        seen.add(res["seed"])
    first4 = spec["block"][:4]
    if any(r["seed"] not in first4 for r in results) and not set(first4) <= seen:
        # reviewer D: the 2-of-4 stop is undecidable without every first-4 seed; the run path never
        # reaches seed 5 in that state
        raise PilotRefused(
            f"{NOT_READABLE}: a seed past the first 4 is read while one of {first4} is missing"
        )
    no_carry = [r for r in results if r.get("outcome")]  # N40.7 item 2: out of every keep contrast
    blocked = len(no_carry_first4(spec, results)) >= 2  # the 2-of-4 seed-level stop
    seeds = [r for r in results if not r["void"] and not r.get("outcome")]
    diffs = [x["aa"] for r in seeds for x in r["loop_reads"]]
    ctx = {
        "spec": spec,
        "seeds": seeds,
        "void": [r for r in results if r["void"]],
        "priced": bool(priced) and named_commit(repo, priced, "priced"),
        "effect": bool(effect) and named_commit(repo, effect, "effect"),
        "margin": eb_aa_margin(diffs) if diffs else None,  # first: E6.4 uses it (design 8 A2)
        "suppress": False,
    }
    out = [
        f"{NO_CARRY}: {len(no_carry)} of {len(results)} run seeds, out of every keep contrast "
        "(never scored as not kept)"
    ]
    out += [f"{NO_CARRY} seed {r['seed']}: {r['outcome']['why']}" for r in no_carry]
    stop = BLOCKED if blocked else None
    if blocked:
        out.append(f"{NO_CARRY} on 2 of the first 4 run seeds: {BLOCKED} (returns to A and B)")
    for n, (name, fn) in enumerate(steps, 1):
        head = f"E6.{n} {name}"
        if stop is not None:
            out.append(f"{head}: NOT OPENED (stop at {stop if stop == BLOCKED else f'E6.{stop}'})")
            continue
        lines, status = fn(ctx)
        out += [f"{head}: {x}" for x in lines]
        out.append(f"{head}: {status}")
        if status in (HALT, OWED, NOT_READABLE):
            stop = n
        elif status == SUPPRESS:
            ctx["suppress"] = True
    return [f"[{spec['label']}] {x}" for x in out], stop


def eb_aa_margin(diffs):
    from snn_data_lake.instruments import g10_engine_binder as eb

    return eb.aa_margin(diffs)


class FixtureLoopBinder(ga.FixtureBinder):
    """NOT an engine: `g10_arms.FixtureBinder` with the binder's ordering rules (`_compare` needs the begun
    generation; a redraw needs exactly one keep decision of that generation) and stub A/A / redraw reads."""

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self._ran, self.calls, self._kept = -1, [], {}

    def begin(self, values, generation):
        self.calls.append(("begin", generation))
        self._ran = generation

    def keep(self, before, after, generation):
        if generation != self._ran:
            raise PilotRefused(f"keep at {generation} after begin {self._ran}")
        self.calls.append(("keep", generation))
        self._kept[generation] = super().keep(before, after, generation)
        return self._kept[generation]

    def aa_read(self, values, generation):
        if generation != self._ran:
            raise PilotRefused(f"aa_read at {generation} after begin {self._ran}")
        self.calls.append(("aa", generation))
        return 0.0

    def redraw_read(self, before, after, generation):
        if generation != self._ran or generation not in self._kept:
            raise PilotRefused(f"generation {generation} has no single keep decision to redraw")
        self.calls.append(("redraw", generation))
        return False


FIXTURE_BLOCK = tuple(range(1, 17))  # never board seeds: the reds can burn nothing


def fixture_spec():
    """The cap4r SPEC with a fixture seed block: for reds only."""
    return dict(
        SPECS["cap4r"],
        block=FIXTURE_BLOCK,
        reserve=tuple(range(17, 25)),
    )


def _selfcheck(tmp):
    spec = fixture_spec()
    binders = {}

    def make(arm, world):
        binders[arm] = FixtureLoopBinder(RATE, best=0.03, shifted=0.15, shift_at=2)
        return binders[arm]

    got = run_seed(spec, 1, make, lambda arm: str(Path(tmp) / f"{arm}.bin"))
    assert got["world"] == 100 and got["void"] is None and list(got["arms"]) == list(ARMS)
    made = [r["generation"] for r in got["arms"]["LOOP"] if r["id"]]
    assert [r["generation"] for r in got["loop_reads"]] == made
    for arm in ARMS:
        if arm != "LOOP":
            assert not any(c[0] in ("aa", "redraw") for c in binders[arm].calls), arm
    for bad in (dict(spec, range=(0.01, 0.20)), dict(spec, start=0.05), dict(spec, chooser={})):
        with contextlib.suppress(PilotRefused):
            check_spec(bad)
            raise AssertionError("a bad pin was accepted")
    return len(made)


def main():
    import tempfile

    with tempfile.TemporaryDirectory() as tmp:
        n = _selfcheck(tmp)
    print(
        f"g10_pilot OK (FIXTURE binder, no brain, slice 1 run half): {n} LOOP decisions each read A/A then "
        "redraw at the next begin; bad pins refuse; no real seed before E5 is shown"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
