r"""CI-IN's fixed input projection (owner ruling D-741; PREREG-CI-IN-PROJ.r5, frozen sha256 d78d017f...).

A raw sense frame wider than the reservoir's input (SHD: 700 channels; the landed pool takes N_IN = 64) is mapped
by ONE fixed, untrained transform, built only on a brain constructed with a raw percept source; the default brain
never builds one and stays byte-identical. The map, in the frozen order (r3.1 sec. 2):

  x_n = (x - mean) / sd        per channel; a channel whose training sd is 0 maps to 0
  u   = clip(c * max(P x_n, 0), 0, 1)

with P a Gaussian N(0, 1/out) draw (out = N_IN) from a recorded seed (stdlib `random.Random(seed).gauss`), and mean, sd and the scalar c fitted ONCE by the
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
# Pure stdlib on purpose: gates/native_ratchet forbids a new src importer of numpy (owner, 2026-10-17); the
#   map is 700 x 64 multiply-adds per tick, which needs no vector library.
# distinct-from: instruments/prior_drift_harness.py, instruments/attention_schema.py -- fixed random projections
#   inside measurement instruments, never on the brain's percept path and never persisted.

from __future__ import annotations

import hashlib
import math
import random
import sys

SCHEMA = "ci_in.projection.v1"


def _sha(rows):
    """sha256 over every float's exact bits, written as float.hex() (native_ratchet counts struct)."""
    h = hashlib.sha256()
    for row in rows:
        h.update(",".join(v.hex() for v in row).encode("ascii"))
        h.update(b";")
    return h.hexdigest()


def draw(seed, d_in, out):
    """The fixed Gaussian N(0, 1/out) matrix (out rows of d_in) for `seed` -- the one place P is drawn."""
    if int(seed) < 0 or int(d_in) < 1 or int(out) < 1:
        raise ValueError(f"REFUSED: projection seed/width out of range: {seed}, {d_in}, {out}")
    rng, sigma = random.Random(int(seed)), 1.0 / math.sqrt(int(out))
    return [[rng.gauss(0.0, sigma) for _ in range(int(d_in))] for _ in range(int(out))]


def _floats(values, what):
    out = [float(v) for v in values]
    if not all(math.isfinite(v) for v in out):
        raise ValueError(f"REFUSED: {what} holds a non-finite value")
    return out


class InputProjection:
    """A frozen raw-frame -> reservoir-input map. Build with `from_seed` or `from_record`."""

    def __init__(self, seed, weights, mean, sd, c):
        w = [_floats(row, "the projection") for row in weights]
        m, s = _floats(mean, "the mean"), _floats(sd, "the sd")
        if not w or any(len(row) != len(m) for row in w) or len(s) != len(m):
            raise ValueError(f"REFUSED: projection shapes {len(w)}x?, mean {len(m)}, sd {len(s)}")
        if any(v < 0 for v in s) or not (math.isfinite(c) and c > 0):
            raise ValueError(f"REFUSED: negative sd or non-positive c ({c})")
        self.seed, self.weights, self.mean, self.sd, self.c = int(seed), w, m, s, float(c)
        self.d_in, self.out = len(m), len(w)

    @classmethod
    def from_seed(cls, seed, d_in, out, mean, sd, c):
        return cls(seed, draw(seed, d_in, out), mean, sd, c)

    def apply(self, frame):
        """u in [0, 1]^out (a list) for one raw frame of width d_in; refuses any other width or a
        non-finite frame."""
        x = list(frame)
        if len(x) != self.d_in:
            raise ValueError(f"REFUSED: frame width {len(x)}, projection expects {self.d_in}")
        x = _floats(x, "the frame")
        xn = [
            (v - mu) / sd if sd > 0 else 0.0
            for v, mu, sd in zip(x, self.mean, self.sd, strict=True)
        ]
        return [
            min(1.0, self.c * max(0.0, sum(w * v for w, v in zip(row, xn, strict=True))))
            for row in self.weights
        ]

    def record(self):
        """The lake record: enough to rebuild P exactly, and its sha256 to prove it."""
        return {
            "schema": SCHEMA,
            "seed": self.seed,
            "d_in": self.d_in,
            "out": self.out,
            "c": self.c,
            "mean": list(self.mean),
            "sd": list(self.sd),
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
    rng = random.Random(0)
    d_in, out = 700, 64
    mean = [rng.random() for _ in range(d_in)]
    sd = [rng.random() + 0.1 for _ in range(d_in)]
    sd[3] = 0.0  # a dead channel
    p = InputProjection.from_seed(123, d_in, out, mean, sd, 0.1)
    x = [rng.random() * 3 for _ in range(d_in)]
    u = p.apply(x)
    assert len(u) == out and all(0.0 <= v <= 1.0 for v in u), "u must lie in [0, 1]^out"
    x2 = list(x)
    x2[3] += 1e6
    assert p.apply(x2) == u, "a zero-sd channel must map to 0"
    q = InputProjection.from_record(p.record())  # restart: the record rebuilds a byte-identical map
    assert q.apply(x) == u and q.weights == p.weights
    reds = 0
    for bad in (
        dict(p.record(), seed=124),  # a different seed -> different P -> sha mismatch
        dict(p.record(), p_sha256="0" * 64),  # a forged hash
        dict(p.record(), schema="d14.reservoir.v2"),  # a foreign record
    ):
        try:
            InputProjection.from_record(bad)
        except ValueError:
            reds += 1
    for frame in ([0.0] * 64, [float("nan")] * d_in):  # wrong width; non-finite
        try:
            p.apply(frame)
        except ValueError:
            reds += 1
    assert reds == 5, f"planted reds fired {reds} of 5"
    w = [list(row) for row in p.weights]  # a one-ULP change in one float must change the sha256
    w[0][0] = math.nextafter(w[0][0], math.inf)
    assert _sha(w) != _sha(p.weights), "a one-ULP change must change the sha256"
    print(
        f"self-check OK: u in [0,1]^{out}, dead channel inert, restart byte-identical, 5/5 planted reds"
    )
    return 0


if __name__ == "__main__":
    sys.exit(_selfcheck())
