"""G-R3 (P9e design r1 section 1.2 + 8 B2/B4): join and leave run through `trial_on_copy` with
scope {} and their rows and effects stay byte-identical to the direct `_transaction_read` build.
The golden was captured from that build (3d18b0877, before routing; regenerate there with this
file's `_capture` per scenario, written as json.dumps(..., sort_keys=True, indent=1) + newline)
on the test_join_leave fixtures; `trial_cost` rows are excluded from the compare (B2) and
checked on their own."""

import json
from pathlib import Path

import pytest
import test_join_leave as T

import snn_data_lake.reservoir.recurrent_pool as rp
from snn_data_lake.growth import feed_readout as fr

GOLDEN = Path(__file__).parent / "fixtures" / "g_r3_join_leave_golden_1215.json"


def _rows(ledger):
    return [r for r in ledger.events() if r.get("kind") != "trial_cost"]


def _canon(x):
    return json.loads(json.dumps(x, sort_keys=True, default=repr))


def _join(tmp_path):
    ledger, batch = T._admitted(tmp_path)
    pool, w = T._born(), T._feed(rp.N, batch)
    out = [
        fr.join_in_transaction(
            pool, w, batch, 41, T._row(pool), ledger, pool_tag="t",
            read_held=lambda c, left: {"a": (True, c.n == rp.N)}, readers=(T._Reader("a", ()),),
        )
    ]  # fmt: skip
    try:
        fr.join_in_transaction(
            pool, w, batch, 41, T._row(pool), ledger, pool_tag="t",
            read_held=lambda c, left: {"a": (True, c.n == rp.N)}, readers=(T._Reader("a", ()),),
        )  # fmt: skip
    except ValueError as e:
        out.append(str(e))
    _, _, record = fr.join_in_transaction(
        pool, w, batch, 41, T._row(pool), ledger, pool_tag="t",
        read_held=lambda c, left: {"a": (True, True)}, readers=(T._Reader("a", (), mark=1),),
    )  # fmt: skip
    out.append(record)
    return ledger, {"returned": out, "fingerprint": pool.params_fingerprint()}


def _leave(tmp_path):
    ledger, live, _ = T._joined_two(tmp_path)
    reader, other = T._Reader("a", (40, 42)), T._Reader("b", ())
    args = dict(pool_tag="t", read_held=T._read_by_unit(rp.N, 2), readers=(reader, other))
    out = [fr.leave_joined_unit(live, 40, ledger, **args)]
    try:
        fr.leave_joined_unit(live, 40, ledger, **args)
    except ValueError as e:
        out.append(str(e))
    reader.state_mark = 1
    out.append(fr.leave_joined_unit(live, 40, ledger, **args))
    reader.state_mark, args["read_held"] = 2, T._read_by_unit(rp.N, None)
    out.append(fr.leave_joined_unit(live, 40, ledger, **args))
    return ledger, {
        "returned": out,
        "fingerprint": live.params_fingerprint(),
        "marked": reader.marked,
        "line_map": reader.line_map,
    }


SCENARIOS = {"join": _join, "leave": _leave}


def _capture(tmp_path, name):
    ledger, effects = SCENARIOS[name](tmp_path)
    return _canon({"rows": _rows(ledger), **effects}), ledger


@pytest.mark.parametrize("name", sorted(SCENARIOS))
def test_g_r3_join_and_leave_rows_and_effects_equal_the_direct_build(tmp_path, name):
    got, _ = _capture(tmp_path, name)
    assert got == json.loads(GOLDEN.read_text())[name]


@pytest.mark.parametrize("name", sorted(SCENARIOS))
def test_join_and_leave_trials_write_one_cost_row_after_each_verdict(tmp_path, name):
    _, ledger = _capture(tmp_path, name)
    rows = ledger.events()
    costs = [k for k, r in enumerate(rows) if r.get("kind") == "trial_cost"]
    assert costs and all(rows[k]["of"] == name and rows[k]["scope"] == {} for k in costs)
    for k in costs:  # each cost row follows its own trial's verdict (a hold row, or none on APPLY)
        assert rows[k]["verdict"] in ("APPLY", "HOLD+VOID")
        if rows[k]["verdict"] == "HOLD+VOID":
            assert rows[k - 1]["kind"] == f"{name}_hold"
        else:  # APPLY: no guard verdict row; the caller's change row follows (dated line, A6)
            nxt = rows[k + 1]
            assert nxt["kind"] == name and nxt["unit_id"] == rows[k]["change_key"]
    holds = [r for r in rows if r.get("kind") == f"{name}_hold"]
    assert len([rows[k] for k in costs if rows[k]["verdict"] == "HOLD+VOID"]) == len(holds)
