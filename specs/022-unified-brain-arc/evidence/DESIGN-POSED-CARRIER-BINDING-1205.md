# DESIGN: how a saved posed actor is bound to the code and the pool that made it (2026-12-05)

Status: DESIGN, nothing here is built. Shape decided by reviewers C and D over two rounds, relayed
by the coordinator on 2026-12-05 (09:16Z to 09:23Z). Reviewer findings, not owner words. Owner
decisions this note depends on: D-558 (2026-11-17, "Open G9 to live home") STANDS and the three
Brain guards it deleted do not come back; the reservoir ruling of 2026-12-05 (posed episodes read a
per-episode reset fork of `Brain.reservoir`). Opening G9 on the live home, and the first restart of
the live brain on any build that carries this, are the owner's own yes, inside the one ordered
restart plan.

REVIEW: reviewers C and D both CONFIRMED this note at 0894a340 against the joint decision, with
conditions (coordinator relay 2026-12-05 09:29Z). The conditions are folded below and marked
[fold 1]. Build order 3, 1, 2, then 4 accepted by both.

Code read for this note: PR 30 head 760d40c8 (`readout/posed_problem.py`, `engine/brain.py`) and
origin/main for the comparison.

## 1. What is wrong today (each line checked in the code)

1. FILE-HASH BINDING. `OwnedPartDReader.load_state_dict` refuses a saved carrier unless
   `saved["source_receipt"] == _source_receipt()`: the sha256 of nine source files
   (`posed_problem.py`, `g5_part_d_cells.py`, `g5_readout_cells.py`, `interaction_learning.py`,
   `recurrent_pool.py`, `replay_gate.py`, `grown_code.py`, `grown_feed.py`, `r_stdp.py`). A comment
   edit in any of them refuses every saved posed carrier. This check is on origin/main too.
2. THE REFUSAL IS GLOBAL. At boot the carriers are restored in `Brain._g9_stage_registry`; a refusal
   raises out of the hydrate step and lands in `self._r2_close("reconcile", exc)`, which closes the
   whole R2 learning latch ("R2 reconciliation refused; writer and checkpoints closed"). One actor's
   mismatch stops ALL learning for the process.
3. NOT REACHABLE ON MAIN, REACHABLE AFTER LANDING. On origin/main every G9 entry calls
   `require_isolated_home`, so the live lake holds no posed carrier. The landing branch carries
   G9LIVE (D-558), which deleted those guards. Once posed carriers exist on the live home, items 1
   and 2 mean: one edited file among the nine stops all learning at the next restart.
4. POOL BINDING BREAKS AT EVERY STRUCTURE CHANGE. The carrier's pool block stores the fork's
   `params_crc`, `input_crc`, `host`, kernel state and `fingerprint`, and restore checks them
   against a fresh fork of the CURRENT reservoir. After any join, leave or encoder swap the current
   reservoir's parameters differ, so every saved posed carrier is refused at the next restore or
   rollback, with no code edit at all (reviewer D, posed_problem.py pool block).
5. UNDER RESET THE RUNNING POOL STATE IS NOT STATE. Each teach or read event already calls
   `pool.reset_carriers()` on the held fork and carries its whole episode in `value["turns"]`. The
   saved kernel state is therefore reproducible from the reservoir's structure alone; saving and
   comparing it buys nothing and causes item 4.
   [fold 1] Two corrections. (D) `reset_carriers` keeps the pool's percept `count`, and
   `percept_drive` branches on it (`adapting = count <= window`, and the boundary fires at
   `count == window`). So `count` and `boundary` are NOT shown droppable by this argument: item 3's
   red decides it, and if the red fails they stay in the carrier and only the kernel state (`fired`,
   `kernel_hex`, `fingerprint`) is dropped. Author's reading, to be settled by that red and not
   relied on: the live reservoir is form "carried" with window 0, where neither branch can fire, and
   under the reset fork the count comes from the live pool at fork time, not from the carrier.
   (C) The pool block also holds `lesion_record` and the `host` triple. A lesion is arm state, not
   running state: both are KEPT when the kernel state goes.
6. REPLAY HAS NO CODE RECEIPT. In `Brain._g9_replay_event`, events after the checkpoint, and ALL
   events when no carrier is saved (`if not saved: return {}` in `_g9_stage_registry`), are replayed
   through today's code with no receipt of the code that first ran them (reviewer D; verified here
   by reading 760d40c8). A behaviour-changing edit silently changes what replay rebuilds.

## 2. Decided shape (C and D signed)

A. ONE binding mode on every home. A carrier is bound by:
   - a declared carrier schema version;
   - parameter fingerprints (the pool's structure, the learner's shape);
   - a BEHAVIOUR DIGEST: a probe run on the STAGED COPY of the actor, never the live one: fixed
     feature vectors (not pool output) through the reader and the learner, plus one teach step, the
     outputs hashed. Bit-stable on one host. The carrier records the host block; a host change is a
     named disposition, not a refusal.
   - the nine file hashes KEPT in the carrier as a REPORTED field. Any hash mismatch is surfaced at
     boot and counted, and "code changed, probe equal" is recorded per actor.
   The digest is necessary, not sufficient: it covers the probed path only.
   [fold 1] What the carrier binds (so A and C do not contradict): the STRUCTURE POSITION it was
   saved at and the LEARNER'S SHAPE. The pool's own fingerprint is checked by the reservoir's
   restore, not by the carrier. The digest is computed at checkpoint write, or cached on the
   learner's state digest; never per event (`_g9_replay_event` rebuilds every carrier on each posed
   event today). The probe vectors are generated by a seeded rule from the schema version and the
   width; they are not stored per carrier.
