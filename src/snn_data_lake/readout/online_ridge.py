"""T131 readout encoding row: the online ridge read ("event.v3/vrls160") for posed actors, a SUBCLASS of the incumbent.

Design: docs/handoff/readout-encoding/ONLINE-RIDGE-READ-R1-DESIGN-1221.md (r1, folded after lens C+D round 1). The
rule is r0's judged one (ONLINE-RIDGE-READ-DESIGN-R0-1221.md, frozen at 503bac424, MET on the fresh fixtures
261019-261034): the pool's membrane v, standardized by a running mean and sd over the teach percepts (Welford, each
percept counted first, population sd), read by recursive least squares toward one-hot label targets, no bias
line and no forgetting. The start is P = I/160 since 2026-12-26 (VRLS160-DESIGN-1226.md; r0 and r1 started at P = I,
under the code name event.v3/vrls). Answers are over the labels taught at least once; ties (within 1e-9 of the largest
term sum, r0's first_max) go to the lowest label index.

Exactness. Every array step is an elementwise IEEE operation and every dot product is `math.fsum` of elementwise
products, so the bits of P, W and every score do not depend on the BLAS build, the thread count or the CPU. Nothing
here calls @, dot, einsum, matmul or numpy.linalg (a red parses this file for them).

Selected per posed actor by the bind factory's `reader_code` marker (posed_problem.READER_CODE_VRLS); every other
learner stays the incumbent. Refused on the live home (READER_CODE_LIVE) until a live default is ruled (Luan's).

  PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.readout.online_ridge
"""

import copy
import math

import numpy as np

from snn_data_lake.readout.block_rank import append_zero_lines
from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner

#: Read statically by `gates/gradient_claim_gate.py`; never imported by it.
GRADIENT_CLAIM = {
    "VrlsLearner.interact": (
        "DIRECT_SOLVE",
        "T131 vrls r1: recursive least squares, the exact online solve of the ridge normal equations "
        "(regulariser 160, no bias, no forgetting) over running-standardized pool membranes, one teach per call. "
        "No error is propagated through any network and no pool weight is touched; P and W are the solve's own "
        "state, updated by the Sherman-Morrison identity (the disposition of growth/feed_readout.py::e1_fit, "
        "online instead of batch)",
    ),
    "VrlsLearner.widen": (
        "NOT_A_RULE",
        "Structural widening (R2): appends k lines in their start state (zero weight, zero mean and m2, P0 on "
        "the diagonal); no error, gradient or activity is read and no existing term changes",
    ),
    "main": (
        "DIRECT_SOLVE",
        "the self-check's independent plain-numpy RLS (the frozen gate's form), the same solve as "
        "VrlsLearner.interact, run beside it only to check it; it updates no learner",
    ),
}

#: the code rule a posed line stamp records for this reader (the incumbent's is posed_problem.RANK_RULE)
CODE_RULE = "event.v3/vrls160"
#: the start of P, a fixed ridge of 160 (P1 case (c): a constant of default-off code). A ridge of 1 learned the taught
#: texts by heart; 160 was taken by A and B after its scores on spent seeds were seen, so only the fresh block judges it
P0 = 1 / 160
#: r0's two judged constants (P1 case (c): constants of default-off code): the guard in z = (v - m)/(s + EPS) and
#: the tie tolerance (a taught label within EPS x the largest taught term sum of the top score is tied)
EPS = 1e-9


def _dot(a, b):
    """The correctly rounded dot product: fsum of the elementwise products."""
    return math.fsum((a * b).tolist())


def _rows_copied(block):
    return {k: [x[:] if type(x) is list else x for x in v] for k, v in block.items()}


