VERDICT: FIX FIRST (1 new blocking item; B1-B5 resolved in text, with B4 and B5 owed before the freeze). Reviewer B,
confirm pass on a1, 2026-12-03. Read-only, nothing run. I read the a1 draft, the new diff and tests/test_pool_width.py,
and grepped existing tests for callers of the loosened functions (`rtk proxy grep`).

## B1-B5

- B1 RESOLVED. test_pool_width.py pins crc32 literals for W_in, W_in at 300 rows, pre, w and a 20-percept phi chain.
  The default call and the explicit-default call are both checked against them. I take the coordinator's word that
  the literals were measured on a7b52b6e; I did not run anything. Owed: the harness's equality assert against
  make_reservoir (section 5 names it).
- B2 RESOLVED. `transported_encoder`, `fresh_encoder`, `replace_encoder` and `apply_join` read the pool's or the
  draw's own width. In `apply_join` the row check now sits before the assignment of `self.pre/w/n`, and
  test_a_wide_join_row_is_refused_before_any_write checks that n and pre are unchanged. Section 7 now matches the code.
- B3 RESOLVED IN SUBSTANCE. Every cell now uses one input law, with c solved on learner speakers so that each input
  element has the same mean square. Advisory: the text overclaims. Matching the mean square does not give the "same
  distribution". The identity and Gaussian-projection inputs differ in sparsity and in how much clipping they see, and
  a unit's 64 picked raw channels can have very different variances (zero-SD channels map to 0). Fix: write "same
  mean-square drive per unit in expectation", and report per-cell drive SD across units from the timing run.
- B4 RESOLVED IN TEXT, OWED IN CODE. `drive()` is still dense in the diff. Section 7 lists the sparse drive as owed,
  and section 10's budget rule is good. Fix: the frozen sha must contain the kept-column `drive` and a test that it is
  bit-identical to the dense `drive` on a fan-in pool and on the default pool.
  Advisory on section 10: "GPU where the probe is GPU-capable" lets the device differ by arm. Fix one device per row,
  for all arms and all seeds, so device numerics cannot enter a paired difference.
- B5 RESOLVED IN TEXT, OWED. The change is still uncommitted (`git status`: M recurrent_pool.py, ?? test_pool_width.py).
  Section 7 says "gate green on the touched tests". That is too narrow, and item N1 is the proof.

## New

N1. BLOCKING: the loosening breaks an existing test and removes a refusal.
`transported_encoder` and `fresh_encoder` now call `_encoder_shaped(w_random, ..., width=np.shape(w_random)[-1])`,
so a random draw of any width is accepted. tests/test_recurrent_pool.py::
test_the_transported_encoder_refuses_a_random_draw_that_is_not_the_encoder still expects
`transported_encoder(np.ones((256, 63)), _block(2))` to raise with `match="encoder shape"`. The (256, 63) draw now
passes the shape check, and the call raises "the transported block's width 64 is not 63" instead. That message does
not match "encoder shape", so pytest.raises fails, and the gate turns red on a file the a1 commit plan does not run.
`fresh_encoder` loses its width refusal entirely: a 63-wide draw now returns a 63-wide encoder with no error.
Fix, either way works:
(a) Give both functions a `width=N_IN` keyword that the caller passes from the pool (`pool.w_in.shape[1]`), so that
    the default refusal stands.
(b) Keep the loosening, update that test explicitly, and add a fresh_encoder test. Record in section 7 that the
    random draw's width is no longer checked against N_IN.
Either way, the frozen commit needs the FULL gate green, not only the touched tests.

N2. ADVISORY: test_fixed_fan_in_rows_and_prefix_stability dropped the tautological planted-65th check, and now
compares the kept entries with the dense draw. That is fine. Nothing else in a1 blocks under my lens (LIN-EXP, the
numeric planted reds and the n0 rule add no implementation or determinism risk I can see).
