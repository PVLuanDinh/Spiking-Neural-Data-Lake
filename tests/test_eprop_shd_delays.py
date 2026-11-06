"""Learnable synaptic delays trained by a LOCAL three-factor rule (Vassallo & Taherinejad 2026,
arXiv 2601.00668) on SNDL's e-prop audio net. D-304, g5-builder-2.

The task (ported from the retired reasoning/delay_learning.py toy, efdd99a8): two classes with
IDENTICAL per-channel spike counts that differ only in temporal ORDER. One hidden coincidence
neuron; each input alone is sub-threshold; weights and readout are frozen, so only the delays can
change the outcome. Class 1 = ch0 two bins BEFORE ch1; class 0 = ch1 before ch0. Delaying ch0 by 2
bins makes class 1's spikes coincide (fire) and keeps class 0 apart (silent).

REDS: the delay rule switched off (lr 0 = fixed delays, the pre-change learner) stays at chance,
50 %; the delay gradient with its sign flipped (a wrong eligibility) learns the mirror solution,
0 %, i.e. never above chance. Scored by
the final-step readout with kappa 1, i.e. by spike COUNT, which order cannot change without a delay.
"""

import torch

from snn_data_lake.sensorimotor.eprop_shd import EpropAudioNet, eprop_grads
from snn_data_lake.sensorimotor.eprop_shd_delays import (
    EpropDelayAudioNet,
    apply_delay_grads,
    delay_eprop_grads,
    delay_readouts,
)

T, GAP = 20, 2


def _order_task():
    xs, ys = [], []
    for t0 in range(3, 13):
        for cls in (0, 1):
            x = torch.zeros(T, 2)
            a, b = (t0, t0 + GAP) if cls == 1 else (t0 + GAP, t0)
            x[a, 0] = 1.0
            x[b, 1] = 1.0
            xs.append(x)
            ys.append(cls)
    return torch.stack(xs), torch.tensor(ys)


def _coincidence_net():
    # max_delay = GAP + 1: class-0 samples keep pushing ch0's delay UP (more separation is always
    # fine for them), so with a larger range the delay hovers at the GAP + 0.5 rounding boundary; at
    # the clamp the solution is stable. The sign-flipped red still shows the direction comes from
    # the gradient, not from the clamp.
    net = EpropDelayAudioNet(
        channels=2, num_classes=2, hidden=1, alpha=0.1, v_th=1.0, gamma=1.0, damp=0.3,
        kappa=1.0, seed=0, max_delay=GAP + 1, sigma=2.0,
    )
    with torch.no_grad():
        net.W_in.fill_(0.6)  # one input alone: 0.6 < v_th; two coincident: 1.2 >= v_th
        net.W_out.copy_(torch.tensor([[-2.0], [2.0]]))
        net.b_out.zero_()
    return net


def _train(delay_lr, grad_sign, steps=150):
    x, y = _order_task()
    net = _coincidence_net()
    opt = torch.optim.Adam([{"params": [net.D_in], "lr": delay_lr}])  # weights + readout frozen
    for _ in range(steps):
        grads, _, _ = delay_eprop_grads(net, x, y)
        apply_delay_grads(net, {"D_in": grad_sign * grads["D_in"]}, opt)
    _, s_final = delay_readouts(net, x)
    return 100.0 * float((s_final.argmax(1) == y).float().mean()), net.delay_taps()


def test_learned_delays_solve_temporal_order_that_fixed_delays_cannot():
    acc_fixed, _ = _train(delay_lr=0.0, grad_sign=1.0)
    acc_flipped, _ = _train(delay_lr=0.1, grad_sign=-1.0)
    acc_learned, taps = _train(delay_lr=0.1, grad_sign=1.0)
    assert acc_fixed == 50.0, acc_fixed  # RED: the pre-change learner (no delay learning)
    # RED: a sign-flipped eligibility learns BACKWARDS -- it delays ch1 instead, so class 0
    # coincides and class 1 does not: the mirror solution, 0 % (measured), never above chance.
    assert acc_flipped <= 50.0, acc_flipped
    assert acc_learned == 100.0, (acc_learned, taps.tolist())
    assert taps.tolist() == [[GAP, 0]], taps.tolist()  # ch0 delayed by the gap, ch1 undelayed


def test_zero_delays_reproduce_the_base_learner():
    """At D = 0 the delay net IS EpropAudioNet: same forward, same e-prop weight gradients (the
    in-run red: a delay arm's epoch-0 state equals the base's)."""
    g = torch.Generator().manual_seed(1)
    x = (torch.rand(3, 12, 6, generator=g) < 0.3).float()
    y = torch.tensor([0, 2, 1])
    base = EpropAudioNet(channels=6, num_classes=3, hidden=5, seed=4)
    net = EpropDelayAudioNet(channels=6, num_classes=3, hidden=5, seed=4, max_delay=4, sigma=2.0)
    params = ("W_in", "W_rec", "W_out", "b_out")
    assert all(torch.equal(getattr(base, k), getattr(net, k)) for k in params)
    assert torch.equal(base(x)[0], net(x)[0])
    gb, lb, _ = eprop_grads(base, x, y)
    gd, ld, _ = delay_eprop_grads(net, x, y)
    for k in params:
        assert torch.allclose(gb[k], gd[k], rtol=1e-5, atol=1e-6), k
    assert abs(lb - ld) < 1e-5
