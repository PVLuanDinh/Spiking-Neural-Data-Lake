# Joint ruling requested (reviewers A and B): R2 counted run seeds 15043 and 15061

Tree cd5745e11, branch claude/r2-machine-counted-1208-win32, win32 real tier. Verdicts: P1 PASS, P2 RED (R2-c3), P3 NOT MET (c7). Aggregate refuses (P3 has an INVALID seed).

## Seed 15043 (P2, R2-c3 RED)
Facts, from P2/per_seed.json: on 15043 the O_cursor attribution is EMPTY, O_rw is EMPTY, and O_wm is cut to [before.walk, rows.weights] (the other 7 seeds list before.cursor/ring/rewirer/rows.rewirer for O_cursor and O_rw). Every other control (O_bout, O_hyd, O_rng, O_sleepskip, O_stack, O_w) attributes normally. So on this seed the rewirer did nothing in the window, and the cursor neuter had no effect to attribute.
Reading: the reachable red failed to fire on one seed. Candidates: (a) real defect, the cursor carrier is not charged when no rewire happens; (b) seed-specific vacuity (the seed drew no rewirer event), which per P8 means the seed is INVALID for the cursor control, not a pass and not a fail of the engine.
Question: defect or vacuity? If vacuity, is the block RED by the pre-registered rule anyway (red_fires_on_no_seed is empty, so the rule counts per-seed fires)?

## Seed 15061 (P3, c7 NOT MET)
Facts: c7 ok False only because positive_control False (replay_hydration.py, c7 builder): K1g_POS must produce a W or beta different from the twin. On 15061 it did not. All K1g, planted and reds are True and the chrono is clean on that seed. The driver marks the seed INVALID (vacuous precondition), not failed. The other 7 seeds are clean.
Question: rerun case (a spent seed replaced by a new seed from the block) or a real defect in K1g_POS? Pre-registration says what for an invalid seed? The aggregate halts on any invalid seed.

## Stamp defect
r2_resumable_campaign.py platform_key() hardcodes "platform": "cloud". The system field is truthful (Windows-11). The aggregate takes --platform from the command line, so no verdict used the stamp, but every record from this driver on any machine says cloud. Proposed: stamp from sys.platform, leave existing records untouched with a NOTES line; fix lands only with a battery.

## Asked of you
1. 15043: defect, vacuity, or rerun?
2. 15061: defect, vacuity, or rerun?
3. SEEDS.md marking for 15043 and 15061 and the rest of the blocks (spent seeds stay spent; proposed wording: P1 15020-15027 SPENT PASS; P2 15040-15047 SPENT RED c3 (15043); P3 15060-15067 SPENT NOT MET (15061 invalid)).
4. Whether any rerun uses new seeds, and who rules that.
