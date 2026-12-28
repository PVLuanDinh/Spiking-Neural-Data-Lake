# D2 re-probe under D-355 option (c): pre-data text r1 (for reviewers C+D, 2026-12-05)

Row D2 picks the reservoir's recurrent mask by two task-free objectives: criticality and small-world structure.
The plan text is `docs/handoff/design-rows/D2/PREREG.md` on branch `claude/design-rows-docs-1205`. This text
carries out that plan's blocking finding (section 0) and RULING D-355. Nothing has been run for it. The only
exception is smokes on DEV_SEED (100), which were not recorded.

r1 (2026-12-05 19:32Z; fold 19:40Z adds the sign-aligned candidate, the pairs floor inside CROSS and
REACH, and the pinned seed list) folds in the nine points C+D raised on r0 (6c52d8e7):
- a hill-climb;
- a repeated-source ladder;
- a select-then-re-read rule;
- a pairs floor;
- hashes on every row, plus a reader committed before the run;
- a named outcome for crossing the band;
- the re-test prediction;
- wording;
- seeds.

## 1. What D-355 asks, and the head it now means

D-355 (2026-11-06) parked D2 "until D3 merges". It then asks for a re-probe of sigma against the mask on the
D3-stacked head, with the SAME reds and the SAME probe script (`probe_basis.py`, sha d559a0a25f22).
- **If the mask still does not reach the band:** D2 is a NULL at that scale (TUNED, the head's threshold, mask
  only, 256 units) and is not built.
- **If it does reach the band:** the PREREG is re-issued before GO, with an engine-level read sized by power.
- **Option (b), a w or g lever:** this changes the G1(b) TUNED result, so it goes to the owner only if (c)
  nulls.

D3 has ended. C+D confirmed it at 87c5e71e (A14 19:02Z):
- the constant threshold 1.0 stays;
- the per-tick rule and the ext-only twin are parked off every live path;
- both await one re-test at >= 2,560 units.

The head D3 leaves behind is therefore the constant-threshold pool.
- PR 34 pins its default digest equal to main f37dd1bf (`tests/test_d3_ext_threshold.py`).
- The live config is unchanged: `PD_POOL_CONFIG == TUNED == {k 8, w 0.25, lambda 0.9, g 4, T_in 1}`.
- The twin is not on the head and is not read here.

## 2. Step 1: parity with the November basis (the script verbatim, report only)

Step 1 runs `docs/handoff/d2/probe_basis.py` exactly as written: sha d559a0a25f22, byte for byte from the
design-rows branch, with seeds 100-103 hard-coded. Its four ruff E501 lines stay as they are, because the
script is verbatim.

**Seeds.** This is a dev use of 100-103 under board line 7, which marks 100-103 as EXPOSED G1 seeds with dev
use allowed (`carried_state_campaign.EXPOSED_SEEDS`).
- The board has no line for the November D2 probe.
- The D3 k probe asked for 100-103, was moved to 104-107 (line 52), and ran on 104-107 and 108-115.
- One board note is filed for this run: "repeat on exposed seeds, report only".

**Instrument check.** On every seed, the k32/w1/g8 witness must read sigma_damage > 1.02, and the self-loop
mask must read < 0.95. If either fails on any seed, the re-probe is VOID: it stops, and nothing is concluded.

**Parity.** Each row is set beside the November `probe_basis.json` (sha 90a6d23dd8b1). The kernel pool has
replaced int3's pool since then, so exact equality is not expected. Any move larger than 0.05 is named, but it
decides nothing.

## 3. Step 2: the mask space (the decision)

`d2_sweep.py` reads every pool at the incumbent's weights w0 (same values, same positions per row), the same
k = 8, and TUNED. Its repo-path sha is in the r1 commit message. Per seed it reads 49 candidates plus two reds.
D2's PREREG section c keeps `_lsm_draw`'s multigraph semantics in every arm, so repeated sources are allowed
(dated note, 19:32Z).

| family | count | built how |
|---|---|---|
| incumbent | 1 | `_lsm_draw` |
| random | 32 | independent in-degree-8 draws |
| small world | 7 | ring at beta {0, 0.05, 0.1, 0.2, 0.3, 0.5, 1.0} |
| modular | 3 | block size {8, 16, 32}; every input comes from the unit's own block |
| hub | 1 | Zipf out-degree |
| ladder (D) | 3 | m = 2, 4, 8: each row has 8/m distinct non-self sources, each repeated m times; the self-loop red is the m = 8 extreme with no spread |
| sign-aligned (C+D, r1 fold) | 1 | in each row, one non-self source on every positive-weight position and a second on the rest: the constructed case the climb (at most ~504 of 2,048 entries re-drawn) and the sign-blind ladder do not reach |
| hill-climb (C) | 1 | see below |
| reds | 2 | self-loop (subcritical); k32/w1/g8 witness (supercritical) |

