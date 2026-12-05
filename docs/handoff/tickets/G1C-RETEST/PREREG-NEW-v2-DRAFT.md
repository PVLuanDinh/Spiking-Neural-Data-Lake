# G1C-NEW PRE-REGISTRATION v2 (DRAFT for review, NOT frozen): carried vs settled reservoir state on the CI-IN raw-frame stream

Author: g1c-new-prereg, 2026-11-10. Replaces PREREG-NEW-DRAFT.md (reviewed REWRITE, OPENCODE-REVIEW-1109 section 5.1; left unedited). Built from seed v2
(PREREG-SEED.md, sha12 6e29a32b87bb), D-446, D-453. Code facts read at origin/main f93f94f9 (`recurrent_pool.py` KernelLsmPool: THR 1.0, DELAY 1,
V_RESET 0, REFRAC 0, S_SETTLE 64, WINDOW 256, `percept_drive` = mean of fired masks over T_in ticks; units that fire reset to 0). Facts not read at that sha
are marked UNVERIFIED. Docs-only: nothing run on the brain, no pytest, no repo edit.

## 0. Placement and the disclosed prior
- Placement (D-453 addendum 23:41:58; ROW-ORDER v15 665f02aac111): **D14 -> CI-IN -> G1C-NEW -> CI1 v1.** The pool under test is D14's pool on the CI-IN brain, so
  no recording exists before D14 and CI-IN land. G1C-NEW runs before CI1 v1's first run; it is a cheap read that tells CI1 what the carried reservoir does with
  history.
- **Disclosed prior (2026-10-03, g1c-carried-state.md :471):** primary D = accuracy(Carried) - accuracy(Settled) = **-0.0074**, sd 0.0191, **t = -2.14**, S = 31
  (8 / 22 / 1 seeds up / down / tie): carried was WORSE than settled. The stream-history reading (e1)-(e1-0) was +0.0011, sd 0.0111, NOT met, so the null was
  worded **stream-null**: the live stream had no usable one-step history. D14 nevertheless defaults the reservoir to CARRIED. This test is NEW (different stream),
  not a re-test of that null; that null is not scale-re-testable (D-446 item 1).
- Disclosure: the 10-03 sd (0.0191) is the planning SD below. It comes from a different stream and is UNVERIFIED for CI-IN.
- Data rule: SHD **TEST split is spent**; only dev-split recordings are used. A recording used to measure POOL-IR impulses is not scored.

## 1. Question and claim
Primary endpoint: D = accuracy(Carried) - accuracy(Settled), same recording, same reference readout, mean over scored segments (None = miss), one value per
recording. A PASS licenses only "carried state improves prospective prediction through this fixed decoder on the CI-IN frame stream" and nothing wider. Claimed
effect Delta = **0.0100** accuracy (author-stated smallest effect of interest; the owner may veto; it is near the 10-03 mde 0.0088 at S = 31).

## 2. Order of gates (all fixed before any primary data)
POOL-IR (section 4) and Gate 1 (section 3) are measured first; Gate 2 (section 5) second; the primary (section 7) runs only if every gate is MET or
carries a stated non-run disposition. A gate that fails does not become VOID unless its own positive control fails.

