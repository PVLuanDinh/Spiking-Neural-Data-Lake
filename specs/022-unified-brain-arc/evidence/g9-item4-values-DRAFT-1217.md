# G9 re-cut: item 4 values for the E-RET arms, dated 2026-12-17 (DRAFT, pre-data; UNCERTIFIED)

**Status.** Pre-data. No seed is claimed, read or spent. Proposed by the arms build thread for reviewers C and D;
nothing here is ruled until both confirm. It fills the values `instruments/g9_arms.py` takes from the
pre-registration (`g9-campaign-prereg-DRAFT.md` section 6 item 4, R1.11) for the arms built so far (A0, A7, A10,
A10T). Values for unbuilt arms are not set here.

**Feasibility read (not a result).** On fixture seed 9900 (`growth_campaign.RED_SEEDS`), A0 posed with
`unit_arm="COL"` ran end to end on ii.twin and on c1d (pose, loop to pause, S = 10 sleep, no fault). Only that it
ran is recorded; no score was read or kept.

## V1. Problems and order

- **Usable today.** The canonical adapter accepts ii.xor, ii.twin and c1d (`growth_loop.CANONICAL_PROBLEMS`).
  ii.xor is C16-REFUSED (unread in G3), so it is not used. That leaves **ii.twin and c1d**.
- **Order (proposed): (c1d, ii.twin).** E-RET's headline is the FIRST problem, and "held-out as the headline"
  holds only where real held-out items exist (c1d, ac1d; lifting amendment section 5). c1d first makes the headline
  a held-out read (`future`); ii.twin second reads recall.
- **Blocked:** the second problem's budget needs G3's BETA once c1d has solved with positive spend
  (`BETA_UNSET`). Until G3's dated beta amendment lands, a two-problem order runs only if c1d does not solve with
  positive spend, which no arm may count on. So **the order is registered now and runs after BETA**.
- **R1.22 (unchanged):** c1d and ii.twin are one-turn problems. No reservoir-crediting leg reads on them; E-RET's
  rows under A0/A7/A10 read grown units, readout weights and lake records (lifting amendment section 5), not
  recurrence. i.S0C1 (R1.22's candidate) is not a canonical problem, so it cannot be posed on the real loop yet:
  admitting it is G3's row, owed before any REACHES-ANSWERS leg.

## V2. S, the sleep after each problem

- **Proposed: S = 10 sleep ticks**, the same for every arm, entered from wake, followed by one wake tick.
- Why 10: it is the G10 carried-lake driver's `sleep_ticks` default (`engine_generation.CarriedLakeEngine`), so G9
  and G10 sleep in the same unit; the sleep work that matters here (percept grower tick, prune, save hooks) runs
  per tick and the posed actors are not touched by a sleep tick (`consolidate_posed` dormant), so S changes no posed
  weight. Losing position: S = 1 (minimum that enters a sleep): rejected, one tick leaves percept growth no room and
  makes A10 vs A10T a one-tick contrast.
- P8 re-test axis: 10x S = 100 is runnable.

## V3. Budget B

R1.11: B per problem = max of (a) three fresh pause budgets converted once and statically to ticks and teaching
exchanges, and (b) twice the engine arm's largest ticks-to-solve and exchanges over a DEV block.

- **(a), computed statically (A0, COL, k = 8, batch 9, diagnosis off).** Budget 52 admits floor(52/9) = 5 batches;
  with diagnosis off every iteration grows, so one budget = 5 attempts of 1 epoch. Exchanges per epoch = the
  problem's teaching episodes (ii.twin 4, c1d 32, at seed 9900; `n_teach_codes` follows the seed, so B is read
  per seed from it). Three budgets: **15 attempts = 60 exchanges (ii.twin), 480 (c1d)**, plus **S = 10 ticks** per
  problem (teaching never ticks the brain). A fresh budget is drawn only by new teaching (`Ledger.new_teaching`),
  so a single `Grower.run` spends one budget; the other two are reached by two re-teach + re-run steps per problem,
  which the arm does not do today. **Owed (build): the arm's re-teach loop up to k_max = 3 budgets, or a C+D
  ruling that one budget per problem is the registered B(a).**
- **(b) needs a DEV block.** Owed: a dev block claimed on the seed board inside R1.9 C4's carve (9000-9999, outside
  9100-9107 and RED_SEEDS 9900-9999), never reused as pilot or campaign seeds. Size proposed: 8 seeds (as G3's
  C16 port control). B = max((a), (b)) is fixed after it, before any pilot.
- **Idle to B:** the arms do not idle to B yet (section 2's equal-compute rule). With teaching the only exchanges
  and S fixed, an arm that solves early simply teaches fewer exchanges; "idle" means reporting compute used beside
  E1, which `taught` rows already carry (spend_units, state). Owed: the exchanges count per row.

## V4. Per-arm pose settings

Common to every built arm (from G3's frozen loop and gate 10):
- `diagnosis=False` (gate 10: a counted canonical run with diagnosis on is refused), `epochs=1` per attempt,
  `k=8` (`column_batch.K_PRIMARY`).
- Factory: `population_origin="born"`, `arm="RSTDP_BRAIN"`, `w_feed` 256 empty columns (born-256 pool, joins off,
  lifting amendment section 4), `t_post_g=15.0` (G3's `T_POST_G`), `source_signs` all +1, no attachments.
- Projections: one entry per lifetime ordinal, `feed` 256 zeros (no wake-tick feed for grown units, R1.14),
  `return` one row per label at weight 0.2, sign +1, delay 0 (G3's fixture shape). Owed: C+D to confirm 0.2 or name
  G5's registered return weight.
- Admission: `make_admission(site=(0.5/14, 1.5/4), centre_um=(0,0), density_per_mm2=DENSITY_FIXTURE_PER_MM2,
  seed=<campaign seed>)` (G7's fixture site; density stays the fixture value until G4 Part B records one).
- Teaching schedule: the problem's own `teach_epochs(seed, E)` with E = the attempts B(a) allows (15 at COL).
- `held=`: per lifting amendment section 7 (a), the second problem is posed holding the first. Owed: C+D confirm
  (a) for every arm.

Per arm:
- **A0: `unit_arm="COL"`** (column batches, G3's engine unit; plan 2.1's A7 contrasts columns with single
  neurons). The fixture tests' BATCH9 is not A0's value.
- **A7: `unit_arm="SINGLE"`**, same unit budget: batch 1 admits up to 52 per budget, so its projection table is
  3 x 52 = 156 ordinals and its schedule E = 52 x 3 attempts. Equal-unit cap with A0: A0 admits at most 45 per
  budget (5 x 9), A7 at most 52. Proposed: cap A7 at 45 units per budget (the loop's budget stays 52; the arm
  refuses a pose whose unit cap differs from A0's). Owed: build the cap, or C+D rule the 45 vs 52 difference is
  disclosed, not matched. A7 stays NOT READ (R1.20).
- **A10, A10T:** A0's pose exactly; only the sleep differs.

## What this does not lift

R1.21 and R1.22, the lifting amendment's confirmation, item 12 (seed blocks), item 14a (transport form), A5 and
C-COST, G3's BETA. A counted run needs all of them.
