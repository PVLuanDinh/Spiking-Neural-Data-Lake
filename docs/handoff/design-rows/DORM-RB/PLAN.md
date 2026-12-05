# DORM-RB (D-366): re-derive recognizer_bank's runtime use, then fix its dormancy record (g5-builder-2, 2026-11-06)

Written before the probe runs. Base int3 2f5a9c22. Worktree lanes\b2-dormrb-1106 (branch claude/b2-dormrb-1106).

## The claim being corrected
gates/dormancy_gate.py:546-551, the `competitive_learning` "permanent" exemption, says: "its one plausible consumer
(recognizer_bank) is itself not live". Static path at 2f5a9c22 says otherwise: LiveBrain(reasoning=True) is the DEFAULT
(engine/live_brain.py:104) -> converse falls through to the research LakeChat -> spike_chat_lake.py:1467-1481 builds
build_default_cortex(..., enable_recognizer_bank=True) -> reasoning_cortex.py:1030-1034 adds RecognizerBankExpert.
Static reachability is not use (P3), so the record is fixed from RUNTIME evidence only.

## Probe (D-351 method), fixed now
- Throwaway NORD_HOME (tempfile dir), PYTHONPATH = worktree src (snn_data_lake.__file__ printed and asserted),
  .venv-lake, LiveBrain(seed=0) with every default unchanged.
- Turns: a fixed list of 12 generic questions none of the grounded intents claim (facts, why-questions, definitions),
  each passed to converse() once; the list is in the probe file and recorded with the output.
- sys.setprofile + threading.setprofile count Python 'call' events by (file, function) for:
  recognizer_bank.py (every function, split: construction __init__ vs per-query score/answer/recognize),
  competitive_learning.py, and KNOWN POSITIVES spike_chat_lake.py and reasoning_cortex.py (zero there = instrument
  fault, VOID, no reading).
- Output: one JSON with counts, the turns, the replies' first 80 chars, wall time, peak RSS (LIGHTRUN class).

## Reading (fixed now; tightened before the probe ran, because RecognizerBankExpert.score returns 0.0 unless the
## text holds 'recognize'/'classify'/'which pattern' AND >= 8 numbers, reasoning_cortex.py:1036 "inert on ordinary text")
- The 12 turns are ordinary questions; one extra turn, a well-formed 'recognize: <64 numbers>' query, is the
  positive for the per-query path (its counts are reported SEPARATELY and never mixed into the ordinary-turn reading).
- R-USED: on ordinary turns, >= 1 answer()/recognize() call, or a score() returning > 0 -> "itself not live" is FALSE.
- R-QUERIED-INERT: on ordinary turns, score() is called but returns 0.0 every time, no answer()/recognize() -> the
  record says "constructed and polled on the default converse path, inert on ordinary text (score 0); it answers only
  'recognize:' queries" (the recognize turn shows whether that path answers).
- R-BUILT-ONLY: only construction calls -> "reachable and constructed on the default converse path, not queried in
  this probe" (reachability is not charge).
- R-NONE: zero calls with the known positives non-zero -> the record stands; DORM-RB reports that and changes nothing.
- competitive_learning: whichever of the above holds for it is stated too (the exemption is ITS record). Whether
  competitive_learning should be WIRED is out of scope (a design row), not decided here.

## The commit (one change)
Only the reason text of the `competitive_learning` entry in gates/dormancy_gate.py, rewritten to the measured fact with
the probe's file and counts cited. The exemption's status ("permanent") is unchanged unless the probe shows
competitive_learning itself runs, in which case the entry is reported to the orchestrator, not edited by me.
Per-commit gate: dormancy_gate --assert (+ self-check), test files that pin dormancy_gate entries, ruff.
Then g5-reviewer GO/AGREE + enforcer AGREE; the integrator merges.
