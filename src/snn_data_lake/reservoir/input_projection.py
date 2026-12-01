r"""CI-IN's fixed input projection (owner ruling D-741; PREREG-CI-IN-PROJ.r5, frozen sha256 d78d017f...).

A raw sense frame wider than the reservoir's input (SHD: 700 channels; the landed pool takes N_IN = 64) is mapped
by ONE fixed, untrained transform, built only on a brain constructed with a raw percept source; the default brain
never builds one and stays byte-identical. The map, in the frozen order (r3.1 sec. 2):

  x_n = (x - mean) / sd        per channel; a channel whose training sd is 0 maps to 0
  u   = clip(c * max(P x_n, 0), 0, 1)

with P a Gaussian N(0, 1/out) draw (out = N_IN) from a recorded seed, and mean, sd and the scalar c fitted ONCE by the
caller on its training set and then frozen. Every entry of u lies in [0, 1], the range the TUNED pool was tuned on.

Persistence (P4b): `record()` is the lake record -- seed, widths, c, the normaliser, and the sha256 of P's float64
bytes; `from_record()` rebuilds P from the seed and REFUSES a record whose rebuilt P does not hash to the recorded
sha256 (a CRC would not do: R-IN commit-2 red (b) plants equal-CRC, different-byte matrices), whose schema is foreign,
or whose arrays are malformed. Nothing is fitted here: no learning rule, no gradient, no class information.

  PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.reservoir.input_projection   # self-check (planted reds)
"""

# distinct-from: reservoir/recurrent_pool.py -- w_in / transported_encoder / fresh_encoder are the POOL'S OWN
#   n x N_IN input weights; this sits in FRONT of them and maps a raw frame down to N_IN.
# distinct-from: sensorimotor/multimodal_encoder.py -- averages each band into an intensity histogram (channel
#   identity lost); this keeps every channel in a fixed linear mix.
# distinct-from: instruments/prior_drift_harness.py, instruments/attention_schema.py -- fixed random projections
#   inside measurement instruments, never on the brain's percept path and never persisted.

from __future__ import annotations

import hashlib
import sys

import numpy as np

SCHEMA = "ci_in.projection.v1"


def _sha(a):
    return hashlib.sha256(np.ascontiguousarray(a, dtype="<f8").tobytes()).hexdigest()


def draw(seed, d_in, out):
    """The fixed Gaussian N(0, 1/out) matrix (out x d_in) for `seed` -- the one place P is drawn."""
    if int(seed) < 0 or int(d_in) < 1 or int(out) < 1:
        raise ValueError(f"REFUSED: projection seed/width out of range: {seed}, {d_in}, {out}")
    rng = np.random.default_rng(int(seed))
    return rng.normal(0.0, 1.0 / np.sqrt(int(out)), size=(int(out), int(d_in)))


