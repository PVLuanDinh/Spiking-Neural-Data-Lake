"""D3's two pool-level threshold rules, kept off every live path under the P8 amendment.

The ext-only twin (`ExtOnlyPool`, A14 19:01Z: NOT ADOPTED, constant 1.0 stays; its code moved here
off the live pool) sets thr_q = max(1, (S * c_q) // (live << 16)), S = sum |ext_q| over live units,
holding the threshold on a zero-drive tick. The per-tick rule follows.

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
    "_ExtOnly._adapt_thr": (
        "NOT_A_RULE",
        "D3 twin: sets the pool's firing threshold from this tick's summed |external drive| (an "
        "instantaneous input-gain normalisation, no state, no error signal); writes no weight.",
    ),
    "_PerTick._adapt_thr_per_tick": (
        "NOT_A_RULE",
        "D3: sets the pool's firing threshold from this tick's summed |drive| (an instantaneous "
        "homeostatic level, no state, no error signal); writes no weight.",
    ),
}


class _ExtOnly:
    """The ext-only twin's rule on a hosted pool (moved off KernelLsmPool, A14 19:01Z)."""

    def __init__(self, *args, thr_ext_c_q, **kwargs):
        if type(thr_ext_c_q) is not int or thr_ext_c_q < 1:
            raise ValueError(f"REFUSED: thr_ext_c_q is a positive int (D3 A5), got {thr_ext_c_q!r}")
        self.thr_ext_c_q = thr_ext_c_q
        super().__init__(*args, **kwargs)

    def _thr_rule_on(self):
        return True

    def _set_thr(self, ext_q, charge_q):
        self._adapt_thr(ext_q)

    def _adapt_thr(self, ext_q):
        """S = sum |ext_q| over live units (a left unit neither adds drive nor counts in the
        divisor) as one Python int; thr_q = max(1, (S * c_q) // (live << 16)). A zero-drive tick
        keeps the threshold as it stands (on a fresh pool, the host's constant). REFUSED at
        thr_q >= 2**24, the float32 exact-integer bound."""
        left = getattr(self, "_left", ())
        if left:
            ext_q = np.delete(ext_q, sorted(left))
        total = int(np.sum(np.abs(ext_q)))
        if total == 0:
            return
        thr_q = max(1, (total * self.thr_ext_c_q) // ((self.n - len(left)) << 16))
        if thr_q >= 2**24:
            raise ValueError(f"REFUSED: adaptive threshold {thr_q} quanta past the float32 bound")
        self._kt.state.arrays["thr"][:] = np.float32(thr_q / 2**self.frac_bits)

    def host_policy(self):
        return {**super().host_policy(), "thr_ext_c_q": self.thr_ext_c_q}


class ExtOnlyPool(_ExtOnly, KernelLsmPool):
    pass


class ExtOnlyForwardTwin(_ExtOnly, _ForwardTwin):
    pass


def ext_only_pool(pool, thr_ext_c_q):
    """The twin over `pool`'s own network, encoder and host options (carriers reset)."""
    out = ExtOnlyPool(
        pool.pre,
        pool.w,
        pool.config,
        pool.form,
        pool.w_in,
        window=pool.window,
        frac_bits=pool.frac_bits,
        p_parts=pool.p_parts,
        threads=pool.threads,
        thr_ext_c_q=thr_ext_c_q,
    )
    out.reset_carriers()
    return out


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


def main():
    """run_selfchecks: both off-path rules move the threshold, the twin holds on a zero-drive tick,
    the per-tick rule refuses the twin's key, and the live pool refuses both rules' keys."""
    from snn_data_lake.reservoir import recurrent_pool as rp

    cfg = {"k": 8, "w": 0.25, "lambda": 0.9, "g": 4, "T_in": 1}
    base = rp.make_pool("lsm", cfg, rp.DEV_SEED, "carried", window=0)
    rng = np.random.default_rng(7)
    u = rp.drive(rp.w_in(rp.DEV_SEED), rng.random(rp.N_IN))
    const = np.float32(rp.LSM_THRESH)
    twin, tick = ext_only_pool(base, 99416), per_tick_pool(base, 98484)
    for pool in (twin, tick):
        pool.step(u)
        assert not np.all(pool._kt.state.arrays["thr"] == const), type(pool).__name__
    held = twin._kt.state.arrays["thr"].copy()
    twin.step(np.zeros(twin.n))
    assert np.array_equal(twin._kt.state.arrays["thr"], held), "twin must hold on a zero-drive tick"
    live = lambda **k: rp.make_pool("lsm", cfg, rp.DEV_SEED, "carried", window=0, **k)  # noqa: E731
    both = lambda **k: PerTickPool(base.pre, base.w, base.config, base.form, base.w_in, thr_c_q=98484, **k)  # noqa: E731
    for make, kw in ((both, {"thr_ext_c_q": 1}), (live, {"thr_ext_c_q": 1}), (live, {"thr_c_q": 1})):
        try:
            make(**kw)
        except (TypeError, ValueError):
            continue
        raise AssertionError(f"red did not fire: {kw}")
    assert not base._thr_rule_on() and twin._thr_rule_on() and tick._thr_rule_on()
    print("self-check OK: d3 off-path threshold rules move thr, twin zero-hold, key refusals on both pools")


if __name__ == "__main__":
    main()
