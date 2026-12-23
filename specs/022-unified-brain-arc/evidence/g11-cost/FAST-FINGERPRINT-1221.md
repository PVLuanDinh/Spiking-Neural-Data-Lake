# G11 fast fingerprint (2026-12-21): same values, the wake tick's edge sort cached

Branch claude/g11-fast-fingerprint-1221, stacked on PR 126 (fast join), on main b4480db3. The brain
calls the reservoir's continuation fingerprint() on every wake percept (Brain._drive_reservoir); at
1e6 on the PC it was 3.45 s of a 3.98 s wake tick, nearly all `_live_edges`' lexsort over n k edges.

- `_packed_sort`: one np.sort of a packed int64 (post | pre | q - min q), lexsort when the fields
  need more than 63 bits. Same triples.
- `_edges_crc`: the same value as `_crc_arrays(_live_edges())`; the edge bodies' crc32s are kept per
  table object (weak map, a few ints) and folded in with zlib.crc32_combine; served only while the
  table holds the same keys and identical bundle objects in order (sound while bundle arrays are
  read-only; dated note 2026-12-21 in docs/handoff/INCREMENTAL-COMPILE-DESIGN-1205.md).
- Lens A (design) CONFIRM WITH CHANGES: cache the CRC, not 192 MB of arrays at 1e6; one items()
  snapshot; write down the read-only invariant. Lens B (code, mutation runs) CONFIRM WITH CHANGES:
  int64 range overflow and empty bundles in the packer, pre-width and 64-bit-edge test gaps, dtype
  kept for stand-in tables, DELAY in the cache key. All folded.

## Cost, cloud 4-core, one thread (FAST-FINGERPRINT-1221.json)

| n | fingerprint main | now | join main | now (with PR 126) | fingerprint after a join, main | now |
|---|---|---|---|---|---|---|
| 1e4 | 0.023 | 0.0014 | 0.039 | 0.011 | 0.023 | 0.006 |
| 1e5 | 0.303 | 0.021 | 0.524 | 0.113 | 0.293 | 0.094 |
| 3e5 | 1.016 | 0.096 | 1.864 | 0.378 | 1.191 | 0.392 |
| 1e6 | 3.877 | 0.303 | 6.615 | 1.310 | 3.943 | 1.207 |

Every fingerprint (9 per size, born and after each join) is identical to main's. At 1e6 a wake
tick (percept ~0.7-0.8 s + fingerprint) goes from ~4.6 s to ~1.1 s in the cloud; a join from 6.6 s
to 1.3 s. What is left in the cached fingerprint is the crc32 over the state arrays and pre/w
(~180 MB at 1e6), which change or are writable, so they are read every time.

Not built, weighed (research round 2026-12-21, SUMMARY-1221.md): the order-free additive hash as the
edge term would make the post-join recompute O(edges touched) instead of one packed sort (~1 s at
1e6), but it is a new fingerprint scheme: every saved record and journaled params value changes, so
it needs a scheme id, the live-record migration and C+D. With the cache above it would save ~1 s per
join at 1e6, not per tick; held as option 2. A maintained sign-matched count M saves ~0.04 s per join
at 1e6 (two count_nonzero passes): not worth a new maintained invariant now.