## 3. GATE 1: the CI-IN stream has history (else it is the same null again)
- Reading: per recording, accuracy(e1) - accuracy(e1-0) through the same reference readout (g1c 2.6). Paired one-sided t over the recordings, alpha = .05.
- **Threshold stated here:** MET iff t > t_crit(df) at the Gate 1 evaluation (look 2 of section 8, n = 13: t_crit = 1.7823, rounded up 1.783; UNVERIFIED
  against the repo's T_BAR helper, which the build must tie by assertion as g1c did). Planning SD 0.0111 (g1c :470); mde at n = 13 = 2.487 x 0.0111 / sqrt(13) =
  **0.0077**, below Delta = 0.0100, so a not-MET Gate 1 is an informative null (stream-null again), not underpowered.
- **Positive control (R-b6 shape):** a synthetic stream through the same instrument in which the next category is a fixed function of the previous one must read
  MET. If it does not, Gate 1 is VOID (instrument blind).
- **Reachable red:** the same CI-IN recordings with frames shuffled within each recording must read NOT MET. If the shuffled stream reads MET, Gate 1 is
  VOID (the reading detects something that is not history).
- If NOT MET with controls valid: record "CI-IN stream-null"; the primary is NOT-RUN; NULL-RECORD per section 9.

## 4. POOL-IR: the pre-registered impulse-response measurement (the ONLY source of any lag)
No lag in this document comes from arithmetic. Not lag 1, not lag 5, not 0.9^8 = 0.43 (that figure is only the subthreshold leak per frame, a lower bound; the
pool is R_B3, k 32, where recurrent reverberation may carry longer).
- **Object:** D14's KernelLsmPool on the CI-IN brain (T_in = 8 kernel ticks per frame, lambda 0.9 per kernel tick as in D14 PREREG; UNVERIFIED here, the build
  reads the values from the live config and states them). Units, k and seeds are read from the same config.
- **Unit of measurement: kernel ticks**, reported also in frames (1 frame = T_in ticks). Lags are measured out to **32 frames** (256 ticks at T_in = 8).
- **Protocol:** two pools from identical state, one frame-pulse apart: the IMPULSED pool receives one real CI-IN frame drive for T_in ticks at frame 0, the BASE
  pool receives zero drive; both then receive zero drive for 32 frames. Same realization, same seed, no reset between. R = 20 impulse frames drawn from unscored
  dev recordings (R UNVERIFIED as sufficient; the build states the measured spread).
