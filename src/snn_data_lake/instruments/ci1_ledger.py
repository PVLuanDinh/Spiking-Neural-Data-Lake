# distinct-from: growth/neurogenesis_engine.py::NeurogenesisSelfImprove.buffered_pairs -- CI0's accessor that LISTS (scope, class, origin); this ledger CHECKS those lists, plus the learner-input and refit sites, against the current task's classes
"""CI1's origin-tagged ledger (CI1 PREREG v6, frozen sha256 1ee6d48e...d408; s3.3 ENFORCEMENT, R-L1..R-L4).

Three sites are logged with each item's (class, origin):
  (i)   the learner's input call site   -- every grower.observe(features, category, origin) call (tapped);
  (ii)  sleep's consolidation call site -- the grower's buffer as each refit reads it (tapped at _refit);
  (iii) the grower's refit buffer       -- buffered_pairs() (CI0's (scope, class, origin) accessor) at check time.
The check: every item's class is in the CURRENT task's classes, except, for arm R ONLY, an item whose origin is
"replay" (s3.3's origin exemption: R's replayed past-class samples are what R is). Any other item is a violation:
a past-class recording at input (R-L1), a past-class transition in the buffer (R-L2), a generated past-class sample
entering as a live observation (R-L3), a replayed sample in a non-R arm (R-L4).
"""


class Ledger:
    def __init__(self, brain, arm, expect=None):
        """expect: optional callable -> (frame, label) of the frame the harness fed this tick; site (i) then asserts
        the observed features are byte-equal to it and the category equals its label (reviewer B, J1(2))."""
        self.brain, self.arm, self.expect = brain, arm, expect
        self.inputs, self.refits, self.substitutions = [], [], []
        self.pruned = 0  # 2.14(b): prune events summed over refits
        self.paused, self.dropped, self.transitions = (
            False,
            0,
            0,
        )  # transitions: observes that buffered a pair (K1)
        eng = brain.neuro
        observe, refit = eng.observe, eng._refit

        def tapped_observe(features, category, origin="live"):
            if self.paused:  # the harness's idle ticks: no feed reaches the grower
                self.dropped += 1
                return None
            if self.expect is not None:
                frame, label = self.expect()
                if (
                    frame is None
                    or [float(v) for v in features] != list(frame)
                    or int(category) != label
                ):
                    self.substitutions.append((int(category), origin))
            chained = getattr(eng, "_prev", None) is not None
            out = observe(
                features, category, origin
            )  # a refused observe raises: never counted as observed
            self.transitions += int(chained)
            self.inputs.append((int(category), origin))
            return out

        def tapped_refit(*a, **k):
            self.refits.append([(int(c), o) for _s, c, o in eng.buffered_pairs()])
            out = refit(*a, **k)
            self.pruned += int(getattr(eng, "_pruned", 0) or 0)  # 2.14(b): prune events, per refit
            return out

        eng.observe, eng._refit = tapped_observe, tapped_refit

    def _bad(self, items, classes):
        return [
            (c, o) for c, o in items if c not in classes and not (self.arm == "R" and o == "replay")
        ]

    def violations(self, task_classes):
        """{site: [(class, origin), ...]} of items outside the current task (empty lists = clean)."""
        classes = {int(c) for c in task_classes}
        buffer = [(int(c), o) for _s, c, o in self.brain.neuro.buffered_pairs()]
        return {
            "substitution": list(self.substitutions),
            "input": self._bad(self.inputs, classes),
            "refit": [v for snap in self.refits for v in self._bad(snap, classes)],
            "buffer": self._bad(buffer, classes),
        }

    def pause(self):
        self.paused = True

    def clean(self, task_classes):
        return not any(self.violations(task_classes).values())


def main() -> int:
    """No-brain self-check of the rule, on a stub engine."""

    class _Eng:
        def __init__(self):
            self.pairs = []

        def observe(self, f, c, origin="live"):
            self.pairs.append((1, c, origin))

        def _refit(self):
            return None

        def buffered_pairs(self):
            return list(self.pairs)

    class _Brain:
        def __init__(self):
            self.neuro = _Eng()

    for arm, origin, ok in (
        ("E_SCOPED", "live", False),
        ("R", "replay", True),
        ("E_SCOPED", "replay", False),
    ):
        b = _Brain()
        led = Ledger(b, arm)
        b.neuro.observe([0.0], 3)
        b.neuro.observe([0.0], 9, origin)  # class 9 is from a past task
        b.neuro._refit()
        assert led.clean({3, 4}) is ok, (arm, origin)
    print(
        "ci1_ledger: past-class input/refit/buffer items red, R's replay exempt, replay outside R red"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
