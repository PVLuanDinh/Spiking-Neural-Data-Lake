"""ArcExpert retired from the default reasoning roster (2026-12-15).

The live brain's chat reached `build_default_cortex` through LiveBrain's reasoning bridge, so an
'arc:' grid task was answered by arc_solver's symbolic DSL search and spoken as the brain's own
reply (measured: a wrong grid marked known=True). Owner: "Do not train the brain for the benchmark
but rather refine a solution using the engine". These reds keep it off; the control re-registers an
arc-grid adapter and must make the check fire.
"""

from snn_data_lake.reasoning.reasoning_cortex import build_default_cortex

ARCQ = "arc: 12|30 -> 03|21 ; 56|70 -> 07|65 ; test 89|10"


def _arc_leaks(cortex):
    """None when no 'arc-grid' expert is on the roster and an arc task routes to an honest gap."""
    names = [r[0] for r in cortex.roster()]
    if "arc-grid" in names:
        return "arc-grid on roster"
    out = cortex.route(ARCQ)
    if out["expert"] == "arc-grid" or out["known"]:
        return f"arc task answered: {out!r}"
    return None


class _PlantedArc:
    name, module, source, uses = "arc-grid", "arc_solver", "gf", "stdlib"

    def score(self, q):
        return 0.95 if q.low.startswith("arc") else 0.0

    def answer(self, q):
        return ("[arc] planted -> 01|98", True)


def test_default_cortex_has_no_arc_expert():
    assert _arc_leaks(build_default_cortex(seed=0)) is None


def test_full_chat_roster_has_no_arc_expert():
    # the roster LakeChat._get_cortex builds for the live chat (every opt-in flag on)
    cortex = build_default_cortex(
        seed=0, enable_recognizer_bank=True, enable_abduction=True, enable_rpm=True
    )
    assert _arc_leaks(cortex) is None


def test_lakechat_does_not_answer_an_arc_task():
    from snn_data_lake.reasoning.spike_chat_lake import LakeChat

    lc = LakeChat(seed=0, persist=False)
    try:
        out = lc.converse(ARCQ)
    finally:
        lc.lake.close(remove=True)
    assert not out["known"], out


def test_control_planted_arc_expert_fires_the_check():
    cortex = build_default_cortex(seed=0)
    cortex.register(_PlantedArc())
    assert _arc_leaks(cortex) is not None
