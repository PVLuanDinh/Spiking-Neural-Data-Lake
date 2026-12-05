# distinct-from: growth/neurogenesis_engine.py::NeurogenesisSelfImprove.predict_next -- predicts the pending category from the LAST live percept and caches it for observe; this scores a held-out recording without touching the live chain
# distinct-from: growth/ng_snn.py::NGSNN.predict -- returns per-row decisions; this sums per-bin class scores over a recording (S_sum) and steps the pool per bin
"""CI1's ONE eval path (CI1 PREREG v6, frozen sha256 1ee6d48e...d408; s3.5 K2).

For each of a recording's bins: the frame steps the brain's pool through the SAME route as a wake percept
(Brain._drive_reservoir, counted in the pool's ticks), and the grower's model scores it (its rates @ beta, the
scores `decide` argmaxes). The recording is scored by SUMMING class scores over its bins (S_sum) and taking the
argmax, lowest class on a tie. The grower is never `observe`d, no percept event is journaled and no online
readout is updated, so an eval recording can never become a training pair. Eval is the LAST phase of a task
process (the harness asserts it; the per-task reopen rebuilds the pool cold).
"""

import numpy as np


def grower_input(frame):
    """The tensor the eval route hands the grower's model for one frame: (1, d) float32, the same cast the grower's own
    refit (`torch.tensor(buf_x, float32)`) and predict (`torch.tensor([prev], float32)`) apply to an observed percept."""
    import torch

    return torch.tensor(np.asarray([frame], dtype=np.float32))


def feature_equality(observed, frame):
    """CALIBRATION-EXPECTED 2.16: the grower's stored percept (as `observe` received it), cast as the grower casts it,
    must be BYTE-equal to the eval route's tensor for the same frame, same order and dtype; else R-FEAT."""
    import torch

    wake = torch.tensor([list(observed)], dtype=torch.float32)
    harness = grower_input(frame)
    if (
        wake.dtype != harness.dtype
        or wake.shape != harness.shape
        or wake.numpy().tobytes() != harness.numpy().tobytes()
    ):
        raise ValueError("R-FEAT: the wake-route grower input differs from the eval-route input")
    return True


def score_recording(brain, frames):
    """S_sum (n_classes,) for one recording, or None when the grower has no fitted model yet."""
    import torch

    model = getattr(brain.neuro, "_model", None)
    if model is None or model.W is None or model.beta is None:
        return None
    total = None
    with torch.no_grad():
        for f in frames:
            brain._drive_reservoir(f)
            x = grower_input(f)
            s = (model._rates(x, model.W, model.b) @ model.beta)[0].cpu().numpy().astype(np.float64)
            total = s if total is None else total + s
    return total


def predict_recording(brain, frames):
    """The class argmax of S_sum (lowest on a tie); None without a fitted model."""
    s = score_recording(brain, frames)
    return None if s is None else int(np.argmax(s))


def accuracy(brain, recordings, frames_of, labels, preds=None):
    """{class: accuracy} over `recordings` (a None prediction is a miss), plus 'all'. A `preds` list, when given,
    receives each recording's (true class, predicted class) so the caller can count predictions without a second
    scoring pass (r4 R4.16: unseen-class wins)."""
    hits, seen = {}, {}
    for r in recordings:
        c = int(labels[r])
        seen[c] = seen.get(c, 0) + 1
        p = predict_recording(brain, frames_of(r))
        hits[c] = hits.get(c, 0) + int(p == c)
        if preds is not None:
            preds.append((c, p))
    out = {c: hits[c] / seen[c] for c in sorted(seen)}
    out["all"] = sum(hits.values()) / max(1, sum(seen.values()))
    return out


def main() -> int:
    """No-brain self-check: an unfitted grower scores nothing (None), never a default class."""

    class _Stub:
        neuro = type("_N", (), {"_model": None})()

    assert (
        score_recording(_Stub(), [[0.0] * 700]) is None and predict_recording(_Stub(), []) is None
    )
    print("ci1_eval: an unfitted grower yields None, never a default class")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
