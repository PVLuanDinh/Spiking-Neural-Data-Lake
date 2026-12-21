# Plan row DRAFT: sleep can only bring back what the 64-entry replay ring still holds (2026-12-21)

Routed by reviewer A (never-forget finding, to the sleep owner = this thread). For reviewers A+B; not built.

## Finding

With replay on, NREM replay decides whether an older memory comes back after conflicting teaching, not REM
(A's reproduction, docs/handoff/G6-REM-RELAX-ROW-1221.md). NREM replays only the learner's ring
(`readout/interaction_learning.py`: `_REPLAY_CAP = 64`, the last 64 wake interactions, oldest dropped at
`del self._replay[:-_REPLAY_CAP]`). So once 64 newer interactions have passed, sleep can no longer rehearse
an older memory: on G2's fixture v0 A came back (the ring still held A); on v1 B's 41 epochs filled the ring
and A never came back under either REM rule. At Luan's scale (millions of neurons, lifelong teaching) 64 is
a vanishing window, which conflicts with never-forget (P4b).

## Row (proposed)

- Name: replay coverage beyond the ring (G6 part (e) owner; touches the learner's ring, R2's ring carrier
  and T058's history line).
- Measure first, change nothing: a census read reporting, per taught task, the interactions since it last
  entered the ring and whether any ring entry still carries it; the red is a planted task pushed out by 64
  newer interactions reading "not covered".
- Then a design choice for reviewers (no value picked here): (a) a larger fixed ring (memory cost linear,
  window still finite); (b) a task-stratified ring (each taught label keeps a reserved share; bounded by
  labels, not by time); (c) replay drawn from the durable lake's episodes (unbounded window, needs the
  journal-out-of-memory path, PR 22 line, and a per-night read budget). Each needs its own redo-exact red,
  since R2 reproduces bouts from the ring carrier.
- Read: G2's fixture v1 with A's teaching outside the ring; success = A returns after a replay-on night
  without B_priv or C_priv falling beyond G2's calibrated delta. Own claimed dev seeds.
- Not touched: brainstem files; the live brain's ring size (any change there goes on Luan's restart list).
