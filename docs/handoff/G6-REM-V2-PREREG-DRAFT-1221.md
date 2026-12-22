# G6 (e) prereg r2 FROZEN 2026-12-21 (A+B confirmed): REM v2 vs v1 in a replay-on night (2026-12-21, for reviewers A+B; NOT frozen, nothing read)

Route: reviewer A's verdict item 2 on docs/handoff/G6-REM-RELAX-ROW-1221.md, with reviewer B's task-C red
folded in. r1 folds both reviewers' reads of r0 (A: confirm with changes; B: confirm for r1 with changes).
Where the two overlap, r1 takes the union; the one conflict is noted under "Tolerance". The `rem_v2` stage
and its reds already exist on PR 116; this read is the only route by which v2 can become an adoption
candidate. r2 folds A's five freeze items and B's read of r1 (B's MEDIUM rewrites the adoption rule, so r2
needs one confirm from both A and B before the read).
Seeds: 50640-50647. PC board SEEDS.md line 191 claimed them 2026-12-21 as "dev use" (kept as history); line 193
AMENDS it, before any read, to "G6 rem_v2 adoption screen (replay-on comparison prereg, PR 116), counted,
single use, never reused", RESERVED SINGLE-USE for this one counted read. Nothing runs on the block, not even
a smoke run, until the frozen prereg has A's fold sha and B's confirm. Driver smoke runs use other seeds.

## Question

In a real sleep night (NREM replay deposits on), does REM v2 (every cascaded row relaxed) recover the older
task A where v1 (argmax row only) does not, without costing the newer tasks B and C?

## Fixture: "v1+C" (G2's fixture v1 plus a third task; NOT G2's v1)

- G2's fixture v1 (`aii_confirm.e5_codes`, blob 62e8621396962bfde17e7f45cbb7739692a50fab at G2's branch head
  05b882928) uses all 52 inputs: A's early inputs are 0-25 and B_priv's are 26-51, and together the 16 codes
  per set cover every input (checked: the union is 26 of 26 in each half). A disjoint task C therefore does
  not fit in 52 inputs.
- Construction rule (frozen as code in the driver before any read):

  ```python
  N_IN_C = 78  # 52 + a third block of 26
  def v1c_codes():
      xa, xp = aii_confirm.e5_codes()  # G2's v1, unchanged
      def pad(x, name, j):              # background on 52-77, below 0.5: early ranks 0-5 unchanged
          r = random.Random(f"e5.fixture.v1c.pad:{name}:{j}")
          return x + [0.5 * r.random() for _ in range(26)]
      def code_c(j):
          r = random.Random(f"e5.fixture.v1c:C:{j}")
          x = [0.5 * r.random() for _ in range(N_IN_C)]
          for i in r.sample(range(52, 78), E5_EARLY):
              x[i] = 1.0 + 0.5 * r.random()
          return x
      return ([pad(x, "A", j) for j, x in enumerate(xa)],
              [pad(x, "P", j) for j, x in enumerate(xp)],
              [code_c(j) for j in range(E5_M)])
  ```

  The learner is `taught_problems.canonical_incumbent(seed, n_in=78)` (same class and stack, 78 wide).
  C has its own row: label `responses[2]`. There are 16 codes per task.
