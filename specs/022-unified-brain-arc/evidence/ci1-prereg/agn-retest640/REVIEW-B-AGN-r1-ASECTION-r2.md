# REVIEW-B on A-SECTION-AGN-r1-DRAFT.md r2 (sha256 417024e12098..., verified) (2026-12-03)

Reviewer B, read-only. Verified on disk: the A-section is 417024e12098970a..., and the frozen prereg is
0b24d0d0b83bca54..., matching the binding line.

## Verdict: ACK

| My item | r2 |
|---|---|
| sha | Settled. It binds 0b24d0d0 (10,102 bytes, LF). 288ca8e4 is explained as a never-frozen intermediate. The stale "unfrozen" header word is disclosed, not edited (correct: an edit would change the sha). |
| 1 R5 | Done. 0 overlap for the encoder training sets (seeds 9395-9429) and for the probe's set against the 1,274 scoring recordings; a planted overlap is detected; the harness asserts it at every run. |
| 2 normaliser by file index | Done: 0 of 5,095; the plant is counted as 50. |
| 3 gates | Quoted verbatim on a7b52b6e. eprop_transport_gate --assert exits 0 with 0 governed findings, and gradient_claim_gate's line is quoted. |
| 4 pins | The full build sha, three harness shas and the frames sha are pinned. |
| 5 R-L 2 epochs | Done: AGN sha equal, ENC sha differs. |
| 6 per-run c | Recorded per run JSON, with mean_norm_reached marking the fallback. |
| reframing | The init row is marked NON-DISCRIMINATING; the invariant rests on the trained row alone. |

**On the falsified mechanism: yes, that is enough for my ack.** My condition was "label it UNVERIFIED, or test it". It was
tested and came back false: the across-recording null reads 0.80 / 0.93 and the uniform-random null 0.85 / 0.92. The
A-section records the result instead of keeping the story, which is P8 owed item 4 working as intended.

The result also strengthens the decision to rest the invariant on the trained row. At init the cosine is high whatever
the targets are, so it could never have been evidence. On trained weights, true targets give 0.995 and step-permuted
targets 0.06 / −0.05, so the check discriminates there. The revised mechanism (at init, the target-independent softmax
term dominates) is correctly labelled UNVERIFIED and carries no downstream weight.

## Cosmetic (no action needed for the ack)

- The older normaliser bullet still says "changes the mean (detected)" next to the new file-index bullet. The file-index
  bullet is the one that answers the frozen text. The duplicate can be dropped in any later revision.
- The R-E line "The bar (cos > 0.5) holds at both" sits just above the NON-DISCRIMINATING judgement. A reader should take
  the judgement as governing; adding "(init row: non-discriminating, see below)" to that line would remove the ambiguity.
