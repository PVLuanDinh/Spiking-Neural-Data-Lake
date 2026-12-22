# A_ii repair: development screen (DRAFT 2026-12-22, written before any candidate has been taught A_ii here; needs A's and B's yes)

**No claim.** Seeds 8000-8007 are all exposed. The result only decides whether one candidate gets a new prereg on the
unread block 8100-8129, or the A_ii repair is parked. Why this and not a lower V floor: aii-stack-repair-prereg-DRAFT.md,
"STAGE A RESULT". V plays no part here; the screen reads learning itself.

## Arms (every one on every seed, E 400)
- Controls: the original stack; the bare learner.
- **K-EI, K-BF, K-COMP:** the frozen r2 patches, unchanged bytes.
- **K-EI-BF (new):** K-EI's and K-BF's edits together. K-EI-BF.patch (5a22ca850c8ae016) is the two r2 patches on one
  file, plus nothing: the only conflict was one context line. No new constant, no new state.
- Each candidate's identity sham. The new one, K-EI-BF-sham.patch (5d54f23512964b49), is the two r2 shams together.

**One-method rule, relaxed for K-EI-BF only.** The prereg let a candidate edit one method, so that a result names its
cause. Stage A shows why one edit is unlikely to be enough: E/I alone cancels the deposit (V 1.01-1.06) and so does
Benna-Fusi alone (0.98-1.00), on 8/8 seeds, so fixing one leaves the other. The cause stays readable, because both
parts run here alone on the same seeds. K-COMP keeps the multiplicative E/I trim, so the same argument applies to it.

## What is read
- **Learned:** A_ii stable at E 400 (solved at each of the last 10 epoch-end validation reads), the prereg's E1.
- **A seed passes** iff the candidate learned it AND met every E2 arm the original met on that seed.
- **Required checks, once per candidate:** E3 (each stabilizer as strong on its designed input as in the original), E4
  (stack self-checks green, text unchanged), B8 on seed 8000, both reds (lr 0 and shuffled labels, seed 8500, do not
  learn), sham equal to the original bit for bit on all 8 seeds, harness arms equal to the original's.
- **Reported, decides nothing except the tie-break below:** first stable epoch, tail accuracy, max accuracy, future-split
  result. E5 (retention) is not run here; it stays in the new prereg, with Luan's report-only ruling.

## Rules, in order
1. **VOID** if the original learns on 5 or more of 8, or the bare learner on 5 or fewer. Back to A and B.
2. **Pass mark: at least 6 of 8 seeds pass, and every required check holds.**
3. **No pass: PARK.** The A_ii repair is parked and 8100-8129 stay unread. No re-run, no new variant on these seeds.
4. **One or more pass: one winner.** Most passing seeds; then a single method before the combination; then the earlier
   median first stable epoch (a seed that never gets there counts as 400); then K-EI, K-BF, K-COMP.
5. A child error stops the screen with no outcome. The partial file is kept and goes to A and B before any second run.

**Why 6 of 8.** At the original's upper bound (p0 0.2209) one candidate passes with probability 0.0021, any of four with
about 0.009. A repair that learns 90% of seeds passes with 0.96, 80% with 0.80, 60% with 0.32, and p1 = 0.4729 with
0.11. So a weak repair is likely to be parked, on purpose: a pass spends the only unread block. (Learning alone; E2 can
only lower these.)

**Predictions (mine, before data):** K-EI, K-BF and K-COMP each learn 0-2 of 8. K-EI-BF is the only one I expect could
pass, and I hold no strong view that it will.

## If there is a winner
A new prereg on 8100-8129 with the safety, no-regression and retention checks kept, frozen after the landing batches with
pins taken from main then. B proposes it is still candidate 1 at alpha 0.0304: no confirmatory seed has been read, and
choosing on exposed seeds does not inflate the error on unread ones. **A must agree to that explicitly.**

## Runner
screen.py.txt (sha256 d74911fc0186), in the cloud on Python 3.15.3 free-threaded, scratch home, about 12-15 minutes. It uses
stage B's own trees, children and per-check code; aii_confirm.py and aii_stage_a.py are unchanged. It checks
REGISTERED_PINS and a clean checkout, writes one file that it never overwrites, and self-checks rules 1-4 before it
starts. It does not check main's blobs: nothing is claimed about main.

Done so far, none of it teaching a candidate A_ii:
- Rehearsal with the ORIGINAL stack in every tree, seed 8000: it completed, all checks true.
- K-EI-BF on random rows, 50 steps: Benna-Fusi receives exactly the learning event (error 5e-17; original 0.0065).
  Its sham matches the original bit for bit.

Known limit: K-BF's corrections ride on the returned weight for that step only and do not accumulate (Addendum 0's
disclosure); K-EI-BF inherits this. E3 and E4 are the guard.
