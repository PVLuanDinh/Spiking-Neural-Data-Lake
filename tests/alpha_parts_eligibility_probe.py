"""Why-look companion (report-only, dev): eligibility rows of the ii.xor items on the posed keys."""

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
    r = a.posed_keys([[(t.text, t.role, None) for t in ep] for ep in eps])
    codes = r["keys"]
    k = L.responses.index("GOAL")
    E = _eligibility_rows(L, k, codes)
    print("t_post", L.t_post, "n_in", L.n_in)
    for x, ep in enumerate(eps):
        print(
            ep[-1].text,
            ep[-1].label,
            "E sum",
            float(E[x].sum()),
            "nonzero",
            int((E[x] > 1e-12).sum()),
            "max",
            float(E[x].max()),
        )
    print(
        "pairwise max |Ex-Ey|",
        [[round(float(np.abs(E[i] - E[j]).max()), 6) for j in range(4)] for i in range(4)],
    )
    b.close()
