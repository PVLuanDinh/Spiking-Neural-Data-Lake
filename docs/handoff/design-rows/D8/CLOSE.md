# D8 voting readout: CLOSED as a DESIGN-STOP before data (D-406, 2026-11-07)

Closed by builder-2 at 2026-11-07 09:45 CST (clock), per orchestrator ruling D-406 (#9141, reply to #9139),
option (A). PREREG `PREREG.md` sha256[:12] e30bec415c74 (47,254 B). No pilot and no campaign ran.
This is NOT a P8 null: no data ran, so nothing is deleted and there is no claim for or against voting.
No null_scale_gate NULL-RECORD is written (a design-stop is not a null; the enforcer's view is requested on #9143).

## Code (kept on lane branch `claude/b2-d8-1106` as a record commit; never promoted)
| file | sha256[:12] |
|---|---|
| src/snn_data_lake/growth/ng_snn.py | 5b6cebfe96c3 |
| src/snn_data_lake/readout/online_readout.py | fd66299fd9b8 |
| src/snn_data_lake/growth/neurogenesis_engine.py | 40f7bbc9f774 |
| tests/test_voting_readout.py | 15bc66b6592e |

Record commit **08319c45** on `claude/b2-d8-1106` (parent d2d2ae16). The shas above are working-tree bytes (CRLF
checkout). The LF blobs in the commit hash to ng_snn.py 3bc57b6fefa3, online_readout.py 198d35b4ee38,
neurogenesis_engine.py 5682d0bf0c31, test_voting_readout.py 15bc66b6592e. Re-adding CR to each blob gives the
working-tree sha back (checked for ng_snn.py), and `git diff HEAD` is clean. D8 claims released (#9165-#9168).

Harness in this folder: d8_harness.py 2c440efc5f9a, test_d8_harness.py 218499c9740a,
draft/d8_pin_incumbent.py dd2146db487e, draft/d8run.sh a85f630ea148.

## Logs (copied from the builder-2 scratchpad `d8logs\`, byte-identical by sha256 compare)
| logs/ file | sha256 |
|---|---|
| diag.log | 24add00a13c35b8fe7a75c4531429777fc5735c23e175991756c4e2cf9f69196 |
| harness.log | 0f45c6bedc8fd5340d88f8349b05c75bb6bcfbe3a1dfeecef92f5eea51b279d2 |
| regress.log | 69e92bd121b2f99c410c617bf8c7474ed4bfc06164afdae27e97fa9c1a34774a |
| regress_k1forced.log | f98990b3ff5d6ce9f9aada15dc3d2306aefb255c0b2ef971bb87b46c7d97c6fe |
| t1.log | 95c8564782be1fb1b83278e1d9e17d82cab211bd34dc6acb663334f51a99b91b |
| voting.log | 1747e02f33cc6f26ba51682bd10ad2599fa3752e22d4923ad37d19cb2fa39848 |

## What stopped it
1. **T12(ii) fired where PREREG :244-247 says it must not** (harness.log; seeds 0-7, planted streams, no SHD row).

   | stream | mean D_vote | mean D_moe | dD (se) | dI (se) | bar_fires | required |
   |---|---|---|---|---|---|---|
   | (i) block-specialized | -0.1592 | -0.0049 | +0.1543 (0.0092) | +0.0625 (0.0089) | True | fire |
   | (ii) redundant | -0.1382 | +0.0487 | +0.1869 (0.0156) | +0.0031 (0.0014) | True | must NOT fire |

   The comparison does not discriminate. Likely cause: voting's cell-removed -inf per-head lesion is harsher
   than MoE's (disclosed in A3); not verified further, because the row stops.
2. **The B3 k-adoption bar admits noise** (diag.log; random labels, n_va=40): k* = 10 at L=30, 16 at L=60,
   51 at L=120. With n_va=200 it still picked k* = 2/4/4. The 1-SE bar is not a guard at small n.
3. **Harm under a closed gate:** test_online_readout::test_under_a_closed_gate_the_online_readout_beats_the_stale_one[delta]
   reds with voting on (live 0.271 vs stale 0.310, seed 0); green with k forced to 1 (regress_k1forced.log).
   The L1c chain (diag.log) adopts k>1 at 2/4 closed refits and 17/30 open refits (seed 0), 1/4 and 13/30 (seed 1).
4. **24 byte-identity pins red at k>1** (regress.log: test_candidate_lifecycle 12, test_grower 12); all green
   with k forced to 1. A designed change would have needed an owner re-pin; none was asked for.
5. **Select cost grows about L^3** (diag.log): `_select_vote_k` 2.6-4.2 ms at live L<=7, 116-133 ms at L=30,
   570-822 ms at L=60, 4.2-6.2 s at L=120 (cpu, 1 thread), against a single solve of 0.1-0.4 ms.
6. **Latent bug, outside the D8 claim:** readout_staleness.py:90-93 `shadow_reading` solves beta jointly and
   then scores with `decide()` at vote_k, so it mismatches at k>1. Latent at k=1. Any reopening fixes it first.

Passing before the stop: T1 pins 4/4 (k=1 bit-identical to the incumbent, t1.log), voting suite 15/15 (voting.log).

Disclosed, not D8: regress.log and regress_k1forced.log both also red
tests/test_grower.py::test_brain_five_arm_matches_t0 with "STDLIB perception tier at seed 0 arm live_a: launch
fault, stop". It reds identically with k forced to 1, so it is an environment/launch fault, not the D8 change.

## Reopening (D-406)
Only as a NEW row whose k-bar gives k* = 1 on random labels at L = 30/60/120 on 8/8 seeds, with a symmetric
lesion, T12 re-run, and the bar disclosed as T12-informed. Option (B) (re-deriving the bar inside D8) was refused
for ARC7: a bar written after T12 is a new design.

## Disclosures owed per reviewer-2 #9188 (D-406 AGREE), added 09:54 CST
- PREREG :244-247 writes a stop only for T12(i) failing to fire. T12(ii) firing has no written stop. This stop rests
  on the argument (a bar that fires on both the must-adopt and the must-not-adopt stream cannot decide P2) and on
  the failed random-label known negative (an instrument fact), not on the letter of the PREREG.
- The reopen bar's "8/8 seeds" is a deterministic fixture check on planted random labels, not a power claim.
