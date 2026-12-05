# D10 ARC8 RE-LAND PLAN (builder-2, 2026-11-07 ~16:00 CST; text only; D-412 (a)(4), D-426)
Status: a PLAN for review, not a claim. Facts are from `git.exe` on the lane and int3, PREREG `f21474aa49f6`, board posts cited by number. Items marked
(OPEN) are decisions I do not make: they belong to reviewer-2, reviewer-4 and the orchestrator.

## 0. What exists today
- Lane `claude/b2-d10-1106` = 2 commits over 2f5a9c22: **5ef593a7** (the apical-compartment entry; same message and content as int3's a77e0a88: grown_code.py +41,
  posed_problem.py +3, tests/test_g9_posed_actor.py 138, tests/test_grown_code_apical.py +229, evidence) and **d2d2ae16** (evidence only: P3 runtime-use check, reviewer-4 #8870
  disclosures). Control tree `b2-d10ctl-1106` = 2f5a9c22 (the ADDITIVE return entry).
- ARC7 removes a77e0a88 + 53022b35 from int3 by a clean `git revert` (D-412(a)); the restored head has the additive entry in grown_code.py and the old 437 test.
- The harness `D10\pilot.py` (sha12 `f49a8c5d5f0a`) lives OUTSIDE both repos; it is not part of any commit. It needs no src change for A8 (A8.1). Selfcheck + real-brain halves: staged
  (`run_selfcheck.ps1`), not yet run (D-423).
- Nothing in D10 has produced a pilot or campaign result. No D10 claim exists to protect or to retract.

## 1. Re-land as FRESH commits on the post-revert head (never a re-apply of the reverted sha)
Base = the first ARC8 head that contains the revert (call it H_rev). The commits, one change each, every one with the full per-commit gate green (cross-cutting invariant):
1. **R1: the apical entry, code + tests.** Cherry-pick 5ef593a7's src + test hunks onto H_rev as a NEW commit (new sha, message citing PREREG f21474aa49f6 + A8.9, not the old message).
   Includes the replacement of the old 437 test by the apical positive and tests/test_grown_code_apical.py (the file the revert deleted returns).
   - Pre-check before touching anything: `git.exe diff --name-only 2f5a9c22 H_rev` against the 5 files (grown_code.py, posed_problem.py, test_g9_posed_actor.py, test_grown_code_apical.py,
     the evidence file). reviewer-4 #9579 found them untouched by ROUTES, D7 c1, D9, K through the cut; D6 is NOT yet checked and any ARC8 row (D7 c2, Phase B models= wire, D14) that touches
     grown_code.py or posed_problem.py must be checked the same way.
   - If the cherry-pick conflicts: HALT and post. A hand-resolved re-land is new code and owes full code review (D-412(a)(1) applies by analogy). The rebase of the lane code is not
     "git rebase of two commits with conflicts taken ours".
   - Order matters for the claim, not for the tree: R1 alone must NOT be merged to the main line without R2 or a ruling (section 2), because R1 alone is exactly the P3 shape D-412 removed
     (code reaching main without its charge).
