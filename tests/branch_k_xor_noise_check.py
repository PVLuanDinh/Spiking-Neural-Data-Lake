"""Branch K r2 sec 13.1 (report-only, dev): are the ii.xor G column differences real or
float noise? Exact dot + 50-digit recompute."""

import sys

sys.path[:0] = ["src", "tests"]
from fractions import Fraction as F  # noqa: E402

import mpmath as mp  # noqa: E402
import numpy as np  # noqa: E402
from test_g9_posed_actor import _bind  # noqa: E402

from snn_data_lake.engine.brain import make_brain  # noqa: E402
from snn_data_lake.growth.capacity_certificate import _eligibility_rows  # noqa: E402
from snn_data_lake.readout.taught_problems import PROBLEMS  # noqa: E402
from snn_data_lake.substrate import home  # noqa: E402

mp.mp.dps = 50
with home.throwaway_home():
    home.require_isolated_home()
    b = make_brain(seed=0, persist=True)
    _bind(b, problem_id="ii.xor", origin="constructed", arm="RSTDP_D")
    L = b._g9_actors["ii.xor"].reader.learner
    a = b._g9_actors["ii.xor"]
    eps = list(next(iter(PROBLEMS["ii.xor"].teach_epochs(0, 1))))
    codes = a.posed_keys([[(t.text, t.role, None) for t in ep] for ep in eps])["keys"]
    print(
        "time types",
        {type(t).__name__ for c in codes for t in c},
        "sample",
        codes[0][:8],
        codes[3][:8],
    )
    print("tau", getattr(L, "tau", None), "t_post", L.t_post)
    P = np.array([[L._psp(L.t_post - t) for t in c] for c in codes])
    E = _eligibility_rows(L, 0, codes)

    # exact dot of float arrays
    def xdot(u, v):
        return sum((F(float(x)) * F(float(y)) for x, y in zip(u, v, strict=False)), F(0))

    for i, j in ((0, 3), (1, 2)):
        d = [float(xdot(E[k], P[i]) - xdot(E[k], P[j])) for k in range(4)]
        print(f"exact-on-floats Gdiff {i}~{j}", d)
    # E vs P relation
    print(
        "E row0 == P row0 ?",
        float(np.abs(E[0] - P[0]).max()),
        "E/P ratio sample",
        (E[0][:5] / np.where(P[0][:5] == 0, 1, P[0][:5])),
    )
    # high precision recompute of psp from the same times, assuming psp = L._psp form
    import inspect

    print(inspect.getsource(type(L)._psp))
    b.close()

# high-precision Gram from integer times (psp = exp(-(t_post - t)/tau), E row == psp row exactly)
with home.throwaway_home():
    home.require_isolated_home()
    b = make_brain(seed=0, persist=True)
    _bind(b, problem_id="ii.xor", origin="constructed", arm="RSTDP_D")
    a = b._g9_actors["ii.xor"]
    eps = list(next(iter(PROBLEMS["ii.xor"].teach_epochs(0, 1))))
    codes = a.posed_keys([[(t.text, t.role, None) for t in ep] for ep in eps])["keys"]
    tp, tau = mp.mpf(256), mp.mpf(8)
    Ph = [[mp.e ** (-(tp - t) / tau) if tp - t > 0 else mp.mpf(0) for t in c] for c in codes]
    Gh = [
        [mp.fsum(x * y for x, y in zip(Ph[k], Ph[j], strict=False)) for j in range(4)]
        for k in range(4)
    ]
    for i, j in ((0, 3), (1, 2)):
        print(f"50-digit Gdiff {i}~{j}", [mp.nstr(Gh[k][i] - Gh[k][j], 12) for k in range(4)])
    # which lines differ and how
    d = [(n, u, v) for n, (u, v) in enumerate(zip(codes[0], codes[3], strict=False)) if u != v]
    print("1~4 differing lines:", len(d), "first", d[:6], "last", d[-3:])
    print("max t in code0", max(codes[0]), "min", min(codes[0]))
    b.close()
