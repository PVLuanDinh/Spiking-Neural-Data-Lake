r"""Learnable INPUT synaptic delays for the e-prop audio net, trained by a LOCAL three-factor rule.

Method: Vassallo & Taherinejad 2026, "Three-Factor Delay Learning Rules for Spiking Neural Networks" (arXiv
2601.00668), section III-C/D, re-stated on SNDL's EpropAudioNet (recurrent LIF, soft reset, leaky readout). NOT DCLS,
NOT BPTT, no autograd on the hidden path: the delay gradient is e-prop's factorisation dE/dD = sum_t L_j(t) e_ji(t),
with the SAME learning signal L = err @ W_out that `eprop_grads` broadcasts to the weights.

  forward (binary spikes, integer taps):   I_j(t) = sum_i W_ji x_i(t - d_ji),  d_ji = round(D_ji) in [0, max_delay-1]
  delay eligibility (Gaussian surrogate):  dv_j(t)/dD_ji = W_ji u_i(t - d_ji),
                                           u_i(s) = sum_k (s - t_k)/sigma^2 G_sigma(s - t_k)
                                           (= d/dD of the Gaussian-smoothed spike train x~_i(t - D); paper eq. 11-12,
                                           sign taken for d/dD, not d/dt)
                                           eps_D = alpha eps_D + dv/dD ; ebar_D = kappa ebar_D + psi_j eps_D
  update                                   dD_ji = sum_t L_j(t) ebar_D_ji(t); D clamped to [0, max_delay-1]
The weight eligibility uses the DELAYED input per synapse (eps_in is [B, H, n_in] here, [B, n_in] in eprop_grads);
at D = 0 every quantity reduces to eprop_grads (pinned by tests/test_eprop_shd_delays.py).

P1 constants (constructor arguments; basis stated, none swept):
  max_delay = 25 taps: the paper's limit (250 ms at 10 ms bins). On per-recording stretch frames a tap is 2.3-13.7 ms.
  sigma = 2.0 taps: NOT stated in the paper. Sets how far (about 3 sigma = 6 taps) a spike can pull a delay.
  D init = 0 (no delay): the net equals EpropAudioNet at init, so a delay arm starts as its base (an in-run red).
Disclosed: (a) delays are on W_in only (the paper's SNN placement; recurrent delays are a second change); (b) u uses
spikes up to 3 sigma in the FUTURE of the read bin (the paper's non-causal kernel; fine for whole-sequence batches,
a ring buffer on chip); (c) u is read at the ROUNDED tap, so D moves by sub-tap amounts between rounding steps;
(d) P2: sensorimotor/rsnn_encoder.py serves DCLS (BPTT-trained) delays and the retired reasoning/delay_learning.py
was a stdlib toy; this is the only LOCAL learner of delays on a live net. Merge into eprop_grads if it lands.
"""

import math

import torch
import torch.nn as nn
import torch.nn.functional as F

from snn_data_lake.sensorimotor.eprop_shd import EpropAudioNet

MAX_DELAY = 25
SIGMA = 2.0


class EpropDelayAudioNet(EpropAudioNet):
    def __init__(self, *args, max_delay=MAX_DELAY, sigma=SIGMA, **kwargs):
        super().__init__(*args, **kwargs)  # identical weight init (same generator draws) as EpropAudioNet
        self.max_delay = int(max_delay)
        self.sigma = float(sigma)
        self.D_in = nn.Parameter(torch.zeros(self.hidden, self.n_in))

    def config(self):
        return {**super().config(), "max_delay": self.max_delay, "sigma": self.sigma}

    def delay_taps(self):
        return self.D_in.detach().round().clamp(0, self.max_delay - 1).long()

    @torch.no_grad()
    def forward(self, x):
        s_sum, _, latent = _run(self, x)
        return s_sum, latent


def _pad_front(a, m):
    return F.pad(a, (0, 0, m, 0))  # [B, T, n] -> [B, m + T, n], zeros before t = 0


def _gather(ap, taps, step, m):
    """ap [B, m + T, n] padded series; returns a(t - d_ji) as [B, H, n]."""
    cols = torch.arange(taps.shape[1], device=ap.device).expand_as(taps)
    return ap[:, m + step - taps, cols]


def _delayed_drive(x, w, taps):
    """sum_i W_ji x_i(t - d_ji) for all t at once: [B, T, H]. One matmul per distinct tap value."""
    out = torch.zeros(x.shape[0], x.shape[1], w.shape[0], device=x.device)
    for k in taps.unique().tolist():
        xk = x if k == 0 else F.pad(x, (0, 0, k, 0))[:, : x.shape[1]]
        out = out + xk @ (w * (taps == k)).t()
    return out


def _gauss_deriv_series(x, sigma):
    """u[b, s, c] = sum_s' x[b, s', c] K(s - s'), K(r) = r / sigma^2 * G_sigma(r): d/dD of the Gaussian-smoothed
    spike train read at s = t - D. [B, T, n] -> [B, T, n]."""
    r_max = int(math.ceil(3 * sigma))
    r = torch.arange(-r_max, r_max + 1, dtype=x.dtype, device=x.device)
    k = r / sigma**2 * torch.exp(-(r**2) / (2 * sigma**2)) / (math.sqrt(2 * math.pi) * sigma)
    n = x.shape[2]
    w = k.flip(0).view(1, 1, -1).expand(n, 1, -1)  # conv1d correlates; flip so out[s] = sum x[s'] K(s - s')
    u = F.conv1d(x.transpose(1, 2), w, padding=r_max, groups=n)
    return u.transpose(1, 2)


