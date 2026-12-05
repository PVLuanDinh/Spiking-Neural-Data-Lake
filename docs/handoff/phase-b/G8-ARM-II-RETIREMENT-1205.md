# G8 R-L1 arm (ii) and the readout_zoo option: RETIRED (2026-12-05)

**Owner decision.** Luan, 2026-12-05 17:36Z, "Yes", in answer to the coordinator's question "Delete the unused
readout_zoo code and retire G8 arm (ii) with a retirement note on the Phase B draft branch?". Draft branch
claude/project-thread-mk8trc only (PR 33, UNCERTIFIED, NOT TO MERGE); nothing toward main.

## What arm (ii) was
G8 (T116, reorganization) pre-registered R-L1, lake continuity (specs/022-unified-brain-arc/evidence/g8-reorganization.md
2.7): a baseline written before the moves, restored in fresh processes after each move stage. Arm (i) is the brain's
home (its walk and probe answers). Arm (ii) was a SpikingInteractionLearner built with the opt-in `readout_zoo` (each
label neuron's membrane read passed through a cached pool of 8 zoo point neurons), taught B2's six fixed turns, its
checkpoint restored into a zoo learner; it carried check (iii), the `delta_sink` refusal. Arm (ii) was recorded PASS at
every M head (g8 record 3.9 to 3.32). G8 CLOSED at 3.38 (2026-10-02). This note does not edit G8's pass condition or
its closed record; a one-line dated pointer to this note is appended at the end of the G8 file.

## Why it is retired
No live path ever constructs a learner with `readout_zoo` (the static red that checked this held on this branch);
the option was kept only so arm (ii) could run, under a dated P3 exemption (plan reviewers A+B, 17:08Z) whose expiry
(G8's close or the final battery) had in effect arrived, since G8 is closed.

## P8 disposition (checked 2026-12-05 ~18:20Z)
Never measured, unused code: NOT a null, so the P8 amendment (no deletion of a null without a 10x re-test) does not
apply; P3 disposition 2 (retired, no honest consumer) does. In this tree and the fetched git history, no NULL-RECORD
or evidence file reads readout_zoo's effect as a readout method; G8 arm (ii) measured checkpoint continuity only. A
read-only search on Luan's machine (lanes/tickets, both memory dirs incl. archive and board messages, research/, rows/,
claude-mem; coordinator relay 18:22Z) found no measured result either: only wiring/opt-in notes (the v327-v328 delta:
default-off byte-identical verified, enabled paths kept opt-in pending a held-out routing re-baseline that was never
recorded), null state fields in g0c campaign JSONs, checkpoint walk lists, D4 PREREG port plans and board reviews of
its refusal in posed_problem.py.

## What was deleted, and what was KEPT
Deleted:
- `readout/interaction_learning.py`: the constructor arguments `readout_zoo=` and `readout_kinds=`, and `_drive`'s
  opt-in branch (the zoo pool path). The default read is unchanged: `return v`, bit-identical (drives and weights
  compared before/after on the 52-input stacked learner fixture, 40 probes + all weights).
- `gates/move_gate.py`: arm (ii)'s subprocess text `_RL1_ZOO`, its entry in `_RL1_ARMS`, its zoo/sink check in
  `rl1_check`, and "zoo" in the arm tuples; R-L1 now runs arm (i) only.
- `growth/neuron_zoo.py`: `sample_population` and `NeuronZoo.sample` (their only consumer was readout_zoo), and
  `DEFAULT_KINDS` which they alone used; the zoo self-check builds its round-robin pools locally with the same seeds.
- `readout/block_rank.py`: its readout_zoo refusal (the argument no longer exists).
- `tests/test_phase_b_models.py`: the static red `test_r_readout_zoo_is_none_on_every_live_construction` and, with it,
  the dated P3 exemption (ZOO-RETIREMENT-SCOPE-1205.md, marked superseded).
**KEPT, so "deleted" is not overstated:** the two ATTRIBUTES `readout_zoo` and `readout_kinds` stay on every learner,
inert and always None. The G0(c) checkpoint saves every instance attribute and `_merge_state` refuses a saved
attribute set that differs from a fresh learner's ("checkpoint attribute mismatch"), so deleting them would make every
saved learner checkpoint, the live chat learner's included, refuse to load (a P4b loss at the first restart). Dropping
them needs a one-way checkpoint migration, which touches restore and the live lake's first restart: Luan's, NOT built.
The live guards that read them (posed_problem.py, brain.py `_r2_supported`) and the test_g0c / test_r2 references stay.

## Reds added
- A checkpoint saved before this commit (fixture tests/fixtures/g0c_checkpoint_pre_zoo_retirement.json, written at
  e543205c with both attributes present) loads on the new learner and answers as before; `readout_zoo=` is now a
  TypeError.
- NOT built (kept out of scope: the edit to interaction_learning.py is limited to the three deletions): a loud refusal
  of a checkpoint that carries zoo state (readout_zoo not None). Today such a checkpoint loads and its flag is ignored,
  so it reads linearly. No live path ever wrote one (no live construction passed readout_zoo; G8's zoo baselines lived
  in temporary homes). A refusal is about four lines in load_state_dict, before _merge_state; owed if wanted.

## Recorded for others
1. `interaction_learning.py` and `posed_problem.py` are two of the nine files in the posed carrier's source receipt,
   so today this edit would refuse every saved posed carrier (none exists on the live lake by the read-only scan;
   carrier item 2 on PR 30 turns the mismatch into a counted report).
2. The steps 6-8 thread takes the same two guard removals at its next rebase (here the guards stay, since the fields
   stay).
3. interaction_learning.py is pinned whole-file by the A_ii pre-registration (PR 19, origin/main value
   f75fd677ca89); on this draft branch the pin is unaffected (the rule reads origin/main). G2's author writes the
   pre-data fold that keeps a landing from voiding A_ii.
4. Owed on Luan's machine: a read-only check that the live home holds no zoo checkpoint (G8 F8: a zoo checkpoint is
   never saved over).
