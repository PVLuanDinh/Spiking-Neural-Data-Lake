"""G3's compose guard reds G1-G11 (tests/test_g3_compose_guards.py, PR 23 60bb8ea15) re-run on the
REAL registered ids cq.and and cq.null (G2 2.19), with no stand-in: G3 wrote them before the kind
was registered."""

import inspect

import pytest

from snn_data_lake.growth.growth_loop import BudgetValues, Ledger
from snn_data_lake.readout import taught_problems as tp
from tests import test_g3_compose_guards as g3

REDS = sorted(
    (name, fn) for name, fn in vars(g3).items() if name.startswith("test_g") and callable(fn)
)
assert len(REDS) == 11, [n for n, _ in REDS]


def _params(fn):
    """The `members` values of a parametrized red, with the stand-in id swapped for the real one."""
    marks = [m for m in getattr(fn, "pytestmark", []) if m.name == "parametrize"]
    return [None] if not marks else list(marks[0].args[1])


CASES = [
    pytest.param(pid, fn, members, id=f"{name}-{pid}-{i}")
    for pid in ("cq.and", "cq.null")
    for name, fn in REDS
    for i, members in enumerate(_params(fn))
]


@pytest.mark.parametrize("pid,fn,members", CASES)
def test_g3_guard_on_the_real_compose_id(pid, fn, members, tmp_path, monkeypatch):
    assert tp.PROBLEMS[pid].kind == "compose" and tp.PROBLEMS[pid].parts == g3.PARTS
    assert g3.CQ not in tp.PROBLEMS  # no stand-in
    monkeypatch.setattr(g3, "CQ", pid)
    monkeypatch.setattr(tp, "BETA", None)
    kwargs = {}
    if "ledger" in inspect.signature(fn).parameters:
        kwargs["ledger"] = Ledger(tmp_path / "lake.bin", BudgetValues(first=52, beta=None))
    if members is not None:
        kwargs["members"] = [(pid if m == "cq.test" else m, n) for m, n in members]
    fn(**kwargs)
