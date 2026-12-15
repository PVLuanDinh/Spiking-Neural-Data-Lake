# G10 protected certificate on the 24 screen sittings: result (Dec 5)

Criteria: g10-protected-certificate-CRITERIA-2026-12-05.md r1 (PR 28 929c173) + addendum 1 (proof rule
form Z, 5179d45). Instrument: PR 44 4ee3e9c (`protect5 OUT SEED WORLD`, `readprotect5 ROWS SCREEN_ROWS`).
Fixture seeds 7 (world 0) and 8900 (world 1), stream B under `combined`, positions 1-12, the same 24
sittings as the capacity screen. Rows: g10-protected-certificate/rows.jsonl; reading:
g10-protected-certificate/reading.json. Fills no rung. SIGNED by reviewers A and B (Dec 5 23:28Z; both recomputed the 24 rows).

Order, disclosed: the run was started right after the form-Z fold was pushed, before its sha reached the
coordinator (the coordinator had said: fold, send the sha, then run). Nothing was changed after the run.

## Table (by the written rule)

| verdict | sittings |
|---|---|
| SEPARABLE (witness with held lines at current weights, accepted on the real reader) | 24 |
| NOT SEPARABLE (form-Z proof) | 0 |
| NO SEPARATOR FOUND | 0 |

Label: SEPARABLE UNDER PROTECTION (24 of 24, threshold 21).

Checks: every unprotected verdict equals the screen's (SEPARABLE on all 24); the carried learner's digest is
unchanged on all 24; no proof row, so no lam.b or residual was written.

Reported beside, deciding nothing: on every sitting only 2 lines per label are free (50 held: the held set
plus every line idle on all of the problem's teach texts); the witness was still found on all 24.

## Reading (reviewers A+B, signed)

Label stands: SEPARABLE UNDER PROTECTION; Stage 1 (P-R2) does not open. The order slip voids nothing (0 proof
and 0 no-separator rows, so the proof rule decided no row). Cost on these sittings is 3.0 to 18.0 times fresh.

Signed wording (replaces the criteria's "growth as built is the wrong tool", which goes one step past the
data): "With every held line fixed at its current weight, a separating setting on just the 2 free lines per
label exists on every slowed sitting. This is existence, not reachability: it does not say the learner can
find that setting quickly. The cost of 3-18 times fresh is the learning rule's path to a setting that
exists, not missing capacity. So growth is not what this cost calls for."

Next row (both agree on order): (1) a deterministic, report-only fixture look at the step (criteria
g10-free-step-look-CRITERIA-2026-12-05.md, written before it runs); (2) only if the look shows a small step,
one pre-registered learning-side candidate (step on free lines scaled by the share of lines left free),
judged against the route line (at most 2x fresh on problems 1-12, both co-primaries, 0 lost); (3) "grow when
slow" stays its own row, only if the look says step size is not the cause. Any change reaching the live chat
learner is Luan's own yes.

## Sample size (P1)

A fixture look, not a measurement. measured SD: none. effect: a verdict change on a sitting. target: the 24
screen sittings. looks: one. spending: none. futility: MIXED reads NOT RESOLVED. cap: 2 seeds, 24 sittings.
