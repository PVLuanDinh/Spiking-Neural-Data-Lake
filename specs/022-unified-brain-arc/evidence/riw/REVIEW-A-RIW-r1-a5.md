# REVIEW A, PREREG-RIW r1 DRAFT a5 (read-only; nothing run; riw.py sha256 f6ff84815ea2 checked)

**FIX FIRST: 1 blocking item, a text-only fix. Everything else is resolved.**

## My a4 items

- **a4 item 1, IDENTITY handicapped: RESOLVED in s5 and in the code.** In `riw.py`, `calibrate` sets
  `id_scale = s * mean(tiled norm) / mean(rotated norm)`, and IDENTITY is `id_scale * (u @ Qm.T)`. For an orthonormal Q
  that gives the same norm as the s-scaled tile, so the probe's first-layer pre-activation has the same law in both
  arms. The paired fire rule against WIDTH-COPY is sound, and the red can now fail for the right reason.
- **a4 item 2, finding paragraph: RESOLVED.** It now says "cause NOT established", names both readings, and
  pre-registers two dev-seed checks on 9599 only, recorded in the freeze. Neither check feeds a bar.
- **a4 item 3, uneven tile: RESOLVED** (disclosed in s2).
- **a4 item 4, no IDENTITY red at (700, 256): RESOLVED.** The cell keeps the graded leak, so the instrument is still
  checked there.
- **a4 item 5, stale lines: RESOLVED in part.** The header and "15 runs" are fixed. Item 1 below is what is left.

## New items

1. **BLOCKING: s11 contradicts itself on IDENTITY, and s11 is declared "binding where it differs from the text
   above".**
   - Line 161 says: "orthonormal-column N x N_IN map, unscaled; ... no rescale (a4)".
   - Lines 165-166 say: "IDENTITY is rescaled to that same mean row norm".
   - The code's comment at riw.py:187 also says "unscaled", while the code rescales.

   A frozen binding clause that can be read as selecting the handicapped stub is the a4 defect back again, this time
   in the text. *Fix:* rewrite line 161 to say "rescaled by id_scale to WIDTH-COPY's mean row norm (a5); N < N_IN: no
   IDENTITY". Fix the riw.py:187 comment. Re-pin the harness sha.

2. **ADVISORY: norm matching WIDTH-COPY to POOL's phi is acceptable.** It is solved on 100 learner recordings, does
   not depend on the outcome, and is recorded per seed. It leaves REF one probe-draw-paired, norm-matched null. One
   consequence to disclose in a single line: s now depends on the pool's rate (around 0.125), so a cell VOID on rate
   also leaves its REF undefined. Add "a VOID POOL makes P_c VOID".

3. **ADVISORY: the two pre-freeze dev checks should have a pre-stated use.** State that their results change no bar,
   arm or REF in r1. If reading B is confirmed, it is disclosed, not acted on. Otherwise the checks become an
   unregistered fork before the freeze.

Nothing else in a5 adds a blocking problem. Once item 1 is fixed, this reviewer confirms without another pass, if the
diff touches only those lines.
