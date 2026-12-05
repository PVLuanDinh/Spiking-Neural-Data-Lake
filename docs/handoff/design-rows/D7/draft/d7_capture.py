"""D7 commit 1: capture byte-identity pins on BASE code (2f5a9c22). Read-only on src."""

import hashlib
import json
import sys

import snn_data_lake
from snn_data_lake.faculties.wholistic_loop import WholisticLoop
from snn_data_lake.sleep.lifelong_consolidation import D, LifelongConsolidator, _make_tasks

print("pkg", snn_data_lake.__file__)
print("torch_loaded_after_imports", "torch" in sys.modules)


def sha(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True).encode()).hexdigest()


def pll_record(seed, mode, decay=0.15):
    tasks = _make_tasks(seed=seed)
    c = LifelongConsolidator(dim=D, budget=6, seed=seed, prune_mode=mode, task_decay=decay)
    accs = []
    for i, t in enumerate(tasks):
        c.learn_task(i, t["train"])
        accs.append([c.accuracy(x["test"]) for x in tasks[: i + 1]])
    rank = sorted(range(c.n_units), key=lambda i: (c.utility[i], i))
    return {"state": c.state_dict(), "accs": accs, "rank": rank}


for mode in ("magnitude", "random"):
    print("PLL", mode, sha([pll_record(s, mode) for s in range(5)]))
print("PLL_state_json_seed0", hashlib.sha256(json.dumps(pll_record(0, "magnitude")["state"]).encode()).hexdigest())
print("PLL_decay016", sha([pll_record(s, "magnitude", 0.16) for s in range(5)]))


def whole(seed):
    w = WholisticLoop(hard=True, seed=seed).run()
    s = WholisticLoop(hard=True, metacog=False, consolidation=False, criticality=True, seed=seed).run()
    return repr(sorted(w.items())) + "|" + repr(sorted(s.items()))


for seed in (0, 1):
    print("WHOLE", seed, hashlib.sha256(whole(seed).encode()).hexdigest())
