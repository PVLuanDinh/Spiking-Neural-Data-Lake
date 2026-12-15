# Battery-owed log (CI1 / CI-IN AGN lane, branch claude/project-thread-gseyoc)

Owner order 2026-12-05: build now, one final full battery later. Every part below was built WITHOUT its
battery. A part is not claimable (P4c amendment) until its owed checks run green on the frozen head.
One line per part: part | commit | checks owed.

Common owed for every row: full gate on the final head (run_selfchecks.py, pytest two-pass xdist,
ruff check, p4c/p6/dependency/red_reachability asserts), ci1_preseed --run (expect_ok = len(TABLE)).

- 2.14 presized-control reds (R-PRUNE, PRUNE-ON, R-6b, R-P9) | 5a300ea2 | preseed rows 2.14; R-6b on real E_SCOPED 741_001
- 3.5 R-P1 drop-growth reopen plant | 175b0441 | preseed rows 3.5; real-home reopen on 741_001 (lock turn)
- s4 determinism fields (pool_digest, kt_end) | a18f74aa | s4 on real 741_001 twice, digests equal (lock turn)
- 2.5 E_LEAK inflation red | b4cd3ab2 | preseed 2.5; E_LEAK vs E_SCOPED on calibration seeds (lock turn)
- J offline ceiling arm | 286873cc | preseed 0a; J run at t=2 on 741_001 (lock turn)
- 2.6 LT2 per-task reading + label-fit plant | 5a003c2e, ba9c6afa | superseded in part by cloud 38a63c98..a38720e3; preseed 2.6 rows
- LT2 exact check, Bonferroni band, stream-leak plant (cloud) | 38a63c98 | preseed 2.6 (7 rows); LT2 on real 741_001
- calibration script Phase1/gate/Phase2 enforcement (cloud) | 6ce81389 | bash -n; dry run with CI1_HEAD + CI1_PYD_SHA12=97ad839a5cd0
- reviewer folds R4.20 (whole-run category, unseen wins split) (cloud) | f14b1311 | preseed UNSEEN-WINS, LT2-exact-across-reopens
- Phase 1 keep pins runner/script sha12 (cloud) | a38720e3 | calibration Phase 1 on 741_001 reads the sha12 fields
- 2.15 journal cost, 2.18 / 2.20 memory cases | (not built as plants; process-memory cases) | run as own processes on lock turn
- restored-vs-reset grower invariance on real data | (test exists, synthetic) | rerun on real 741_001 (lock turn)
- CI1 full calibration 741_001..741_004 | (no code) | last in HEAVY-RUN.lock order
- AGN 640 retest harness agn640.py + prereg r4 addendum + sim640.json | THIS COMMIT | ruff (E501 fixed in the follow-up commit);
  `agn640.py range` (band + x10/x0.1 reds, verdict OK), `agn640.py ceiling`, timing probe (lock turn);
  reviewer acks A+B; FREEZE-AGN-RETEST640.md; then seeds >= 9420 runs. Needs PYTHONPATH at res-widen-1203 9df8384d
  (make_pool n_in) until that lands.
- Step 6 claim analysis ci1_claim.py (round-1 folds + owner cap 16 in A-section r5, see later commit) (s5 endpoints ACC_final/F/BWT, g, VOID upper-80% bound, s9 single-bar OBF
  sequential design with guard (a), decide at a look) | bd572869 | `ci1_claim.py selftest`; ruff; reviewer acks on the
  futility PROPOSAL (mirror of D14's bar); `design --s-pilot <calibration sd_g> --cap <owner cap>` after calibration;
  sha12 pinned in the A-section before seed 1.
- 1a default-path restatements (D14 s8) | local ticket PREREGs, not in git (D14, D11, D5-PRE, D5-TRACE, D3) | KP1
  re-count on origin/main (the counted KP1 ran on pre-merge tip e0958ec3, and F32 changed posed reads since)
- Journaled encoder swap (encoder-swap note r2): `recurrent_pool` born_units / swapped_encoder / block_sha256 /
  encoder_block_row / block_from_row / draw_swap / apply_swap; `replace_encoder` keeps joined rows and refuses on a
  brain's reservoir; `feed_readout.journal_swap` + the one live-home guard; `rebuild_joined_pool` replays swap rows in
  lake order; Brain marks its reservoir journal-only. tests/test_encoder_swap_journal.py (9 reds) + test_feed_readout +
  test_recurrent_pool green locally; pool self-check green. OWED: full gate battery; dormancy (journal_swap has no live
  caller until the D3/join-caller brain build); merge with PR 31's pool_tag rebuild (swap rows carry "pool"; filter by
  tag there); R-SWAP-ROLLBACK and R-WIDEN-JOINED wait on the sleep-transaction and widening builds.
- Swap conditions C/D (3ba465ec, note r2.8 8412432c; same on draft PR 41 db3c3221 onto PR 38): replay gated on
  `sleep_mask_commit` (uncommitted swap rolls back), `KernelLsmPool.n0` at birth, per-(pool, sleep_id) cadence,
  in-memory ledger refused by name. Reds: real live-home guard, restarted brain (two processes, mutant goes red),
  deepcopy fork, uncommitted rollback. Swap + feed + restart tests green locally. OWED: full battery; PR 41 is the form
  that lands (PR 14's swap code is the pre-pool-tag copy and retires once PR 41 is on the composed head).
- Swap own-commit fold (PR 41 b0d56cf3, note r2.9 26dc6769): journal_swap stages on a copy, commit_swap writes the
  swap's own commit row then applies; replay applies a swap only at its own following commit row. OWED: full battery.
- G5 D2 home-copy cost (PR 37 r4.4): measure lake-size x reads, or per-seed copy with its red, before any campaign run.