**Hill-climb (C): an adversarial search, not a sample.**
- It starts from the incumbent and tries to raise sigma at the same weights and the same k.
- The budget is fixed now: 64 evaluations, including the start.
- Each proposal re-draws 8 (row, position) entries to any source, from the seeded stream `d2-climb|<seed>`.
  A proposal is accepted only if sigma rises.
- The climb is free to put one source on several positions with the same weight sign. That is the one thing a
  mask can do at fixed signed weights.
- It is scored on kick set A. The smoke cost was about 0.6 s per evaluation, so about 40 s per seed.

**Estimator.**
- `probe_basis.sigma_damage` is used unchanged.
- `damage_trace` keeps the pairs per kick. Every kick-set-A read of a candidate asserts that its pooled ratio
  equals `sigma_damage`'s bit for bit. The parity smoke on DEV_SEED gave 0.368 from 126 pairs.
- The upper bound is a 97.5% percentile bootstrap: 2,000 draws over kicks, seeded per seed.
- The band is `CriticalityRegulator`'s default (0.95, 1.02), read from its signature.
- That band was set on undriven cascade sigma and is used here on driven damage sigma. The transfer is
  disclosed (PREREG section c), and the reds are its check.

**Select on one kick set, read on another (C).**
- Kick set A is `probe_basis`'s own stream.
- Kick set B is an independent stream, `d2-reread|<seed>`, with the same drive and the same pool.
- After all the A reads for a seed, two candidates are re-read on B: the in-band candidate nearest the band
  centre, if there is one, and the climb's winner, always.

**Pairs floor (D), fixed now.** A pool with fewer than 60 pairs has no usable upper bound. It is NOT READ, and
it blocks NULL. A red with fewer than 60 pairs makes the seed VOID. The November rows had 101-541 pairs.

**Rows (D).**
- Each jsonl row carries the 12-hex sha256 of three files, read from the tree at run time: `recurrent_pool.py`
  (7ab6619ba555 at this head), `probe_basis.py` and `d2_sweep.py`.
- The output file is opened in append mode.
- The reader `d2_read.py` is committed with this text, before any seed. It refuses three things: a duplicate
  (seed, mask, kicks) row; hashes that differ between rows or from the tree; a seed list other than
  48713-48720 (pinned, r1 fold).

**Seeds.** 48713-48720 (board line 96, PENDING-REVIEW).
- None of them runs before C+D confirm r1.
- They avoid 100-107 and the smoke seed.
- The cost is about 2 minutes per seed.

### Decision table (applied by `d2_read.py`)

Per seed:

| class | rule |
|---|---|
| VOID | a red is missing, has fewer than 60 pairs, or does not fire (witness <= 1.02, self-loop >= 0.95) |
| REACH | a candidate reads in [0.95, 1.02] on kick set A and again on kick set B, each read with >= 60 pairs |
| CROSS | on A, among candidates with >= 60 pairs, some read above 1.02 and some below 0.95, and none is in the band |
| NOT READ | not REACH or CROSS, and some candidate has fewer than 60 pairs |
| BELOW | every candidate's A upper bound is < 0.95, the climb's winner included |
| OTHER | anything else: in band on A but not on B, or an upper bound >= 0.95 with sigma below the band |

Overall, applied in this order:

| label | rule | consequence |
|---|---|---|
| VOID | any seed is VOID | stop, fix the instrument, re-run on fresh seeds |
| REACHES | >= 6 of 8 seeds are REACH | the PREREG is re-issued for GO (section 5) |
| NULL (not reached at 256 units) | all 8 seeds are BELOW | D2 is not built; NULL-RECORD (section 4) |
| CROSSES BAND | any seed is CROSS, and the label is not REACHES | returns to C+D with the table |
| INCONCLUSIVE | anything else | goes to C+D; no build |

DECIDED (C+D, round 3, 19:37Z; letters differed, so the stated tie rule applied): CROSSES BAND is always its
own outcome and returns to the reviewers. It never counts as REACHES. Losing position, recorded: the merged form
(CROSS on 6 or more of 8 seeds counts as REACHES if the above-band candidate re-reads above 1.02 on kick set B
with 60+ pairs), signed by C, withdrawn by D. `d2_read.py` already applies it this way.

The climb's A read is selected upward, which makes NULL harder to reach. That bias is in the conservative
direction.

## 4. If NULL: prediction first, then the record

**Prediction, written before the re-test (D).** At fixed k, fixed weights and a matched firing rate, the number
of coincident inputs a unit sees per tick does not depend on pool size. So the 2,560-unit re-test is predicted
to null again. That re-test meets the P8 amendment on its named axis, units. The axis that could change the
answer is w or g. That is option (b), the owner question D-355 reserves; the coordinator routes it, and it is
not settled here.

