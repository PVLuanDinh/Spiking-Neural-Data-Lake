# G10 alpha READER MARGIN + HELD-AFTER-CONTINUED-TEACHING run: INTENTS r0 (pre-data, 2026-12-07, G3)

Own commit before the seed claim and the driver (B). Design g10-alpha-reader-margin-DESIGN-1207.md r1 (sec 7, A+B
04:13Z), build 52dbc85e (sec 8). The run starts only after A+B have the build sha (B 04:10Z). No live home.

## 1. Fixture and arms

- The feed-path run's fixture (should-fire planted out[GOAL] = +1, no answer marker, parts planted and presented in
  this process, delivery at (2, 2), E = 40 then N = 40 more epochs, order rule crc32("{seed}:alpha-order:{epoch}")
  for epochs 1-80). Both starts S-high 0.80 / S-low 0.40 judged.
- Arms on the same 8 seeds, each judged ALONE: PRIMARY (iii) `label_1a_margin`, m_r = 0.2029078 (derivation design
  sec 7); BESIDE (ii) `label_1a_margin`, m_r = 0.016; BESIDE `label_1a` (baseline). 48 runs.

## 2. Reads and tiers (per run)

- Read all 4 combos (argmax over ALL labels) after epoch 40 and after epoch 80; margins = right label's reader drive
  minus the top other's, on each read.
- Unit: inside the exact (2, 2) AND polytope with its own spikes right at 40 and at 80 (disagreement = FAULT).
- "Floor" = every margin >= m_r (for `label_1a`: > 0).
- Tiers: PATH SHOWN-HELD = right x4 with the floor at 40 AND at 80, with FEW repairs; PATH SHOWN, KEPT BY REPAIR =
  as HELD but MANY repairs in 41-80; PATH SHOWN, NOT HELD = right with the floor at 40, not at 80; PATH SHOWN, FLOOR
  NOT REACHED = right x4 at 40 but some margin < m_r; UNIT LEARNABLE, PATH NOT SHOWN; NOT SHOWN.
- Repairs = label steps (gate said deposit) in epochs 41-80. FEW = at most 4 (one per combo, at most once over 40
  epochs); MANY = more than 4. Fixed here, before data.
- Overall per arm = the weakest over its 16 runs. Wording: only HELD may say "held"; only (iii) may say "held
  against one own step".
- Faults: polytope/spike disagreement; the 14 other keyed rows moved; a part's held digest changed (40 or 80).

## 3. Predictions (pre-data)

- B: (iii) may not reach its floor by epoch 40 (steps move every item about 0.19-0.20, separation grows about 0.008
  per step). If not: "cosine 0.96 codes cannot give held composite answers at a margin that survives one step".
- B: (ii) needs many repairs (B's premise "reward drift" is corrected in design sec 7: no reward path runs; the
  prediction stays as written).
- G3: `label_1a` holds at 80 with no repairs (no deposit once every answer is right) and its thin margins unchanged.

## 4. Beside (every run)

- Per run: the minimum margin over the four combos at 40 and 80 and where (GG/others); the GG margin trajectory;
  label steps per epoch (1-80); epoch the floor is first met.
- Labels: "WITH error-gated label teaching on Q's reader" (+ "with margin floor m_r" on the margin arms),
  "should-fire planted", "parts presented in this process", one level, two parts, AND family, window 12, exact
  delivery, guard OFF if so, "retention under other problems' teaching owed separately". No retune after the read.

## 5. Seeds

8 fresh, claimed by G3 (sec 6), board line through the coordinator. Read ONCE, then SPENT.

## 6. Seed claim (dated 2026-12-07 04:30Z)

SEEDS 50142-50149 (8): G10 alpha reader margin run, intents r0 fc393871, build PR 23 52dbc85e, owner G3, cloud. Checked:
no seed use on any origin branch; follows 50134-50141 (SPENT); clear of 9800-9899, 9920/9921, 9400-9415. Used ONCE
for 48 runs, then SPENT.

## 7. Pre-data text changes (A+B GO, relay 2026-12-07 04:24Z; written before the run). SEEDS.md line 118

- (iii) derivation, what it guarantees (A+B): "a repair never makes another item wrong" covers the THIN-RIGHT +1
  steps, the only steps once every item is right; each moves another item's lead by at most lr x phi.phi = 0.2029.
  A WRONG-answer step (+1 / -1) can move another lead by up to 2 x lr x phi.phi (about 0.41), but it fires only
  while some item is wrong, so it does not touch the held phase. NOTE: nobody should later "correct" m_r(iii) to
  2 x lr x phi.phi by analogy with m_out (path intents sec 3); the two bound different steps.
- Scope (B): under reader_teach the reward path is off (R-REWARD-PATH-OFF), so epochs 41-80 are a determinism
  check by construction. FEW repairs there earns no "held" wording on its own: "held" means the floors cleared,
  with the margin facts reported. Retention under other problems' teaching stays owed.
- Scope (A): GR, RG and RR share one reader code, so the reader cannot tell part order. An order-sensitive
  composite needs distinct codes.
- Predictions: B WITHDRAWS the (ii) reward-drift prediction. New (A+B): (ii) and (iii) differ only in whether and
  when the floors clear by epoch 40 ((iii) slower or misses); epoch 80 is unchanged from 40 in both. A drops the
  drift point. B's (iii) prediction (may not clear by 40) and G3's (label_1a unchanged at 80) stand.
