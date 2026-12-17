"""Branch K first read companion (report-only, dev): psp / G column differences of the
ii.xor pairs."""

import sys

sys.path[:0] = ["src", "tests"]
import numpy as np  # noqa: E402
from test_g9_posed_actor import _bind  # noqa: E402

from snn_data_lake.engine.brain import make_brain  # noqa: E402
from snn_data_lake.growth.capacity_certificate import _eligibility_rows  # noqa: E402
from snn_data_lake.readout.taught_problems import PROBLEMS  # noqa: E402
from snn_data_lake.substrate import home  # noqa: E402

with home.throwaway_home():
    home.require_isolated_home()
    b = make_brain(seed=0, persist=True)
    _bind(b, problem_id="ii.xor", origin="constructed", arm="RSTDP_D")
    a = b._g9_actors["ii.xor"]
    L = a.reader.learner
    eps = list(next(iter(PROBLEMS["ii.xor"].teach_epochs(0, 1))))
    codes = a.posed_keys([[(t.text, t.role, None) for t in ep] for ep in eps])["keys"]
    P = np.array([[L._psp(L.t_post - t) for t in c] for c in codes])
    E = _eligibility_rows(L, 0, codes)
    print(
        "psp max|diff| pairs:",
        [[float(np.abs(P[i] - P[j]).max()) for j in range(4)] for i in range(4)],
    )
    print("psp exactly equal 1~4:", bool((P[0] == P[3]).all()), "2~3:", bool((P[1] == P[2]).all()))
    G = E @ P.T
    print("G", G)
    print(
        "codes differ at lines:",
        [
            int(sum(1 for u, v in zip(codes[0], codes[3], strict=False) if u != v)),
            int(sum(1 for u, v in zip(codes[1], codes[2], strict=False) if u != v)),
        ],
    )
    print(
        "G col diff 1~4",
        float(np.abs(G[:, 0] - G[:, 3]).max()),
        "2~3",
        float(np.abs(G[:, 1] - G[:, 2]).max()),
    )
    W0 = np.array([n.w for n in L.neurons])
    base = P @ W0.T
    k1, k2 = L.responses.index("GOAL"), L.responses.index("GREET")
    print("base diff (GOAL-GREET) per item", [float(base[x, k1] - base[x, k2]) for x in range(4)])
    b.close()