`NULL-RECORD: d2-criticality-mask | units=256 | ticks=<BURN + PERTURB x HORIZON = 1,632 per pool> | seeds=8 |
mde=<0.95 minus the largest upper bound read> | retest=PENDING since <head sha>`

The record goes in `specs/022-unified-brain-arc/evidence/` and says:
- **Label:** "not reached at 256 units", never "cannot".
- **Re-test:** at 2,560 units, proposed for the same >= 2,560-unit campaign the D3 null record already owes,
  under one pre-registration.
- **Nothing is deleted.** D2 has no code, and the incumbent draw is untouched (P4d).
- **The structural reason, disclosed but not used as the verdict.** The weights w0 are signed and uniform on
  [-0.25, 0.25], with a mean |w| of 0.124. For recurrent input alone to reach threshold 1.0, four maximal
  excitatory spikes arriving together is only the best case. A typical row needs many more, against the drive
  and the leak. A mask can only change which inputs coincide, and with which signs.

## 5. If REACHES: what the re-issued PREREG must carry

**Selector and controls, as in PREREG sections a and c.**
- The selection is opt-in (`mask="selected"`).
- Two controls: a degree-preserving shuffle and the incumbent.
- Three neuters.
- The default stays unchanged until lineage question Q4 is answered, because a new law refuses every old
  reservoir record by `params_crc`.

**Memory evidence.** Pool-level only, on E1's wiring-visible streams rank1 and multi. Zeroing recurrence costs
-0.241 and -0.124 there at gain 1 (D3 read). The wake MC is NOT memory evidence: it reads input pass-through,
and zeroing recurrence raises it (join pilot 5a).

**Posed-problem read.** Only on problems the PR 31 census labels REACHES ANSWERS (1a2ad54e, seeds 100-107). As
built, a one-turn, one-tick posed read resets the pool per event, so recurrence does not reach it. If no such
problem allows three arms at equal budget, the engine outcome is NOT YET REACHABLE, and the row claims the pool
read only.

**Sizing.** By power from a measured SD; sequential, with alpha spending, futility and a cap (P1 amendment).
Seeds come from the board.

## 6. What this text does not do

- No src change.
- No live brain, no lake, no posed problem.
- No read of the twin.
- No w or g change.
- Nothing decided about D2's later selector beyond section 5.

## 7. RESULT (2026-12-05 19:58Z; read once with the frozen reader, for C+D's signed reading)

- **Step 1** (`probe_basis_step1.out`, `probe_basis.json`): both reds fired on all four seeds (witness
  1.062-1.075, self-loop 0.087-0.150), and every sigma_damage row equals the November value to three places.
- **Step 2** (`d2_sweep.jsonl`, 416 rows, seeds 48713-48720; hashes recurrent_pool 7ab6619ba555, probe_basis
  d559a0a25f22, d2_sweep 245dab3010e8): `d2_read.out` gives **VERDICT: NULL (not reached at 256 units)**.
  All 8 seeds are BELOW. The largest upper bound is 0.833 (hub, seed 48715), against 0.95.
- **Per family** (`d2_sweep_summary.out`), on kick set A:

| family | sigma range | largest upper bound |
|---|---|---|
| climb | 0.563-0.667 | 0.801 |
| hub | 0.271-0.662 | 0.833 |
| random | 0.155-0.602 | 0.735 |
| small world | 0.330-0.558 | 0.661 |
| sign-aligned | 0.305-0.466 | 0.606 |
| ladder | 0.098-0.437 | 0.592 |
| modular | 0.198-0.424 | 0.525 |

- **Reds in the sweep:** witness 1.058-1.069, self-loop 0.090-0.168.
- **Pairs:** at least 83 per pool. No pool was NOT READ.
- **Kick set B:** no candidate was in band on A, so only the climb winners were re-read on B. Their largest
  value is 0.536. That is below their A reads, as expected for a winner selected on A.

## Sample size (P1)

Added 2026-12-28 for landing batch 19 (`sample_size_gate` R-NO-SECTION), after every read named here. DISCLOSED P1 OMISSION: this
section was owed before the seeds ran. It records the sizing that was used and changes no count, line or reading.

- One-shot: 8 seeds in a single fixed block, each judged on its own bound and read once, with no interim read.
- Measured SD: none was measured before the run, and the count was not derived from one. After the run, the SD across the 8
  seeds of each pool's largest upper bound is 0.039 (0.706 to 0.833; `d2_sweep.jsonl`, reds left out).
- Effect: the band's lower edge, 0.95, against each pool's bootstrap upper bound. The smallest distance read was 0.117.
- Target: no power target was set. The label needed all 8 seeds BELOW, which is a rule about each seed, not a test of a mean.
