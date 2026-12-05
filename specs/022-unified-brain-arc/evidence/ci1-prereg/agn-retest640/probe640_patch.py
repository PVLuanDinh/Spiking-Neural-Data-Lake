"""TIMING-ONLY patch for agn_probe640.py (AGN 640 re-test r3, s1/s5): the brain's reservoir at n_in = 640, DENSE W_in,
built by make_pool at 9df8384d (PYTHONPATH=D:/AI-project/lanes/res-widen-1203/src). Prints the mean |W_in u| per run.
Never a result."""
import atexit
import os

import numpy as np
from snn_data_lake.engine import brain as _b
from snn_data_lake.instruments.g5_readout_cells import PD_POOL_CONFIG
from snn_data_lake.reservoir.recurrent_pool import make_pool

NIN = int(os.environ.get("PROBE_NIN", "640"))
_orig = _b.make_reservoir
_drive = []


def _wide(seed):
    pool = make_pool("lsm", PD_POOL_CONFIG, _b.reservoir_recording_seed(seed), "carried", window=0, n=256, n_in=NIN)
    percept = pool.percept

    def tapped(u):
        _drive.append(float(np.abs(pool.w_in @ np.asarray(u, np.float64)).mean()))
        return percept(u)

    pool.percept = tapped
    return pool


# the widening's pin, restated: the constructor at n_in = 64 is the default pool
_p64 = make_pool("lsm", PD_POOL_CONFIG, _b.reservoir_recording_seed(1), "carried", window=0, n=256, n_in=64)
assert np.array_equal(_p64.w_in, _orig(1).w_in), "REFUSED: widened constructor differs from make_reservoir at n_in 64"
_b.make_reservoir = _wide
atexit.register(lambda: print(f"PROBE mean|W_in u| = {np.mean(_drive):.5f} over {len(_drive)} frames (n_in {NIN}, dense)"))
