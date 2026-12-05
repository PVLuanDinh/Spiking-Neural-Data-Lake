# REVIEW A, DESIGN lens, of CI1 PREREG-DRAFT.v6-DRAFT.md section 0b (sha256 7fdef28f49da...)

2026-12-03. Reviewer A, independent of reviewer B. Text only, no runs; nothing else edited. Read against branch
claude/project-thread-gseyoc a7b52b6e.

## VERDICT: FIX FIRST (1 blocking item, 3 should-fix). The two OPEN questions are ruled below.

## Ruling on OPEN (1), item 2b, pool across tasks: DISCLOSE, do not reset
- Keep the restore. A per-task reopen that restores the pool is the brain as built (P4b: the lake is part of the brain).
  A reset at task start would be a test-only edit to the brain, and it would buy nothing measurable, because nothing on the
  scored learner path reads phi (item 1, verified).
- s3.3's scope sentence covers this exactly. Rehearsal is anything derived from a past class reaching the SCORED learner
  path (grower, refit, online readout, S_sum, or a consolidation that writes them). Restored pool state reaches none of
  them, so it is CANNOT CARRY, like rows 4, 7 and 17 of the store audit. Add it to s3.8 as its own row: pool carrier
  restored across reopen, CANNOT CARRY, reason "phi is consumed by no learner".
- The proof is not the sentence. Cite CI0's R-9' (restored vs cold pool leaves the grower byte-identical, with a planted
  phi feed that must red) as this row's red.
- Tripwire, binding: if any build makes a learner consume phi (D14 A24.2's feed, or the D14 fix row), this row becomes
  COVERED-or-RESET and CI1 re-opens before data.

## Ruling on OPEN (2), item 1, P2 and bringing PROJ back as a map: ACCEPT the builder's one-interface proposal, conditioned
- One input-map mechanism: a frozen 700 -> 64 map with a lake record, rebuilt on restart, refused on mismatch. It has one
  interface (apply / reset / record / from_record) and two record schemas (e-prop encoder; fixed projection). That is ONE
  mechanism under P2.
- input_projection.py must return only as that schema, not as a second code path. The kernel review gives the restore
  dispatch this needs.
- Disclose the P3 consequence in item 1: in v1 the front end and the pool reach no scored learner. They are therefore
  UNCHARGED for CI1's claim (reachability is not charge), and no CI1 sentence may credit either one. "Same body"
  (item 8c(i)) is about equality across arms, not contribution. Say that once.

## Blocking
1. **Item 8c(ii) and CI0 v3 item 14 describe opposite replay paths.**
   - 8c(ii) drives R's replay "through the same wake path" and counts about 3.5 MB of replay in the lake (8c(iii)). That
     means replayed frames are JOURNALED as percept events.
   - CI0 item 14 says a replayed pair "is NOT persisted to the lake (a replayed pair is not a percept event)" and is
     tagged origin "replay" only in the in-memory accessor.
   - If replay is journaled, the next per-task reopen hydrates those pairs with origin "hydrated", not "replay". R's
     R-L2 ledger then miscounts replay as hydrated live data from task 2 on.
   Pick one design in BOTH texts:
   - (a) replay journaled, with the origin persisted as an unlisted event key (CI0 item 6's rule) and hydrated back as
     "replay"; or
   - (b) replay not journaled (it enters the engine `observe` directly), re-injected by the harness at each task, with
     8c(iii)'s lake-byte line corrected.
   Either way, add a red: after a reopen, the ledger's replay count equals the number of replayed pairs.

## Should fix
2. **Say what happens to CI1 if a later AGN result arrives.** The AGN null owes a units re-test (ruling
   RULING-A-AGN-RETEST-AXIS.md). Item 1 should say that CI1 freezes with PROJ, and that a later AGN result changes CI1's
   front end only through a dated A-section before CI1 data, never mid-campaign.
3. **Add CI0's block to item 8b's disjointness list.** CI0 v3 item 15 uses 750_000-750_999. It is disjoint today, but
   list it so the driver's scan checks it.
4. **Item 10's RIW dependency should name its trigger.** "If RIW changes N or N_IN" should also cover RIW adding a phi
   consumer (the 2b tripwire), since that, not width, is what would change CI1's claim.