# distinct-from: instruments/memory_diagnostic.py::ReferenceReadout -- the G1B instrument's batch ridge, solved by
#   LAPACK every 20th pair with a bias line; its LAPACK bits are frozen in CI-IN v26's known answers, so it is left
#   as it is (design r1, "P2"). readout/event_code.py -- the fired-mask readers this one competes with on the posed
#   path; their P2 fate is the owed benchmark. Sites read 2026-12-21.
class VrlsLearner(SpikingInteractionLearner):
    """The posed label reader over the pool's membrane v: running-z, RLS (P0 = I/160), no bias, no forgetting.

    The incumbent's label neurons are kept untouched: the posed emission times its return packet with one of them.
    No R-STDP weight answers for this reader, so `_drive`, `_deposit` and `replay` refuse.

    P3: its trigger, the first src caller, was met on 2026-12-28 (instruments/g5_part_d2.py) and is closed. It is used on
    scratch brains only; a live bind is refused (READER_CODE_LIVE) until Luan's own yes. Whether it, event.v1/raw or the
    rank reader stays is the P2 line beside posed_problem.READER_CODE_EVENT (at the latest 2027-05-31).
    Its start P = I/160 passed a fresh test (docs/handoff/readout-encoding/VRLS160-FRESH-RESULT-1227.md). What it costs:
    it learns i.S1C0.f16 more slowly (after 200 lessons 46 of 96 seeds, the start P = I 86) and, below 400 lessons,
    ii.xor; 6 of 34 used brains needed 1,254 to 6,833 lessons on D2's two parts; and on 2 of 29 practice seeds old
    lessons outvoted 200 epochs of contradicting new ones. test_16 in tests/test_posed_vrls_reader.py pins who may name
    or bind it."""

    CODE_RULE = CODE_RULE

    def __init__(self, responses, n_in, *, seed=0):
        super().__init__(responses, n_in, seed=seed)
        n, k = self.n_in, len(self.responses)
        #: the whole learned state, as exact Python floats and ints (the incumbent's codec carries it)
        self._vrls = {
            "taught": [0] * k,
            "mean": [0.0] * n,
            "m2": [0.0] * n,
            "p": (np.eye(n) * P0).tolist(),
            "w": [[0.0] * n for _ in range(k)],
        }

    def encode(self, stimulus):
        """-> the percept (one membrane value per line) as float64. Refuses a wrong width or shape, or a non-finite
        value, so a teach that is refused changes nothing (lens D D5)."""
        if len(stimulus) != self.n_in:
            # on the posed path a pool grown by a join never gets here: `lines` refuses an open learner
            # (G9_POOL_WIDTH_CHANGED) and cuts a solved one's read to its own lines (reviewer D low 1)
            raise ValueError(
                f"VRLS_WIDTH: the percept has {len(stimulus)} lines, this reader {self.n_in}; a wider "
                "reader is R2, held (design 'Owed')"
            )
        x = np.array(stimulus, dtype=np.float64)
        if x.ndim != 1:
            raise ValueError("VRLS_PERCEPT: a percept is one value per line")
        if not np.isfinite(x).all():
            raise ValueError("VRLS_PERCEPT: a membrane value is not finite")
        return x

    def widen(self, k):
        """R2 for the ridge read (docs/handoff/R2-CODED-READER-WIDENING-1228.md): k lines at the end, each as a
        born line starts (P0 on its own diagonal, every other new term 0), with its running mean and sd counted
        from its own first teach (`since`). Its weight is 0, so no score changes until it is taught."""
        self.born = getattr(self, "born", self.n_in)
        n, v = self.n_in, self._vrls
        append_zero_lines(self, k)
        p = np.eye(n + k) * P0
        p[:n, :n] = v["p"]
        zeros = [0.0] * k
        v.update(
            mean=v["mean"] + zeros,
            m2=v["m2"] + zeros,
            p=p.tolist(),
            w=[row + zeros for row in v["w"]],
            since=v.get("since", [0] * n) + [sum(v["taught"])] * k,
        )

    def _counts(self):
        """Teach percepts each line has seen: all of them, or since its join for a widened line."""
        n = sum(self._vrls["taught"])
        since = self._vrls.get("since")
        return n if since is None else n - np.array(since)

    def _stats(self):
        """The running mean and population sd over the teach percepts (0 and 0 before the first teach)."""
        v = self._vrls
        sd = np.sqrt(np.array(v["m2"]) / np.maximum(self._counts(), 1))
        return np.array(v["mean"]), sd

    def _label_drives(self, code):
        """Every label's score on the standardized percept; taught labels within the tie tolerance of the top
        taught score are set to it, so the lowest-index max is r0's first_max. Untaught labels score 0: no teach
        moves their rows, and `_pick` never answers one."""
        mean, sd = self._stats()
        terms = np.array(self._vrls["w"]) * ((code - mean) / (sd + EPS))
        scores = [math.fsum(row) for row in terms.tolist()]
        taught = [k for k, c in enumerate(self._vrls["taught"]) if c]
        if taught:
            top = max(scores[k] for k in taught)
            floor = top - EPS * max(math.fsum(np.abs(terms[k]).tolist()) for k in taught)
            for k in taught:
                if scores[k] >= floor:
                    scores[k] = top
        return scores

    def _pick(self, drives):
        """The answer: the highest score among taught labels, ties to the lowest index; the first label before any
        teach (an untaught label's 0 must never beat two negative taught scores, design r1 lens C H1)."""
        taught = [k for k, c in enumerate(self._vrls["taught"]) if c]
        return max(taught, key=lambda k: drives[k]) if taught else 0

    def interact(self, stimulus, feedback, _record=True, _key=None, _event_id=None):
        """One supervised teach of label `feedback` on `stimulus`. Returns None: no pre-teach answer is taken."""
        self._require_effect_boundary()
        if type(feedback) is not str:
            raise ValueError(
                "VRLS_REWARD: this reader learns labels; a scalar reward has no ridge target"
            )
        if feedback not in self.responses:
            raise ValueError(f"unknown response label: {feedback!r}")
        mask = self._g9_neuron_mask
        if mask is not None and not all(mask):
            raise ValueError(
                "VRLS_MASK: one teach moves every label's row; a partial neuron mask means nothing here"
            )
        # a refused percept is refused before anything is remembered or learned
        x = self.encode(stimulus)
        if _record:
            self._remember(x.tolist(), feedback, _key, _event_id)
        v, li = self._vrls, self.responses.index(feedback)
        v["taught"][li] += 1
        n = self._counts()
        mean, m2 = np.array(v["mean"]), np.array(v["m2"])
        d = x - mean
        mean = mean + d / n  # counted first (r0)
        m2 = m2 + d * (x - mean)
        z = (x - mean) / (np.sqrt(m2 / n) + EPS)
        p, w = np.array(v["p"]), np.array(v["w"])
        u = np.array([_dot(row, z) for row in p])  # Pz (P is symmetric, so a row is a column)
        c = 1.0 + _dot(z, u)
        e = -np.array([_dot(row, z) for row in w])
        e[li] += 1.0  # the one-hot target minus Wz
        w = w + np.multiply.outer(e, u) / c
        # u_i u_j == u_j u_i bit for bit, so P stays exactly symmetric
        p = p - np.multiply.outer(u, u) / c
        v.update(mean=mean.tolist(), m2=m2.tolist(), p=p.tolist(), w=w.tolist())

    def _drive(self, neuron, code):
        raise ValueError(
            "VRLS_NO_DRIVE: this reader answers by its ridge scores; no label neuron drives it"
        )

    def _deposit(self, li, code, d):
        raise ValueError("VRLS_NO_DEPOSIT: this reader has no R-STDP deposit")

    def replay(self, k=8):
        raise ValueError("VRLS_NO_REPLAY: re-teaching a recorded percept would count it twice")

    def state_dict(self):
        """What the incumbent's codec writes, with the vrls block's rows copied whole: that codec takes its 27,000
        numbers one at a time, and every trial copies every reader of the brain. What it refuses it still refuses."""
        v = self._vrls
        for row in (v["mean"], v["m2"], *v["p"], *v["w"]):
            if set(map(type, row)) != {float} or not all(map(math.isfinite, row)):
                return super().state_dict()
        bare = copy.copy(self)
        bare._vrls = {}
        d = SpikingInteractionLearner.state_dict(bare)
        d["tree"]["attrs"]["_vrls"]["items"] = _rows_copied(v)
        return d

    def load_state_dict(self, d):
        """The incumbent's codec, with the vrls block checked first, so a refused block changes nothing. Only the
        dict itself is wrapped in the saved form: its rows are the rows, copied whole as in `state_dict`."""
        try:
            wrapped = d["tree"]["attrs"]["_vrls"]
            block = wrapped["items"] if wrapped["__kind__"] == "dict" else None
        except (KeyError, TypeError) as exc:
            raise ValueError("VRLS_STATE: the checkpoint carries no vrls block") from exc
        self._check_block(block)
        tree = d["tree"]
        slim = {**tree["attrs"], "_vrls": {"__kind__": "dict", "items": {}}}
        report = super().load_state_dict({**d, "tree": {**tree, "attrs": slim}})
        self._vrls = _rows_copied(block)
        return report

    def _check_block(self, b):
        n, k = self.n_in, len(self.responses)

        def floats(x, size):
            return (
                type(x) is list
                and len(x) == size
                and set(map(type, x)) == {float}
                and all(map(math.isfinite, x))
            )

        ok = (
            type(b) is dict
            and set(b)
            == {"taught", "mean", "m2", "p", "w"} | ({"since"} if hasattr(self, "born") else set())
            and type(b["taught"]) is list
            and len(b["taught"]) == k
            and all(type(c) is int and c >= 0 for c in b["taught"])
            and floats(b["mean"], n)
            and floats(b["m2"], n)
            and all(f >= 0.0 for f in b["m2"])
            and type(b["p"]) is list
            and len(b["p"]) == n
            and all(floats(row, n) for row in b["p"])
            and type(b["w"]) is list
            and len(b["w"]) == k
            and all(floats(row, n) for row in b["w"])
        )
        if ok and "since" in b:  # a widened reader: 0 for a born line, then never falling
            s, total = b["since"], sum(b["taught"])
            ok = (
                type(s) is list
                and len(s) == n
                and all(type(c) is int and 0 <= c <= total for c in s)
                and not any(s[: self.born])
                and s == sorted(s)
            )
        if ok:
            p = np.array(b["p"])
            # each teach subtracts u_i u_i / c >= 0, so no diagonal entry ever rises above the start
            ok = bool((p == p.T).all() and (np.diag(p) > 0.0).all() and (np.diag(p) <= P0).all())
            if ok and not any(b["taught"]):
                ok = (
                    not any(b["mean"])
                    and not any(b["m2"])
                    and bool((p == np.eye(n) * P0).all())
                    and not any(any(row) for row in b["w"])
                )
        if not ok:
            raise ValueError(
                "VRLS_STATE: a malformed vrls block (shapes, counts >= 0, m2 >= 0, P symmetric with a diagonal "
                "above 0 and at most P0, the zero state at zero teaches)"
            )


