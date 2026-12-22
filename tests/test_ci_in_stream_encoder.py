"""CI-IN ENC port, step 1 (RESULT-CI-IN-PROJ-1202: ENC replaces PROJ): stream the frozen encoder.

`EpropAudioEncoder.step_frame` must reproduce, frame by frame and bit for bit, the trace the
confirmatory harness measured (per-step drive, state reset at the recording start), and
`reset_stream` must restart it.
"""

import numpy as np
import torch

from snn_data_lake.sensorimotor.eprop_shd import EpropAudioEncoder, EpropAudioNet


def _harness_zbar(net, x):
    # the confirmatory harness's forward (pilot/conf_enc.py::_zbar_batch), for one recording
    with torch.no_grad():
        xt = net.flatten_frames(torch.as_tensor(x, dtype=torch.float32)[None])
        h = net.hidden
        w_rec = net.W_rec * net.offdiag_mask(xt.device)
        v = z = zbar = torch.zeros(1, h)
        out = []
        for step in range(xt.shape[1]):
            cur = xt[:, step] @ net.W_in.t() + z @ w_rec.t()
            v = net.alpha * v - net.v_th * z + cur
            z = (v >= net.v_th).float()
            zbar = net.kappa * zbar + z
            out.append(zbar[0].tolist())
    return out


def _recording(seed):
    return np.random.default_rng(seed).normal(0.0, 1.0, (40, 700))


def test_streaming_equals_the_measured_trace_bit_for_bit():
    enc = EpropAudioEncoder(EpropAudioNet(channels=700, num_classes=2, hidden=64, seed=3))
    x = _recording(0)
    assert [enc.step_frame(f) for f in x] == _harness_zbar(enc.net, x)


def test_reset_stream_restarts_the_recording():
    enc = EpropAudioEncoder(EpropAudioNet(channels=700, num_classes=2, hidden=64, seed=3))
    a = [enc.step_frame(f) for f in _recording(0)]
    enc.reset_stream()
    assert [enc.step_frame(f) for f in _recording(0)] == a
    # the planted red: without the reset, the carried state changes the second pass
    b = [enc.step_frame(f) for f in _recording(0)]
    assert b != a


def test_a_wrong_width_frame_is_refused():
    enc = EpropAudioEncoder(EpropAudioNet(channels=700, num_classes=2, hidden=64, seed=3))
    try:
        enc.step_frame([0.0] * 64)
    except ValueError:
        return
    raise AssertionError("a 64-wide frame reached a 700-input encoder")
