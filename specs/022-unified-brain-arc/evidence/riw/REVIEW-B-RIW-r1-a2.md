VERDICT: CONFIRM (0 blocking), on one condition already owed from B5: the frozen sha must be one where the full gate
is green. Reviewer B, a2 / 9df8384d, 2026-12-03. Read-only, nothing run.

- N1 RESOLVED. `transported_encoder` and `fresh_encoder` are not in the 9df8384d diff, so they are byte-for-byte the
  parent's and only accept width 64. The refusal and its test stand. `make_pool` with no new arguments calls
  `w_in(seed, n)`, the parent's call at n = N. The pinned parent crcs cover it.
- B4 RESOLVED. `_Pool._drive` sums each row's kept columns in ascending order with the same sequential cumsum from 0.0.
  It takes this path only when every row has the same nonzero count k and k < width, so the default dense W_in still
  goes through `drive()` unchanged. Both `percept` and `percept_fed` use it. There is a bit-identity test against
  `drive()`. The cache is keyed on the W_in object. `replace_encoder` and `apply_join` both assign a new array, and
  the one in-place write (`self.w_in[n] = row`, apply_join) happens on the fresh array before any drive. A dense
  joined row makes the counts unequal, so the pool falls back to the dense path, which is correct.
- B5: committed, which is resolved. Still owed: the full gate. 145 passed across five reservoir files is not the gate:
  memory_diagnostic, carried_state, feed_readout and pool_selection also build pools. If the gate forces another
  commit, freeze that sha.

Advisory only:
1. A non-finite input reached on the sparse path loses the dense NaN: `0 * inf` gives NaN in `drive()`, but the skipped
   term vanishes on the sparse path. Fix: when the shape check runs, also refuse a non-finite x on the sparse path.
   The harness inputs are clipped to [0, 1], so this cannot fire in this row.
2. The sparse path can also switch on for a hand-built encoder whose rows happen to have equal zero counts, for
   example one zeroed column. The result is still bit-identical, as long as x is finite. Fix: note this in the
   `_drive` docstring.
