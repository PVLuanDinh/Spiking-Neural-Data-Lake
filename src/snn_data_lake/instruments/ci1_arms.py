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

L = L_peak(E_SCOPED) of the same seed: the fixed-size arms cannot be built before E_SCOPED has run (refused without it).
"""

ARMS = ("E_SCOPED", "E_REFIT", "P_NAIVE", "R", "P_SCOPED", "E_DEFAULT")
FIXED_SIZE = ("P_NAIVE", "R", "P_SCOPED")
CLASS_VOCAB, LEARNER_DIM = 20, 700


def grower_kwargs(arm, t, l_peak=None):
    """CI0's grower_kwargs for `arm` during task t (1..10)."""
    if arm not in ARMS:
        raise ValueError(f"REFUSED: unknown arm {arm!r}")
    if arm == "E_DEFAULT":
        return {"prune": False}
    if not 1 <= int(t) <= 10:
        raise ValueError(f"REFUSED: task {t} outside 1..10")
    kw = {"task_scope": int(t), "scoped_refit": arm in ("E_SCOPED", "P_SCOPED"), "prune": False}
    if arm in FIXED_SIZE:
        if l_peak is None or int(l_peak) < 1:
            raise ValueError(f"REFUSED: {arm} needs L_peak(E_SCOPED) of its seed (got {l_peak!r})")
        kw.update(presize=int(l_peak), l_max=int(l_peak))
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
    assert grower_kwargs("P_NAIVE", 3, 40) == grower_kwargs("R", 3, 40)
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
    print("ci1_arms: six arms, one body, fixed-size arms need L_peak, refusals OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
