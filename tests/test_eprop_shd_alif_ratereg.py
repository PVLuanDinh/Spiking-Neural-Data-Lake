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


@torch.no_grad()
def _eprop_alif_without_eps_a(net, x, y):
    """Test-local NEUTERED rule: the ALIF forward and psi(v - beff*a), but eligibility e = psi*eps_v -- the Bellec
    adaptive term eps_a dropped. Hidden grads only. The control the ALIF test compares e-prop against."""
    x = net.flatten_frames(x.float())
    b, t = x.shape[0], x.shape[1]
    h, n_in, k = net.hidden, net.n_in, net.num_classes
    onehot = F.one_hot(y.long(), k).float()
    w_rec = net.W_rec * net.offdiag_mask("cpu")
    beff = net.v_th * net.beta
    v, z, a = torch.zeros(b, h), torch.zeros(b, h), torch.zeros(b, h)
    yint = torch.zeros(b, k)
    eps_in, eps_rec = torch.zeros(b, n_in), torch.zeros(b, h)
    ebar_in, ebar_rec = torch.zeros(b, h, n_in), torch.zeros(b, h, h)
    d_in, d_rec = torch.zeros(h, n_in), torch.zeros(h, h)
    for step in range(t):
        z_prev, xt = z, x[:, step]
        v = net.alpha * v - net.v_th * z_prev + xt @ net.W_in.t() + z_prev @ w_rec.t()
        vs = v - beff * a
        z = (vs >= net.v_th).float()
        pj = net.psi(vs)
        a = net.adapt_decay * a + z
        yint = net.kappa * yint + z @ net.W_out.t()
        lsig = (torch.softmax(yint + net.b_out, dim=1) - onehot) @ net.W_out
        eps_in = net.alpha * eps_in + xt
        eps_rec = net.alpha * eps_rec + z_prev
        ebar_in = net.kappa * ebar_in + pj.unsqueeze(2) * eps_in.unsqueeze(1)
        ebar_rec = net.kappa * ebar_rec + pj.unsqueeze(2) * eps_rec.unsqueeze(1)
        d_in += torch.einsum("bj,bji->ji", lsig, ebar_in)
        d_rec += torch.einsum("bj,bjk->jk", lsig, ebar_rec)
    return {"W_in": d_in, "W_rec": d_rec * net.offdiag_mask("cpu")}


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
    # The Bellec eps_a term itself, isolated (as the rate-reg test isolates its term): vs the test-local rule without it,
    # it must point TOWARD true BPTT and remove >= 5 % of the residual. Dropping eps_a leaves only float noise vs this
    # rule, so the residual-ratio assert catches it (ratio ~1); the norm assert guards the exactly-zero case only.
    # Fixture = the commit-2 fixture (T 8, beta 0.5, rho 0.9), kept, not searched: over the whole probed grid
    # T {8,32,64} x beta {0.5,1,2} x rho {0.9,0.97} the term's cos ranged +0.984..+0.9997 and the residual ratio
    # 0.07..0.66; this fixture is the grid's WEAKEST cell (cos +0.985, ratio 0.660), so no cell was cherry-picked.
    # The test-local neutered rule matched the eps_a-dropped mutant (allclose rtol 1e-5) in 16/18 cells; the 2 misses
    # (T32 b2 r.97, T64 b2 r.9) are float-tolerance only at the largest drives, off this fixture.
    hf, hb, hn = _hidden(ge, net), _hidden(gb, net), _hidden(_eprop_alif_without_eps_a(net, x, y), net)
    assert float((hf - hn).norm()) > 0.0, "Bellec eps_a term has no effect on the e-prop gradient"
    cos_term = _cosine(hf - hn, hb - hn)
    assert cos_term > EPROP_BPTT_COSINE_FLOOR, cos_term
    resid_ratio = float((hb - hf).norm() / (hb - hn).norm())
    assert resid_ratio <= 0.95, resid_ratio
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
