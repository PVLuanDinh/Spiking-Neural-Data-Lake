"""Pin the int3 incumbent's L1c-chain fingerprints for D8's T1 (k=1 bit-identity). Run on the UNMODIFIED tree."""

import hashlib

import torch

from snn_data_lake.readout.online_readout import ClosingGate, OnlineReadout, _run


def digest(eng):
    h = hashlib.sha256()
    for t in (eng._model.W, eng._model.b, eng._model.beta, eng._batch_beta):
        h.update(t.detach().cpu().contiguous().numpy().astype("<f4").tobytes())
    h.update(repr([(t, u, round(float(a), 12)) for t, u, a in eng.trajectory]).encode())
    h.update(repr((eng.live_n, eng.live_correct, eng.live_persist)).encode())
    return h.hexdigest()[:16]


torch.set_num_threads(1)
for seed in (0, 1):
    closed = _run(seed, OnlineReadout("delta"), ClosingGate(3))
    open_ = _run(seed, OnlineReadout("delta"))
    print(f"seed {seed} closed {digest(closed)} L={closed._model.n_units}")
    print(f"seed {seed} open   {digest(open_)} L={open_._model.n_units}")
