"""D3 #9001 OPEN item: do the t0 brains (tests/test_grower.py::test_brain_five_arm_matches_t0) exercise
KernelLsmPool's adaptive threshold at all? Counting wrappers on KernelLsmPool.__init__ and every
_adapt_thr definition in recurrent_pool (behaviour unchanged: each wrapper calls the original), then the
t0 test in-process, then a KNOWN POSITIVE (g5_readout_cells.pd_pool + pool_features) that must move the
counters. A zero from the t0 run counts only if the known positive is non-zero afterwards.
Run from the D3 worktree with PYTHONPATH=<worktree>/src and the five SNN_* asset env vars."""

import sys

import pytest

from snn_data_lake.reservoir import recurrent_pool as rp

COUNT = {"init": 0, "adapt": 0}
PATCHED = []


def _wrap_init(orig):
    def init(self, *a, **k):
        COUNT["init"] += 1
        return orig(self, *a, **k)

    return init


def _wrap_adapt(orig):
    def adapt(self, *a, **k):
        COUNT["adapt"] += 1
        return orig(self, *a, **k)

    return adapt


rp.KernelLsmPool.__init__ = _wrap_init(rp.KernelLsmPool.__init__)

# D-401 addendum: in-process construction witness. make_brain() returns Brain(**kwargs), so a counter on
# Brain.__init__ proves the t0 brains are built in THIS process (a 0 here makes any t0 zero VOID).
from snn_data_lake.engine import brain as _brain_mod  # noqa: E402

COUNT["brain"] = 0
_orig_brain_init = _brain_mod.Brain.__init__


def _brain_init(self, *a, **k):
    COUNT["brain"] += 1
    return _orig_brain_init(self, *a, **k)


_brain_mod.Brain.__init__ = _brain_init
for name in dir(rp):
    obj = getattr(rp, name)
    if isinstance(obj, type) and issubclass(obj, rp.KernelLsmPool) and "_adapt_thr" in vars(obj):
        obj._adapt_thr = _wrap_adapt(vars(obj)["_adapt_thr"])
        PATCHED.append(name)
print("patched _adapt_thr on:", PATCHED, flush=True)

rc = pytest.main(["tests/test_grower.py::test_brain_five_arm_matches_t0", "-q", "-p", "no:cacheprovider"])
t0 = dict(COUNT)
print(f"T0 RUN rc={int(rc)} Brain.__init__={t0['brain']} KernelLsmPool.__init__={t0['init']} "
      f"_adapt_thr={t0['adapt']}", flush=True)

from snn_data_lake.instruments import g5_readout_cells as g5  # noqa: E402

pool = g5.pd_pool(0, "carry")
g5.pool_features(pool, "known positive")
kp = {k: COUNT[k] - t0[k] for k in COUNT}
print(f"KNOWN POSITIVE pd_pool+pool_features: __init__ +{kp['init']} _adapt_thr +{kp['adapt']}", flush=True)
ok = kp["init"] > 0 and kp["adapt"] > 0
if not ok:
    verdict = "VOID: known positive did not move the counter"
elif t0["adapt"] > 0:
    verdict = "t0 reach = YES (real no-regression check on the pool path)"
elif t0["init"] > 0:
    verdict = "t0 reach = NONE (pools built in-process, never stepped)"
elif t0["brain"] > 0:
    verdict = "t0 reach = NONE (brains built in-process, no pool built)"
else:
    ok = False
    verdict = "VOID: no in-process Brain construction witnessed in t0 phase"
print("VERDICT:", verdict, flush=True)
sys.exit(0 if ok and int(rc) == 0 else 1)