- **Quantity:** d(L) = fraction of pool units whose frame output (mean fired mask over that frame's T_in ticks, the value the readout sees) differs between the
  IMPULSED and BASE pool at frame lag L (L = 1 is the frame right after the impulse frame). Also logged per tick: units whose membrane or fired bit differs.
- **"Trace present" threshold, fixed here before data:** trace present at lag L iff d(L) >= **0.02** (at least 6 of 256 units) in at least 80% of the R impulses.
  Rationale: below ~6 units the difference is inside what one boundary spike can produce; UNVERIFIED as a calibrated floor, which is why the controls below must
  fire first.
- **L_IR** = the largest L <= 32 such that trace is present at every lag 1..L (consecutive). L_IR = 0 if trace is absent already at lag 1.
- **Positive control (delay line):** a harness pool of the same size built as a pure delay line of known lag L* = 5 frames (DELAY = 40 ticks, identity weights)
  must read L_IR = 5. If not, POOL-IR is blind and nothing downstream is read (VOID by instrument).
- **Negative control:** the same pool with recurrent weights zeroed (leak only) must read L_IR no greater than 1; if it reads more, the measurement picks up
  something other than recurrence.
- **Rule for memory shorter than one frame (L_IR = 0):** the result is **STRUCTURAL / NOT-RUN**, never VOID. The record carries the POOL-IR measurement (d(L)
  curve in ticks and frames) and the passing controls. Meaning: the carried default has no frame-scale memory on CI-IN, which is a **finding against the carried
  default** reported to D14 A8.2 (owner-wait exception, D-453 item 3), not a blind harness. Per P8 item 4, a structural argument owes its own check: the controls
  above are that check. A frame-lag plant is not reachable in that case, so Gate 2 and the primary are NOT-RUN, and the record states why.

## 5. GATE 2: a reachable known positive inside the measured span
- The plant lag is **L_plant = ceil(L_IR / 2) frames**, from section 4 only (a design choice inside the span so the plant is not at the threshold edge; UNVERIFIED
  that half is detectable, which the run itself answers). If L_IR = 0, Gate 2 is NOT-RUN per section 4.
- Plant: a synthetic CI-IN-shaped stream in which the target category depends on the frame L_plant frames earlier. Carried - Settled must be MET (same t bar as
  the primary), else the harness is blind (VOID).
- **Reachable red (a constructed input that must fail):** the same plant at a lag **beyond** the measured span, L = L_IR + 8 frames (clipped to the span POOL-IR
  measured; if L_IR = 32 the red uses a plant with the dependency removed), must read Carried - Settled **NOT MET**. If it reads MET, the harness leaks history
  some other way (state not reset, window not pinned, readout memory) and every reading is VOID.
- The red for the Settled arm is in section 6.

## 6. The arms, and the pinned Settled window
- **Carried:** never resets. **Settled:** resets before every percept, runs S_SETTLE = 64 uncounted ticks on the CURRENT percept's drive, then T_in = 8 counted
  ticks (`percept_drive`, form "settled"), so it holds nothing from earlier percepts.
- **Window pinned: window = 0 for both arms.** The code default is WINDOW = 256 and a CI-IN recording has 100 bins, so at the default the Settled arm would run
  as Carried for every percept and never reset, making the arms identical.
- **Red that Settled resets (constructed, must fail):** (i) with window = 256 on a 100-bin recording, Settled features must equal Carried features exactly;
  that planted configuration must be detected and REFUSE (the arms-identical check fires). (ii) with window = 0, Settled row i must equal an independent
  derivation (fresh KernelState, 64 settle ticks, T_in counted ticks on percept i only) and must differ from Carried in at least one row of a recording that has
  history. Failing either is VOID.
- **KP1 on the Settled arm (g5 B2):** Settled rebuilds the KernelTick each percept, so D14's KP1 rule TI == KT - 1 cannot hold over a window. Fixed here: Settled's
  reach is counted **per percept**, KT_i == 64 + 8 = 72 with TI restarting at each rebuild, summed over rebuilds. The Carried arm keeps KP1 as frozen.
- **Control that is not the method:** the Settled arm; the within-block time shuffle D_shuf (g1c 2.6: Carried - Settled on shuffled blocks, expected near 0 and
  below the primary); and the frame-shuffled stream of Gate 1's red. A D that does not exceed D_shuf is not a carried-state effect.
- **Attribution (neuter per part, reported, never decisive):** Carried-NoRec (recurrent weights zeroed, leak only) vs Carried vs Settled separates recurrent
  carry from membrane leak; the 64 uncounted settle ticks are held fixed (they are the Settled arm's definition).

## 7. Primary, decision, reported beside
D per recording through the reference readout; one-sided paired t over recordings against the boundary of section 8; mean, one-sided lower bound and per-seed
up / down / tie reported against Delta. The grower's D is reported, never decisive. **Harm reading:** at the final look t < -t_crit is a measured harm of
carried state (the 10-03 sign), reported to D14 A8.2; the sequential boundaries below are benefit-only and not simulated for harm stops (UNVERIFIED).

## 8. Sample size (P1): sequential
- **Planning SD:** 0.0191 accuracy units, the paired SD of D on the 31 recordings of g1c (:471). **Accuracy units, not seconds** (the withdrawn draft's 1.728 s
  was a timing figure). UNVERIFIED on CI-IN; one pre-registered re-check at look 1 reports the observed SD but never changes the cap.
- **Fixed-sample target** at Delta = 0.0100, one-sided .05, power .8: **n = 24** (Monte Carlo on the t statistic, 200,000 paths; exact t-power would be
  confirmed by the build).
- **Looks (seed blocks = recordings):** 6, 13, 19, 26. **Alpha spending:** O'Brien-Fleming-type Lan-DeMets, one-sided total .05, spend(f) = 2[1 - Phi(1.645 /
  sqrt f)]. Boundaries on the t statistic (Monte Carlo calibrated, 200,000 paths; the build recalculates with >= 2,000,000 paths or recursive integration before
  freeze, so these are approximate): look 1 (n 6) 9.12 (no practical stop); look 2 (n 13) 3.00; look 3 (n 19) 2.18; look 4 (n 26) 1.82.