class InputProjection:
    """A frozen raw-frame -> reservoir-input map. Build with `from_seed` or `from_record`."""

    def __init__(self, seed, weights, mean, sd, c):
        w = np.asarray(weights, dtype=np.float64)
        m = np.asarray(mean, dtype=np.float64)
        s = np.asarray(sd, dtype=np.float64)
        if w.ndim != 2 or m.shape != (w.shape[1],) or s.shape != (w.shape[1],):
            raise ValueError(
                f"REFUSED: projection shapes P {w.shape}, mean {m.shape}, sd {s.shape}"
            )
        if not (np.all(np.isfinite(w)) and np.all(np.isfinite(m)) and np.all(np.isfinite(s))):
            raise ValueError("REFUSED: projection holds a non-finite value")
        if np.any(s < 0) or not (np.isfinite(c) and c > 0):
            raise ValueError(f"REFUSED: negative sd or non-positive c ({c})")
        self.seed, self.weights, self.mean, self.sd, self.c = int(seed), w, m, s, float(c)
        self.d_in, self.out = w.shape[1], w.shape[0]

    @classmethod
    def from_seed(cls, seed, d_in, out, mean, sd, c):
        return cls(seed, draw(seed, d_in, out), mean, sd, c)

    def apply(self, frame):
        """u in [0, 1]^out for one raw frame of width d_in; refuses any other width or a non-finite frame."""
        x = np.asarray(frame, dtype=np.float64)
        if x.shape != (self.d_in,):
            raise ValueError(f"REFUSED: frame width {x.shape}, projection expects ({self.d_in},)")
        if not np.all(np.isfinite(x)):
            raise ValueError("REFUSED: frame holds a non-finite value")
        xn = np.zeros(self.d_in)
        nz = self.sd > 0
        xn[nz] = (x[nz] - self.mean[nz]) / self.sd[nz]
        return np.clip(self.c * np.maximum(self.weights @ xn, 0.0), 0.0, 1.0)

    def record(self):
        """The lake record: enough to rebuild P exactly, and its sha256 to prove it."""
        return {
            "schema": SCHEMA,
            "seed": self.seed,
            "d_in": self.d_in,
            "out": self.out,
            "c": self.c,
            "mean": self.mean.tolist(),
            "sd": self.sd.tolist(),
            "p_sha256": _sha(self.weights),
        }

    @classmethod
    def from_record(cls, rec):
        """Rebuild from `record()`; ValueError("REFUSED: ...") on a foreign schema, a malformed record, or a
        rebuilt P whose sha256 differs from the recorded one. Nothing is returned on a refusal."""
        try:
            if rec.get("schema") != SCHEMA:
                raise ValueError(f"foreign schema {rec.get('schema')!r}")
            proj = cls.from_seed(
                rec["seed"], rec["d_in"], rec["out"], rec["mean"], rec["sd"], rec["c"]
            )
        except (KeyError, TypeError, AttributeError, ValueError) as exc:
            raise ValueError(f"REFUSED: projection record unreadable: {exc}") from None
        if _sha(proj.weights) != rec["p_sha256"]:
            raise ValueError("REFUSED: rebuilt projection does not match its recorded sha256")
        return proj


def _selfcheck():
    rng = np.random.default_rng(0)
    d_in, out = 700, 64
    mean, sd = rng.random(d_in), rng.random(d_in) + 0.1
    sd[3] = 0.0  # a dead channel
    p = InputProjection.from_seed(123, d_in, out, mean, sd, 0.1)
    x = rng.random(d_in) * 3
    u = p.apply(x)
    assert u.shape == (out,) and np.all(u >= 0) and np.all(u <= 1), "u must lie in [0, 1]^out"
    # the dead channel contributes nothing: changing it leaves u unchanged
    x2 = x.copy()
    x2[3] += 1e6
    assert np.array_equal(p.apply(x2), u), "a zero-sd channel must map to 0"
    # restart: the record rebuilds a byte-identical projection
    q = InputProjection.from_record(p.record())
    assert np.array_equal(q.apply(x), u) and np.array_equal(q.weights, p.weights)
    # planted reds
    reds = 0
    bad = dict(p.record(), seed=124)  # a different seed -> different P -> sha mismatch
    try:
        InputProjection.from_record(bad)
    except ValueError:
        reds += 1
    bad = dict(p.record(), p_sha256="0" * 64)  # a forged hash
    try:
        InputProjection.from_record(bad)
    except ValueError:
        reds += 1
    bad = dict(p.record(), schema="d14.reservoir.v2")  # a foreign record
    try:
        InputProjection.from_record(bad)
    except ValueError:
        reds += 1
    for frame in (np.zeros(64), np.full(d_in, np.nan)):  # wrong width; non-finite
        try:
            p.apply(frame)
        except ValueError:
            reds += 1
    assert reds == 5, f"planted reds fired {reds} of 5"
    # sha catches a byte change a weaker checksum is not built to catch: flip one float's last bit
    w = p.weights.copy()
    w.view(np.uint64)[0, 0] ^= 1
    assert _sha(w) != _sha(p.weights), "a one-bit change must change the sha256"
    print(
        f"self-check OK: u in [0,1]^{out}, dead channel inert, restart byte-identical, 5/5 planted reds"
    )
    return 0


if __name__ == "__main__":
    sys.exit(_selfcheck())
