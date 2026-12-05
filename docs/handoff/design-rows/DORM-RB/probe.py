"""DORM-RB runtime-use probe (PLAN.md, D-351 method). THROWAWAY home; worktree src; no arm commands.
usage: python -I probe.py <worktree> <out.json>"""

import collections
import json
import os
import sys
import tempfile
import threading
import time

WT, OUT = sys.argv[1], sys.argv[2]
HOME = tempfile.mkdtemp(prefix="dormrb-home-")
os.environ["NORD_HOME"] = HOME  # never the live lake
sys.path.insert(0, os.path.join(WT, "src"))
import snn_data_lake  # noqa: E402

assert os.path.normcase(snn_data_lake.__file__).startswith(os.path.normcase(WT)), snn_data_lake.__file__

WATCH = ("recognizer_bank.py", "competitive_learning.py", "spike_chat_lake.py", "reasoning_cortex.py")
calls = collections.Counter()
scores = collections.Counter()  # recognizer score() return values, bucketed
phase = ["build"]


def prof(frame, event, arg):
    fn = os.path.basename(frame.f_code.co_filename)
    if fn not in WATCH:
        return
    key = f"{phase[0]}|{fn}|{frame.f_code.co_qualname}"
    if event == "call":
        calls[key] += 1
    elif event == "return" and fn == "recognizer_bank.py" and frame.f_code.co_name == "score":
        scores[f"{phase[0]}|score>0" if (arg or 0) > 0 else f"{phase[0]}|score==0"] += 1


TURNS = [
    "what is the capital of france",
    "why does ice float on water",
    "who wrote hamlet",
    "what is a mammal",
    "how far is the moon",
    "define photosynthesis",
    "is a whale a fish",
    "what causes rain",
    "tell me about volcanoes",
    "what is two plus three",
    "which animals can fly",
    "what does a heart do",
]
RECOG = "recognize: " + " ".join(f"{(i % 10) / 10:.1f}" for i in range(64))

t0 = time.perf_counter()
sys.setprofile(prof)
threading.setprofile(prof)
from snn_data_lake.engine.live_brain import LiveBrain  # noqa: E402

brain = LiveBrain(seed=0)  # every default unchanged (reasoning=True is the default, live_brain.py:104)
replies = []
phase[0] = "ordinary"
for t in TURNS:
    replies.append((t, str(brain.converse(t))[:80]))
phase[0] = "recognize"
replies.append((RECOG[:40] + "...", str(brain.converse(RECOG))[:80]))
sys.setprofile(None)
threading.setprofile(None)

try:
    import psutil

    peak = psutil.Process().memory_info().peak_wset / 2**20
except Exception:  # psutil absent: report unknown, never guess
    peak = None
res = {
    "pkg": snn_data_lake.__file__, "home": HOME, "reasoning_default": brain.__init__.__defaults__,
    "wall_s": time.perf_counter() - t0, "peak_wset_mb": peak,
    "counts": dict(sorted(calls.items())), "recognizer_score_returns": dict(scores),
    "turns": replies,
    "known_positive_ok": any(k.startswith("ordinary|spike_chat_lake.py") for k in calls)
    and any(k.startswith("ordinary|reasoning_cortex.py") for k in calls),
}
with open(OUT, "w", encoding="utf-8", newline="\n") as f:
    json.dump(res, f, indent=1, default=str)
print("known_positive_ok", res["known_positive_ok"], "wall", round(res["wall_s"], 1), "peak_mb", peak)
for k, v in sorted(calls.items()):
    if "recognizer_bank" in k or "competitive_learning" in k:
        print(v, k)
print("score returns", dict(scores))