def main():
    """Self-check: a three-label reader learns a linear rule, matches a plain float64 RLS (written with numpy
    sums, so this module holds no BLAS call at all), never answers its untaught label, refuses a reward."""
    import random

    rng = random.Random(7)
    lr = VrlsLearner(["A", "B", "C"], 6, seed=7)
    assert lr.respond([0.5] * 6) == "A", "before any teach the answer is the first label"
    xs = [[rng.gauss(0.0, 1.0) for _ in range(6)] for _ in range(120)]
    ys = ["AB"[x[0] + x[1] > 0.0] for x in xs]  # "C" is never taught
    m, m2, p, w = np.zeros(6), np.zeros(6), np.eye(6) / 160, np.zeros((3, 6))
    for t, (x, y) in enumerate(zip(xs, ys, strict=True), 1):
        lr.interact(x, y, _record=False)
        x = np.array(x)
        d = x - m
        m += d / t
        m2 += d * (x - m)
        z = (x - m) / (np.sqrt(m2 / t) + EPS)
        pz = (p * z).sum(1)
        g = pz / (1.0 + (z * pz).sum())
        w += np.outer(np.eye(3)["ABC".index(y)] - (w * z).sum(1), g)
        p -= np.outer(g, pz)
    assert np.allclose(np.array(lr._vrls["w"]), w, rtol=1e-10, atol=1e-12), (
        "W differs from plain RLS"
    )
    assert np.allclose(np.array(lr._vrls["p"]), p, rtol=1e-10, atol=1e-12), (
        "P differs from plain RLS"
    )
    right = sum(lr.respond(x) == y for x, y in zip(xs, ys, strict=True))
    assert right >= 110 and all(lr.respond(x) != "C" for x in xs), (
        right,
        "an untaught label answered",
    )
    try:
        lr.interact(xs[0], 1.0)
    except ValueError:
        pass
    else:
        raise AssertionError("a scalar reward was taken")
    print(f"online_ridge self-check OK ({right}/120 taught items right, W and P equal plain RLS)")


if __name__ == "__main__":
    main()
