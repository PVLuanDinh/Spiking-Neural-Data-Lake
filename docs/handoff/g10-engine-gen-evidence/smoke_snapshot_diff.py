import json, os, shutil, subprocess, sys

sys.path.insert(0, "/home/claude/g10e/tests")
from snn_data_lake.instruments import engine_generation as eg
from snn_data_lake.substrate import home as H
import test_engine_generation as T
import test_g9_growth_adapter as g9


def plain(o):
    return json.loads(json.dumps(o, sort_keys=True, default=eg._plain, allow_nan=True))


CHILD = """
import json,sys
from snn_data_lake.engine.brain import make_brain
from snn_data_lake.instruments import engine_generation as eg
b = make_brain(seed=%d, persist=True)
try:
    print("SNAP " + json.dumps({"fault": b._r2_fault, "snap": b.brain._ixn._snapshot()}, sort_keys=True, default=eg._plain, allow_nan=True))
finally:
    b.close()
"""
captured = {}
real_ld = eg.learner_digest


def ld(ixn):
    captured["last"] = plain(ixn._snapshot())
    return real_ld(ixn)


eg.learner_digest = ld
real_fp = eg.fresh_process_read


def fp(copy, seed, timeout=900):
    env = dict(os.environ, NORD_HOME=str(copy), NORD_PERSIST="1")
    out = subprocess.run(
        [sys.executable, "-B", "-X", "gil=0", "-c", CHILD % seed],
        env=env,
        capture_output=True,
        text=True,
    )
    line = [l for l in out.stdout.splitlines() if l.startswith("SNAP ")]
    child = json.loads(line[0][5:])
    print("fresh read, fault", child["fault"])
    a, b = captured["last"], child["snap"]

    def walk(x, y, p):
        if type(x) != type(y):
            print("  TYPE", p, type(x).__name__, type(y).__name__)
            return
        if isinstance(x, dict):
            for k in sorted(set(x) | set(y)):
                if k not in x or k not in y:
                    print("  KEY", p + "/" + str(k), "closed" if k in x else "child")
                    continue
                walk(x[k], y[k], p + "/" + str(k))
        elif isinstance(x, list):
            if len(x) != len(y):
                print("  LEN", p, len(x), len(y))
                return
            n = 0
            for i, (u, v) in enumerate(zip(x, y)):
                if u != v:
                    n += 1
                    if n <= 3:
                        walk(u, v, p + f"[{i}]")
            if n > 3:
                print("  ...", p, n, "items differ")
        elif x != y:
            print("  VAL", p, repr(x)[:150], repr(y)[:150])

    walk(a, b, "")
    return real_fp(copy, seed, timeout)


eg.fresh_process_read = fp
with H.throwaway_home() as root:
    with T._engine(root, "CARRIED") as e:
        e.make_learner()
        adapter = g9._bind(e.brain)
        _, units, rows, ticket = g9._batch(e.brain, adapter)
        adapter.admit(units, rows, ticket)
        e.between(0, e.brain.brain._ixn, None)
