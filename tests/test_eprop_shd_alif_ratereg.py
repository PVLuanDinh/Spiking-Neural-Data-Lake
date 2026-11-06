"""D-304 (owner: "Design all of this as well to see if we can boost results"): ALIF + firing-rate regularization in
the SHD e-prop learner. ONE test per mechanism. The reference gradient is an INDEPENDENT reverse-mode autograd rebuild
of the same unrolled ALIF net + the same loss (test-local, so the shared eprop_kernel.bptt_grads reference is untouched).
"""

import torch
import torch.nn.functional as F

from snn_data_lake.plasticity.eprop_kernel import EPROP_BPTT_COSINE_FLOOR, _cosine, _SpikeFn
from snn_data_lake.sensorimotor.eprop_shd import EpropAudioNet, _make_synthetic, eprop_grads

N_CLASSES, T_STEPS, CHANNELS, HIDDEN = 3, 8, 24, 12  # run_smoke's fixture geometry


def _data():
    return _make_synthetic(10, N_CLASSES, T_STEPS, CHANNELS, seed=1)


def _net(**kw):
    return EpropAudioNet(channels=CHANNELS, num_classes=N_CLASSES, hidden=HIDDEN, seed=0, **kw)


def _bptt(net, x, y):
    """Autograd BPTT of sum_t CE + 0.5*c_reg*B*T*sum_j (f_j - f_target)^2 through the ALIF recurrence."""
    x = net.flatten_frames(x.float())
    b, t = x.shape[0], x.shape[1]
    mask = net.offdiag_mask(x.device)
    w_rec = net.W_rec * mask
    v = torch.zeros(b, net.hidden)
    z = torch.zeros(b, net.hidden)
    a = torch.zeros(b, net.hidden)
    yint = torch.zeros(b, net.num_classes)
    loss = torch.zeros(())
    zsum = torch.zeros(net.hidden)
    s_sum = torch.zeros(b, net.num_classes)
    for step in range(t):
        cur = x[:, step] @ net.W_in.t() + z @ w_rec.t()
        v = net.alpha * v - net.v_th * z + cur
        z = _SpikeFn.apply(v - net.v_th * getattr(net, "beta", 0.0) * a, net.v_th, net.gamma, net.damp)
        a = getattr(net, "adapt_decay", 0.0) * a + z
        yint = net.kappa * yint + z @ net.W_out.t()
        logits = yint + net.b_out
        s_sum = s_sum + logits
        loss = loss + F.cross_entropy(logits, y.long(), reduction="sum")
        zsum = zsum + z.sum(0)
    if net.c_reg:
        f = zsum / (b * t)
        loss = loss + 0.5 * net.c_reg * b * t * ((f - net.f_target) ** 2).sum()
    g = torch.autograd.grad(loss, (net.W_in, net.W_rec))
    return {"W_in": g[0], "W_rec": g[1] * mask}, s_sum.detach()


def _hidden(g, net):
    m = net.offdiag_mask("cpu").bool()
    return torch.cat([g["W_in"].reshape(-1), g["W_rec"][m].reshape(-1)])


def test_alif_eprop_tracks_bptt_and_adapts():
    x, y = _data()
    net, net0 = _net(beta=0.5, adapt_decay=0.9), _net()
    ge, _, rate = eprop_grads(net, x, y)
    gb, s_ref = _bptt(net, x, y)
    ge0, _, rate0 = eprop_grads(net0, x, y)
    cos = _cosine(_hidden(ge, net), _hidden(gb, net))
    assert cos > EPROP_BPTT_COSINE_FLOOR, cos  # e-prop with the adaptive eligibility term follows true ALIF BPTT
    assert rate < rate0, (rate, rate0)  # adaptation acts: a raised threshold lowers the spike rate
    assert not torch.equal(ge["W_in"], ge0["W_in"])  # the mechanism reaches the gradient
    s_sum, _, _ = net.readouts(x)
    assert torch.allclose(s_sum, s_ref, atol=1e-4)  # the scorer serves the same ALIF recurrence it trains


def test_rate_reg_term_tracks_bptt():
    x, y = _data()
    net, net0 = _net(c_reg=50.0, f_target=0.0), _net()
    d_e = _hidden(eprop_grads(net, x, y)[0], net) - _hidden(eprop_grads(net0, x, y)[0], net0)
    d_b = _hidden(_bptt(net, x, y)[0], net) - _hidden(_bptt(net0, x, y)[0], net0)
    assert float(d_e.norm()) > 0.0
    cos = _cosine(d_e, d_b)
    assert cos > EPROP_BPTT_COSINE_FLOOR, cos  # the local rate term follows the true rate-loss gradient
