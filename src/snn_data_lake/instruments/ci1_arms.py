# distinct-from: instruments/sleep_pressure.py::run_seed_arm -- runs one seed/arm of the sleep-pressure burst workload on a scratch brain; this only maps CI1's arm names to CI0 grower_kwargs and make_brain kwargs
# distinct-from: instruments/replay_hydration.py -- R2 replay-hydration process checks per head; no CI1 arm table
# distinct-from: instruments/sleep_plasticity_ab.py::require_scratch_home -- a scratch-home guard for children; no arm construction
"""CI1's arm table (CI1 PREREG v6, frozen sha256 1ee6d48e...d408; s4, 0b 8c, CLAIM-ARM-DELTA-1203 item 5).

Every arm of a seed is the SAME body (0b 8c(i)): the seed's one input-map record, the brain's own pool, a 700-wide learner
with attention off, class labels as the grower's target over a 20-class vocabulary (class_vocab, the reopen fix), and a
persisted lake reopened per task. Arms differ ONLY in CI0's grower_kwargs:

  E_SCOPED  {task_scope: t, scoped_refit: True,  prune: False}                       the claim arm, growth on
  E_REFIT   {task_scope: t, scoped_refit: False, prune: False}                       growth on, unscoped refit
  P_NAIVE   {task_scope: t, scoped_refit: False, prune: False, presize = l_max = L}  fixed size, the forgetting floor
  R         P_NAIVE's kwargs; the harness adds replay(M) (0b 8c(ii))
  P_SCOPED  {task_scope: t, scoped_refit: True,  prune: False, presize = l_max = L}
  E_DEFAULT {prune: False}                                                           report-only, "not rehearsal-free"
  P_DEFAULT {prune: False, presize = l_max = LP_D}                                   report-only twin of E_DEFAULT
  F         E_SCOPED's kwargs; from task 2, l_max = L(task 1) of its own run          frozen features
  PERMUTED  E_SCOPED's kwargs; the harness permutes labels within each task           chance control (case 2.9)
  E_NOGROWTH E_SCOPED's kwargs with l_max = 1                                         forced-difference plant (case 3.3)
  E_LEAK    E_SCOPED's kwargs; the harness presents R's replay store as LIVE pairs     inflation red (case 2.5)
  J         {prune: False, l_max = LP}; task 2 is ALL ten tasks' recordings at once    offline ceiling (0a row J)

L: the fixed-size arms take LP = E_SCOPED's MAX peak over the four calibration seeds, and P_DEFAULT takes LP_D =
E_DEFAULT's (CALIBRATION-EXPECTED 0a); refused without it. F takes its own task-1 size from task 2 on.
"""

ARMS = (
    "E_SCOPED",
    "E_REFIT",
    "P_NAIVE",
    "R",
    "P_SCOPED",
    "E_DEFAULT",
    "P_DEFAULT",
    "F",
    "PERMUTED",
    "E_NOGROWTH",
    "E_LEAK",
    "J",
)
FIXED_SIZE = ("P_NAIVE", "R", "P_SCOPED")
SCOPED_HEAD = ("E_SCOPED", "P_SCOPED", "F", "PERMUTED", "E_NOGROWTH")
CLASS_VOCAB, LEARNER_DIM = 20, 700


def frozen_kwargs(arm, t, l_peak=None):
    """The arm table exactly as CI1 v6 froze it (a bare `prune: False` on every arm). Read by
    `grower_kwargs`, which declares the unscoped no-prune arms' mode (AMENDMENT-CI0v3-CI1v6-1210)."""
    if arm not in ARMS:
        raise ValueError(f"REFUSED: unknown arm {arm!r}")
    if not 1 <= int(t) <= 10:
        raise ValueError(f"REFUSED: task {t} outside 1..10")
    need = arm in FIXED_SIZE or arm in ("P_DEFAULT", "J") or (arm == "F" and int(t) > 1)
    if need and (l_peak is None or int(l_peak) < 1):
        raise ValueError(
            f"REFUSED: {arm} needs its size (LP, LP_D or F's task-1 L; got {l_peak!r})"
        )
    if arm == "J":  # the offline ceiling: no scope token, E's size cap
        return {"prune": False, "l_max": int(l_peak)}
    if arm in ("E_DEFAULT", "P_DEFAULT"):  # no scope token
        kw = {"prune": False}
        if arm == "P_DEFAULT":
            kw.update(presize=int(l_peak), l_max=int(l_peak))
        return kw
    scoped = (
        arm in SCOPED_HEAD or arm == "E_LEAK"
    )  # E_LEAK is E_SCOPED's body; outside SCOPED_HEAD so R-6b reports
    kw = {"task_scope": int(t), "scoped_refit": scoped, "prune": False}
    if arm in FIXED_SIZE:
        kw.update(presize=int(l_peak), l_max=int(l_peak))
    elif arm == "F" and int(t) > 1:
        kw.update(l_max=int(l_peak))
    elif arm == "E_NOGROWTH":
        kw.update(l_max=1)
    return kw


