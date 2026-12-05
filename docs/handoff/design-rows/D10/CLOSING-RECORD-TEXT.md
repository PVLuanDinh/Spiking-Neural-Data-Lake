# D10 closing-record text for the ARC7 record (builder-2, 2026-11-07 ~16:02 CST; for the integrator's section 1 D10 row + section 2 items; text only)
Facts: `git.exe show --stat` on int3 for a77e0a88 / 53022b35; board #9265 #9372 #9376 #9538 #9562 #9579 #9591 #9603; D-412(a). Shas read from the files today:
REVERT-STATEMENT 73a74ef5c9bd (reviewer-4 GO #9603), ARC8-RELAND-PLAN 6138bd5d0634, PREREG f21474aa49f6, pilot.py f49a8c5d5f0a.

## Row D10 (D-352; OUT of ARC7 by D-412(a); removed by revert, not by a null)
**What leaves int3.** ONE revert pair of 53022b35 (docs only: P3 runtime-use check + reviewer-4 #8870 disclosures) then a77e0a88 (apical-compartment entry for the
readout's return signal: `growth/grown_code.py` +41 `_drive` multiplicative apical gate with theta refusals, `readout/posed_problem.py` +3 `_chat_context` theta refusal,
`tests/test_g9_posed_actor.py` the additive-era 437 port-charge positive REPLACED by an apical positive, `tests/test_grown_code_apical.py` +229, and the evidence file
`d10-apical-return.md`). 437 insertions, 31 deletions in a77e0a88. The revert must be CLEAN (D-412(a)(1)); a conflict halts and posts.
**What it restores.** The ADDITIVE return entry in `grown_code.py` (the 2f5a9c22 behaviour: return afferents add to a grown unit's basal drive, no theta refusal at context
build) and the old 437 additive port-charge test. `tests/test_grown_code_apical.py` and the D10 evidence file are removed with it. The revert row gates on `-Set kernel` +
`-Mods g5_readout_cells` (D-427 A1), not `-Set d10` (D-425's pre-check would name the deleted test as a gate-set mismatch). Reviewer-4 #9579 re-derived that the 5 files are
touched by none of ROUTES, D7 c1, D9 db129f77, K d66b23b0; the same overlap test on D6 is owed before the revert row.
**Why D10 is OUT (D-412(a), #9265).** As built, the pilot can only read REVERT: the posed teach deposits on the actor's own Part D learner, whose `_g9_context` is None, so
`chat_grown_deposit` is never reached; every grown `out` stays 0.0 after teach on both trees, `chat_grown_drives` = sum(out*phi) is 0, and every A4.8 gap is 0 by construction.
Code that reaches main without its charge is the P3 shape (reachability is not charge; the P4c amendment makes anything on main claimable), so the apical entry leaves.
This is not a null and deletes no method on a result: no D10 campaign or pilot ever ran on the apical build, so the P8 deletion-on-a-null rule does not apply.
**P3-1 binding (reviewer-2 #9372, carried into the pilot's words in f49a8c5d5f0a).** Result words say "with harness-taught grown out (A8.1)"; D10 does NOT re-land on a pilot
PASS alone. A8.7.1 must close in src (a real engine call site on the posed path + a reachability test) or reviewer-2 and the orchestrator rule an explicitly restricted claim
before the pilot. The harness refuses a bare "SHIP": a positive reads "PASS GIVEN HARNESS-TAUGHT GROWN OUT (A8.1) ... no landing until A8.7.1 is closed in src (P3-1b)".
**Pilot state (not claimed as a result).** PREREG f21474aa49f6 (A8 + A8.9) has GO (reviewer-4 #9376) and AGREE (reviewer-2 #9372). `pilot.py` f49a8c5d5f0a (items 17-19, A8.9
(i)-(iii), A8.3 born-zero, P3-1 words, CTL KP-out in `selfcheck_ctl`): reviewer-4 resolved C1 and C2 statically (#9591); synthetic reds ran 22/22; the real-brain halves
(WT: KP-out + 5 plants; CTL: KP-out + the item-18 plant) are STAGED (`run_selfcheck.ps1`) and NOT RUN under the compose hold (D-423); reviewer-4 code AGREE and the reviewer-2
enforcer read are held for those logs. No pilot, fixture probe, census or birth probe has run. Nothing is claimed about D10's effect.
**Where D10 lives and how it returns.** The code stays on `claude/b2-d10-1106` (5ef593a7 apical build, d2d2ae16 evidence); the harness is `D10\pilot.py` outside both repos. It re-lands in
ARC8 as FRESH commits on the post-revert head: R1 apical entry (new cherry-pick commit, overlap pre-check, a conflict halts), R2 the A8.7.1 closure in src, R3 the record commit last;
ARC8-RELAND-PLAN 6138bd5d0634 has the gate set (full kernel + D10 readers + `test_grown_code_apical.py` returning) and the open paths X (src fix) / Y (ruled restricted claim). Default if neither is ruled: D10 stays on its lane.

## ARC8 opening: G9-KP-MAGNITUDE (reviewer-4 #9538; the 437 KP is "born, not learned")
The restored 437 test passes because unit 0 is BORN with output 10000.0 on the target label (test_g9_posed_actor.py :460 at a77e0a88~1), thresholds are hand-set 5e-18 against w 1e-17
(:458, :462-463), and its only learning assert is `max(actor.port.weights) > 0.0` (:483). It proves wiring, sign and necessity (the neutered-return control, :485), NOT that learning reaches a
working magnitude. Owed in ARC8: a variant KP born with output 0.0 (or a birth draw from the engine's own grower rule) that reaches the posed answer by return learning within a pre-registered
episode budget, with the neutered-return control FAILING to reach it, the threshold from the engine's rule or disclosed as a constructed fixture, and the docstring stating the born out. Until then no result
words may call the 437 KP "learned". The same check applies to D10's return (the pilot's A8.3 born-zero rule and KP-out are that check on the harness side). Carried with it: A8.7.1 (grown-out
learning dormant on the posed teach path), the A8.2 LOW (a per-arm digest mismatch cannot tell a bad transplant from a read that changed out).

## Not claimed
No D10 mechanism or pilot result; no landing date; no statement that the apical gate helps or hurts. The 437 KP is not evidence of learning. The revert is a removal of unproven code from the cut, not a verdict on it.