B. A MISMATCH IS HANDLED PER ACTOR, never by a global latch. That actor is refused by name, its
   carrier is kept (never dropped), and it is either re-solved or passed through a registered
   upcaster with a declared disposition (the T103 pattern). All other learning stays open.
C. STRUCTURE CHANGES (join, leave, swap). The carrier's pool block records the STRUCTURE POSITION it
   was saved at (which join/leave/swap rows had been applied), not the running kernel state. On a
   change the actor resumes at an episode boundary with a fresh reset fork, as a named disposition.
   Width rule: a new unit is a zero column; a unit that left is masked. An episode that is open
   across a structure change is abandoned and re-posed, as a journaled, counted disposition; its
   budget spend stands.
   [fold 1] No new position counter: the position is read from the pool parameter and encoder
   fingerprints the carrier already holds (`params_crc`, `input_crc`), and from the reservoir's own
   structure watermark once PR 31 / PR 38 land. A SWAP IS NOT A JOIN: an encoder swap between save
   and restore changes what every existing column means, so it has its own named disposition: the
   actor is marked stale and gets the same bounded refit and retention read before it serves.
D. CAMPAIGN HOMES. The driver compares the carrier's reported file hashes, as well as its harness
   sha, and voids the run on any difference. UNTIL a planted red shows that (an edit to a hashed
   file between save and restore voids a campaign run), the strict file-hash refusal stays for
   campaign homes.
E. REPLAY RECEIPT (owed row). Give posed event rows, or the checkpoint, the same binding as A; or
   compare the recorded outcomes on replay and handle a divergence per actor as in B.

Losing positions, recorded: two binding modes chosen by home (C's round 1); re-adding the
isolated-home guards at landing (written before the reviewers knew D-558 had removed them).

## 3. Blocking items in the ordered restart plan

No code reaches the live home before the restart the owner approves, so these are PRECONDITIONS of
that restart, not of the landing. Each is its own commit with its own red. None is built yet; the
commit column is filled when the commit exists.

| # | item | red (fails before the commit) | commit |
|---|---|---|---|
| 1 | Per-actor mismatch handling: refusal by name, carrier kept, other learning open; the refused set listed by name and count at boot and in `state()` | [fold 1] a PLANTED per-actor mismatch (one saved carrier's schema or fingerprint altered) refuses ONLY that actor; a second actor and chat learning still learn after boot. (A file edit mismatches every actor under file-hash binding, so the file-edit red belongs to item 2.) | not built |
| 2 | Binding digest (A), file hashes reported and counted | a comment-only edit in one of the nine files still boots and learns; the boot report counts one hash mismatch and records "code changed, probe equal" for each actor | not built |
| 3 | Structure-position disposition (C), pool running state dropped from the carrier | [fold 1] (i) an actor restored WITHOUT the pool block gives a bit-identical next read to one that never restarted, with the event count straddling the window; (ii) a join between save and restore keeps the actor, and it reads at the new width (DEPENDS on the unbuilt readout widening: the posed learner is fixed at 256 inputs, `cells._learner(labels, PD_H, seed)`); (iii) an episode open across the join is re-posed and counted; (iv) an encoder swap between save and restore marks the actor stale and it is refit and retention-read before it serves | not built |
| 4 | Campaign crossing (D) | an edit to a hashed file between save and restore voids a campaign run | not built |
| 5 | Replay receipt (E) | a behaviour-changing edit between the events and their replay is reported per actor, not silently absorbed | not built, owed |

Items 1 to 3 are BLOCKING for the first restart on a live home that may hold posed carriers.
Item 4 gates only the removal of the strict hash on campaign homes. Item 5 is owed and named:
[fold 1] not blocking for the first restart, but BLOCKING for the second deploy onto a live home
that holds posed events. All three reds of items 1 to 3 are re-run after the last of the three
commits.

Order: 3 first (it removes the join-seam refusal and shrinks the carrier), then 1, then 2, then 4.
Where: `readout/posed_problem.py` and the hydrate block of `engine/brain.py`, on the F32 branch
(PR 30) or a branch stacked on it.

## 4. What the owner is asked, in plain words

"Today, once a posed problem has been saved on the live home, changing ONE of nine source files,
even a comment, makes the next restart refuse that saved problem, and the refusal stops ALL
learning until the process is fixed. A join alone, with no code edit at all, causes the same
refusal today. Three changes (items 1 to 3 above) must land before the first
restart of the live brain on a build that opens posed problems there. That restart is your yes."

## 5. Open, not decided here

- Re-solve for an actor refused in item 1: re-teach it from its lake events onto the current
  reservoir. This changes replay receipts, so it needs its own disposition name and its own red.
  Options: (a) re-solve automatically at boot, counted; (b) keep the actor refused and re-solve
  only on a posed request. Recommendation: (b), because (a) spends learning budget nobody asked for
  and hides the mismatch behind a working actor.
  [fold 1] DECIDED (b) by C and D. Adds: the refused set is listed by name and count at boot and
  in `state()`; a re-solve is charged to the normal budget and journaled under its own
  disposition; a refused actor counts as unsolved / lost in any solved-rate or no-forgetting
  figure until it is re-solved; and a refusal is reported to the owner, not only logged.
- What the probe's fixed feature vectors are, and how many: to be frozen with item 2, with a
  planted behaviour change the probe must catch and one it is known to miss (disclosed).
- Problem ids must be unique and permanent in the lake (GAP5, draft PR 39): `_g9_replay_event`
  resolves `p in PROBLEMS` at replay, and candidate stream keys now carry the problem id
  (9416996a). Owed to this thread; no design yet.
