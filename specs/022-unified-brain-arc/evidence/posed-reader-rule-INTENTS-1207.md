# POSED-READER RULE row: learnability + retention RUN INTENTS r0 (pre-data, 2026-12-07)

Design posed-reader-rule-DESIGN-1207.md r1 + secs 11-13 (A+B confirmed the build 7c1aeabb at 09:28Z; folds built
1a108982). This file is written and committed BEFORE any seed is read. Driver tests/posed_reader_rule_run.py
(sha sent with the board line). Cloud scratch only, every run its own throwaway home, never a live home.

## 1. Seeds

8 fresh: proposed 50182-50189 (repo scan of the 40 most recent origin branches: no claim above 50181; 50182
appears only as the exclusive end of range(50174, 50182)). Claimed only by the coordinator's SEEDS.md board line.
Read ONCE; then spent. The factory `seed` = the seed (reader init + the problem's teach/held item streams); brain
seed 0. No retune, no extension, no re-read.

## 2. Arms (every result names the reader arm)

| arm | problem | reader arm(s) | marker | epochs |
|---|---|---|---|---|
| L1 | ii.twin | RSTDP_BRAIN, RSTDP_D | label_margin_v1, m_r = D1 | 200 judged + 40 held |
| L2 | ii.xor | RSTDP_BRAIN, RSTDP_D | label_margin_v1, m_r = D1 | 200 |
| L3 | composite AND (reader-margin run fixture, both starts) | RSTDP_BRAIN | label_margin_v1, m_r = D1 | 40 judged + 40 held |
| C1 | ii.twin, ii.xor | RSTDP_BRAIN | none (reward path) | 200 |
| RR | ii.twin then ii.xor then c1d, plain and port Brain | RSTDP_D (all three) | label_margin_v1 | see sec 5 |

Constructed parts as in the why-look (2 units, w_in 0.1 x 52, theta 0.5, window 12, feed 0.0). D1 = reader_d1 of
the bound reader (0.2112487).

## 3. Verdicts (pre-data, quoted verbatim from the design where so marked)

Per L1 run, judged on the FULL read (held_out.v1 record, out term included; reader lead reported beside each item):
- SOLVED-HELD = right on all 4 items AND every reader lead >= D1 at epoch 200 AND right on all 4 at epoch 240.
- SOLVED-THIN = right on all 4 at 200, some lead < D1. NOT SOLVED otherwise.
- Prediction: SOLVED-HELD 16/16 (8 seeds x 2 arms). R-ARMS-BYTE-EQUAL predicts the two arms' rows identical.

L2 (ii.xor), design sec 11.1 verbatim: "CYCLING = for every label neuron, max sum |w| over epochs 101-200 <= max
sum |w| over epochs 1-100 + one epoch's bound (items x 0.4506 = 4 x 0.4506 = 1.8025 for ii.xor). GROWTH = above
that (finding)." Prediction: NOT SOLVED and CYCLING on 16/16; branch K read beside (marked: STRUCT cone):
CAPACITY or UNRESOLVED, never SEPARABLE.

L3 (composite): "PATH SHOWN-HELD 16/16 at 40 (50142 cleared 0.2029 by epoch 29; D1 is 4% higher, risk named)"
with D1 = 0.2112 and the stop (design 10.7): "If L3 misses at epoch 40 it is a finding; no extension, no
retune." Tiers as in the reader-margin driver (tests/alpha_reader_margin.py), judged on the full read.

C1: predicted 2/4 constant answer on every seed (exploration failure, why-look d3b5a679). Plus C1-dev (no seed):
the why-look protocol at seed 0 re-run on this build; its answers and |w| norms must equal
g10-alpha-parts-whylook/rows.json for the RSTDP_BRAIN rows (old path unchanged; else INSTRUMENT FAULT).

Beside, every arm, every epoch: label steps, min lead, per label neuron sum |w| and max |w|, share of reader
weights at a clip (design 10.8: "0 by construction; a non-zero value is an INSTRUMENT FAULT").

## 4. Pre-data lines carried verbatim

- Scale (design 7 + 11.2): "Per teach: one extra drive read over the labels (L x n_in multiply-adds) for the lead,
  the same size as the `respond` already done; no new state per reader; D1 computed once at bind in O(n_in)."
  "with no clip, an unsolvable taught problem keeps cycling at a bounded cost per teach (the same
  one-read-plus-at-most-two-deposits as any teach). The growth loop's own stop (attempt cap, or a CAPACITY
  certificate sending the problem to growth) ends it; this row adds no stop."
