"""D14 reach probe v4: the counted v3 (sha256 eecec49b8c31, KP1 on e0958ec3) re-pinned to main
6380fd80 by the D14 A-section of 2026-12-10 (A-REPIN-MAIN-1210.md). Changes, each named there:
T_IN 8 -> 1 (main's TUNED T_in), the pool is brain.reservoir (no _reservoir), P is a percept called
from _drive_reservoir (main's one caller, under _wake_tick), the grower sees the percept alone
(main's pool output is unconsumed, so OBS width == d, not d + 256), the settled-form red patches
recurrent_pool.make_pool, and reservoir refusals join the feed rule. Everything else is v3's.

D14 reach probe (REACH-PROBE-PLAN.md ead3c5b30865, PREREG A5/A5.2).

Is KernelTick.tick reached on the default loop? One python process per tree (base, then D14, never
concurrent), a throwaway NORD_HOME, a profiler that matches by CODE OBJECT (never by name), a
planted positive B counted exactly once, and a header printed FIRST that is refused on any
mismatch. Derived from lanes/tickets/D11-RECFLAG/p3_runtime_check.py arm B (the D-351 method).

Run (LIGHT, one process, LIGHTRUN on the board):
    python -I d14_reach.py --tree <worktree> --role base|d14
Exit codes: 0 PASS, 1 FAIL, 2 usage, 3 VOID, 4 a planted red the probe did NOT read as it
must. The driver writes no bytecode (sys.dont_write_bytecode)
and nothing else under the tree; run it with -B as well.

D14 tree (v2): `--role d14 --pool-attr _reservoir.pool` reads P on the brain's own pool and TI on
its KernelTick; the verdict adds "no feed refused" and "every observe() sees d + 256 features".
Five planted reds, each in its own process via `--red`: wire-cut, over-count (the plan's s5) and
forced-rebuild, settled-form, second-kernel (A10.2b N1-N3); each reads as the table D14_REDS says
or the run exits 4. The static Brain.tick caller list (A4.2) is `d14_tick_callers.py`. Built: the
verdict rules, the header refusals, the code-object counter, planted positive B, the blind-filter
red.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

T_IN = 1  # v4: main's TUNED T_in (carried_state_campaign.TUNED); v3 read 8 on the k32 pool
S_SETTLE = 64  # recurrent_pool.S_SETTLE: the settled form's ticks before each percept
POOL_COLS = 0  # v4: main's pool output feeds no grower (UNCONSUMED); v3 read d + 256
P_CALLER = "_drive_reservoir"  # v4: main's one caller of pool.percept (v3: _wake_tick)
SCOPE = (  # v4 (C+D 2026-12-10): what a PASS on main carries, said in the record itself
    "KP1 on main carries the kernel-reach clause only; the observe() width rule checks that the "
    "grower sees a percept as wide as the pool's input, not that the grower reads the pool. "
    "Any 'grower/learner reads the reservoir' claim stays NOT MEASURED."
)
# the planted reds of the plan (s5) and A10.2b (N1-N3), each in its OWN process, with the
# verdicts that prove the probe can tell them from a healthy run (the control must PASS)
D14_REDS = {
    "wire-cut": ("FAIL",),  # the kernel is cut BELOW percept: P > 0, KT - 1 == 0
    "over-count": ("FAIL",),  # t_in = T_IN + 1: KT - 1 == 2 P, the exact T_IN x P rule fails
    "forced-rebuild": ("VOID",),  # N1: a mid-run reset_carriers, TI < KT - 1
    "settled-form": ("FAIL", "VOID"),  # N2: settled form, TI = 65 against KT - 1 = 65 P
    "second-kernel": ("VOID",),  # N3: a ticked deepcopy, KT - 1 exceeds TI
}
BUDGET_S = 225.0  # LIGHT: a cut-off is reported
TICKS = 800


class Void(Exception):
    """A reading that must not be trusted: the header, the filter or an environment is wrong."""


# ---- pure rules (unit-tested without a tree) ---------------------------------------------------
def env_snapshot(environ=None) -> list[tuple[str, str]]:
    environ = os.environ if environ is None else environ
    return sorted((k, v) for k, v in environ.items() if k.startswith(("SNN_", "NORD_")))


def env_differences(a, b) -> list[str]:
    """Differences between two trees' SNN_*/NORD_* sets (NORD_HOME's VALUE is per-process)."""
    da = {k: v for k, v in a}
    db = {k: v for k, v in b}
    out = []
    for key in sorted(set(da) | set(db)):
        if key == "NORD_HOME" and key in da and key in db:
            continue
        if da.get(key) != db.get(key):
            out.append(f"{key}: {da.get(key)!r} vs {db.get(key)!r}")
    return out


def require_under_tree(path, tree) -> None:
    src = (Path(tree) / "src").resolve()
    if not Path(path).resolve().is_relative_to(src):
        raise Void(f"{path} is not under {src}")


def sha12_file(path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()[:12]


def pyd_sha12(tree) -> str:
    found = sorted((Path(tree) / "src" / "snn_data_lake").glob("_native*.pyd"))
    if not found:
        raise Void(
            f"_native pyd missing under {tree}\\src\\snn_data_lake "
            "(engine/brain.py imports _native)"
        )
    return sha12_file(found[0])


def porcelain_refusal(porcelain_src) -> str | None:
    """A counted run needs `git status --porcelain -- src` == 0; None (unavailable) is refused."""
    if porcelain_src == 0:
        return None
    return f"git status --porcelain -- src is {porcelain_src}, not 0"


def loop_guard(verdict: str, why: str, a_loop: int) -> tuple[str, str]:
    """A is satisfied at construction, so a profiler dead during the ticks could still read PASS.
    A PASS needs the known positive A to fire INSIDE the counted window (A_loop > 0)."""
    if verdict == "PASS" and a_loop <= 0:
        return (
            "VOID",
            "A_loop == 0: the known positive never fired in the counted ticks (not live)",
        )
    return verdict, why


def finalize(role: str, counts: dict, before: dict, red=None) -> tuple[str, str, int]:
    """The one place a counted run's verdict is made: the role's rule, then the loop guard fed
    A_loop = A now minus A right after make_brain (A at construction does not count)."""
    verdict, why = (base_verdict if role == "base" else d14_verdict)(counts)
    if role == "d14" and verdict == "PASS":
        extra = d14_extras(counts)
        if extra is not None:
            verdict, why = extra
        elif red is None and counts["ticks_done"] < TICKS:  # KP1 is read at 800 ticks
            verdict, why = (
                "VOID",
                f"only {counts['ticks_done']} of {TICKS} ticks ran: not a KP1 reading",
            )
    a_loop = counts["A"] - before["A"]
    verdict, why = loop_guard(verdict, why, a_loop)
    return verdict, why, a_loop


def base_verdict(c: dict) -> tuple[str, str]:
    """Base tree: KT - 1 == 0 and P == 0, planted B == 1, A > 0; anything else VOID."""
    if c["A"] <= 0:
        return (
            "VOID",
            "known positive A (criticality_regulator) read 0: the profiler is blind",
        )
    if c["B"] != 1:
        return (
            "VOID",
            f"planted positive B read {c['B']}, not exactly 1: the filter does not match",
        )
    if c["ticks_done"] < TICKS and c["P"] == 0:
        return "VOID", f"cut off at {c['ticks_done']} ticks with P == 0"
    if c["KT"] - 1 != 0 or c["P"] != 0:
        return (
            "VOID",
            f"base reads KT - 1 = {c['KT'] - 1}, P = {c['P']}: "
            "not the D-377 tree or the instrument is blind",
        )
    return (
        "PASS",
        "base: KernelTick.tick is not reached on the default loop (KT - 1 == 0, P == 0)",
    )


def red_cause(red: str, c: dict) -> bool:
    """True only when the counts show the NAMED cause of that planted red, on a live profiler
    (A > 0, B == 1). N1 and N3 are told apart: N1 keeps KT - 1 == 8 P, N3 keeps TI == 8 P."""
    if c.get("A", 0) <= 0 or c.get("B") != 1:
        return False
    planted = c.get("planted")

    if red == "wire-cut":
        return c["P"] > 0 and c["KT"] - 1 == 0
    if red == "over-count":
        return c["P"] > 0 and c["KT"] - 1 == (T_IN + 1) * c["P"]
    if red == "forced-rebuild":
        return (
            planted is True
            and c["TI"] is not None
            and c["KT"] - 1 == T_IN * c["P"]
            and c["TI"] < c["KT"] - 1
        )
    if red == "second-kernel":
        return (
            planted is True
            and c["TI"] is not None
            and c["TI"] == T_IN * c["P"]
            and c["KT"] - 1 > c["TI"]
        )
    if red == "settled-form":
        settled = S_SETTLE + T_IN  # N2: the settled form ticks 64 + T_IN per percept
        return c["P"] > 0 and c["TI"] == settled and c["KT"] - 1 == settled * c["P"]
    return False


def red_exit(verdict: str, red: str, c: dict) -> int:
    """A planted red exits 0 only when the probe read it the way it must (D14_REDS)
    for its NAMED cause (red_cause), else 4."""
    if red in D14_REDS and verdict in D14_REDS[red] and red_cause(red, c):
        return 0
    return 4


def d14_extras(c: dict) -> tuple[str, str] | None:
    """After the reach claim (A1.3, plan s3 OBS): a missing measurement is VOID; then a refused feed
    is FAIL; then a width not read for every observe() call (obs_read == obs > 0) is VOID; then a
    width other than d + 256 is FAIL. Returns that reading, or None when all hold."""
    for key in ("refusals", "res_refusals", "obs_widths", "d", "obs", "obs_read", "same_pool"):
        if c.get(key) is None:
            return "VOID", f"{key} was not measured: the D14 feed cannot be certified"
    if c["same_pool"] is not True:  # v4 (D): a restore (brain.py:5709) swapped the pool mid-run
        return "VOID", "the brain's pool at the end is not the pool counted at the start"
    if c["refusals"] != 0:
        return "FAIL", f"_neuro_feed_refusals == {c['refusals']}, not 0"
    if c["res_refusals"] != 0:
        return "FAIL", f"_reservoir_refusals == {c['res_refusals']}, not 0"
    if c["obs"] <= 0 or c["obs_read"] != c["obs"]:
        return (
            "VOID",
            f"observe() widths were read for "
            f"{c['obs_read']} of {c['obs']} calls: a missing measurement",
        )
    if c["obs_widths"] != [c["d"] + POOL_COLS]:
        return (
            "FAIL",
            f"observe() widths {c['obs_widths']} != [d + {POOL_COLS}] = [{c['d'] + POOL_COLS}]",
        )
    return None


def d14_verdict(c: dict) -> tuple[str, str]:
    """D14 tree: A > 0, B == 1, P > 0, TI == KT - 1 (else VOID); KT - 1 == T_IN x P > 0 (else
    FAIL)."""
    if c["A"] <= 0:
        return (
            "VOID",
            "known positive A (criticality_regulator) read 0: the profiler is blind",
        )
    if c["B"] != 1:
        return (
            "VOID",
            f"planted positive B read {c['B']}, not exactly 1: the filter does not match",
        )
    if c["P"] <= 0:
        return "VOID", f"P == 0: 0 = {T_IN} x 0 proves nothing"
    if c["TI"] != c["KT"] - 1:
        return (
            "VOID",
            f"TI {c['TI']} != KT - 1 {c['KT'] - 1}: the profiler is blind on a thread "
            "or the KernelTick was rebuilt",
        )
    if c["KT"] - 1 <= 0:
        return (
            "FAIL",
            f"KT - 1 = {c['KT'] - 1}: the kernel is not reached (P = {c['P']})",
        )
    if c["KT"] - 1 != T_IN * c["P"]:
        return (
            "FAIL",
            f"KT - 1 = {c['KT'] - 1} != {T_IN} x P = {T_IN * c['P']}: "
            f"the exact '== {T_IN} x P' rule failed",
        )
    return "PASS", f"D14: KT - 1 == {T_IN} x P == {c['KT'] - 1}, TI == KT - 1"


# ---- the profiler ------------------------------------------------------------------------------
class ReachProfiler:
    """Counts by code object: KT = calls into KernelTick.tick's code, A = criticality_regulator.py
    calls, P = calls into a pool `percept` made from P_CALLER, OBS = observe() calls.
    `blind_name_filter` is the planted red: a basename match instead of the code object, which must
    read B != 1."""

    def __init__(
        self,
        kernel_tick_cls,
        blind_name_filter: str | None = None,
        percept_codes=(),
        pool_ref=None,
    ):
        self._tick_code = kernel_tick_cls.tick.__code__
        self._blind = blind_name_filter
        self._percept_codes = set(percept_codes)
        self._pool_ref = pool_ref
        self.counts = {"KT": 0, "A": 0, "P": 0, "OBS": 0}
        self.obs_widths: list[int] = []

    def _prof(self, frame, event, arg):
        if event != "call":
            return
        code = frame.f_code
        if self._blind is not None:
            if os.path.basename(code.co_filename) == self._blind and code.co_name == "tick":
                self.counts["KT"] += 1
        elif code is self._tick_code:
            self.counts["KT"] += 1
        if code.co_filename.endswith("criticality_regulator.py"):
            self.counts["A"] += 1
        if code in self._percept_codes:
            back = frame.f_back
            if back is not None and back.f_code.co_name == P_CALLER:
                pool = self._pool_ref() if self._pool_ref else None
                if pool is None or frame.f_locals.get("self") is pool:
                    self.counts["P"] += 1
        if code.co_name == "observe" and code.co_filename.endswith("neurogenesis_engine.py"):
            self.counts["OBS"] += 1
            names = code.co_varnames
            if len(names) > 1:
                try:
                    self.obs_widths.append(len(frame.f_locals[names[1]]))
                except Exception:  # a non-sized argument is not a width reading
                    pass

    def install(self) -> None:
        threading.setprofile_all_threads(self._prof)  # threads that exist now
        threading.setprofile(self._prof)  # threads started later (P3)

    def uninstall(self) -> None:
        threading.setprofile_all_threads(None)
        threading.setprofile(None)


def plant_positive_b(kernel_state_cls, kernel_tick_cls, synapses_cls) -> None:
    """ONE direct KernelTick(...).tick() on a tiny throwaway state, BEFORE the brain is built."""
    state = kernel_state_cls([("b", 2)])
    state.arrays["thr"][:] = 1.0
    syn = synapses_cls([0], [1], [0.5], [1], 2, 1, 16)
    kernel_tick_cls(state, syn, decay=0.9, v_reset=0.0, refrac_ticks=0).tick(None)


# ---- the header, printed FIRST ------------------------------------------------------------------
def _git(tree, *args) -> str:
    try:
        r = subprocess.run(
            ["git.exe", "-C", str(tree), *args],
            capture_output=True,
            text=True,
            timeout=60,
        )
        return r.stdout.strip() if r.returncode == 0 else "unavailable"
    except OSError:
        return "unavailable"


def build_header(tree: Path, role: str, home: str, files: dict | None) -> dict:
    porcelain = _git(tree, "status", "--porcelain", "--", "src")
    return {
        "kind": "header",
        "role": role,
        "tree": str(tree),
        "script": str(Path(__file__).resolve()),
        "script_sha12": sha12_file(__file__),
        "pyd_sha12": pyd_sha12(tree)
        if list((tree / "src" / "snn_data_lake").glob("_native*.pyd"))
        else None,
        "head": _git(tree, "rev-parse", "HEAD"),
        "porcelain_src": len([ln for ln in porcelain.splitlines() if ln.strip()])
        if porcelain != "unavailable"
        else None,
        "python": sys.version.split()[0],
        "gil": bool(sys._is_gil_enabled()) if hasattr(sys, "_is_gil_enabled") else None,
        "threads": sorted(t.name for t in threading.enumerate()),
        "env": env_snapshot(),
        "nord_home": home,
        "files": files or {},
    }


def void_exit(msg: str) -> None:
    print(f"VOID: {msg}")
    raise SystemExit(3)


def arg_refusal(a, counted: bool) -> str | None:
    """The one place the CLI's refusals are decided."""
    if a.red in D14_REDS and a.role != "d14":
        return f"--red {a.red} needs --role d14"
    if not counted:
        return None
    if a.insert_src:
        return "--insert-src is for header-only and planted-only checks: a counted run refuses it"
    if a.red == "blind-filter":
        return (
            "--red blind-filter needs --planted-only: a counted run would "
            "build a brain and spend the run as a VOID"
        )
    if a.role == "d14" and not a.pool_attr:
        return "--role d14 needs --pool-attr (P and TI are read on the brain's pool)"
    if a.role == "base" and a.pool_attr:
        return "--role base refuses --pool-attr: it would narrow the P filter"
    if a.red is None and a.ticks != TICKS:
        return f"a counted run without --red takes exactly {TICKS} ticks, got {a.ticks}"
    if a.role == "d14" and not a.expect_head:  # v4 (C+D): the tree pin is checked in the driver
        return "--role d14 needs --expect-head (the full sha the tree must be at)"
    return None


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tree", required=True)
    ap.add_argument("--role", choices=("base", "d14"), required=True)
    ap.add_argument(
        "--insert-src",
        help="TEST-ONLY wrong-tree red: insert THIS tree's src instead of --tree's",
    )
    ap.add_argument("--header-only", action="store_true")
    ap.add_argument("--header-out")
    ap.add_argument(
        "--compare-header",
        help="the other tree's --header-out JSON; the SNN_*/NORD_* sets must match",
    )
    ap.add_argument(
        "--red",
        choices=("blind-filter", *D14_REDS),
        help="a planted red; the D14 reds (wire-cut, over-count, forced-rebuild, settled-form, "
        "second-kernel) need --role d14 and --pool-attr, each in its own process",
    )
    ap.add_argument(
        "--pool-attr",
        help="dotted attribute path from make_brain()'s result to the brain's pool (D14 tree)",
    )
    ap.add_argument(
        "--planted-only",
        action="store_true",
        help="header, then planted positive B alone (no brain, no counted data): the filter's "
        "positive control, or with --red blind-filter its red",
    )
    ap.add_argument("--ticks", type=int, default=TICKS)
    ap.add_argument("--expect-head", help="v4: the full sha --tree's HEAD must equal (else VOID)")
    a = ap.parse_args(argv)
    counted = not (a.header_only or a.planted_only)
    refusal = arg_refusal(a, counted)
    if refusal:
        ap.error(refusal)
    sys.dont_write_bytecode = True  # no .pyc under the tree (reviewer-b #11088 blocker 3)

    tree = Path(a.tree).resolve()
    home = tempfile.mkdtemp(prefix="d14_reach_home_")
    os.environ["NORD_HOME"], os.environ["NORD_PERSIST"] = home, "0"
    files: dict[str, str] = {}
    try:
        pyd_sha12(tree)  # a missing pyd is VOID before anything is imported (g5-reviewer #9573)
    except Void as exc:
        print(json.dumps(build_header(tree, a.role, home, None), sort_keys=True))
        void_exit(str(exc))
    # P1: python -I ignores PYTHONPATH and the editable .pth points at MAIN's src, so the driver
    # inserts its own.
    sys.path.insert(0, str(Path(a.insert_src or tree) / "src"))
    import snn_data_lake
    import snn_data_lake.engine.brain as brain_mod
    import snn_data_lake.reservoir.kernel_tick as kernel_tick
    import snn_data_lake.reservoir.recurrent_pool as recurrent_pool

    for name, mod in (
        ("snn_data_lake", snn_data_lake),
        ("recurrent_pool", recurrent_pool),
        ("kernel_tick", kernel_tick),
        ("engine.brain", brain_mod),
    ):
        files[name] = str(Path(mod.__file__).resolve())
    header = build_header(tree, a.role, home, files)
    header["args"] = {"ticks": a.ticks, "pool_attr": a.pool_attr, "red": a.red}
    header["args"]["expect_head"] = a.expect_head
    print(json.dumps(header, sort_keys=True))
    if a.header_out:
        Path(a.header_out).write_text(json.dumps(header, sort_keys=True), encoding="utf-8")
    try:
        for path in files.values():
            require_under_tree(path, tree)
        if (
            Path(home).resolve() != Path(os.environ["NORD_HOME"]).resolve()
            or os.environ.get("NORD_PERSIST") != "0"
        ):
            raise Void("NORD_HOME is not the throwaway home or NORD_PERSIST is not 0")
        if a.compare_header:
            other = json.loads(Path(a.compare_header).read_text(encoding="utf-8"))
            diff = env_differences(
                [tuple(x) for x in other["env"]], [tuple(x) for x in header["env"]]
            )
            if diff:
                raise Void("SNN_*/NORD_* differ between the two trees: " + "; ".join(diff))
        if not (a.header_only or a.planted_only):
            refusal = porcelain_refusal(header["porcelain_src"])
            if refusal:
                raise Void(refusal)
            if a.expect_head and header["head"] != a.expect_head:  # v4: before the first tick
                raise Void(f"tree head {header['head']} is not --expect-head {a.expect_head}")
    except Void as exc:
        void_exit(str(exc))
    if a.header_only:
        return 0
    if a.planted_only:
        return _planted(a, kernel_tick)
    return _run(a, tree, kernel_tick, recurrent_pool, brain_mod)