class ControlNoPrune:
    """The declared no-prune mode of an UNSCOPED CI1 control arm (AMENDMENT-CI0v3-CI1v6-1210, A1).

    Built only for an arm in CONTROL_NO_PRUNE_ARMS (derived from the frozen table, never typed). It is
    falsy, so every "prune off" reading of the kwargs stays as frozen. The engine that receives it at
    construction asks for a seal (`seal`), and admission accepts the mode only for a seal this token
    issued to that engine: a flag set on an engine after it was built, or a token handed to it later,
    has no seal and is refused (R-P8c). Python attributes stay writable; forging needs both the token's
    private record and the engine's seal, which is deliberate, not a slip (disclosed)."""

    mode = "control_no_prune"
    __slots__ = ("arm", "_issued")

    def __init__(self, arm):
        if arm not in CONTROL_NO_PRUNE_ARMS:
            raise ValueError(
                f"REFUSED: control_no_prune is only for the unscoped no-prune arms "
                f"{sorted(CONTROL_NO_PRUNE_ARMS)}, not {arm!r}"
            )
        self.arm, self._issued = arm, set()

    def __bool__(self):
        return False  # prune OFF, as frozen

    def __repr__(self):
        return f"ControlNoPrune({self.arm!r})"

    def seal(self, *, task_scope, scoped_refit, presize, l_max):
        """A fresh seal for the engine being built with this token (called by its constructor), issued only
        when the engine's own keys are this arm's frozen keys: the scope token present iff the arm is scoped,
        presize and l_max present iff the arm sets them, presize == l_max where it sets both. An engine
        built with another arm's keys (or none of a control's) is refused here, at construction."""
        import secrets

        frz = frozen_kwargs(self.arm, task_scope if task_scope is not None else 1, 4)
        got = {
            "task_scope": task_scope is not None,
            "scoped_refit": bool(scoped_refit),
            "presize": bool(presize),
            "l_max": l_max is not None,
        }
        want = {
            "task_scope": "task_scope" in frz,
            "scoped_refit": bool(frz.get("scoped_refit", False)),
            "presize": "presize" in frz,
            "l_max": "l_max" in frz,
        }
        if got != want or (want["presize"] and want["l_max"] and presize != l_max):
            raise ValueError(
                f"control_no_prune: the engine's keys {got} (presize {presize}, l_max {l_max}) are not "
                f"arm {self.arm}'s frozen keys {want}"
            )
        s = secrets.token_hex(16)
        self._issued.add(s)
        return s

    def issued(self, seal):
        return isinstance(seal, str) and seal in self._issued


def _control_arms():
    """The arms whose frozen kwargs set a bare prune=False WITHOUT scoped_refit, in any task."""
    out = set()
    for arm in ARMS:
        for t in range(1, 11):
            kw = frozen_kwargs(arm, t, 4)
            if kw.get("prune") is False and not kw.get("scoped_refit", False):
                out.add(arm)
    return frozenset(out)


#: DERIVED from the frozen table (red: tests/test_amendment_control_no_prune_1210.py).
CONTROL_NO_PRUNE_ARMS = _control_arms()


def grower_kwargs(arm, t, l_peak=None):
    """CI0's grower_kwargs for `arm` during task t (1..10): the frozen table, with an unscoped
    no-prune arm's `prune` declared as its ControlNoPrune mode (amendment A1)."""
    kw = frozen_kwargs(arm, t, l_peak)
    if kw.get("prune") is False and not kw.get("scoped_refit", False):
        kw["prune"] = ControlNoPrune(arm)
    return kw


def brain_kwargs(arm, t, *, input_map, percept_source, l_peak=None):
    """make_brain keyword arguments for one task of one arm (persisted; the seed and NORD_HOME are the caller's)."""
    return {
        "persist": True,
        "device": "cpu",
        "percept_source": percept_source,
        "learner_dim": LEARNER_DIM,
        "attention": False,
        "input_map": input_map,
        "class_vocab": CLASS_VOCAB,
        "grower_kwargs": grower_kwargs(arm, t, l_peak),
    }


def main() -> int:
    """Self-check: the arm table, the same-body rule and the refusals (no brain is built)."""
    assert grower_kwargs("E_SCOPED", 3) == {"task_scope": 3, "scoped_refit": True, "prune": False}
    assert frozen_kwargs("P_NAIVE", 3, 40) == frozen_kwargs("R", 3, 40)
    g, p = grower_kwargs("R", 3, 40), grower_kwargs("P_NAIVE", 3, 40)
    assert {**g, "prune": False} == {**p, "prune": False}  # A1 tokens name their arm
    for arm, kw in (("R", g), ("P_DEFAULT", grower_kwargs("P_DEFAULT", 4, 9))):
        tok = kw["prune"]
        assert type(tok) is ControlNoPrune and not tok and tok.arm == arm
    assert grower_kwargs("P_SCOPED", 1, 40)["l_max"] == 40
    a = brain_kwargs("E_SCOPED", 1, input_map="m", percept_source="s")
    b = brain_kwargs("P_NAIVE", 1, input_map="m", percept_source="s", l_peak=7)
    same = [k for k in a if k != "grower_kwargs"]
    assert all(a[k] == b[k] for k in same)
    for bad in (("P_NAIVE", 1, None), ("X", 1, None), ("E_SCOPED", 11, None)):
        try:
            grower_kwargs(*bad)
            raise AssertionError(f"{bad} accepted")
        except ValueError:
            pass
    assert frozen_kwargs("P_DEFAULT", 4, 9) == {"prune": False, "presize": 9, "l_max": 9}
    assert (
        grower_kwargs("F", 1) == grower_kwargs("E_SCOPED", 1)
        and grower_kwargs("F", 2, 5)["l_max"] == 5
    )
    assert grower_kwargs("PERMUTED", 2) == grower_kwargs("E_SCOPED", 2)
    assert grower_kwargs("E_NOGROWTH", 2)["l_max"] == 1
    print("ci1_arms: ten arms, one body, sized arms need their size, refusals OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