def _run(net, x):
    """The serving recurrence with delayed input. Returns (S_sum, S_final, latent_sum)."""
    x = net.flatten_frames(x.float())
    b, t = x.shape[0], x.shape[1]
    dev = x.device
    v = torch.zeros(b, net.hidden, device=dev)
    z = torch.zeros(b, net.hidden, device=dev)
    yint = torch.zeros(b, net.num_classes, device=dev)
    s_sum = torch.zeros(b, net.num_classes, device=dev)
    latent = torch.zeros(b, net.hidden, device=dev)
    w_rec_t = (net.W_rec * net.offdiag_mask(dev)).t()
    w_out_t = net.W_out.t()
    drive = _delayed_drive(x, net.W_in, net.delay_taps().to(dev))
    for step in range(t):
        cur = drive[:, step] + z @ w_rec_t
        v = net.alpha * v - net.v_th * z + cur
        z = (v >= net.v_th).float()
        yint = net.kappa * yint + z @ w_out_t
        s_sum = s_sum + (yint + net.b_out)
        latent = latent + z
    return s_sum, yint + net.b_out, latent


@torch.no_grad()
def delay_readouts(net, x):
    """(S_sum, S_final) as shd_frames.readouts, for the delay net (shd_frames.readouts has no delays)."""
    s_sum, s_final, _ = _run(net, x)
    return s_sum, s_final


@torch.no_grad()
def delay_eprop_grads(net, x, y):
    """x [B, T, C], y [B]. Returns (grads, loss, spike_rate); grads has W_in, W_rec, W_out, b_out (as eprop_grads)
    and D_in (the three-factor delay gradient)."""
    x = net.flatten_frames(x.float())
    b, t = x.shape[0], x.shape[1]
    dev = x.device
    h, n_in, k = net.hidden, net.n_in, net.num_classes
    m = net.max_delay
    taps = net.delay_taps().to(dev)
    onehot = F.one_hot(y.long(), k).float().to(dev)
    mask = net.offdiag_mask(dev)
    w_rec = net.W_rec * mask
    drive = _delayed_drive(x, net.W_in, taps)
    xp = _pad_front(x, m)
    up = _pad_front(_gauss_deriv_series(x, net.sigma), m)

    v = torch.zeros(b, h, device=dev)
    z = torch.zeros(b, h, device=dev)
    yint = torch.zeros(b, k, device=dev)
    eps_in = torch.zeros(b, h, n_in, device=dev)  # per SYNAPSE: each synapse sees its own delayed input
    eps_rec = torch.zeros(b, h, device=dev)
    ebar_in = torch.zeros(b, h, n_in, device=dev)
    ebar_rec = torch.zeros(b, h, h, device=dev)
    zbar = torch.zeros(b, h, device=dev)
    dW_in = torch.zeros(h, n_in, device=dev)
    dW_rec = torch.zeros(h, h, device=dev)
    dW_out = torch.zeros(k, h, device=dev)
    db_out = torch.zeros(k, device=dev)
    eps_d = torch.zeros(b, h, n_in, device=dev)  # alpha-filtered dv/dD
    ebar_d = torch.zeros(b, h, n_in, device=dev)
    dD = torch.zeros(h, n_in, device=dev)
    loss_sum = torch.zeros((), device=dev)
    spikes = torch.zeros((), device=dev)

    for step in range(t):
        z_prev = z
        cur = drive[:, step] + z_prev @ w_rec.t()
        v = net.alpha * v - net.v_th * z_prev + cur
        z = (v >= net.v_th).float()
        pj = net.psi(v)
        spikes = spikes + z.mean()
        yint = net.kappa * yint + z @ net.W_out.t()
        logits = yint + net.b_out
        err = torch.softmax(logits, dim=1) - onehot
        loss_sum = loss_sum + F.cross_entropy(logits, y.long(), reduction="sum")

        eps_in = net.alpha * eps_in + _gather(xp, taps, step, m)
        eps_rec = net.alpha * eps_rec + z_prev
        ebar_in = net.kappa * ebar_in + pj.unsqueeze(2) * eps_in
        ebar_rec = net.kappa * ebar_rec + pj.unsqueeze(2) * eps_rec.unsqueeze(1)
        eps_d = net.alpha * eps_d + net.W_in * _gather(up, taps, step, m)  # dv_j/dD_ji = W_ji u_i(t - d_ji)
        ebar_d = net.kappa * ebar_d + pj.unsqueeze(2) * eps_d
        lsig = err @ net.W_out
        dW_in += torch.einsum("bj,bji->ji", lsig, ebar_in)
        dD += torch.einsum("bj,bji->ji", lsig, ebar_d)
        dW_rec += torch.einsum("bj,bjk->jk", lsig, ebar_rec)
        zbar = net.kappa * zbar + z
        dW_out += torch.einsum("bk,bj->kj", err, zbar)
        db_out += err.sum(0)

    grads = {"W_in": dW_in, "W_rec": dW_rec * mask, "W_out": dW_out, "b_out": db_out, "D_in": dD}
    return grads, float(loss_sum.item()) / max(t, 1), float(spikes.item()) / max(t, 1)


def apply_delay_grads(net, grads, opt):
    """eprop_kernel._apply_grads plus D_in: load every given grad, one optimizer step, zero W_rec's diagonal, clamp
    the delays. Delays get their own param group (the paper: weights 1e-4, delays 1e-2). Params absent from `grads`
    keep grad None and are not stepped."""
    opt.zero_grad(set_to_none=True)
    for name, g in grads.items():
        getattr(net, name).grad = g
    opt.step()
    with torch.no_grad():
        net.W_rec.copy_(net.W_rec * net.offdiag_mask(net.W_rec.device))
        net.D_in.clamp_(0.0, net.max_delay - 1)
