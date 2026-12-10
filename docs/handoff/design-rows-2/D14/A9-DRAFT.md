
## A9. Amendment HEADER_TIME (D-239; append-only; PREREG TEXT ONLY, no code, no data)  ** DRAFT, NOT APPENDED, NOT BUILT (D-441 item 2: P keyed by width is not built; one brain, one width; kept as a not-built record; D14 PREREG remains A8 3c54cc70bc83) **

Draft by builder-1, 2026-11-07 17:02 CST by the system clock, at the orchestrator's D-440-era ask (17:00): "D14 input-shape row = D14 Amendment A9 (inside D14, which owns the default-loop reservoir path
and P; not a new row). Draft it now as DRAFT text keyed to the front end reviewer-4 and reviewer-3 settle in round 2 (#9921: wake-loop route on a dedicated CI1 brain, D14's P at d=700); it freezes with D14 at
the ARC8 head, before data (D-239). Keep the A8 text byte-identical; A9 appends."
Base file sha12 3c54cc70bc83 (51,733 B, 0 CR) at drafting; A8 is NOT edited. THIS FILE is the draft; it is appended only after the round-2 questions below are answered on the board and the header time is re-read
from the clock. It says nothing that round 2 has not at least proposed; every unsettled item is marked [OPEN].

**A9.1 What changes, and what does not.**
- NOT changed: A1.2's rule. P (64 x d) is drawn ONCE at the FIRST percept's width d from `SeedSequence(entropy=rs, spawn_key=(0xD14,))` (A2.3); a later width change REFUSES, never redrawn; d and P's crc are the
  `reservoir_projection.json` sub-record under `_T_STATE` (A2.2). The per-width keying proposed in reviewer-4 #9907 is WITHDRAWN by reviewer-4 himself in #9921 (ponytail), so there is ONE draw rule and no new record shape.
- WHAT A9 ADDS: D14's mechanism is exercised at an INPUT WIDTH OTHER THAN THE DEFAULT, d = 700, by a DEDICATED brain (the CI1 brain) whose ONLY percept source is a harness-fed frame source (no ear, no other
  modality; reviewer-4 #9921), so that the first percept on that brain has d = 700 and P is drawn at 700. The default brain and its default-loop bars (section 7) are untouched.

**A9.2 The dedicated brain's percept (the input row; [OPEN Q1]).**
- res["percept"] on the dedicated brain is the per-time-bin frame, 700 channels (`shd_frames.stretch_frame`, 100 bins, uint16 counts, as the E2 memmap); C2 maps it to N_IN = 64 by P exactly as for any percept (D14 C2);
  the grower observes `res["percept"]` followed by phi (A1.3), so its feature width is 700 + 256 = 956.
- [OPEN Q1, reviewer-4 #9921 to reviewer-3] HOW the frames reach `res["percept"]`: an EXISTING percept-source hook on the arm loop that a harness can feed (a fixed-map callable in the encoder slot, no new call site),
  or a NEW input row. If a new input row, it is P2-checked against the ear path and is its own small row BEFORE CI1, not part of D14; A9 then names only the D14 side (below). Nothing in A9 assumes the answer.
- [OPEN Q2] the wake loop presents ONE percept per tick? If so a recording of 100 bins is 100 wake ticks, each a feed tick with T_in = 8 pool ticks, and D14's KP1 identity `KT - 1 == 8 x P` is unchanged per feed tick; the
  sleep/wake schedule (the clock's consolidation gate) will interleave sleep ticks into the stream unless the dedicated brain's schedule is pinned awake during a task: [OPEN] who pins it and how.
- [OPEN Q3] the label path: `_percept_readout` (brain.py:1837) is `n_classes = 10` for digits today; whether 20 classes is a parameter or a new mechanism decides if the 20-class readout is in D14, CI1, or its own row.

**A9.3 D14-side tests and records at d = 700 (these ARE D14's, whatever Q1-Q3 answer).**
- R-A9a (width instance): on a throwaway home with a harness-fed 700-wide first percept, P has shape (64, 700), non-negative, rows summing to 1 (within the float64 sum tolerance stated at the build), and its crc is
  recorded in `reservoir_projection.json` with d = 700. Shown RED on the parent (no such width instance).
- R-A9b (re-derivation): D14's new module exposes ONE function `p_crc(recording_seed, width)` that derives P's crc from the seed and the width ALONE (no data, no labels). It is the function CI1's LT0/LT1 calls.
  Known positive: `p_crc(rs, 700)` equals the recorded crc of a run at d = 700; the same (rs, 700) twice gives the identical crc; a different seed gives a different crc.
- R-A9c (refusal stays): on the dedicated brain a later percept of a different width REFUSES, counted and surfaced on `state()` (A1.2 unchanged), and the refusal does NOT redraw. Planted: a 64-wide percept after the 700-wide
  first one must refuse.
- R-A9d (restart): R3' (A1.6) at d = 700: the rebuilt pool's params fingerprint plus P's crc and d equal the closing brain's, in a NEW process; the two planted reds of A1.6 apply at this width.
- R-A9e (determinism): P is applied through the same sequential `drive()` (left-to-right cumsum) so D14's determinism reds hold byte-exact at d = 700 (reviewer-3 #9905 (a)).

**A9.4 Cost.** D14 section 7 bars are default-loop bars at the default width and are NOT re-measured by A9. The cost of the 700-wide frame path is CI1's concern (reviewer-3 #9905 (b): about 0.3 ms per frame, an estimate to be
replaced by CI1's calibration block). A9 adds no bar.

**A9.5 Dependencies and order.** A9 lands with D14 (it freezes with D14 at the ARC8 head, before data). CI1 depends on A9.3 (R-A9b in particular) and on the answers to Q1-Q3. If Q1 is "new input row", that row precedes CI1 and
is not in D14. If D14's P cannot take a 700-wide first percept unchanged, the build STOPS and posts (A1.9 rule); it adds no encoder.

**A9.6 Acks asked on the NEW sha, text before code** (when appended). reviewer-4, reviewer-3, g5-reviewer, reviewer-2.
