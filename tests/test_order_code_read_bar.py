"""Plants for the order code's counted bar reader (ORDER-CODE-PREDATA-1215.md); synthetic rows."""

import json
import subprocess
import sys
from pathlib import Path

READER = (
    Path(__file__).resolve().parents[1]
    / "docs/handoff/readout-encoding/order-code-1215/read_bar.py.txt"
)
SEEDS = list(range(8))


def _rows(tmp_path, shuf_acc=0.5, acc=1.0, drop=None):
    out = []
    for s in SEEDS:
        for p in ("ii.xor", "ii.twin"):
            for mode, a in (("rule", acc), ("rule-shuf", shuf_acc)):
                if (s, p, mode) == drop:
                    continue
                answers = {"GREET": 8, "GOAL": 8} if mode == "rule" else {"GREET": 16}
                out.append(
                    {
                        "seed": s,
                        "problem": p,
                        "mode": mode,
                        "epoch": 60,
                        "acc": a,
                        "n": 16,
                        "answers": answers,
                        "margin_med": 1.0,
                        "code": "event.v2/ticks2",
                    }
                )
    path = tmp_path / "rows.jsonl"
    path.write_text("".join(json.dumps(r) + "\n" for r in out))
    return path


def _verdict(path):
    seeds = ",".join(map(str, SEEDS))
    done = subprocess.run(
        [sys.executable, "-I", str(READER), str(path), seeds], capture_output=True, text=True
    )
    return json.loads(done.stdout)["verdict"]


def test_a_clean_block_is_released(tmp_path):
    assert _verdict(_rows(tmp_path)) == "RELEASED"


def test_a_shuffled_leak_fails_the_pooled_clause(tmp_path):
    assert _verdict(_rows(tmp_path, shuf_acc=0.75)) == "NOT RELEASED"


def test_an_unlearned_part_and_a_missing_row_fail(tmp_path):
    assert _verdict(_rows(tmp_path, acc=0.5)) == "NOT RELEASED"
    assert _verdict(_rows(tmp_path, drop=(3, "ii.xor", "rule-shuf"))) == "NOT RELEASED"
