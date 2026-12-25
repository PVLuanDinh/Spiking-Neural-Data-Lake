"""T106 enumeration probe 1: which ProximityIndex knobs move a deterministic counter at window scale?

Counts Victor-Purpura distance calls (build, query) and true disk reads; checks answers equal across
every setting. Deterministic episodes, no RNG, no seed. Counts only, never timings, so a GIL build is
acceptable: run from src/ with  NORD_ALLOW_GIL=1 PYTHONPATH=. python <this file> [N]  (default N=64,
the live window capacity). Asserts: answers identical everywhere; in RAM mode (N <= disk_threshold)
cache_cap changes nothing.
"""
import sys

from snn_data_lake.substrate import proximity_index as P
from snn_data_lake.substrate.lake_recall import encode_episode

SLOTS = ["who", "what", "where", "when", "why"]


def ep(i):
    return {s: f"{s}{(i * (j + 3) + j * j) % (7 + j)}" for j, s in enumerate(SLOTS)}


N = int(sys.argv[1]) if len(sys.argv) > 1 else 64
pats = [encode_episode(ep(i)) for i in range(N)]
cues = [encode_episode({k: v for k, v in ep(i * 5 + 1).items() if k in SLOTS[: 1 + i % 5]}) for i in range(40)]
calls = [0]
_orig = P.ProximityIndex._d


def _counted(self, a, b):
    calls[0] += 1
    return _orig(self, a, b)


P.ProximityIndex._d = _counted
ref, ram = None, {}
for m in [None, 4, 8, 16, 32, 64]:
    for cap, thr in [(256, 4096), (32, 4096), (1024, 0), (32, 0)]:
        calls[0] = 0
        ix = P.ProximityIndex(q=1.0, n_medoids=m, disk_threshold=thr, cache_cap=cap).build(pats)
        b, calls[0] = calls[0], 0
        ans = [ix.nearest_exact(c, k=3)[0] for c in cues]
        row = (b, calls[0], ix._disk_reads)
        ref = ref or ans
        assert ans == ref, "a knob changed an answer"
        if N <= thr:
            assert ram.setdefault(m, row) == row, "cache_cap moved a counter in RAM mode"
        print(f"m={m!s:>4} cap={cap:>5} thr={thr:>5} build_calls={b:>6} query_calls={row[1]:>6} disk_reads={row[2]:>5}")
print("probe 1 OK: answers equal at every setting; cache_cap inert in RAM mode")
