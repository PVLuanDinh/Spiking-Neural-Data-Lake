import json, sys

sys.path.insert(0, "/home/claude/g10e/tests")
from snn_data_lake.substrate import home as H
import test_engine_generation as T

gt, SEED, eg = T.gt, T.SEED, T.eg


def walk(x, y, p, out):
    if type(x) != type(y):
        out.append(("TYPE", p, type(x).__name__, type(y).__name__))
        return
    if isinstance(x, dict):
        for k in sorted(set(x) | set(y), key=str):
            if k not in x or k not in y:
                out.append(("KEY", f"{p}/{k}", "restored-only" if k in x else "fixture-only"))
                continue
            walk(x[k], y[k], f"{p}/{k}", out)
    elif isinstance(x, (list, tuple)):
        if len(x) != len(y):
            out.append(("LEN", p, len(x), len(y)))
            return
        for i, (u, v) in enumerate(zip(x, y)):
            walk(u, v, f"{p}[{i}]", out)
    elif x != y:
        out.append(("VAL", p, repr(x)[:100], repr(y)[:100]))


with H.throwaway_home() as root:
    with T._taught(root, B=60, fresh_process=False) as e:
        e.make_learner()
        s = e.bind(e.brain.brain._ixn, gt.tp.PROBLEMS["ii.xor"], SEED)
        e.runner(s, e.make_ledger(0))
        e.between(0, e.brain.brain._ixn, None)
        brain = e.brain
        restored = brain._g9_actors["ii.xor"].factory
        fix = T._taught_pose(brain, gt.tp.PROBLEMS["ii.xor"], SEED)
        out = []
        walk(restored, fix["factory"], "", out)
        print("restored vs fixture factory diffs:", len(out))
        for d in out[:20]:
            print(" ", d)
        print("grower holds:", sorted(brain.grower.problems))
        # rerun the re-pose with the factory taken from the restored brain
        import copy

        f2 = copy.deepcopy(restored)
        f2.pop("engine_binding", None)

        def pose(b, problem, seed):
            v = T._taught_pose(b, problem, seed)
            v["factory"] = copy.deepcopy(f2)
            return v

        try:
            loop = brain.grower.pose_taught(
                brain,
                gt.tp.PROBLEMS["ii.xor"],
                **{k: v for k, v in pose(brain, gt.tp.PROBLEMS["ii.xor"], SEED).items()},
            )
            print("re-pose with restored factory: ACCEPTED")
        except Exception as ex:
            print("re-pose with restored factory: REFUSED", type(ex).__name__, ex)