- Finding (11.3): "posed reader unclipped; magnitude not bounded by design". Owned by the band owner (G3).
- Claim wording: "WITH error-gated label teaching (margin floor D1)", never "under the brain's reward rule".

## 5. Retention read (design sec 4 + 10.9)

- RR1 own (from L1): held_out.v1 record at 240 vs at the first epoch where every lead >= D1: byte-equal expected;
  labelled "deterministic by construction under the gate".
- RR2 others, per seed, on a PLAIN Brain and on a multi_problem_port Brain (one shared population): P1 = ii.twin
  (units 10-11) taught under the rule until SOLVED-HELD's epoch-200 condition holds at an epoch end (cap 200, else
  VOID for that seed); h1 = held_output_record(P1). Then P2 = ii.xor (units 0-1) bound and taught 40 epochs;
  held_out_check(P1, h1). Then P3 = c1d (units 20-21) bound and taught 40 epochs; held_out_check(P1, h1).
  Verdicts per check: HELD / MOVED / UNREAD. Any MOVED = LOSS (P8 finding, no retune; the row does not land on
  live homes until explained). Quoted retention result = the PORT Brain's only (design 10.9: "RR2 on a plain Brain
  is labelled 'near-true by construction (F5: separate readers, shared pool fork only)'. The port Brain (one shared
  population) is the real test, and only its verdict is quoted as the retention result.").
- RR3 rule switch, per seed, plain Brain: ii.xor bound UNMARKED (RSTDP_D) and taught 10 epochs; h0 =
  held_output_record(ii.xor); then ii.twin bound with the rule and taught 40 epochs; held_out_check(ii.xor, h0):
  HELD expected.

## 6. Order

Intents (this commit) -> driver commit -> board line + driver sha to the coordinator -> claim -> ONE run (4
processes, results written per run to OUT.d/ so a container restart resumes without re-reading a finished run)
-> READING.md. No change to intents or driver after the claim except an INSTRUMENT FAULT fix, disclosed.

## 7. Driver and dev observations BEFORE the claim (spent dev seed 0 only; report only, nothing judged)

- Driver tests/posed_reader_rule_run.py (this commit). Instrument smoke (--smoke, seed 0, 3/2/2/2 epochs): every job
  kind runs end to end; no fault. C1-dev (--dev): the why-look RSTDP_BRAIN rows at seed 0 are reproduced EXACTLY on
  this build for both parts (posed-reader-rule-dev/c1-dev-whylook-equal.json): the old reward path is unchanged.
- DEV OBSERVATION that bears on L1's prediction, disclosed before any claim (posed-reader-rule-dev/
  l1-dev-seed0-RSTDP_D.json; one full L1 run on seed 0, RSTDP_D marked): right on all 4 from epoch 134, but
  SOLVED-THIN at 200: min reader lead 0.113 (epoch 151) -> 0.142 (epoch 200), about +0.0006 per epoch, so the
  floor D1 = 0.2112 would be reached near epoch 320 at that pace. Leads sit in the two near-identical pairs
  (items 1~4 low, 2~3 high), so each thin +1 target step on a low item also raises the same label on its
  pair-mates' codes; separation grows slowly, not a stall (no weight at a clip, sum |w| flat). RR2 on seed 0 was
  VOID (P1 not floored by 200) for the same reason.
