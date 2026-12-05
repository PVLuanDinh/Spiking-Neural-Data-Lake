# D10 REVERT statement (builder-2 draft, 2026-11-07 ~16:00 CST; D-412, D-426 item 2). The revert itself is the integrator's (D-412).

Facts from `git.exe show` on int3 (53022b35 = a77e0a88 + docs): a77e0a88 (2026-11-06 19:23 CST, "feat(grown-code): apical-compartment entry for the
readout's return signal (D10, D-352)") changed `growth/grown_code.py` (_drive: multiplicative apical gate; theta refusals at context build),
`readout/posed_problem.py` (_chat_context theta refusal), `tests/test_g9_posed_actor.py` (old 437 additive port-charge positive REPLACED by an
apical positive + isolation probe), added `tests/test_grown_code_apical.py` and `specs/022-unified-brain-arc/evidence/d10-apical-return.md`.
53022b35 (20:55 CST) is docs-only: sections 5 (P3 runtime-use check) and 6 (reviewer-4 #8870 disclosures) of that evidence file.
Lane copy of a77e0a88 is 5ef593a7 (same message), then d2d2ae16 on `claude/b2-d10-1106`.

## 1. For the ARC7 closing record (disclosure item "D10 revert")
D10 (apical-compartment return entry) is OUT of ARC7 (D-412). int3 carried it as a77e0a88 + 53022b35; ARC7 removes both by a clean `git revert`
(53022b35 first, then a77e0a88), restoring the ADDITIVE return entry in `growth/grown_code.py` (the 2f5a9c22 behaviour: return afferents ADD to
a grown unit's basal drive, no theta refusal at context build) and the old 437 additive port-charge test in `tests/test_g9_posed_actor.py`.
The revert also removes `tests/test_grown_code_apical.py` and the D10 evidence file with them.

What this is NOT: it is not a null and it deletes no method on a result. No D10 campaign or pilot ever ran on the apical build (a77e0a88's own
message: "No campaign/pilot has run"); the only runtime checks were the P3 use probe (53022b35 section 5) and the unit tests. D10 is removed from
the ARC7 cut because the posed teach path never reaches `chat_grown_deposit` (blocker #9265): every grown `out` stays 0.0 after teach on both trees,
so every A4.8 gap is 0 by construction and the pilot could only read REVERT. The P8 amendment's deletion-on-a-null rule does not apply.

Where D10 lives and when it returns: the code stays on `claude/b2-d10-1106` (apical build 5ef593a7, evidence d2d2ae16) and the harness at
`lanes/tickets/DESIGN-ROWS-1106/D10/pilot.py` (not in any repo). It re-lands in ARC8 as its own gated commit under PREREG `f21474aa49f6`
(A8 + A8.9; reviewer-4 GO #9376, enforcer AGREE #9372). Binding on the re-landing (reviewer-2 P3-1): result words say "with harness-taught grown out
(A8.1)"; D10 does not re-land on a pilot PASS alone, it needs A8.7.1 closed in src (a real engine call site on the posed path + a reachability
test) or an explicitly restricted claim ruled by reviewer-2 and the orchestrator before the pilot.

Carried to ARC8: P3 grown-out learning dormant on the posed-actor teach path (A8.7.1); P8 the 437 known positive passes only because unit 0 is
born with out = 10000.0 (A8.7.2; panel-3 N2 #9390).

Gate-set note (panel-3 #9345 item 2; reviewer-4 F1 #9579): the revert row gates on `-Set kernel` + `-Mods g5_readout_cells` (D-427 A1);
`-Set d10` is not used on the reverted tree, and if it were, the D-425 pre-check would name `tests/test_grown_code_apical.py` as a gate-set
mismatch (RC=MISMATCH) before pytest. No script change is owed. Clean-revert check (reviewer-4 #9579): the 5 files of a77e0a88 + 53022b35 are
touched by none of ROUTES, D7 c1, D9 db129f77, K d66b23b0; D6 is not yet checked, so the same overlap test is re-run on D6 before the revert row.
The A8.7.2 carry (the 437 test's born out = 10000.0) has its own ARC8 opening, G9-KP-MAGNITUDE (#9538); the restored 437 test is the one it names.

## 2. Revert commit message (for the integrator; two commits, 53022b35 first)
```
revert(grown-code): remove the D10 apical-compartment return entry from int3 (D-412; re-lands in ARC8)

Reverts 53022b35 (docs: P3 runtime-use check + reviewer-4 #8870 disclosures) and a77e0a88 (feat(grown-code):
apical-compartment entry for the readout's return signal). a77e0a88 changed growth/grown_code.py (_drive's
multiplicative apical gate, theta refusals), readout/posed_problem.py (_chat_context theta refusal) and
tests/test_g9_posed_actor.py (the additive-era 437 port-charge positive was replaced by an apical positive), and
added tests/test_grown_code_apical.py and the d10-apical-return evidence file. This revert restores the ADDITIVE
return entry in grown_code.py (the 2f5a9c22 behaviour) and the old 437 test.

Not a null and not a deletion on a result: no D10 campaign or pilot ever ran on the apical build. D10 leaves the
ARC7 cut because the posed teach path never reaches chat_grown_deposit (every grown out stays 0.0, so every pilot
gap is 0 by construction; blocker #9265). The D10 code lives on claude/b2-d10-1106 and re-lands in ARC8 under
PREREG f21474aa49f6 + A8.9 (GO #9376, enforcer AGREE #9372), with reviewer-2's binding P3-1 (harness-taught out
stated; no re-land on a pilot PASS alone).

The revert row gates on -Set kernel + -Mods g5_readout_cells (D-427 A1). -Set d10 names
tests/test_grown_code_apical.py, which this revert deletes; it is not used on the reverted tree, and the D-425
pre-check would name that file as a gate-set mismatch if it were. The restored 437 test is the one the ARC8
opening G9-KP-MAGNITUDE names.
```
(Add the `Claude-Session:` trailer the integrator's session requires.)
