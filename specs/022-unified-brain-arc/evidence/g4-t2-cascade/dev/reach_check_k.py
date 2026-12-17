# learner-free: first admission whose K draws (argv 3), planted-only, is witness 0 or 1, CORRECT vs SHUFFLED
import sys
import zlib

import numpy as np

from snn_data_lake.growth.placement import place_labeled
from snn_data_lake.instruments import g4_part_d as d
from snn_data_lake.instruments import g4_t2_cascade as x

dens = float(sys.argv[1])
sig = float(sys.argv[2])
k = int(sys.argv[3])
seeds = range(10500, 10532)
rec = x.planted_record(sigma_um=sig, density_per_mm2=dens)


def first_hit(units, seed, budget=64):
    first = len(units)
    grown = place_labeled(
        budget,
        unit_ids=list(range(first, first + budget)),
        region="cortex",
        site=d.SITE,
        problem_id=d.PROBLEM,
        batch_id=2,
        seed=seed ^ zlib.crc32(b"g4d/grown"),
        centre_um=d.CENTRE_UM,
        density_per_mm2=dens,
        roles=("E",) * budget,
    )
    rng = np.random.default_rng(seed)
    for t, g in enumerate(grown):
        if set(d.draw_afferents(g, units, rec, k, rng)) & {0, 1}:
            return t + 1
    return budget + 1


c, s = [], []
for seed in seeds:
    w = d.planted_world(rec, seed=seed)["units"]
    c.append(first_hit(w, seed))
    s.append(first_hit(d.shuffle_positions(w, seed), seed))
print(
    dens,
    sig,
    "K",
    k,
    "N",
    d.sheet_size(rec),
    "correct median",
    np.median(c),
    "censored",
    sum(v == 65 for v in c),
    "| shuffled median",
    np.median(s),
    "censored",
    sum(v == 65 for v in s),
)
