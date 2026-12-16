"""RED for the landing batch's oracle loss (PR 89, ORACLE-FRESH-BLOCK-PREDATA-1214.md outcome C),
found by the cloud diagnosis thread "Find the seed-change cause of the batch's drop" (2026-12-16,
direction only; the counted comparison stays on the PC).

Mechanism. In the ORACLE_PREVCAT cell the percept is one-hot(previous category), so the substrate
the grower keeps is mostly chosen by the FIRST refit, on 16 rows: NGSNN.fit grows until the train-
RMSE stop (absolute, eps_tol 0.28) fires, and later grow-on-top refits inherit units whose RMSE
over all N x m one-hot elements already sits under 0.28 (it shrinks as m grows: growth-stop-eps-
design-1205.md section 2, "weak form"), so on about half the seeds nothing is ever added. The G3
tie-order fix (bf9ca458, admission ranked by float64 score instead of the float32 `score + 1e12`
bonus that made every passing candidate one rank) picks the best candidate each step, so the first
fit reaches the stop with fewer units: cloud knockouts on 54000-54047 read first-fit units 4.27
(main's tie-break) vs 3.48 (the fix), 22 seeds fewer vs 6 more, on the engine seed; the refit-seed
change (a271c38f4) moved no unit count (3.48 vs 3.50). Landing with BOTH main's tie-break and
main's seed matched main on 41 of 48 seeds.

The red: on a 90 %-deterministic 8-category chain fed as one-hot(previous category) -- the oracle
cell's input shape -- the engine's final held-out accuracy reaches 0.7 on at least 9 of 10 fixture
seeds. Measured (cloud, 3.15t): engine default 3 of 10 (mean 0.61, 4-9 units); with the opt-in
stop_rule="a3" (growth-stop-eps-design-1205.md r3, reviewers A+B) 10 of 10 (mean 0.82, 7-13 units).
"""

import torch

from snn_data_lake.growth.neurogenesis_engine import NeurogenesisSelfImprove

SEEDS = range(10)  # fixture seeds: the chain draw is seed s, the engine seed is 1000 + s
K, TICKS, BAR, NEED = 8, 400, 0.7, 9


def _chain(n, seed):
    g = torch.Generator().manual_seed(seed)
    nxt = torch.randperm(K, generator=g).tolist()
    c = 0
    for _ in range(n):
        yield c
        if torch.rand(1, generator=g).item() < 0.9:
            c = nxt[c]
        else:
            c = int(torch.randint(K, (1,), generator=g))


def _final_acc(seed):
    eng = NeurogenesisSelfImprove(seed=1000 + seed, device="cpu")
    prev = None
    for c in _chain(TICKS, seed):
        f = [0.0] * 64
        if prev is not None:
            f[prev] = 1.0
        eng.observe(f, c)
        eng.tick()
        prev = c
    assert eng.trajectory, "the fixture ran no refit"
    return eng.trajectory[-1][2]


def test_one_hot_chain_keeps_growing_past_the_first_fit():
    accs = [_final_acc(s) for s in SEEDS]
    hit = sum(a >= BAR for a in accs)
    assert hit >= NEED, (
        f"held-out accuracy >= {BAR} on {hit} of 10 seeds: {[round(a, 2) for a in accs]}"
    )
