"""E2-PORT (D-344, PREREG e2port fcd576426acd): learned per-connection INPUT delays served by
EpropAudioNet's ONE forward (EpropLIFBase.forward -> input_drive). The serving half of
claude/b2-delays-1106's EpropDelayAudioNet (dmech pin 6449739b9828); the three-factor delay trainer
stays on b2, so every weight-gradient path REFUSES a delayed net instead of silently ignoring D_in
(GO #8473 requirement a).

T1 max_delay=0 is the pre-port forward, bit-exact; T2 a delayed net at D_in = 0 equals it, bit-exact
(b2's own pin, tests/test_eprop_shd_delays.py:91, re-stated here); T3 a hand-derived single-synapse
delay; T4 the RED of T3: the undelayed drive fails T3's check; T5 the trainers refuse; T6 the
brain's loader rebuilds the delayed net.
"""

import pytest
import torch

from snn_data_lake.plasticity.eprop_kernel import _fwd_bwd, _heaviside_no_surrogate, bptt_grads
from snn_data_lake.sensorimotor.eprop_shd import EpropAudioEncoder, EpropAudioNet, eprop_grads

KW = dict(channels=12, num_classes=4, hidden=6, seed=3)


def reference_forward(net, x):
    """EpropLIFBase.forward before the port (int3 265b8193), verbatim, x @ W_in.t() inline."""
    x = net.flatten_frames(x.float())
    b, t = x.shape[0], x.shape[1]
    v = torch.zeros(b, net.hidden)
    z = torch.zeros(b, net.hidden)
    y = torch.zeros(b, net.num_classes)
    logits_sum = torch.zeros(b, net.num_classes)
    latent_sum = torch.zeros(b, net.hidden)
    w_rec_t = (net.W_rec * net.offdiag_mask("cpu")).t()
    w_out_t = net.W_out.t()
    x_proj = x @ net.W_in.t()
    for step in range(t):
        cur = x_proj[:, step] + z @ w_rec_t
        v = net.alpha * v - net.v_th * z + cur
        z = (v >= net.v_th).float()
        y = net.kappa * y + z @ w_out_t
        logits_sum = logits_sum + (y + net.b_out)
        latent_sum = latent_sum + z
    return logits_sum, latent_sum


def spikes(seed, b=3, t=20, c=12):
    return (torch.rand(b, t, c, generator=torch.Generator().manual_seed(seed)) < 0.3).float()


@pytest.mark.parametrize("seed", range(3))
def test_t1_undelayed_forward_is_the_pre_port_forward(seed):
    net = EpropAudioNet(**KW)
    assert net.max_delay == 0 and not hasattr(net, "D_in") and "max_delay" not in net.config()
    x = spikes(seed)
    got, ref = net(x), reference_forward(net, x)
    assert torch.equal(got[0], ref[0]) and torch.equal(got[1], ref[1])


@pytest.mark.parametrize("seed", range(3))
def test_t2_delayed_net_at_zero_delay_equals_undelayed(seed):
    base, net = EpropAudioNet(**KW), EpropAudioNet(**KW, max_delay=25)
    params = ("W_in", "W_rec", "W_out", "b_out")
    assert all(torch.equal(getattr(base, k), getattr(net, k)) for k in params)
    assert torch.equal(net.D_in, torch.zeros(6, 12)) and net.config()["max_delay"] == 25
    x = spikes(seed)
    assert torch.equal(base(x)[0], net(x)[0]) and torch.equal(base(x)[1], net(x)[1])


def lands_only_at(drive, t_hit):
    """drive [1, T, H]: neuron 0 gets 1.0 at t_hit and 0 elsewhere; neurons 1.. silent."""
    want = torch.zeros_like(drive)
    want[0, t_hit, 0] = 1.0
    return torch.equal(drive, want)


def single_synapse_net(d):
    net = EpropAudioNet(channels=3, num_classes=2, hidden=2, seed=0, max_delay=8)
    with torch.no_grad():
        net.W_in.zero_()
        net.W_in[0, 1] = 1.0
        net.D_in[0, 1] = d + 0.3  # rounds to d: the served tap is round(D)
    x = torch.zeros(1, 10, 3)
    x[0, 2, 1] = 1.0  # one spike on channel 1 at t = 2
    return net, x


@pytest.mark.parametrize("d", [0, 1, 3, 7])
def test_t3_one_synapse_spike_arrives_d_steps_later(d):
    net, x = single_synapse_net(d)
    assert lands_only_at(net.input_drive(x), 2 + d)


def test_t4_red_undelayed_drive_fails_t3():
    net, x = single_synapse_net(3)
    # the pre-port drive ignores D_in: the check can fail
    assert not lands_only_at(x @ net.W_in.t(), 2 + 3)


def test_t4b_taps_clamp_to_max_delay():
    net, x = single_synapse_net(0)
    with torch.no_grad():
        net.D_in[0, 1] = 99.0  # > max_delay - 1 = 7 -> served at 7; t = 2 + 7 = 9 < T = 10
    assert lands_only_at(net.input_drive(x), 9)


def test_t5_weight_trainers_refuse_a_delayed_net():
    net = EpropAudioNet(**KW, max_delay=25)
    x, y = spikes(0), torch.tensor([0, 1, 2])
    for call in (
        lambda: eprop_grads(net, x, y),
        lambda: bptt_grads(net, x, y),
        lambda: _fwd_bwd(net, x, y, _heaviside_no_surrogate),
    ):
        with pytest.raises(ValueError, match="delay"):
            call()
    grads, _loss, _rate = eprop_grads(EpropAudioNet(**KW), x, y)  # the undelayed net still trains
    assert set(grads) == {"W_in", "W_rec", "W_out", "b_out"}


def test_t6_brain_loader_rebuilds_the_delayed_net(tmp_path):
    net = EpropAudioNet(**KW, max_delay=25)
    with torch.no_grad():
        net.D_in.copy_(torch.rand(6, 12, generator=torch.Generator().manual_seed(1)) * 24)
    path = tmp_path / "ckpt.pt"
    torch.save({"model": net.state_dict(), "config": net.config()}, path)
    enc = EpropAudioEncoder.load(str(path))
    assert enc.net.max_delay == 25 and torch.equal(enc.net.D_in, net.D_in)
    x = spikes(4)
    assert enc.classify(x) == [int(v) for v in net(x)[0].argmax(1)]
    # the delays change the served answer here
    assert not torch.equal(net(x)[0], EpropAudioNet(**KW)(x)[0])
