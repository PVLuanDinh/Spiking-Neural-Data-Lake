"""O-16 (A_ii repair prereg, fold 6): stabilize() and learning_step() run ONE composition.

Parity red: twin stacks, one driven by learning_step, one by the live order
(pre_gain -> R-STDP update -> stabilize), must return bit-identical rows AND BCM thetas.
Reachable red: on 7b1d7053 the rows agree but theta differs from step 1 (learning_step
observed the post-consolidation drive), measured 2026-12-04. Disclosed: on these fixtures
the metaplastic gate never leaves 1.0, so a theta split cannot reach the rows here; theta
parity is what this test can see."""

import pytest

from snn_data_lake.plasticity import homeostatic_plasticity_stack as HPS
from snn_data_lake.plasticity.plasticity_rule_stack import PlasticityRuleStack
from snn_data_lake.plasticity.r_stdp import RSTDPNeuron


def _run(path, w0, lr, steps=120, n_in=10, seed=1):
    code, activity, t_post = HPS._drive_code(n_in)
    nr = RSTDPNeuron(
        n_in, lr=lr, a_plus=1.0, a_minus=1.0, tau_plus=8.0, tau_minus=8.0, w0=w0, seed=seed
    )
    upd = HPS._rstdp_update_fn(nr, code, t_post)
    st = PlasticityRuleStack(1, seed=seed)
    w, rows, thetas = list(nr.w), [], []
    for _ in range(steps):
        if path == "learning_step":
            w, _ = st.learning_step(0, w, activity, upd)
        else:
            w = st.stabilize(0, upd(st.pre_gain(0), w), activity)
        rows.append(list(w))
        thetas.append(st.meta_theta()[0])
    return rows, thetas


@pytest.mark.parametrize("w0,lr", [(0.3, 0.1), (2.0, 1.0)])
def test_learning_step_and_live_path_are_one_composition(w0, lr):
    a_rows, a_theta = _run("learning_step", w0, lr)
    b_rows, b_theta = _run("live", w0, lr)
    assert a_rows == b_rows
    assert a_theta == b_theta