- Disjointness red (in the driver's tests, run before any read): the early synapse sets of A, B_priv and C
  (`_early(u.encode(x), u.t_post)`) are pairwise disjoint. The padded A and B_priv sets must equal G2's
  unpadded v1 sets exactly.

## Teaching (G2's `e5_read` rule, from a PINNED blob)

Settled as "pin the blob" (A allowed either form; B chose this): the codes and the teaching rule come from
`aii_confirm.py` blob 62e8621396962bfde17e7f45cbb7739692a50fab (G2's branch head 05b882928). The driver loads
THAT blob (by `git cat-file`, refusing on a hash mismatch), never G2's moving branch, which is about to change
B's teaching length to a fixed 64 epochs. Learner red (built before the read): the 78-wide learner matches
`canonical_incumbent(seed)` (52 wide) in class, stack class and every constructor argument except `n_in`.

Order stream: `random.Random(f"e5.order:{seed}")`. Each phase is capped at E5_CAP = 300 epochs.

1. A: X_A -> responses[0] until stable, then 59 more epochs.
2. B: X_A -> responses[1] and X_P -> responses[1], until stable.
3. C: X_C -> responses[2], until stable.

All reads are on TAUGHT codes, so they measure retention:
- A = accuracy of X_A -> responses[0]
- B_priv = accuracy of X_P -> responses[1] (taught, not held out)
- B_shared = accuracy of X_A -> responses[1] (B's re-teaching of A's inputs: the CORRECTION)
- C_priv = accuracy of X_C -> responses[2]

## The night (the exact plan)

- Plan: G2's STAGED plan (`E5_STAGED` = `sleep_plasticity_ab.F5_STAGES["STAGED"]`): nrem 128 / rem 64 /
  nrem 128 per bout, 7 bouts, `learner_bout(v, stages, seed * 100 + b)` for b = 1..7. This is the plan of
  G2's reported night and of A's table.
- The trailing NREM re-deposits after REM, and that can undo REM's effect. This is kept on purpose: it is
  the real night the question is about.
- v1 arm: stage name `rem`. v2 arm: stage name `rem_v2`. Nothing else differs (red below).
- Both arms start from deep copies of the same taught learner, with the same bout seeds (paired).

## Arms

| Arm | Plan | Deposits | Role |
|---|---|---|---|
| PRIMARY | v1 vs v2 | on | Decides adoption. |
| TWIN | v1 with bout seeds `seed * 100 + 50 + b` (a second registered rng_seed) | on | Read before any v2 value. Report-only noise line. |
| BESIDE | v1 vs v2 | off (`_deposit` stubbed, as G2 does) | Reported, decides nothing. |

The BESIDE arm is expected to show loss under both rules (A's v1 8000 read).

## Recorded per seed

- Teaching: first-stable epoch per phase (A, B, C) per seed, and any phase that hit the 300-epoch cap. A capped
  seed is still read (the arms are paired) but flagged in the record.
- Before the bout: A, B_priv and C_priv, plus the ring at bout start, classified by code set AND taught label:
  X_A -> responses[0] = A; X_A -> responses[1] = B's overlap; X_P -> responses[1] = B_priv;
  X_C -> responses[2] = C; anything else counted separately.
- B_shared before the bout and after it in EVERY arm (beside A, B_priv, C_priv).
- After the bout, for each arm: A, B_priv and C_priv. Also per-row relax counts (`StageReport.relaxed`),
  presentations, deposits and wall time.
- The per-presentation cost line: v2 runs n_rows relax steps per REM presentation; v1 runs 1.

## Reds for the read itself (built before the read)

1. v1 run twice on one seed is byte-equal (weights and reads).
2. The deposits-on arm deposits at least once. The deposits-off arm never deposits.
3. The v1 and v2 plans differ only in the REM stage name. Same budgets, same seeds, and the payloads differ
   only in `rem` vs `rem_v2` and the profile.
4. Disjointness, as above.

## Tolerance (written now; needs nothing from G2)

- Bound: on any seed, B_priv or C_priv may fall by at most ONE code (1/16) under v2 relative to v1. This is
  fair because the arms are paired: same taught copy, same bout seeds.
- Twin: the v1 TWIN arm is read before any v2 value. If the twin moves B_priv, B_shared or C_priv by more
  than 1/16 on two or more seeds, a "not adopted" outcome is labelled NOISE-LIMITED, not a cost. If the twin differs
  from v1 on A on 3 or more seeds, a "candidate" outcome is labelled NOISE-LIMITED as well (reviewer A).
- A asked for a report-only v1 order twin. B asked for a calibrated tolerance not borrowed from G2's
  deposits-off delta. B's later fixed bound plus the bout-seed twin satisfies both. There is no conflict:
  r1 does not use G2's delta anywhere.

## Adoption rule (written before any read; decides on the PRIMARY arm only)

Which way the rule points depends on Luan's conflict ruling (/mnt/project-files/g6/
LAKE-REPLAY-CONFLICT-QUESTION-1221.md, taken to Luan with G2's ruling). Phase B re-teaches every X_A code to
responses[1], so "A up" means B's correction on those codes is lost: under #2565 that is retention; under
"latest answer only" it is a lost correction. Both branches are written now. Until Luan rules, BOTH verdicts
are printed and nothing is adopted; the ruling picks the branch.

Branch R (#2565, retention). v2 is a candidate only if ALL hold:
1. A: v2 above v1 on at least 3 of 8 seeds and below on none (builder's choice; a screen, so the record must
   not claim that v2 brings memories back more often).
2. B_priv: on no seed is v2 below v1 by more than 1/16.
3. C_priv: on no seed is v2 below v1 by more than 1/16.

Branch L (latest answer only, option 1 or 3). "A up" counts AGAINST. v2 is a candidate only if ALL hold:
1. B_priv (the older no-conflict task): v2 above v1 on at least 3 of the 8 seeds and below by more than 1/16
   on none. The count runs over ALL 8 paired seeds. "Outside the ring" is a LABEL applied seed by seed: a seed
   whose ring holds no B entry (overlap or B_priv) at bout start. The record may say "v2 brings back what the
   ring no longer holds" only from gains on seeds carrying that label.
2. B_shared (the correction): on no seed is v2 below v1 by more than 1/16.
3. C_priv: on no seed is v2 below v1 by more than 1/16.
4. A: reported; any seed where v2 raises A while lowering B_shared is listed as a lost correction.

Twin control on the gain clause (both branches; covers A's item 2): a gain counts only if the TWIN (v1 under
the second bout seeds, against v1) does NOT itself meet the same gain clause (R1 on A, L1 on B_priv);
otherwise the outcome is NOISE-LIMITED.

If the branch Luan's ruling picks fails, v2 is NOT adopted. Then:
- A dated line adds `rem_v2` to `NEW_PLANS_REFUSED`, so new plans are refused and held plans still redo.
- No second attempt is made on these seeds.

A v2 that meets the gain clause but costs C_priv (or, in branch L, B_shared) beyond the bound is a trade. That
trade goes to Luan, not settled here.

## Freeze line (2026-12-21)

FROZEN at PR 116 commit 151174c13 (reviewer A: CONFIRM for freeze with its clause fold, d558bca49; reviewer B:
CONFIRM for freeze with its twin-line fold, 74c89c5e8). Blobs:
- driver src/snn_data_lake/instruments/g6_rem_v2_prereg.py: 4793efd2e73807bb77cc76613576d6387a5a954c
- src/snn_data_lake/engine/staged_sleep_bout.py: 644b9631367e16aa0cfdbeaa5a3df5e1ba0e9059
- aii_confirm.py (codes + teaching rule, loaded by hash): 62e8621396962bfde17e7f45cbb7739692a50fab
One counted read on 50640-50647 with `--counted`; smoke seed used before the freeze: 61000 (unclaimed, not
counted). Any change to these blobs before the read voids the freeze.

## Expectation (stated now)

On fixture v1, B's long teaching fills the ring with B. Under v1+C, C's teaching does the same: more than
four epochs of C leaves only C in the ring. So at bout start neither A nor B is likely to be in the ring on
any seed. The likely outcome is all ties on A.

All ties means "v2 does not help once the ring has lost A". It does NOT mean "inconclusive, try another
fixture". That question belongs to docs/handoff/G6-REPLAY-RING-BOUND-ROW-1221.md.

## If adopted (then, not now)

- Versioning is built: staged-bout.v2, and v1 plans redo exact.
- The red where an older build refuses a v2 bout is built (the one-way door).
- The per-presentation cost line goes into the census.
- Both reviewers confirm before any default change.
- v2 on the live brain goes on Luan's restart list.

## Sample size (P1)

ADDED 2026-12-22, AFTER the counted read. The frozen text had no such section: an omission, found by
`sample_size_gate` when the landing batch was composed. It is a BREACH of P1 amendment items 1 and 3. This records what was and was not fixed before the read.
It changes no rule, threshold or verdict, and nothing below was computed from the counted data.

Fixed before the read (freeze b04479c1b):
- Count: 8 seeds, 50640-50647, paired arms from one taught copy per seed.
- One-shot: the block is reserved single-use on the board (SEEDS.md line 193), so it is read once, whole.
  There was a single look, with no interim read and no extension.
- Smallest effect the rule acts on, in codes of 16: a gain on at least 3 of 8 seeds, a cost bound of 1 code
  (1/16) on any seed. Both were chosen by the builder and reviewers; neither came from a power calculation.

NOT fixed before the read, and not filled in now:
- Measured SD: none was computed. CORRECTED 2026-12-22 (reviewer B; the first version of this line said no paired
  difference had been measured on dev seeds): five paired dev values did exist before the freeze, in
  docs/handoff/G6-REM-RELAX-ROW-1221.md, and nobody took their SD. The v1 twin arm gauges bout-seed noise, but
  it was read inside the counted run, so it is not a prior SD.
- Target power or error rate: none. No power simulation was run, so 8 seeds is an unsized count.

Worked out AFTER the read, from those five dev pairs only (never the counted data): v2 - v1 on B_priv with replay
on is -8, 0, -8, -4, -5 codes of 16 (fixture v0 seeds 8000-8003, fixture v1 seed 8000), mean -5.0, SD 3.3. At that
SD a paired t-test on 8 seeds detects a mean change of about 3.2 codes (one-sided .05, power .8). The rule acts on
1 code, which would need about 70 seeds. This is a rough guide: five values, from mixed fixtures, neither of them
the screen's v1+C.

What follows (reviewers A+B, 2026-12-22): NOT ADOPTED stands as the frozen rule's outcome, and the read is
INCONCLUSIVE on benefit (P1 amendment item 3, P8 item 4). It is not a powered null and does not show that v2 has
no benefit. `sample_size_gate` checks only that the field words are written, so its green here is not compliance.
rem_v2 stays in NEW_PLANS_REFUSED; its stage and driver are kept, since P8 item 4 allows no deletion on an
INCONCLUSIVE read and held plans need the stage to redo.

If v2 ever returns, it needs a new pre-registration with:
- fresh seeds (50640-50647 are spent);
- a paired SD measured on dev seeds of its own fixture, and a count derived from it;
- a fixture that leaves B out of the replay ring at bout start;
- a cost bound on the AVERAGE change, not on any one seed, a rule that v1's own noise twin breaks.
