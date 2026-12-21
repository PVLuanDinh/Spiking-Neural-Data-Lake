r"""arc_score -- score reasoning/arc_solver on an ARC-AGI split, program library ON or OFF.

This is the instrument behind the ARC rates in docs/DEPTH_CEILINGS.md ("Ceiling 1 -- general fluid
intelligence"): the post-arc_solver rate on the evaluation split, and the library-on / library-off A/B
that says what the learned composite programs are actually worth.

PROMOTED into tools/ (2026-07-30) from scratchpad/, which is gitignored (.gitignore:88). A document may
not present an untracked script as its reproduction path -- see tools/citation_guard.py for the three
incidents that established the rule and now enforce it. Promotion means three concrete things: the input
path is EXPLICIT (--data), an absent input SKIPs with a message instead of printing 0/0, and the module
bootstraps its own sys.path so `python tools/arc_score.py ...` works on a fresh clone with no env setup.

Usage:
  python tools/arc_score.py <training|evaluation> <on|off> [limit] [--data DIR] [--engine HOME]

  --data DIR   root holding DIR/training and DIR/evaluation (default: <repo>/data/arc).
               Download: https://github.com/fchollet/ARC-AGI/archive/refs/heads/master.zip
  --engine HOME  score the LEARNING brain instead (GA/GB, readout/grid_answer.py, its reservoir arm only),
               built with persist=False under the scratch home HOME (never the live home). Report only;
               the score line names the reservoir arm's input (grid_answer.FEATURE_SCHEMA).
               The engine never reads the evaluation split without --prereg FILE (an existing
               pre-registration): no looking at held-out tasks before the reading is fixed.
"""

import hashlib
import os
import sys
import time

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.abspath(os.path.join(_HERE, ".."))
sys.path.insert(0, os.path.join(_ROOT, "src"))

from snn_data_lake.reasoning import arc_bench  # noqa: E402

USAGE = (
    "usage: python tools/arc_score.py <training|evaluation> [limit] [--data DIR] [--engine HOME]"
)


def pop_opt(argv, name, default):
    """Remove `--name VALUE` from argv in place and return VALUE, else default.

    Deliberately not argparse: these tools are read as often as they are run, and the positional
    contract below is the one docs/DEPTH_CEILINGS.md quotes verbatim.
    """
    if name not in argv:
        return default
    i = argv.index(name)
    del argv[i]
    return argv.pop(i) if i < len(argv) else default


def engine_solver(brain):
    """arc_bench's solver signature over the learning brain's grid answer (reservoir arm only; the percept
    control is not reachable from here). A refused task (shape not supported) returns [], a fail. Each task
    gets a fresh reader (carry=False): this score is the CLEAN arm (Luan's card 22:14:47Z); a carried arm is
    the ladder's runner, beside it."""

    def solver(train, test_input, attempts=2):
        (result,) = brain.answer_grid_task(train, [test_input], arm="reservoir", carry=False)
        return result.get("attempts", [])[:attempts]

    return solver


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    data = pop_opt(argv, "--data", os.path.join(_ROOT, "data", "arc"))
    if argv[-1:] == ["--engine"]:  # a bare --engine would silently score the symbolic solver
        print(USAGE)
        return 2
    engine_home = pop_opt(argv, "--engine", None)
    prereg = pop_opt(argv, "--prereg", None)
    if not argv:
        print(USAGE)
        return 2
    split = argv[0]
    # The library A/B is RETIRED (P2, 2026-08-03): ArcLibrary was measured earning 0 solves --
    # library on and off returned the byte-identical solved-ID set on BOTH splits -- and is deleted
    # from arc_solver. A legacy `on|off` token is still ACCEPTED so the reproduction path quoted in
    # docs/DEPTH_CEILINGS.md does not silently mean something new, but it selects nothing: there is
    # exactly one code path now, and this says so out loud rather than pretending to switch.
    if len(argv) > 1 and argv[1] in ("on", "off"):
        print(
            f"NOTE: '{argv[1]}' ignored -- the composite library is RETIRED (P2); one path remains"
        )
        del argv[1]
    limit = int(argv[1]) if len(argv) > 1 else None
    if split not in arc_bench.SPLITS:
        print(USAGE)
        return 2

    # SKIP rather than score an empty split. arc_bench.score() returns rate 0.0 on zero tasks, so
    # without this guard a missing download prints "0/0 = 0.00%" -- a number, and a false one. The
    # recurring defect this repo tracks is a stage that fails, swallows it and reports a placeholder.
    if not os.path.isdir(os.path.join(data, split)):
        print(f"SKIP arc_score: no ARC '{split}' split under {data}")
        print(
            "  download: https://github.com/fchollet/ARC-AGI/archive/refs/heads/master.zip -> data/arc/"
        )
        return 0

    if (
        engine_home is not None
        and split == "evaluation"
        and not (prereg and os.path.isfile(prereg))
    ):
        print(
            "REFUSED: the engine reads the evaluation split only with --prereg FILE (an existing file)"
        )
        return 2
    if engine_home is None:
        from snn_data_lake.reasoning.arc_solver import make_solver

        solver = make_solver(node_budget=4000, time_budget=5.0)
    else:  # a scratch home: the brain is built and read there, the live home refused
        os.environ["NORD_HOME"] = os.path.abspath(engine_home)
        os.environ["SNDL_LIVE_HOME_GUARD"] = "1"
        from snn_data_lake.engine.brain import make_brain

        solver = engine_solver(make_brain(seed=0, persist=False, device="cpu"))
    bound = ""  # an engine run names the pre-registration it was read under, by path and sha256
    if engine_home is not None:  # and the reservoir arm's input it read (lens fold H1)
        from snn_data_lake.readout.grid_answer import FEATURE_SCHEMA

        bound = f" features={FEATURE_SCHEMA}"
    if engine_home is not None and prereg:
        with open(prereg, "rb") as f:
            bound += f" prereg={prereg} sha256={hashlib.sha256(f.read()).hexdigest()}"
    t0 = time.time()
    r = arc_bench.score(solver, split, limit=limit, root=data)
    dt = time.time() - t0
    print(
        f"{'engine ' if engine_home else ''}split={split} limit={limit}{bound} : "
        f"{r['solved']}/{r['total']} = {100 * r['rate']:.2f}%  ({dt:.0f} s)"
    )
    print(f"solved_ids: {','.join(r['solved_ids'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
