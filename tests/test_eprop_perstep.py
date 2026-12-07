"""CI-IN AGN r1 (frozen sha256 0b24d0d0...8d2c) sec. 1: the per-step learning signal option of the
ONE e-prop step (sensorimotor/eprop_shd.eprop_grads) and of its BPTT reference
(plasticity/eprop_kernel.bptt_grads).

A per-step target y [B, T] (class index per step, -1 = no target at that step) replaces the one
label per recording; a [B] label is unchanged. RED FIRST: written before the option existed."""

import torch

from snn_data_lake.plasticity.eprop_kernel import _cosine, bptt_grads
from snn_data_lake.sensorimotor.eprop_shd import EpropAudioNet, eprop_grads


def _fixture(seed=3, b=4, t=30, c=700, k=21):
    g = torch.Generator().manual_seed(seed)
    x = (torch.rand(b, t, c, generator=g) < 0.05).float()
    y = torch.randint(0, k, (b, t), generator=g)
    return x, y


def _net(k=21, seed=0):
    return EpropAudioNet(channels=700, num_classes=k, hidden=64, seed=seed)


def test_a_constant_per_step_target_equals_the_recording_label():
    x, _ = _fixture()
    net = _net()
    label = torch.tensor([1, 5, 0, 20])
    per_step = label[:, None].expand(-1, x.shape[1])
    for fn in (lambda y: eprop_grads(net, x, y)[0], lambda y: bptt_grads(net, x, y)):
        a, b = fn(label), fn(per_step)
        assert all(torch.equal(a[k], b[k]) for k in a)


def test_no_target_steps_add_no_gradient():
    x, y = _fixture()
    net = _net()
    none = torch.full_like(y, -1)
    for grads in (eprop_grads(net, x, none)[0], bptt_grads(net, x, none)):
        assert all(float(g.abs().max()) == 0.0 for g in grads.values())
    masked = y.clone()
    masked[:, -1] = -1  # the last step's target only
    a = eprop_grads(net, x, masked)[0]
    b = eprop_grads(net, x, y)[0]
    assert not torch.equal(a["W_out"], b["W_out"])


def test_per_step_eprop_tracks_bptt_and_a_wrong_sign_signal_does_not():
    x, y = _fixture()
    net = _net()
    e = eprop_grads(net, x, y)[0]
    t = bptt_grads(net, x, y)
    for key in ("W_in", "W_rec"):
        assert _cosine(e[key], t[key]) > 0.5, key
        assert _cosine(-e[key], t[key]) < 0.0, key


def test_a_shape_mismatched_target_is_refused():
    x, y = _fixture()
    net = _net()
    for fn in (eprop_grads, bptt_grads):
        try:
            fn(net, x, y[:, :-1])
            raise AssertionError("a [B, T-1] target was accepted")
        except ValueError as err:
            assert "REFUSED" in str(err)
