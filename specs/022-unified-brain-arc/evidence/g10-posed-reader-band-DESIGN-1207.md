# POSED-READER BAND ROW: a ratchet clip on posed readers' weights at the borrowed w_max (DESIGN r0, 2026-12-07)

**Correction, dated 2026-12-23:** the next line's "nothing built, nothing run" was true of r0 only. The band is built
(section 9) and stage B read seeds 50198-50205 on 2026-12-07 (posed-reader-band-stageB-50198/README.md). See section 13.

Owner: G3 (band owner, PR 23). Draft only; nothing built, nothing run. Raised by the posed-reader rule run (PR 57
02e57627, signed by A and B): on the unsolvable L2 (ii.xor), reader weights grow without bound (16/16; sum |w| about
+0.21 per epoch per moving neuron, max |w| 0.37 -> 5.3 over 200 epochs). Earlier finding (PR 57 cbbdcf57): "posed
reader unclipped; magnitude not bounded by design". A and B asked for the grown band's form: a ratchet at the
borrowed w_max that branch K already uses, so reader states are certifiable in band. A live posed caller of the
rule waits for this row; the rule's code may land dormant once its teach-cap stop is in.

## 1. Code facts (PR 23 d61aea55 and PR 57 02e57627)

- Every write of a posed reader's weights goes through `SpikingInteractionLearner._deposit`
  (readout/interaction_learning.py ~501-548): `n.reward(d)` (w += lr x d x e), then NACA and the stack, both None
  on posed readers (PR 57's `reader_d1` asserts it). Two callers on the posed path: the label-gated path
  (`PosedActor._reader_label_1a` -> `learner.interact`, PR 57 ~2220-2245) and the legacy reward path (unmarked arms,
  producer feedback). No posed reader write is clipped today.
- The borrowed band: `canonical_out_w_max(n_labels, seed)` (posed_problem.py ~1274) = `label_band` of the canonical
  stack = 4.0 (read just now for seeds 0, 1, 50182). Branch K's SEPARABLE needs |w| <= this w_max and margin >=
  max(D1, 1e-6 x scale); D1 = 0.2112487 on these readers.
- The ratchet form exists: `grown_code.clip_to_sign(..., band=, prior=)` caps each synapse at max(band, |prior|).
  Reader weights are signed and carry no Dale sign, so the reader clip is the magnitude half only.

## 2. Measured from PR 57's spent job files (no new run; read from jobs.tar.gz rows' max_abs)

L1 (ii.twin, label_margin_v1), RSTDP_D rows (the two arms are identical):

| seed | first epoch at the D1 floor | max |w| at that epoch | first epoch with max |w| > 4.0 |
|---|---|---|---|
| 50182 | 314 | 14.123 | 164 |
| 50183 | none by 400 (THIN) | (22.727 at 400) | 126 |
| 50184 | 257 | 7.942 | 204 |
| 50185 | 211 | 3.996 | never |
| 50186 | 251 | 6.504 | 215 |
| 50187 | 196 | 2.098 | never |
| 50188 | 200 | 2.174 | never |
| 50189 | 196 | 2.101 | never |

So on 4 of 8 seeds twin reached the floor only after its weights passed 4.0 (to 6.5-14.1). L2 passed 4.0 on every
seed (4.93-5.69 by 200). L3 (composite) rows record no reader |w|: unknown.

**Pre-data risk, said now:** under a clip at 4.0, the four seeds that floored above the band may not reach the D1
floor. If that happens it is a DESIGN CONFLICT (w_max against D1 x scale) for A and B, never a threshold change.

## 3. Rule

- One opt-in learner attribute, set only by `PosedActor` from its bind row: `learner._g9_reader_band` = the band
  (float) or None. None (the default, the chat learner, every unmarked reader) = today's code byte for byte.
- In `_deposit`, right after `n.reward(d)` and before `_record_synapse_delta`: when the band is set, each synapse
  i takes `copysign(min(|w_new[i]|, max(band, |w_old[i]|)), w_new[i])`, `w_old` being its value before this
  deposit. Inside the band a weight stays inside; above it (an over-band start) it never grows and may shrink.
- The band value is read by the one accessor (`canonical_out_w_max(len(labels), seed)` -> `label_band`), recorded
  in the bind factory as `reader_band` = {"form": "ratchet_v1", "w_max": 4.0}, and refused at bind if it differs
  from the accessor's value (as `out_w_max` is for out_v1).
- One-way door: the factory field `reader_band` is refused by older builds (exact field set). Replay recomputes
  every deposit with the recorded band, so a marked actor replays byte-identical; unmarked rows replay unchanged.
- Live: once this row lands, a new live posed bind carrying `reader_teach label_margin_v1` must also carry
  `reader_band` (the same live-home check as READER_RULE_LIVE). Live use still needs Luan's yes.
- Certificate: a marked reader whose every weight started in band stays in band, so branch K's |w| <= w_max holds
  by construction; over-band starts keep today's OVER_BAND_START label.

What the clip does NOT do: it treats the magnitude, not the cause. The cause (PR 57 finding 2) is the uncentred
+1-only thin step on items already right, which never balances on an unsolvable code. Centring that step is a rule
change and belongs to the posed-reader rule row; this row only bounds the magnitude.

## 4. Measurement (pre-registered before any seed)

Stage A, dev only, report-only, on PR 57's SPENT seeds 50182-50189 (labelled "dev, spent seeds, not a reading"): re-run
L1 (both arms), L2 and L3 (S-high and S-low) with the clip on, unchanged otherwise. Report per seed: epoch at the
D1 floor (or none by 400), max |w| per epoch, share of deposits that touched the band, min lead at 400. Purpose:
size the conflict in section 2 before fresh seeds are claimed. If L1 floors on fewer than 6 of 8 seeds under the
clip, stage B is not run; the conflict goes to A and B first (options listed in section 6, none chosen here).

Stage B, judged, on 8 fresh seeds (asked of the coordinator after A+B confirm), driver = PR 57's
`posed_reader_rule_run.py` with the marker on and nothing else changed:
- L1 twin, RSTDP_D primary, RSTDP_BRAIN beside: SOLVED-HELD / SOLVED-THIN / NOT SOLVED by 400, as PR 57.
- L3 composite AND, S-high and S-low: PATH SHOWN-HELD at D1, as PR 57.
- L2 xor: the boundedness check, max |w| <= max(4.0, max |w0|) at every epoch (exact, every synapse). Any breach
  is a FAULT.
- Retention RR1-RR3 re-read as PR 57 (held_out.v1 byte-equal), on the clipped runs.
Predictions (pre-data): L2 bounded 16/16 (by construction); L1 floors on the 4 seeds whose unclipped path stayed
in band, and on the other 4 only if the clipped path finds a separator inside the band (unknown); L3 unknown.

## 5. Reds (to be written first, their intents in their own commit)

1. Band None: `_deposit` is byte-identical to today (golden weights over a fixed deposit sequence, chat learner and
   an unmarked posed reader).
2. Band set: after any deposit (label +1, label -1, thin +1, reward-path d), every synapse |w| <= max(band, |w_old|).
3. A deposit that stays inside the band is bit-equal to the unclipped one.
4. An over-band synapse never grows and may shrink.
5. `_last` and the returned deltas are the APPLIED change under a band (Q2), so recorded synapse deltas match the
   weights.
6. Replay of a marked bind + teach rows is byte-identical after restart; an older build refuses the bind factory
   by its field set (git show).
7. A bind whose `reader_band.w_max` differs from the accessor is refused.
8. The band equals branch K's borrowed w_max (`canonical_out_w_max`) on the same reader (pinned equality).
9. `reader_d1` and `behaviour_digest` are unchanged for unmarked readers; a marked reader's probe uses the band.
10. An L2-shaped fixture taught 200 epochs: max |w| stays <= 4.0 at every epoch.

## 6. Open for A and B

- Q1. Scope: every posed reader write (label path and legacy reward path) when marked (recommended: one rule for
  every posed reader), or the label_margin_v1 path only?
- Q2. Report the applied (clipped) delta in `_last` / the returned deltas (recommended: the record must match the
  weights), or keep the raw delta and record the clip apart?
- Q3. Stage A on spent seeds as the sizing step before fresh seeds (recommended), or go straight to stage B?
- Q4. If stage A shows the conflict, the options to put to you (none chosen): (a) centre the thin step (rule row);
  (b) a reader band derived on its own (its own design, preregistered, as the grown band's section 4 required);
  (c) accept SOLVED-THIN under the band as the honest state and label it. The threshold D1 is not on the list.
- Q5. Where it is built: the rule code is on PR 57's branch, not yet in PR 23. Recommended: merge PR 57's head into
  PR 23 first (I own PR 23's merges), then build this row on PR 23.

## 7. Scale line

One compare per synapse per deposit (n_in = 52 per reader neuron today): O(n_in) per deposit, no memory. At millions
of readers it is the same per deposit; the band is one constant per population, read once at bind.

## 8. r1 (A and B CONFIRM FOR STAGE A, 11:04Z, relayed; union folded, pre-data)

- Q1: every write of a MARKED reader's weights, on the label path and the reward path. Placement: the clip runs
  at the end of `_deposit`'s weight writes (after reward, NACA and the stack; the last two are None on posed
  readers), with the prior taken at the start of the deposit, so any writer inside a deposit is covered. Added
  red 11 (static): the source scan lists every writer of a reader neuron's `w` (RSTDPNeuron.reward; `_deposit`'s
  NACA and stack lines; the restore/load paths, which restore and do not learn). Every learning writer is inside
  `_deposit` before the clip. A new writer fails the red until it is listed and covered.
- Q2: `_last` and the returned deltas are the APPLIED change. Added: a per-learner count of clipped synapses
  (session only, outside every snapshot), read per epoch by the drivers (`clipped` per epoch row). Added red 12:
  a replayed clipped teach is byte-equal to live.
- Q3: stage A first, report-only, on PR 57's spent seeds 50182-50189. The stop is written here, before it runs:
  **if L1 (RSTDP_D) reaches the D1 floor by 400 on fewer than 6 of 8 seeds under the band, stage B is not run** and
  the order below starts. L3 records the reader's max |w| per epoch this time (and L1, L2 as before), plus the
  clipped count.
- Q4, the order, fixed now (D1 stays fixed throughout):
  1. Centre the thin step: +1 on the target and a matching -1 shared over the other labels (-1/(n-1) each). It is
     a NEW rule version `label_margin_v2`, with its own pre-data intents, a dev run on the spent seeds under the
     band, then fresh seeds. Trigger, by dated amendment: L2's measured drift (sum |w| about +0.21 per epoch per
     moving neuron, max |w| 0.37 -> 4.93-5.69 by 200, PR 57 02e57627).
  2. If centring also fails, SOLVED-THIN is accepted and labelled as a code finding: "twin's near pairs cannot
     carry D1 in band". It goes to the encoder/readout rows, with the cost stated.
  3. No reader-specific w_max (B's stricter form). A bound chosen so that L1 passes would be tuning, and it would
     break the one shared w_max that branch K certifies against.
- Q5: PR 57's head 02e57627 is merged into PR 23 (191008d5), branch to branch only. The build sits on PR 23.
- Exact read: xor RSTDP_BRAIN stopped, recorded UNRESOLVED (out of scope, not read); no checkpoint/resume.

Stage A driver: PR 57's `tests/posed_reader_rule_run.py` with the band marker on and `clipped` plus reader max |w|
added to the L3 rows. Nothing else changes. The output goes to evidence `posed-reader-band-stageA-dev/`, labelled
"dev, spent seeds, not a reading".

## 9. Build record (2026-12-07)

Reds' intents at 6a54f816 (own commit, before the build). Build on PR 23:

- `interaction_learning.py`: `_reader_ratchet(w, prior, band)` gives |w_new| <= max(band, |w_prior|) per synapse.
  It runs at the end of `_deposit`'s weight writes, with the prior taken at the start of the deposit. `_last`
  deltas are rewritten to the applied change. `_g9_reader_band` and `_g9_reader_clipped` are class defaults
  (None and 0) and are left out of `_state_attrs`, so snapshots are byte-identical with the band off or on.
- `posed_problem.py`: `READER_BAND_FORM = "ratchet_v1"`; factory key `reader_band` (shape checked); the bind
  refuses a `w_max` that differs from `canonical_out_w_max(len(labels), seed)`; the staged learner on restore
  copies the band.
- `brain.py`: READER_BAND_LIVE: a new posed bind on the live home must carry the band (after READER_RULE_LIVE).

Fixture changes after the intents commit (disclosed, none loosens a bar):
- `_bind_banded` calls `_bind` directly with the rule, m_r and band (nesting `_bind_marked` double-deleted the
  wrapper).
- Reds 6/12 and 10 plant the ACCESSOR `canonical_out_w_max` at 0.5 (bind, check and replay all read it), since
  the canonical 4.0 is reached only after ~150 epochs. Measured before planting: ii.twin's unbanded max |w| is
  0.372 at bind, 0.579 after 5 epochs, 1.374 after 20. ii.xor's reader does not move after epoch 1 on this
  fixture (max |w| stays 0.372), so both reds use ii.twin for 20 epochs, not xor for 40. Red 10 is renamed
  "a growing reader stays bounded"; its unbanded control must cross 0.5 and does.
- Red 11 (static writers): the actual writer set is RSTDPNeuron.reward, `_deposit`, and `r_stdp.__init__`;
  `load_state_dict` restores and is not a writer.
- Red 9 uses `reader.load_state_dict(reader.state_dict())`, the real restore path.
- Two existing reds now also carry the band on their live-home binds, the same way PR 57 added the rule:
  `test_posed_reader_rule.py::test_r_live_home_marked_a_live_home_takes_a_marked_bind` and
  `test_g10_unit_answer_path.py::test_r_plain_is_refused_on_the_live_home`.

Result: tests/test_posed_reader_band.py 16 pass; related set (13 files + band + rule) 328 pass, after the
second fixture above.

## 10. Stage A driver (before any stage A row)

`tests/posed_reader_band_stageA.py` imports PR 57's `tests/posed_reader_rule_run.py` unchanged and adds only:
- one class-level wrapper of `Brain.bind_part_d_reader`: a bind carrying `reader_teach` also gets
  `reader_band {ratchet_v1, canonical_out_w_max(len(labels), seed)}` (4.0); unmarked C1 binds stay unmarked;
- `band` and `clipped` in the per-epoch weight stats (L1, L2, C1; RR rows carry no weight stats, as before);
- L3: the driver's job body with one more asserted single-source substitution, a per-epoch `band_rows` entry
  (reader max |w|, band, clipped) after the epoch's steps;
- its own `main`, the driver's job list and resume rule, with the band installed in every spawned worker.
Seeds 50182-50189 (spent). Output: evidence `posed-reader-band-stageA-dev/`, labelled "dev, spent seeds, not a
reading". Stop rule as in sec 8 Q3.

Smoke on dev seed 0 (not a result): every job kind ran end to end; L1/L2 rows carry band 4.0, C1 rows band
null; one L3 job (S-high, 80 epochs) ran in 53 s with checks all true and 80 band rows.

## 11. A+B GO for stage A (11:19Z, relayed), lines recorded before the run

1. "No teach cap in this stack (pre-merge); the cap is 400 epochs, equal to the driver's L1/RR2 teach length; L2
   shows the band alone." Stage B on fresh seeds runs with PR 57's cap merged.
2. The xor difference between the reds and PR 57's L2 rows, named. It is the EPOCH CONTENT. The reds' `_epoch`
   (test_posed_reader_rule `_items`) replays epoch 0 of seed 0's teach stream, in the same order, every epoch.
   The driver walks `teach_epochs(seed, N)`, whose item order changes each epoch. Measured on the reds' own
   bind (seed 0, RSTDP_BRAIN, marked, unbanded), 4 label steps per epoch in both forms:
   - fixed epoch 0 repeated: max |w| 0.3725 at epochs 1, 10, 20, 30, 40 (the epoch's deposits return the
     weights to the same point; max change from bind 0.0529 at epochs 1, 5, 20, 60);
   - the seed's stream: 0.3725, 0.3817, 0.4206 (epochs 1-3), 0.685 (10), 1.003 (20), 1.546 (40).
   Marker, lr, horizon and seed are not needed to explain it: the stream alone reproduces growth on seed 0.
   Both forms reach weights only through `_deposit`, so the reds and the run exercise the same write path; the
   band reds use ii.twin, which grows under the fixed epoch too.
3. Built-in check (B): stage A must show clipped > 0 on L2 on every seed and arm, and on L1 for the four seeds
   that floored above 4.0 in PR 57 (50182, 50183, 50184, 50186). Zero on any of those = INSTRUMENT FAULT: no
   reading, back to A and B. Checked first, before any other number is read.
The 6-of-8 stop, the dev label and the Q4 order stand.

## 12. Stage B INTENTS (A+B 14:00-14:06Z, relayed; pre-data, before the seed claim)

**Hypothesis label:** "band removes the pair-mate runaway". It is a hypothesis.

**Build:** PR 23 at 633b3492 or later.
- The band is in (426f8504) and PR 57's posed-reader rule with its teach cap is merged (ba6017b4).
- Cap fix 633b3492 (reds 5a42360b): the door's cap check passes a SOLVED reader, so G9_SOLVED_FROZEN refuses
  it by name. Before the fix, a solved reader at its cap was refused as "POSED_TEACH_CAP: ... unsolved".

**Seeds:** 50198-50205. These are fresh, and claimed after this commit. The coordinator approved the block.
The repo scan of 50190-50240 hit only 50190 (reserved for the unit-source re-cut), 50235 and 50238.

**Driver:** `tests/posed_reader_band_stageB.py`, written after the claim and sent to A+B before any run.
- It uses the merged `posed_reader_rule_run.py` (the cap rides every marked bind) and stage A's band wrapper
  (`band`/`clipped` per epoch, L3 `band_rows`).
- Changes against stage A, and nothing else:
  1. **L1 is judged at 360 and held over 361-400** (A+B option (a)).
     - Why: A's per-problem cap ruling counts held epochs as teaches. 400 + 40 epochs is 1,760 events, past
       twin's cap of 1,600.
     - This is dev-informed: stage A's first floors were at 196-240.
     - Label: "SOLVED-HELD by 360".
     - RR2's P1 stays at 400 (its teaching ends at the solve).
  2. **L1 freeze tail**, after epoch 400, on every job whose verdict is SOLVED-HELD or SOLVED-THIN:
     - take `held_output_record("ii.twin")`;
     - send the real `{"op":"solved"}` through `_g9_apply_source`;
     - send one more teach. It must be refused with G9_SOLVED_FROZEN by name, and with no POSED_TEACH_CAP. Under
       the fix the freeze is the first refusal, at the cap as below it;
     - one read; `held_output_record` must be byte-identical to the one taken before the solve.
     - A NOT SOLVED L1 job takes no solve op. Its next teach must be refused with POSED_TEACH_CAP, and it must
       appear in `unsolved_at_teach_cap`.
  3. **L2-CAP tail**, after the frozen 200 epochs:
     - teach epochs 201-400, which brings the reader to 1,600 events, its cap;
     - one more teach: exactly one POSED_TEACH_CAP;
     - `posed_port_report()["unsolved_at_teach_cap"]` must hold ii.xor with teaches 1,600 and cap 1,600;
     - close the home, reopen it in a FRESH PROCESS, and capture the boot stderr line "posed actor ii.xor unsolved
       at teach cap (1600 teaches, cap 1600); waits on growth".
  4. **L2 reporting**, per epoch 1-400: max |w|, sum |w| per label neuron against the ceiling n x 4.0 (n = 256
     synapses, so 1,024), and clipped increments. Saturated share (|w| = 4.0 to 1e-12) at epochs 200 and 400.
  5. **L2 label for banded readers:** "BOUNDED AT BAND", with GROWTH/CYCLING dropped. The old GROWTH only meant
     that the max sum |w| over 101-200 exceeds the max over 1-100 by more than 4 x 0.4506 = 1.8025; it is
     reported beside the label under its old name.
- Cap counts: POSED_TEACH_CAP refusals are counted per job. They must be 0 on every L1 job in epochs 1-400, and
  0 on every RR2 job.

**Arms:** L1/L2 carry no arm contrast (stage A and PR 57: both arms give identical rows). Both arms are kept for
C1 and RR, as before.

**Dev-informed expectations from stage A** (expectations, not derived predictions):
- L1 SOLVED-HELD by 360 on at least 7/8 seeds.
- L1 freeze tail clean on every solved job.
- L3 PATH SHOWN-HELD 16/16, never clipped.
- RR2 held 16/16 and RR3 held 8/8, with zero loss.
- C1 CONSTANT 2/4, unmarked.
- L2 NOT SOLVED and BOUNDED AT BAND on 16/16.
- The L2-CAP tail behaves as in 3 on 16/16.

**FAULTs (no reading, back to A+B):**
- any L2 epoch with max |w| > 4.0;
- no clipping on an L2 job (stage A check, kept);
- POSED_TEACH_CAP on an L1 job before epoch 400, or on an RR2 job;
- a freeze-tail refusal that does not name G9_SOLVED_FROZEN;
- held_out moved across the freeze tail;
- a missing boot line, or a missing report row.

**One read.** The result goes to A+B. Nothing goes to Luan before their signed sentence.

### 12.1 Seed claim (after the intents commit d2d287e9)

Seeds **50198-50205** are CLAIMED for stage B of this row. Board check: SEEDS.md is not in the repo, because
the board is on Luan's machine, so the coordinator enters the line. A repo scan on PR 23 found these seeds in
no file before this claim. They are used once, read once, and SPENT after the run.

### 12.2 L2 wording pin (A+B 14:09Z, relayed; pre-data)

The L2 reading (BOUNDED AT BAND, solved or not, saturation share) is judged at the frozen 200 epochs. Epochs
201-400 are a cap and boundedness tail and never re-judge "solved". If L2 floors in the tail, that is reported
as a tail finding. The epoch-400 figures, and the max |w| <= 4.0 fault check through epoch 400, are reported
as part of the tail.

### 12.3 Stage B driver and dev smoke (before any claimed seed)

`tests/posed_reader_band_stageB.py` does what sec 12 items 1-5 and 12.2 describe, on stage A's wrapper and the
merged run driver. Fixes made during the smoke:
- the driver's originals are kept once per process, because a second import had wrapped the wrappers and made
  the L2 tail recurse;
- the module installs only on import by name.

Disclosed: the inherited L1 row field names `rr1_held_record_400_eq_440` and `steps_401_440` now cover the
judged 360 and held 400 epochs. The names are kept unchanged, since the driver is reused and not edited.

Dev smoke, seed 0 (spent, not a result), full horizons:
- L1 RSTDP_D: "SOLVED-HELD by 360", first floor at epoch 226. Freeze tail: G9_SOLVED_FROZEN by name, teaches
  stay at 1,600, held_out byte-identical, held_out_check "held".
- L2 RSTDP_D: NOT SOLVED, BOUNDED AT BAND; max |w| 4.0 at 200 and through 400. Saturated share 0.0017 at 200
  and 0.0039 at 400. Exactly one POSED_TEACH_CAP at 1,600. The unsolved_at_teach_cap row is present. After a
  fresh-process reopen: fault None, the boot line is present, and the report row is the same.
- C1 twin: CONSTANT 2/4. L3 S-high and S-low: PATH SHOWN-HELD. RR2 plain: held. RR3: held.

## 13. Sample size (P1), retroactive record (2026-12-23)

- NOT P1-compliant: stage B was read without this section. No SD was measured and no power was stated before the
  read. A green gate on this file is not compliance.
- One-shot, because the read is already spent: 8 fresh seeds (50198-50205), read once, a family size and not a
  power calculation. The two arms gave identical rows, so 16 jobs are 8 seeds. SD: none measured, each seed is
  solved or not.
- Effect: none was pre-stated. Target: L1 SOLVED-HELD by 360 on at least 7 of 8 seeds, written before the read as
  an expectation, not as a powered bar.
- POST HOC: 8 of 8 gives a one-sided 95% lower bound of 0.69 on the share of seeds that hold.
