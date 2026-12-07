# k* record for i.S1C0: de611554 SUPERSEDED by a Dale fault (dated correction, 2026-12-07)

- `i.S1C0.json(l)` in this folder (de611554, k* = 1, "oak fox", m 0.3071) stays on record, **superseded**:
  its k* rested on a column with +0.5 synapses on a sign -1 unit, a column the bind refuses (Dale,
  `grown_feed.check_feed`). It was never a bindable unit.
- **The k* of record is k* = 1 under excitatory (+1) units with Dale-correct columns:**
  `dale-1207/sign-plus1-dale.json(l)` ("oak fox" SEPARABLE_IN_CONE 14/14, m 0.3049 >= T 0.2112; "elm owl"
  CAPACITY_IN_BAND 0.1019). Read at 135da84b's tool; this commit names it as the record, before any seed
  claim (A+B 14:03Z).
- **Finding, not the reading (A's wording):** "Under Dale, an inhibitory grown unit on the a2 output path
  cannot lift this fixture: every subset stays CAPACITY_IN_BAND, margins 0.1007-0.1676 < T 0.2112 on head (f775b38f, Dale-correct -f0 probe)." (Corrected A 15:38Z: the earlier "at margin 0.1008" came from 135da84b's +f0 probe, a probe the bind refuses.)
  (`dale-1207/sign-minus1-dale.json(l)`; its probe used +f0 on a sign -1 unit, which the tool now refuses
  through `bind_checked`; reproducible at 135da84b.)
- Red so it cannot recur (B): every probe, planted and k* read passes `growth_loop.bind_checked` (the bind's
  own sign, finite and Dale checks) before it is read (`tests/test_unit_output_path.py`, 3 reds).
