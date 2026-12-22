# A_ii repair: development screen (2026-12-22, written before any candidate has been taught A_ii here; A and B: yes with the changes marked r2)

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
- **A seed passes** iff the candidate learned it AND lost no arm the original met on that seed, over the five E2 arms and
  (r2) the six harness arms. All eleven carry the stack (`canonical_incumbent` attaches it), so a repair may change them;
  the first draft demanded equality on the harness arms, which could have rejected a good repair. Gains are reported.
- **Candidate checks, once each:** E3 (each stabilizer as strong on its designed input as in the original) and E4 (stack
  self-checks green, text unchanged).
- **Instrument checks (r2; a failure VOIDs, it does not count against a candidate):** each sham equals the original bit for
  bit on all 8 seeds; B8 on seed 8000, every tree; both reds (lr 0 and shuffled labels, seed 8500) do not learn; the two
  learning reads of each arm agree; on the original, the E3 reds are rejected, E3's 1-ulp and loop twins hold, and the
  self-checks are green.
- **Reported, decides nothing except the tie-break below:** first stable epoch, tail accuracy, max accuracy, future-split
  result. E5 (retention) is not run here; it stays in the new prereg, with Luan's report-only ruling.

## Rules, in order
1. **VOID** if any instrument check fails (r2), or the original learns on 5 or more of 8, or the bare learner on 5 or fewer. Back to A and B.
2. **Pass mark: at least 6 of 8 seeds pass, and E3 and E4 hold.**
3. **No pass: PARK.** This reads "not shown", not "refuted", and is no null result under P8, so the patches stay. The A_ii repair is parked and 8100-8129 stay unread. No re-run, no new variant on these seeds.
4. **One or more pass: one winner.** Most passing seeds; then a single method before the combination; then the earlier
   median first stable epoch (a seed that never gets there counts as 400); then K-EI, K-BF, K-COMP.
5. The report gives every arm's count out of 8, and names any candidate that learns 6 or more seeds but fails E3 or E4. It
   still does not pass.
6. A child error stops the screen with no outcome. The partial file is kept and goes to A and B before any second run.

**Why 6 of 8.** At the original's upper bound (p0 0.2209) one candidate passes with probability 0.0021, any of four with
about 0.009. A repair that learns 90% of seeds passes with 0.96, 80% with 0.80, 60% with 0.32, and p1 = 0.4729 with
0.11. So a weak repair is likely to be parked, on purpose: a pass spends the only unread block. (Learning alone; E2 can
only lower these.)

**Predictions (mine, before data):** K-EI, K-BF and K-COMP each learn 0-2 of 8. K-EI-BF is the only one I expect could
pass, and I hold no strong view that it will.

## If there is a winner
A new prereg on 8100-8129 with the safety, no-regression and retention checks kept, frozen after the landing batches with
pins taken from main then. B proposes it is still candidate 1 at alpha 0.0304: no confirmatory seed has been read, and
choosing on exposed seeds does not inflate the error on unread ones. A agrees
explicitly (12:41Z). The new prereg must name the one winner and its place in the series before any data. The screen's
seeds never count as confirmatory evidence. Any later candidate is number 2, at alpha 0.0076. That prereg must also correct
the old one's line calling the harness arms "non-stack arms".

## Runner
screen.py.txt (sha256 1a64a1643d36, r2), in the cloud on Python 3.15.3 free-threaded, scratch home, about 12-15 minutes. It uses
stage B's own trees, children and per-check code; aii_confirm.py and aii_stage_a.py are unchanged. It checks
REGISTERED_PINS and a clean checkout, writes one file that it never overwrites, and self-checks the rules on synthetic rows (14 planted
faults, each must VOID) before it starts. It does not check main's blobs: nothing is claimed about main.

Done so far, none of it teaching a candidate A_ii:
- Rehearsal with the ORIGINAL stack in every tree, seed 8000: it completed, all checks true.
- K-EI-BF on random rows, 50 steps: Benna-Fusi receives exactly the learning event (error 5e-17; original 0.0065).
  Its sham matches the original bit for bit.

Known limit: K-BF's corrections ride on the returned weight for that step only and do not accumulate (Addendum 0's
disclosure); K-EI-BF inherits this. E3 and E4 are the guard.

## RESULT (2026-12-22, run once, finished 13:04Z at head c21214ac14ac): PARK, not shown

File: screen-8000-8007.jsonl (sha256 d2123e742fde). No instrument fault. Original 0 of 8, bare learner 8 of 8 (first
stable epoch 101-141).

| Arm | Learned, of 8 | Arms lost / gained | E3 | E4 |
|---|---|---|---|---|
| K-EI | 0 | none / none | holds | holds |
| K-BF | 0 | none / none | fails | fails |
| K-COMP | 0 | none / none | fails | fails |
| K-EI-BF | 0 | none / none | fails | fails |

All eleven E2 and harness arms are met on 8 of 8 seeds by the original and by every candidate. No candidate learned 6 or
more seeds, so none is named under rule 5.

- **By rule 3 the A_ii repair is parked. 8100-8129 stay unread, no alpha is spent, and the patches stay.**
- **Not close.** No arm but the bare learner was ever stable for 10 epochs in a row. Tail accuracy is 0.50 for K-EI on
  every seed. The best tail is K-COMP's 0.85 on seed 8001; that arm also solved the future read on 8001, 8003 and 8007,
  K-BF and K-EI-BF on 8003 only. Those are single reads of answers that keep flipping (descriptive).
- **The three that move Benna-Fusi off the corrections also weaken the stabilizers.** On the runaway fixture the drive
  settles at 8.57 (K-BF, K-EI-BF) or 7.37 (K-COMP) against the original's 3.20, and E/I's effect falls from 2.53 to 0.22
  or 0.39. They fail E4 on the tick-charge self-check. This is the known limit above: their corrections do not accumulate.
- **My prediction** that each single edit learns 0-2 of 8 held. The combination, the only one I thought could pass, did
  not: changing both stages that each cancel the deposit alone was not enough. Why is not known, and this screen does not say.
