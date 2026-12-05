# REVIEW-B on the CI1 v7 SIZE amendment and A-section r3, KERNEL + ENFORCER (2026-12-04)

Hashes verified before reading:
- PREREG-v7-SIZE-AMENDMENT-DRAFT.md: sha256 4e096202f9cf68633f7019bc0908efc58caab0a4cac7bd848970e8c7bf2730bc (matches).
- A-SECTION-CI1-v6-DRAFT.md: sha256 11fcdff2b9edfb0788ababdd332cef102560cacdebeafd5460010e3dd0578796 (matches).

Code was read at c5b0cd06 (log ca02ab8d -> 342cdc05 -> c5b0cd06). Read only; nothing run.

## Verdict: A-section r3, ACK. v7 amendment: ONE required disclosure (D1), then ACK with no further round

### My r1 blocker (R1) is closed (A-section r2, ca02ab8d)
- `Ledger.tapped_observe` now appends to `inputs` only AFTER the engine's `observe` returns.
- `run_task` takes the `_neuro_feed_refusals` delta (r0 .. refused) and VOIDs on a refusal or when observed != fed.

### The v7 amendment
The owner's ruling is quoted verbatim, and s9 reserves cost knobs to the owner, so the amendment is in scope. A1-A4 are
mechanical caps:
- 50 per class per task, in v6's seeded order, the same for every arm;
- a fixed 300-recording dev subset, 15 per class, from crc32(b"ci1_dev_subset"), the same everywhere;
- the front-end fit on the capped task-1 list;
- M unchanged.

The SE disclosure (about 1.2 to 2.9 pp) and the "mde above 3 pp means INCONCLUSIVE, never a refutation" line are
correct and in the right place.

**D1 (required, P8 owed item 4: unprompted disclosure).** The cap changes arm R's handicap by about 5x, and the text
does not say so. Under v6, R's equal-count cut cost about 40 of ~494 live recordings at task 2 (about 8%). Under v7,
with M = 20 per class unchanged and a 100-recording task:
- task 2: the store holds 40, so R trains on 60 live + 40 replay (40% of current-task data removed);
- task 3 onward: n_replay = 50, so R gets 50 live (half removed).

The store now holds 40% of each past class's seen data, against about 8% under v6. So R is a much stronger replayer of
the past and a much weaker learner of the present than in v6. Any E-vs-R reading, and M2's VOID floor
(ACC_final(R) − ACC_final(P_NAIVE)), shift in ways the paired cap does not cancel, because the cap does not apply
"equally" to R. Add a paragraph to "Disclosed consequences" with these per-task counts. State that v6's M is kept
deliberately, or put M scaling (≈4 per class keeps v6's store-to-stream ratio) to the owner as a rule change. Keeping
M = 20 is acceptable if disclosed.

### Notes (no action needed for the ack)
- **Fixed dev subset.** Scoring every seed on the same 300 makes between-seed variance omit test-sample variance. The
  seed CI is then a statement about these 300 recordings. Say so in one clause beside the SE line.
- **342cdc05.** It changes default-path arithmetic (`_mathutils.dot`, `growing_learner._cosine`), not only CI1's. Any
  frozen record whose known answers were pinned at bit level on an earlier head is not re-read on this head without its
  own re-pin. The amendment already says no CI1 seed mixes heads.
- **Calibration.** Re-measures the A5 cost estimate. Before the counted block, print the projected mde at the seed cap
  beside the 3 pp effect, so INCONCLUSIVE risk is visible before seeds are spent.
