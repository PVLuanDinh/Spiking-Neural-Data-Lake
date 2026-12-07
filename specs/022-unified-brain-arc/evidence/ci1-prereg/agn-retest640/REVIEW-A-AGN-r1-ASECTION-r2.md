# REVIEW A final check of A-SECTION-AGN-r1-DRAFT.md r2 (sha256 417024e12098...)

2026-12-03. Reviewer A, design lens, independent of reviewer B. Read only; nothing edited.

## VERDICT: ACK

### The falsified mechanism does not change my ack
My ack was of the CONCLUSION, already narrowed in REVIEW-A-AGN-r1-ASECTION.md: the init row is non-discriminating, and the
trained row is the only operative e-prop evidence. I flagged the builder's "target counts" mechanism as needing a test; it
was not part of what I acked. Reviewer B's count-breaking nulls (across recordings 0.80 / 0.93, uniform-random 0.85 / 0.92)
falsify that mechanism, and they strengthen the conclusion: at init the cosine barely depends on the targets at all, so the
init row is even less informative than claimed. The trained row is unaffected:
- cosine 0.9954 / 0.9946;
- the permutation null at 0.0571 / -0.0496;
- the wrong-sign red at -0.995.
That alone clears the invariant's bar (cos > 0.5, with a reachable red that fires).

The revised mechanism (the target-independent softmax term of the error adds coherently across steps through the W_out
broadcast, while the one-hot terms of varied targets partly cancel) is plausible. It is correctly marked UNVERIFIED, and
nothing downstream depends on it.

### Fold of my earlier items: all done
- The sha is settled: it binds 0b24d0d0b83b... (10,102 bytes, matching the on-disk file I hashed). 288ca8e4 is explained
  as a never-frozen intermediate. The stale "unfrozen" header word is disclosed, not edited (correct: editing would change
  the sha).
- The harness, build and frames shas are pinned in full.
- R-L was re-run at 2 epochs and holds; the 1-epoch original is labelled.
- The init row is marked NON-DISCRIMINATING.
- Also checked:
  - Gate lines quoted verbatim.
  - Normaliser leak 0 with plant counted 50.
  - R5 overlap 0 for seeds 9395-9429 and for the probe set, with a planted overlap detected.
  - c and mean_norm_reached recorded per run.

### Note (no action needed)
The normaliser and R-L bullets appear twice (the r1 text kept below the r2 additions). They are consistent, so this is
cosmetic.
