# REVIEW A (design lens) of PREREG-CI-IN-AGN.r1-DRAFT.md

2026-12-03. Reviewer A, independent of reviewer B (B's review not read). Read only; the draft is not edited.
Read against: PREREG-CI-IN-PROJ.r5.1.md (parent) and CI1-CLASS-INCREMENTAL/PREREG-DRAFT.md sections 2 and 3.5.

## VERDICT: FIX FIRST (6 items; 1-4 block the freeze)

### Blocking

1. **The decision leaves out the label-free option CI1 already has.** CI1 s2 forbids any front end fit on base-task class
   labels, and s3.5 already fixes a class-agnostic front end: D14's P projection, seeded and non-negative. So for CI1 the real
   choice is AGN vs PROJ (both label-free); ENC is ruled out by CI1's own text. Yet sec. 2 has no PROJ arm, and sec. 4's
   "(a) fails" branch offers the owner ENC, which CI1 s2 forbids. Fixes:
   - Add a PROJ arm: r5.1's PROJ, 4-draw mean, same pool and probe recipe.
   - Make CI1 adoption require RS(AGN) - RS(PROJ) with a lower bound above 0. AGN must earn its training over the fixed
     label-free map.
   - Keep the non-inferiority-to-ENC test (a) as the answer to "does dropping the labels cost us", not as the adoption gate
     for CI1.
   - When AGN fails, the fallback is PROJ (CI1 s3.5 as written), not ENC.
   UNT then stays as the "training charged" control.

2. **Normalisation constants were computed on the scoring speakers.** Sec. 1 uses the frozen normaliser N (norm.npz,
   sha de83e4da). r5.1 fit N on SHD train minus speakers 10/11, which includes validation speakers 6 and 9, the scoring set
   here. The constants c_agn and c_enc (and c for PROJ/UNT) have the same problem if solved on that pass. CI1 s2 says
   validation is "the only place any choice is made", so no fitted quantity may see it. Fix:
   - Refit N on the six learner speakers {0,1,2,3,7,8} only, and re-pin its sha.
   - Solve every c on that set.
   - Extend R5 to cover N and every c: a planted scoring recording in the fit set must be detected.

3. **"One evaluation, no looks" contradicts the add-seeds rule.** Sec. 4 says n = 15, no looks. It then says that if
   underpowered, seeds are added in blocks of 5 up to 30, with "alpha split evenly over the looks taken". Splitting alpha by
   the number of looks actually taken is decided after seeing data and does not control the error rate. Fix: pre-state the
   maximum of 4 looks (n = 15, 20, 25, 30) and the per-look alpha (alpha/4 each, or Lan-DeMets O'Brien-Fleming), with the
   P1-amendment simulation guard: a planted null keeps alpha, and a planted MARGIN effect crosses with power .8 under
   exactly this rule. Also define "underpowered" at n = 15 using the pilot SD, not the observed SD.

4. **The draft doesn't settle where AGN sits in CI1's stream.**
   - CI1 s2 says a front end is "trained from scratch INSIDE the stream, task by task". AGN trains on task-1 recordings and
     is then frozen. State which it is in CI1: frozen after task 1, or retrained or continued at each task.
   - If frozen: frozen weights are allowed state under CI1 s3 item 3. But CI1 s3.5 currently fixes "FRONT END = RAW FRAMES
     ... D14's P", so adopting AGN needs a dated CI1 amendment naming it before CI1 freezes. Say that in sec. 4 and sec. 6.
   - If continued per task: the per-task training is part of CI1's ledger (input call site) and must be tagged there.

### Should fix

5. **Brain-wide adoption on non-inferiority is a P2 question.** Sec. 4 adopts AGN "by P2, as the brain's one input map"
   (replacing ENC, adopted by RESULT-1202) on a non-inferiority result. P2 asks for "better" with a benchmark. Either:
   - scope the adoption to the CI1 brain, with the brain-wide swap left to its own decision; or
   - name the unique capability that justifies a non-inferior swap (label-free training, required by CI1 s2) and say that
     ENC's capability (none beyond accuracy) is not lost.

6. **UNT's input map can be undefined.** An untrained recurrent net may emit near-zero spikes, so c_unt solved to mean
   norm 1.73 may not exist or may clip everything. Apply r5.1 0c's fallback rule to UNT explicitly, and report UNT's mean
   spikes per frame.

### Checked and fine
- The label-free target (next-frame channel-group category, 21 outputs with the all-zero class) and its R-T check.
- The per-step e-prop option built inside the one trainer (P2-clean), and the cosine-vs-BPTT check with its wrong-sign red.
- ENC retrained on the same six speakers, so AGN and ENC differ only in target.
- Probe training on learner speakers and scoring on validation speakers {6, 9}: consistent with CI1 s2. The test split is
  not opened and dev 10/11 are not read.
- The disclosure that AGN shares step 3's target.
- Using AND of (a) and (b) needs no multiplicity correction (intersection-union).
