# read-length-reset: the scripts are retired as executables (2026-12-10)

A+B compose ruling 2026-12-10 (P4c). The driver `drive.py`, its helper `reach_run.py` and the reader `read.py`
are deleted from the tree as executables. They remain evidence: read them at commit `f517a617fbc7` of
branch `claude/land-g3-main-1210` (`git show f517a617fbc7:docs/handoff/read-length-reset/drive.py`). Their last
change is 9ca300813. drive.py hashes itself (LF-normalised) and read.py refuses mixed driver hashes, so any
recorded run stays checkable against that pinned copy.

Recorded results and data are untouched (deleting result data is the owner's call). The design and any
results live in `docs/handoff/READ-LENGTH-RESET-PREDATA-DRAFT-1205.md`.
