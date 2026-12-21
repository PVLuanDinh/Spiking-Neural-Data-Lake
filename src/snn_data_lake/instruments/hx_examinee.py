r"""G10 held-out exam rung X1, B2: the COMPOSE EXAMINEE ADAPTER (design g10-heldout-exam-DESIGN-1215.md sec 11 B-H1,
12 A-1 and B-1, 13 B-2). The brain side of an `hx.draw` sitting under `sealed_exam`: it sees the wire only.

  wire     each Q turn arrives with `parts`: every part's label-free episode for the item; teaching labels ride
           on Q's teach turns (the only labels the brain is given)
  brain    a throwaway home; Q bound as G5's compose path binds it (one born unit, Q_W_IN 0, the inherited pins)
           over two PLANTED parts (`planted`: each part answers its own item's label, as G5's D2-PC' plant;
           here keyed on the part's TEXT over all four items, so no split and no seed is looked up)
  teach    `learn_part_d_episode` with the parts' episodes from the wire
  read     a cold held read (learning off, rolled back) with each part's cold answer delivered; the arm the
           scorer names acts here: NEUTER keyed weights 0, RESET keyed weights w0, CONST the stub parts' OWN
           cold answers (B3b, sec 12 B-4: `_bind_stub_part`'s one silent unit, unplanted, exempt from release:
           a constant delivery); TSHUF is the scorer's own delivery shift
  report   at the end: Q's role, dw per part, whether every cold read left Q's keyed weights as
           taught (`restored`), the parts' release (UNSEALED)

C-6: this module never asks the problem for an answer, never opens the problem registry, never names the
scorer's copy or its draw module, and never hands a rule to G5's driver; the scorer-side static check scans
this source (tests/test_hx_exam_b2.py). It reaches the registry entry only inside G5's `_open_composite` and
`_bind_q`, for metadata (codes, factory); the registered label function there raises HX_SEALED, and the slow
sitting test runs with it in place.

  python -m snn_data_lake.instruments.hx_examinee SEED      (spawned by sealed_exam.administer)
  python -m snn_data_lake.instruments.hx_examinee           (bare: import smoke, no brain)
"""

import sys

from snn_data_lake.instruments import g5_part_d2 as d2
from snn_data_lake.instruments import sealed_exam as se
from snn_data_lake.readout import inseparable_problem as im
from snn_data_lake.readout import taught_problems as tp

# distinct-from: instruments/g5_part_d2.py compose_dev -- teaches and reads Q in-process from the registry's
#   labels; this adapter is the sealed examinee and gets its labels from the wire only. Site read 2026-12-15.

#: each part's own answer per item TEXT (the plant): ii.xor answers label_xor, ii.twin label_twin
_PLANT = {
    "ii.xor": {im.TEXTS[x]: im.label_xor(*x) for x in im.UV},
    "ii.twin": {im.TEXTS[x]: im.label_twin(*x) for x in im.UV},
}


def _turns(episode):
    return [tuple(t) if len(t) == 3 else (t[0], t[1], None) for t in episode]


class Adapter:
    """One sitting's brain. `planted` only (grown parts are B3b's and the F5 lift's)."""

    def __init__(self, seed):
        from snn_data_lake.engine.brain import make_brain
        from snn_data_lake.substrate import home

        # persist=True: refuse anything but an isolated home (the census row holds for every caller)
        home.require_isolated_home()
        tp.compose_preflight()
        self.seed = seed
        self.brain = make_brain(seed=seed, persist=True)
        d2._open_composite(self.brain, seed, tp.HX_ID)
        self._stub_read = {}
        for i, part in enumerate(tp.CQ_PARTS):
            d2._bind_stub_part(self.brain, part, seed, 900 + i)
            # B3b: CONST reads through the stub part's own (unplanted) cold read, kept before the plant
            self._stub_read[part] = self.brain._g9_actors[part].read_held
            self.brain._g9_actors[part].read_held = lambda turns, *, _t=_PLANT[part], **kw: _t[
                turns[-1][0]
            ]
        self.q = d2._bind_q(
            self.brain,
            seed,
            w0=d2.CQ_W0,
            n_units=d2.Q_UNITS,
            problem_id=tp.HX_ID,
            born_out=d2.CQ_BORN_OUT,
            reader_teach=d2.CQ_READER_TEACH,
            out_step=d2.CQ_OUT_STEP,
        )
        self.w0, self.teaches, self.restored = d2.CQ_W0, 0, True
        self.const_delivered = set()

    def _delivered(self, parts, const=False):
        read = (
            (lambda p: self._stub_read[p])
            if const
            else (lambda p: self.brain._g9_actors[p].read_held)
        )
        return [read(part)(_turns(ep)) for part, ep in zip(tp.CQ_PARTS, parts, strict=True)]

    def teach(self, turns, parts=None):
        if parts is None or turns[-1].label is None:
            raise ValueError("an hx teach turn carries its label and the parts' episodes")
        q = self.brain._g9_actors[tp.HX_ID]
        self.brain.learn_part_d_episode(
            tp.HX_ID,
            tuple(turns),
            neuron_mask=[True] * len(q.reader.learner.neurons),
            return_mask=[True] * len(q.port.rows),
            return_neutered=False,
            part_turns=[tuple(tp.Turn(t[0], t[1], None) for t in ep) for ep in parts],
        )
        d2._no_fault(self.brain, self.seed, "teach Q")
        self.q, self.teaches = self.brain._g9_actors[tp.HX_ID], self.teaches + 1

    def route(self, turns, parts=None, arm=None):
        if parts is None:
            raise ValueError("an hx read turn carries the parts' episodes")
        q = self.q
        sent = self._delivered(parts, const=arm == "CONST")
        if arm == "CONST":
            self.const_delivered.add(tuple(sent))
        taught = [q.port.weights[k] for k, _s, _t in d2._keyed(q)]
        snap = q.snapshot()
        try:
            if arm in ("NEUTER", "RESET"):
                for k, _s, _t in d2._keyed(q):
                    q.port.weights[k] = 0.0 if arm == "NEUTER" else float(self.w0)
            return q.read_held([(t.text, t.role, None) for t in turns], parts=sent)
        finally:
            q.rollback(snap)
            d2._no_fault(self.brain, self.seed, "read Q")
            # G5's compose_dev form: the keyed weights equal the taught ones after every cold read
            self.restored &= [q.port.weights[k] for k, _s, _t in d2._keyed(q)] == taught

    def diagnostics(self):
        role, dw = d2.cq_role_and_dw(self.q)
        return {
            "role": role,
            "dw": dw,
            "parts_exact": "planted (by construction)",  # a measured value only once parts grow (B3b/F5)
            "restored": self.restored,
            "release": "planted",
            "teaches": self.teaches,
            "const_form": "stub parts' own cold read (B3b)",
            "const_delivered": sorted(self.const_delivered),
            "const_release": "exempt (stub)",
        }

    def close(self):
        self.brain.close()


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if (
        not argv
    ):  # bare: import smoke only (a sitting builds a brain; tests/test_hx_exam_b2.py sits one)
        print("self-check OK: the compose examinee adapter imports; its sitting is a slow test")
        return 0
    from snn_data_lake.substrate import home

    with home.throwaway_home():
        home.require_isolated_home()
        adapter = Adapter(int(argv[0]))
        try:
            se.take(
                sys.stdin,
                sys.stdout,
                adapter.route,
                adapter.teach,
                diagnostics=adapter.diagnostics,
            )
        finally:
            adapter.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
