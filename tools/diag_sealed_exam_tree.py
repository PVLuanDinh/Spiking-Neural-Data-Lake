"""Diagnostic (2026-12-14, PC battery reds on the sealed exam's CPU/child reading): prints, for each
fixture sitting, the process tree under the examinee pid and what _cpu_seconds reads, at the first
turn and at the end. Scratch dirs only; nothing persists. Run from the repo root:
    python tools/diag_sealed_exam_tree.py
"""

import os
import sys
import tempfile
from pathlib import Path

import psutil

SRC = str(Path(__file__).resolve().parents[1] / "src")
sys.path.insert(0, SRC)
os.environ["PYTHONPATH"] = SRC + os.pathsep + os.environ.get("PYTHONPATH", "")  # the children too
from snn_data_lake.instruments import sealed_exam as se  # noqa: E402

print(
    f"python {sys.version.split()[0]} exe {sys.executable} base {getattr(sys, '_base_executable', None)}"
)
print(f"prefix {sys.prefix} base_prefix {sys.base_prefix} os {os.name}")
real = se._cpu_seconds


def tree(pid):
    try:
        p = psutil.Process(pid)
    except psutil.Error as e:
        return [f"  pid {pid}: gone ({type(e).__name__})"]
    out = []
    for q in [p, *p.children(recursive=True)]:
        try:
            t = q.cpu_times()
            out.append(
                f"  pid {q.pid} ppid {q.ppid()} status {q.status()} cpu {t.user + t.system:.4f} "
                f"cmd {q.cmdline()}"
            )
        except psutil.Error as e:
            out.append(f"  pid {q.pid}: {type(e).__name__}")
    return out


def spy(pid):
    got = real(pid)
    print(
        f" _cpu_seconds({pid}) -> {got}; past_launcher -> {se._past_launcher(psutil.Process(pid)).pid}"
    )
    print("\n".join(tree(pid)))
    return got


se._cpu_seconds = spy
for kind in ("rote", "forker"):
    with tempfile.TemporaryDirectory() as tmp:
        print(f"== {kind}")
        job = {"tag": kind, "problem": "i.S0C1", "seed": 9900, "split": "validation", "cap": 96}
        _, got = se.administer(Path(tmp) / "exam", Path(tmp) / "home", job, se._fixture(kind))
        print(
            f" receipt: boot {got['examinee_boot_cpu_s']} cpu {got['examinee_cpu_s']} "
            f"children {got['examinee_children']}"
        )