def _planted(a, kernel_tick) -> int:
    """Planted positive B alone: no brain is built, so no counted data exists.

    With the real code-object filter B must read exactly 1 (the positive control); with --red
    blind-filter (a mis-spelled basename match) it must NOT, which is the filter's red: VOID."""
    from snn_data_lake.reservoir.kernel_state import KernelState

    blind = "no_such_basename.py" if a.red == "blind-filter" else None
    prof = ReachProfiler(kernel_tick.KernelTick, blind_name_filter=blind)
    prof.install()
    try:
        plant_positive_b(KernelState, kernel_tick.KernelTick, kernel_tick.Synapses)
    finally:
        prof.uninstall()
    b = prof.counts["KT"]
    ok = b == 1
    record = {
        "B": b,
        "filter": "blind-name" if blind else "code-object",
        "verdict": "PASS" if ok else "VOID",
        "why": "the filter matched the planted tick exactly once"
        if ok
        else f"planted positive B read {b}, not exactly 1: the filter does not match",
    }
    print("D14REACH-PLANTED " + json.dumps(record, sort_keys=True))
    return 0 if ok else 3


def _run(a, tree, kernel_tick, recurrent_pool, brain_mod) -> int:
    from snn_data_lake.reservoir.kernel_state import KernelState

    t0 = time.perf_counter()
    percepts = [
        v.percept
        for v in vars(recurrent_pool).values()
        if isinstance(v, type) and "percept" in vars(v)
    ]
    import copy

    import numpy as np

    holder: dict = {"pool": None}
    red = a.red if a.red in D14_REDS else None
    if red == "wire-cut":  # cut BELOW percept: the pool's step never reaches KernelTick.tick
        recurrent_pool.KernelLsmPool.step = lambda self, u: np.zeros(self.n)
    if red == "settled-form":  # N2: the brain's pool is built in the SETTLED form
        real_make = recurrent_pool.make_pool  # v4: make_reservoir imports it at call time
        recurrent_pool.make_pool = lambda c, cfg, seed, form="carried", **kw: real_make(
            c, cfg, seed, "settled", **kw
        )
    prof = ReachProfiler(
        kernel_tick.KernelTick,
        blind_name_filter="no_such_basename.py" if a.red == "blind-filter" else None,
        percept_codes=[p.__code__ for p in percepts],
        pool_ref=(lambda: holder["pool"]) if a.pool_attr else None,
    )
    prof.install()
    try:
        plant_positive_b(KernelState, kernel_tick.KernelTick, kernel_tick.Synapses)
        b = prof.counts["KT"]
        brain = brain_mod.make_brain(seed=0)
        if a.pool_attr:
            obj = brain
            for part in a.pool_attr.split("."):
                obj = getattr(obj, part)
            holder["pool"] = obj
            if red is None and obj.t_in != T_IN:  # v4: the pinned rule must be the pool's
                void_exit(f"pool t_in {obj.t_in} != T_IN {T_IN}: not the pinned main pool")
        if red == "over-count":  # t_in = T_IN + 1: one more tick per percept
            holder["pool"].t_in = T_IN + 1
        before = dict(prof.counts)
        kinds: dict[str, int] = {}
        done, planted = 0, False
        for _ in range(a.ticks):
            if time.perf_counter() - t0 > BUDGET_S:
                break
            k = str(brain.tick())
            kinds[k] = kinds.get(k, 0) + 1
            done += 1
            if red in ("forced-rebuild", "second-kernel") and not planted and prof.counts["P"] >= 2:
                planted = True  # after >= 2 feed ticks, ONCE, test-only
                if red == "forced-rebuild":
                    holder["pool"].reset_carriers()  # N1: the KernelTick is rebuilt
                else:  # N3: a second KernelTick is ticked once
                    copy.deepcopy(holder["pool"]).step(np.zeros(holder["pool"].n))
    finally:
        prof.uninstall()
    same_pool = None
    if a.pool_attr and holder["pool"] is not None:  # v4 (D): the same pool object at the end
        obj = brain
        for part in a.pool_attr.split("."):
            obj = getattr(obj, part, None)
        same_pool = obj is holder["pool"]
    ti = (
        holder["pool"]._kt.tick_index
        if holder["pool"] is not None and hasattr(holder["pool"], "_kt")
        else None
    )
    counts = {
        "A": prof.counts["A"],
        "B": b,
        "KT": prof.counts["KT"],
        "P": prof.counts["P"],
        "TI": ti,
        "ticks_done": done,
        "refusals": getattr(brain, "_neuro_feed_refusals", None),
        "res_refusals": getattr(brain, "_reservoir_refusals", None),
        "d": holder["pool"].w_in.shape[1] if holder["pool"] is not None else None,
        "obs_widths": sorted(set(prof.obs_widths)),
        "obs": prof.counts["OBS"],
        "obs_read": len(prof.obs_widths),
        "same_pool": same_pool,
    }
    verdict, why, a_loop = finalize(a.role, counts, before, red)
    record = {
        "role": a.role,
        "counts": counts,
        "obs": prof.counts["OBS"],
        "obs_widths": sorted(set(prof.obs_widths)),
        "before": before,
        "A_loop": a_loop,
        "tick_kinds": kinds,
        "threads_end": sorted(t.name for t in threading.enumerate()),
        "reservoir_ticks": getattr(brain, "_reservoir_ticks", None),
        "red": red,
        "red_expected": list(D14_REDS[red]) if red else None,
        "planted": planted,
        "verdict": verdict,
        "why": why,
        "scope": SCOPE,
        "wall_s": round(time.perf_counter() - t0, 1),
    }
    print("D14REACH " + json.dumps(record, sort_keys=True))
    try:
        brain.close()
    except Exception as exc:  # reported, never silent
        print(f"close_error {type(exc).__name__}: {exc}")
    if red is not None:  # a planted red: rc 0 only when the probe read it the way it must
        return red_exit(verdict, red, {**counts, "planted": planted})
    return {"PASS": 0, "FAIL": 1, "VOID": 3}[verdict]


if __name__ == "__main__":
    sys.exit(main())
