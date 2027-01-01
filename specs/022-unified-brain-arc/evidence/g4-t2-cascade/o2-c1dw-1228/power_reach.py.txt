"""r7 sample size, learner-free: U taken as the first unit that DRAWS a witness (PORT: a kept witness is adopted and
solves), on the 32 exposed reach seeds 10500-10531, then 20,000 resamples of S pairs read by the frozen rule."""

import json
import zlib

import numpy as np

from snn_data_lake.growth.placement import place_labeled
from snn_data_lake.infra.paired_statistic import contrast
from snn_data_lake.instruments import g4_part_d as d
from snn_data_lake.instruments import g4_t2_cascade as x

rec, budget = x.planted_record(), x.BUDGET


def first_hit(units, seed):
    first = len(units)
    grown = place_labeled(
        budget, unit_ids=list(range(first, first + budget)), region="cortex", site=d.SITE, problem_id=d.PROBLEM,
        batch_id=2, seed=seed ^ zlib.crc32(b"g4d/grown"), centre_um=d.CENTRE_UM, density_per_mm2=d.density(rec),
        roles=("E",) * budget,
    )  # fmt: skip
    rng = np.random.default_rng(seed)
    for t, g in enumerate(grown):
        if set(d.draw_afferents(g, units, rec, x.K, rng)) & {0, 1}:
            return t + 1
    return budget + d.BATCH


pairs = []
for seed in range(10500, 10532):
    w = d.planted_world(rec, seed=seed)["units"]
    pairs.append((first_hit(w, seed), first_hit(d.shuffle_positions(w, seed), seed)))
p, rng, out = np.array(pairs), np.random.default_rng(1228), {}
for s in (8, 12, 16):
    met = live = 0
    for _ in range(4000):
        q = p[rng.integers(0, len(p), s)]
        ok = (q[:, 0] <= budget).sum() >= x.MIN_LIVE
        live += ok
        met += (
            ok and bool(contrast("d", [float(v) for v in q[:, 1] - q[:, 0]]).met) if s == 8 else 0
        )
    out[s] = {"p_live": live / 4000, "p_separates": met / 4000 if s == 8 else None}
print(
    json.dumps(
        {
            "pairs": pairs,
            "correct_censored": int((p[:, 0] > budget).sum()),
            "shuffled_censored": int((p[:, 1] > budget).sum()),
            "median": np.median(p, 0).tolist(),
            "S": out,
        }
    )
)
