# FREEZE RECORD: CI1 PREREG v6 (text)

- Frozen text: PREREG-DRAFT.v6-DRAFT.md (LF-only), byte length 85459, sha256 1ee6d48e50df0f220097ed7d404306450c2cb4df11ba092e4d257a7d4de1d408
- Frozen at: 2026-12-03 19:53 UTC, before any CI1 code or datum.
- Reviews (s12's four lenses, two independent reviewers): reviewer A = design + kernel-1 (REVIEW-A-DESIGN-CI1-v6*.md, REVIEW-A-KERNEL1-CI1-v6-r3.md: CONFIRMED); reviewer B = kernel-2 + enforcer (REVIEW-B-KERNEL-CI1-v6-r3.md, REVIEW-B-ENFORCER-CI1-v6-r2.md: CONFIRM). The only change after the r3 confirms is the one line both asked to add at freeze (the replay skip's own "skipped" outcome, never a fault or latch, with its red).
- Freeze-point states (s10 + 0b item 10): D14 landed (origin/main cefb75a6). CI-IN BUILT on claude/project-thread-gseyoc (PR #14), NOT landed: CI1 is claimable for main only after it lands (P4c amendment). CI0: PREREG sha12 3045f0ec6dce, BUILD-PLAN s17 32aad83561d9, not built. RIW (reservoir input widening): in progress in its own thread; if it changes N or N_IN before CI1 data, 0b item 1 is re-read through a dated A-section before data.
- Owner decisions carried: "Train a class-agnostic encoder for C1" (front end decided by AGN r1: PROJ); "Pause step 3 and go to step 4".
- Next: the CI1 driver's first commit (width-700 percept tag with its three width reds), then the input-map schema dispatch (four reds), the replay origin token, the harness, the calibration block (seeds 741_001-741_004).
- Text change between the reviewers' last confirms (d5657c47e3ab, both A and B r3) and the frozen 1ee6d48e: exactly TWO edits, both
  requested at freeze. (1) The header line: "CI1 PREREG DRAFT v6 r3 (... DRAFT, unfrozen)" -> "CI1 PREREG v6 (FROZEN text: ...; four
  lenses confirmed, see FREEZE-CI1-v6.md)". (2) One added paragraph in 0b 8c(ii), after "...the sink consumes the pseq and writes
  nothing.": the replay skip is its own outcome "skipped", never _r2_fault, the all-kind latch or a raise in observe, with the red "after
  a replay segment, live journal events == live ticks" and its planted refusal-path variant (reviewer A r3 build note, reviewer B r3
  line to add). Nothing else changed (diff checkable against PREREG-DRAFT.v6-DRAFT r3 bytes, d5657c47e3ab).
- Build ownership (step 5 thread, agreed): the CI1 driver builds Brain.set_percept_origin("replay") and the "skipped" outcome of
  _record_percept with their reds; CI0 builds observe(origin=), the origin slot, the (scope, class, origin) accessor, and the one
  _wake_tick line that passes the origin to grower.observe (reviewer A's CI0 ownership note).
- Build note for the A-section (pre-data, no rule change): the CI0 build thread found that a class-target brain's reopen
  hydration refused every class label >= the arm learner's prototype count (vocab / stale_proto), so the grower would hydrate
  nothing across CI1's per-task reopen. Fixed on claude/project-thread-gseyoc 9be83628: Brain(class_vocab=K) (CI1 passes K = 20)
  makes percept events carry K as their durability proof and hydration check categories against K; default brain unchanged. The
  CI1 brain is constructed with class_vocab=20; the A-section pins this with the commit.
- A-section BOUND: A-SECTION-CI1-v6-DRAFT.md r2, sha256 0a058ab4a790fa311a1f6338df1fe3d18faa844604b8a16b1354360e9abfb2a2, code at ca02ab8de2810bc6b1f0f2f45ed22d4b9edd5680. Reviewer A confirmed r1 (REVIEW-A-ASECTION-CI1-v6-r3.md); reviewer B confirmed r1 conditional on R1 (REVIEW-B-ASECTION-CI1-v6-r1.md), R1 fixed in ca02ab8d with its planted red ("with that fixed it is CONFIRM, no further round"). Bound 2026-12-04 11:19 UTC, before any calibration datum.

## v7 size amendment BOUND (2026-12-04 ~17:05Z)
- Owner ruling "1" (2026-12-04 16:41Z, thread). PREREG-v7-SIZE-AMENDMENT-DRAFT.md sha256 96bc294f2fc01e1cb3f2dba2b97d881c9c803d3c5bf16de8e2cb4af8e0f40ab0
  (acked: reviewer A REVIEW-A-v7-SIZE-and-ASECTION-r3-r2.md; reviewer B REVIEW-B-CI1-v7-SIZE-r2.md).
- A-SECTION-CI1-v6-DRAFT.md r3 sha256 c7cfec1682465a27199f1e0011c9ae726fc25479f4647e5d67fb884dec48133c: B's stale-line fix plus reviewer A's
  direction-wording correction recorded as a governing line (amendment bytes kept at the acked sha).
- Build head for calibration: c5b0cd0621149bf4f03b2ac0482fb78d13760b72. No calibration seed has run.