- This is a dev reading, so any change it prompts is a disclosed, dated pre-data amendment for A+B, not a
  retune by the builder. Nothing in sections 1-6 is changed here. Options sent to A+B (via the coordinator):
  (a) run as written: L1 predicted mostly SOLVED-THIN, the finding being "the D1 floor is not reached by 200
  under the +1-only thin step on this code"; RR2 mostly VOID. (b) Cap 400 for L1 and for RR2's P1 (the dev pace
  says about 320). (c) RR2's P1 solved predicate = right on all 4 (not floors), floors reported beside.
  (d) The runner-up step (design 10.3 says only by dated amendment "if the saturation read shows a stall"; this
  is slow progress, not a stall, so the builder does not recommend it). Builder's recommendation: (b) + (c).

## 8. DATED PRE-DATA AMENDMENT A1 (2026-12-07, A+B ruling relayed 09:47Z). DEV-INFORMED (sec 7, spent seed 0)

Seeds: 50182-50189 CLAIMED, SEEDS.md line 123 (coordinator, 09:47Z). Not yet read.

Ruling: both reviewers pick (b) and refuse (d). On (c) they split: A refuses it (it lowers the floor after dev);
B accepts it (RR2 compares output bits, so the floor is not what RR2 judges). Tie goes to the stricter form, A's:
NO (c). B's reasoning is recorded here as the losing position.

1. The cap goes to 400 for L1 and for RR2's P1 ONLY. L2 (200), L3 (40 + 40) and C1 (200) stay frozen.
2. Every L1 seed also reports its reading at epoch 200 (tier at 200, right count, min lead). L1 is judged at 400
   (right x4 and every lead >= D1), held read at 440. RR1 = held_out.v1 record at 400 vs 440.
3. SOLVED-THIN at 400 is reported as a FINDING ABOUT COST, never relabelled, and never a reason for a runner-up
   step (design 10.3 needs a stall).
4. RR2's P1 "solved" stays at the D1 floor (right x4 AND every lead >= D1 at an epoch end). Right x4's first
   epoch is reported beside. If P1 has not reached the floor by 400, RR2 is VOID for that seed. Every RR2 verdict
   sentence names P1's minimum lead.
5. Every result reports epochs-to-floor per seed against the minimum pair distance (PSP space, |phi_i - phi_j|
   over the held items' posed keys; also the minimum over pairs with different labels). Scale line added: "D1
   costs most where codes are crowded" (the floor is fixed by the reader, so a problem whose items sit close in
   code space needs more thin steps to clear it).
6. The ~320-epoch projection (sec 7) rests on ONE spent seed and is NOT a prediction. The sec 3 L1 prediction
   (SOLVED-HELD 16/16) stands as written; it is judged at 400 under this amendment.

## 9. INSTRUMENT FAULT fix during the run (disclosed)

The pool stopped on RR2-port (first seed): "port append: new unit ids must exceed every held id (append order = id
order)". The driver bound P2 = ii.xor at units 0-1 after P1 = ii.twin at 10-11; a port Brain refuses a lower id.
Fix (f9422f6a): P2 at 20-21, P3 = c1d at 30-31, on both Brains (sec 5 said 0-1 and 20-21). No RR2 result had been
written; the finished jobs (one file each) stand and the run resumes. Nothing else changed. (f9422f6a's comment
line is 103 chars; reflowed in the next commit, no code change.)
- INSTRUMENT FAULT 2 (fix 73ba0aaf): the pool stopped on an L3 job: "reader-margin driver changed: L3 substitution
  refused". A pool worker reused for a second L3 job read the source of the already-substituted `one_run`. Fix: the
  substitution always starts from the module's original function (kept on first use). The guard refused and
  nothing was written. Finished jobs stand; the run resumes. (Comment reflow in the next commit, no code change.)