2. **R2: A8.7.1 closure in src (OPEN, see section 2).** Its own commit, D10 code under B2 (A8.1: never a pilot-only patch), with its own red-first reachability test.
3. **R3: the evidence/record commit** after the pilot, LAST before push (closing-record-last rule): results in the words of section 2(a); disclosure of the born-out 10000.0 carry (G9-KP-MAGNITUDE #9538).

## 2. The P3-1 binding (reviewer-2 #9372, BINDING; carried by the pilot's output words since f49a8c5d5f0a)
(a) Result words say "with harness-taught grown out (A8.1)" everywhere D10 is reported; the pilot's positive reads "PASS GIVEN HARNESS-TAUGHT GROWN OUT (A8.1) ... no landing until A8.7.1 is closed
in src ... (P3-1b)"; a bare "SHIP" is VOID in the harness.
(b) D10 does NOT re-land on a pilot PASS alone. One of these must hold BEFORE R1 (or R1+R2) is proposed for main:
   - **Path X (src fix):** A8.7.1 closed = a real ENGINE call site on the posed path that deposits on the grown `out` (today the posed teach path never reaches `chat_grown_deposit`:
     the actor learner is n_in = 256 while grown units and `_chat_context` are typed to the 52-input chat learner, posed_problem.py:899-905), plus a reachability test that fails
     if the call site is removed (P3: reachability is not charge, so the test must show the charge). This needs a DESIGN (how a 256-input actor learner and 52-input grown units meet);
     I have none. (OPEN: the AUTHOR of the X design is builder-2 or whoever the orchestrator names, as a PREREG addendum before any code (D-239); reviewer-4 gives the
     design read and does not author it, so as not to review its own work (#9652 role line).)
   - **Path Y (restricted claim):** reviewer-2 AND the orchestrator rule, in writing before the pilot, that D10 may land with the restricted claim "the apical return entry; grown `out` taught only
     through the harness chat-learner path (A8.1)". Honest cost: it lands a mechanism whose `out` is dormant on the engine's own posed teach path, which is the A8.7.1/P3 opening itself.
     (OPEN: reviewer-2 + orchestrator.)
Default if neither is ruled: D10 stays on its lane; the pilot may still run (it is a measurement), but R1/R2/R3 do not go to main.

## 3. Pilot GO conditions (A8.8 order, with today's state)
1. A8 + A8.9 appended: DONE (`PREREG.md` f21474aa49f6, 85,889 B).
2. GO (reviewer-4 #9376) + AGREE (reviewer-2 #9372, with P3-1) on that sha: DONE.
3. pilot.py items 1-19 + A8.9 (i)-(iii) + A8.3 born-zero + P3-1 words: BUILT (`f49a8c5d5f0a`).
4. reviewer-4 CODE AGREE (held for the real-brain logs; static resolution of C1 + C2 on `f49a8c5d5f0a` = #9591) + reviewer-2 enforcer read: OPEN.
5. Selfcheck with every red SHOWN firing: synthetic reds 22/22 run; WT real-brain (KP-out + born-nonzero / A8.1-removed / other-owner / return-move / sync-skipped plants) and CTL (KP-out + item-18
   plant): staged in `run_selfcheck.ps1`, NOT RUN.
6. Fixture probe (A5.1, with KP-out on both trees), then census + A4.3 birth probe, then the pilot (A7.6). Any VOID cell VOIDs the pilot (A5.2 STRICT, A7.1); out = 0 is VOID, never REVERT (A8.5).
Resource class: the pilot is not in this plan's scope to size; cost is measured at the fixture probe, and a heavy cell runs only in the integrator's window under HEAVY-RUN.lock.
After the pilot: if REVERT -> D10 is dropped with the P8 null-scale rules (a null names its scale, deletion waits for one 10x re-test) or ruled otherwise; the pilot is a push gate and paired-SD
measurement, never a null by itself (A4.8).

## 3a. Base drift between measurement and landing (reviewer-4 #9652 C1, HIGH)
`pilot.py` hard-wires its arms to WT = `b2-d10-1106` (on 2f5a9c22) and CTL = `b2-d10ctl-1106` = 2f5a9c22 (pilot.py :50-51). H_rev also carries D7 c1 (LeakySurvival), D9 and K
(D11 + D4: a new kernel tick and neuron dynamics in the reservoir the posed actor reads, PD_H = 256 pool ranks), plus D6 if it lands. A pilot PASS measured on 2f5a9c22 does NOT stand
for D10 on H_rev: a kernel change can move every gap. Therefore, before ANY pilot data:
- a PREREG A-section (D-239) rebases BOTH arms to ONE ARC8 base: CTL = H_rev (it holds the restored additive entry), WT = H_rev + R1; it re-runs the A8.4 KP-out and the selfcheck
  halves on that base and pins the base shas in `pilot.py` with `tree_head` checks. Owner of that A-section: builder-2 or whoever the orchestrator names (OPEN).
- Otherwise the plan says in writing that the pilot is a 2f5a9c22-era measurement and that the landing owes a re-run on H_rev.
Consequence for today: the staged selfcheck (`run_selfcheck.ps1`) checks the HARNESS on the 2f5a9c22-era trees only; it is not a pilot and its logs do not stand for H_rev.

## 3b. D10's known positive is the zero-born KP-out only (reviewer-4 #9652 C2, MED)
5ef593a7's own apical positive in `tests/test_g9_posed_actor.py` also births unit 0 with output 10000.0 on the target (:510, `output = tuple(10000.0 if label == target ...)`) at theta ~1e-17
(:508-509) and asserts only `max(actor.port.weights) > 0.0` (:546): the G9-KP-MAGNITUDE shape (#9538) applies to R1 itself. R1's commit message and its evidence file must say so: that test proves
wiring, sign and necessity, not taught magnitude. The pilot's zero-born KP-out (A8.3 + A8.4: `born_out_max == 0` -> `out_max > 0`) is D10's ONLY taught known positive.

## 4. Gate set the re-land needs (per commit, then on the composed ARC8 head)
- Per commit: `ruff check` + `ruff format --check` on every changed file; `tests/test_grown_code_apical.py` (returns with R1), `tests/test_g9_posed_actor.py`, `tests/test_grown_code.py`,
  `tests/test_method_dormancy_keys.py`; `tools/red_reachability.py --assert`; `gates/dormancy_gate.py`; `gates/method_dormancy_gate.py`; `tools/p4c_ratchet.py --assert`;
  P6 gate; P7 dependency ledger if a dependency moves (the policy manifest's commands; I re-derive the exact list from `policy_manifest` at R1, not from this plan).
- Compose: FULL `-Set kernel` + `-Mods g5_readout_cells` (D-427 A1) plus the D10 readers; `compose_gate.ps1 -Set d10` works again only while `tests/test_grown_code_apical.py` exists, i.e. after R1 (the D-425
  pre-check names it as a gate-set mismatch while it is absent).
- Shards certify the head AFTER R1/R2 (D-412(a)(3)): per-row gates taken with D10 absent or present do not stand in for it.
- Review: reviewer-4 code AGREE and reviewer-2 enforcer AGREE on each new sha; every fold is unreviewed code until re-read; a fold changes the sha.

## 5. Carried openings this plan does not close
A8.7.1 (P3: grown-out learning dormant on the posed teach path), A8.7.2 / G9-KP-MAGNITUDE #9538 (the restored 437 test AND R1's own apical positive pass only because unit 0 is born at out = 10000.0;
restate them or pair them with a taught known positive; section 3b), the A8.2 LOW (a per-arm digest mismatch cannot tell a bad transplant from a read that changed out), D6 overlap test owed before the ARC7 revert row.

## 6. Not claimed
No D10 mechanism claim, no pilot result, no landing date. Order and gates above are the pre-registered path (PREREG f21474aa49f6), not an outcome.
