"""D3's per-tick adaptive threshold, kept off every live path under the P8 amendment.

Null record: specs/022-unified-brain-arc/evidence/d3-per-tick-null-record.md (C4 futility, powered;
re-test PENDING: one run on a pool of >= 2,560 units). Only the D3 runner (docs/handoff/d3/e1_run.py)
and the tests import this module; dormancy_gate carries its "scale-retest" EXEMPT row. The rule is the
measured one, byte for byte (A14 18:18Z / 18:31Z): thr_q = max(1, (S * c_q) // (live << 16)), S = sum
|acc + ext_q| over ALL units (only the divisor counts live units), floor one quantum, no zero-drive hold.
"""

import numpy as np

from snn_data_lake.reservoir.recurrent_pool import KernelLsmPool, _ForwardTwin

#: Read statically by `gates/gradient_claim_gate.py`; never imported by it.
GRADIENT_CLAIM = {
    "_PerTick._adapt_thr_per_tick": (
        "NOT_A_RULE",
        "D3: sets the pool's firing threshold from this tick's summed |drive| (an instantaneous "
        "homeostatic level, no state, no error signal); writes no weight.",
    ),
}


class _PerTick:
    """The per-tick rule on a hosted pool: overrides the host's one threshold point."""

    def __init__(self, *args, thr_c_q, **kwargs):
        if type(thr_c_q) is not int or thr_c_q < 1:
            raise ValueError(f"REFUSED: thr_c_q is a positive int (D3 A5), got {thr_c_q!r}")
        if kwargs.get("thr_ext_c_q") is not None:
            raise ValueError("REFUSED: thr_c_q and thr_ext_c_q are exclusive (D3, A14 18:18Z)")
        self.thr_c_q = thr_c_q
        super().__init__(*args, **kwargs)

    def _thr_rule_on(self):
        return True

    def _set_thr(self, ext_q, charge_q):
        self._adapt_thr_per_tick(charge_q + ext_q)

    def _adapt_thr_per_tick(self, drive_q):
        total = int(np.sum(np.abs(drive_q)))
        live = self.n - len(getattr(self, "_left", ()))
        thr_q = max(1, (total * self.thr_c_q) // (live << 16))
        if thr_q >= 2**24:
            raise ValueError(f"REFUSED: adaptive threshold {thr_q} quanta past the float32 bound")
        self._kt.state.arrays["thr"][:] = np.float32(thr_q / 2**self.frac_bits)

    def host_policy(self):
        return {**super().host_policy(), "thr_c_q": self.thr_c_q}


class PerTickPool(_PerTick, KernelLsmPool):
    pass


class PerTickForwardTwin(_PerTick, _ForwardTwin):
    pass


def per_tick_pool(pool, thr_c_q):
    """The per-tick pool over `pool`'s own network, encoder and host options (carriers reset)."""
    out = PerTickPool(
        pool.pre,
        pool.w,
        pool.config,
        pool.form,
        pool.w_in,
        window=pool.window,
        frac_bits=pool.frac_bits,
        p_parts=pool.p_parts,
        threads=pool.threads,
        thr_c_q=thr_c_q,
    )
    out.reset_carriers()
    return out
