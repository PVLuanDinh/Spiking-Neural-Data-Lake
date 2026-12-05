# CI-IN AGN r1: look 1 (n = 10, seeds 9400-9409), read against the frozen rule (PREREG sha 0b24d0d0, A-section 417024e1)

Harness pilot/agn.py 5092f3f4c971 (unchanged since the A-section pin); reader pilot/read_agn_look.py -> pilot/look_agn_n10.json.
80/80 runs, no errors. Scoring: validation speakers {6, 9}, 1,274 recordings. Alpha per look 0.01 (0.05 / 5 looks).

| arm  | mean RS |
| AGN  | 0.4983  |
| ENC  | 0.5637  |
| UNT  | 0.4997  |
| PROJ | 0.4818  (mean of 4 draws per seed) |
| RAW  | 0.5675  |

- (b) AGN - UNT: mean -0.0014, 98% two-sided bounds [-0.0321, +0.0293]; upper bound below MARGIN 0.05 and lower bound not above 0:
  **FUTILITY, decided NULL for (b)**. AGN's label-free training did not charge over its untrained twin. mde at n 10, alpha .01, power
  .8: 0.040 (below MARGIN, so the null is powered for a one-chance-unit effect).
- (a) AGN - PROJ: mean +0.0164, bounds [-0.0242, +0.0570]: UNDECIDED. mde 0.053.
- AGN - ENC (report only): mean -0.0655, one-sided .05 lower bound -0.0913: dropping the labels costs more than a chance unit here.

## Disposition (sec. 4, applied as written)
- Adoption needs (a) AND (b) (intersection-union): (b) is decided null, so **AGN is NOT adopted; CI1's front end is PROJ** (the
  label-free fixed projection, rebuilt for the CI1 brain only; ENC stays excluded by CI1 s2).
- (b) null: "a null on the scale axis 'encoder training passes', owing one 10x re-test (300 epochs) before any deletion" (P8
  amendment). NULL-RECORD fields: units = 64 hidden encoder units; ticks per run = 30 training epochs over task-1 recordings of six
  learner speakers; seeds = 10; mde = 0.040 RS; retest = PENDING (300 epochs). The per-step e-prop option (a7b52b6e) stays: it is the
  method's trainer, not deleted on this null.
- Stop rule: the text stops at the first look where (a) AND (b) are both decided. (a) is undecided, so look 2 runs for (a) only
  (seeds 9410-9414, AGN and PROJ arms; UNT, ENC and RAW are not needed for a decided contrast). Its result cannot change adoption; it is REPORTED only and is NOT used to redesign the 10x re-test (fixed as the same endpoint,
  bar and control at 300 epochs) [REVIEW-A-AGN-LOOK1 fix 1]. Launched 2026-12-03 ~17:45Z.

## Reading (not a claim)
ENC (labels) beats UNT by about 0.064 and AGN does not move off UNT: the next-frame channel-group target, at 30 epochs, taught the
encoder nothing the probe can use for word identity. RAW (0.568) still beats every 64-wide front end, the same direction CI-IN r5.1
found (the 700 -> 64 bottleneck), which the reservoir input-widening row addresses.

## Folds (REVIEW-A-AGN-LOOK1, REVIEW-B-AGN-LOOK1), recorded BEFORE look 2's number was read
- Stop rule, chosen now: (a) continues at the registered looks (15, 20, 25, 30) until decided or the cap, as sec. 4 is written
  (reviewer B's reading; reviewer A found it valid). (a) carries one registered consequence: the PROJ fall-back is not read as AGN being
  worse unless (a) is decided null. Only the AGN and PROJ arms run after look 1 (the decided (b) needs no more UNT runs).
- NULL-RECORD lives in specs/022-unified-brain-arc/evidence/ci-in-agn-encoder.md (branch claude/project-thread-gseyoc, uncommitted
  until the arc closes), in the null-scale gate's literal form; `null_scale_gate --assert` reads it OK (since = ce73e828, the CI-IN
  arc's closing record). Nothing on a live path is retired by it (the per-step option is reached through eprop_grads).
- Simulation record: pilot/sim_agn.py sha256 213d4607b4109f06..., pilot/sim_agn.json 95a82bc735135c19...: pilot SDs 0.031 (a) /
  0.022 (b) predicted power 0.998 / 1.000 at MARGIN and familywise alpha 0.0115 / 0.0099. Observed at look 1: SD 0.046 (a) / 0.034
  (b); mde 0.053 (a), above MARGIN, 0.040 (b), below it. The pilot under-estimated both SDs by about half.
- UNT (0.500) is above PROJ (0.482): an untrained recurrent e-prop layer already beats the fixed projection by about as much as AGN
  does, which is why (a) sits close; not a registered contrast.
- Did AGN learn its target? AGN's weights differ from UNT's on all 10 seeds (weight sha). The next-frame category accuracy at epochs 0,
  1 and 30 (seed 9400, 200 learner recordings outside task 1; pilot/agn_target_check.json): epoch 0 0.032, epoch 1 0.164, epoch 30 0.171,
  majority rate 0.129. AGN DID learn its target above the majority rate, and the learning PLATEAUED after one epoch (+0.007 over
  29 more epochs). If the target is well
  learned, the null is a TARGET failure and "10x training passes" is the wrong re-test axis; that is disclosed in the NULL-RECORD's file
  before any 300-epoch run.
- Re-test axis (P8 amendment item 2, author proposal for panel review): the registered axis "training passes" is weakly motivated
  by this check, since 30 passes already sit on a plateau reached at pass 1. The null reads as a TARGET / CAPACITY limit, not an
  under-training one. Proposed axis instead: encoder UNITS (64 -> 640 hidden), same target, endpoint, bar and control; it is also the
  axis the reservoir input-widening row moves. Until the panel rules, the NULL-RECORD keeps the registered axis with this disclosure.

## Look 2, contrast (a) only (n 15, seeds 9400-9414; pilot/look_agn_n15_a.json)
AGN - PROJ: mean +0.0262, 98% bounds [-0.0066, +0.0591], mde 0.044: UNDECIDED. Per the stop rule chosen before look 2, (a) continues
to look 3 (seeds 9415-9419, AGN and PROJ only). Look 3 is DEFERRED until the engine landing branch's compose gate and suite run have
had the machine (coordinator request, 2026-12-03 19:45Z); deferral changes no registered rule. Adoption is unchanged: not adopted.