- **Hard cap = 26 = 24 x 1.083 (the inflation factor).** Simulated (planned SD, 100,000 paths): power at the cap **0.813**, false-positive rate under the null
  **0.050**. Both must be re-run by the build before data; failing .8 / .05 voids the registration.
- **Futility (non-binding):** a futility stop is taken only at a look whose mde at the planning SD is at or below Delta. Mde by look (n 6, 13, 19, 26) =
  0.0194, 0.0132, 0.0109, **0.0093**: only look 4 qualifies (look 3's 0.0109 > 0.0100), so no early futility stop exists; look 4 stops at t < 0.
- Simulated outcome probabilities at the cap: planted null: cross 0.049, futility 0.499, cap uncrossed 0.452; planted effect Delta: cross 0.812, futility 0.004,
  uncrossed 0.184; 10-03 harm (-0.0074): cross 0.000, futility 0.975, uncrossed 0.025. INCONCLUSIVE is reported with its probability.
- **A futility stop or an uncrossed cap is NOT a null by itself.** It reports its mde (observed SD and planning SD); P8 item 4 decides: a null only if the mde at
  the cap is at or below Delta, else INCONCLUSIVE. It stops only at a look, on a written boundary; seeds added after an unregistered look void the reading.
  rule "one pre-registered run, its null is FINAL" from the withdrawn draft is dropped.
- Recording supply: at least 26 dev recordings must exist; if fewer, the run reports INCONCLUSIVE with its mde (UNVERIFIED how many CI-IN dev recordings exist).

## 9. What a null means: its scale axis, named in advance
- A null here (Gate 1 met, Gate 2 met, primary not crossed at a valid cap) is a **pool-null at the measured scale**, and the NULL-RECORD line is written into the
  evidence file with: units = the pool's (256 from g1c; read from the live config), ticks per recording = 100 frames x 8 = 800 kernel ticks (UNVERIFIED), seeds =
  recordings used (<= 26), mde = 0.0093 at the planning SD, retest state.
- **Scale axis of a null: pool units** (capacity mechanism; a 10x re-test = 10x units, 2,560). Stream length is NOT the axis (D-446: it adds precision and
  live-brain drift, not carry span); lambda and T_in are D14's selected parameters, not scaled here. POOL-IR's L_IR is reported beside every null as the
  measured carry span in ticks.
- The pool is an owner-drawn P4d part: **never deleted on a null.** A null reads retest=CANDIDATE (null-scale-triage.md); D14's default and its A8.2
  owner-wait exception stand. A Gate 1 not-MET result names the STREAM, with no unit axis. An L_IR = 0 result is STRUCTURAL (section 4).

## 10. Dispositions at a glance
| Outcome | Record |
|---|---|
| Gate 1 or POOL-IR positive control fails | VOID by instrument; fix and re-pre-register |
| Gate 1 not MET (controls valid) | CI-IN stream-null; primary NOT-RUN |
| L_IR = 0 (controls valid) | STRUCTURAL / NOT-RUN with the POOL-IR measurement; finding against the carried default |
| Gate 2 plant not MET, or its red MET | VOID by instrument |
| Primary crosses at a look | PASS (claim scoped as section 1) |
| Cap uncrossed, mde <= Delta | pool-null at the named scale (section 9), nothing deleted |
| Cap uncrossed, mde > Delta, or fewer than 26 recordings | INCONCLUSIVE |

## 11. Defects of OPENCODE-REVIEW-1109 section 5.1 and where each is fixed
1 lag measured not assumed: section 4/5. 2 disclosure: section 0. 3 placement: section 0. 4 reachable red: sections 3, 5, 6. 5 scale axis: section 9. 6 memory
shorter than one frame: section 4. 7 window pinned: section 6. 8 thresholds stated here: sections 3, 4, 5. Minor: SD in accuracy units, derived cap, no "FINAL"
single run, per-part attribution, data rule: sections 8, 6, 0.
