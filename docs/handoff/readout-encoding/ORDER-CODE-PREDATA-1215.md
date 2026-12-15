# Order code event.v2/ticks2: counted pre-data line (Dec 15)

Lenses C+D: design r1 folds (POSED-ORDER-CODE-DESIGN-R0-1215.md), lens C's pooled (c) ruling (04:5xZ), lens D's build
CONFIRM with R1/R2 (+N1-N3) folded. Fixture rows (not evidence): order-code-1215/FIXTURE-1215.md.

- Build pin: branch claude/posed-event-reader-1215, src as at 7935d367a (later heads that touch src need a dated line).
- Driver: order-code-1215/exp2.py.txt (sha256 prefix 47317d80), run per seed x part x mode as
  `CODE=event.v2/ticks2 python -P exp2.py.txt SEED 60 PART MODE all ROWS` with MODE in {rule, rule-shuf}.
  rule = label_margin_v1 + band (m_r = D1 per active line, the registered teach cap, canonical band);
  rule-shuf = the same bind taught per-episode random labels (GREET/GOAL drawn afresh per teach episode), once per
  seed, no reruns, no choosing among epochs.
- Reader: order-code-1215/read_bar.py.txt (sha256 prefix 685e5daa) over the 60-epoch rows; plants in tests/test_order_code_read_bar.py.
- Seeds: 50452-50459 (n = 8), CLAIMED 2026-12-15 ~05:10Z by this thread on the coordinator's instruction (03:31Z relay:
  "pick the next free range ... commit the claim line with your pre-data"). Free check: no range or seed in
  50452-50459 is named on PR 89 5f6dd2888, PR 91 f2fc1c708, PR 86 4dbe440a0, the landing branch or this branch
  (only float values 50468.7 in tools/g4_t3_campaign.json); the last 504xx block named is 50428-50451 (never-forget,
  SEEDS.md line 151); latest board line known here is 161. The SEEDS.md board itself is not in these git trees: the
  coordinator writes the board line. Read ONCE; spent after the run.
- COUNTED bar (both parts ii.xor and ii.twin, 60 epochs, through the posed path): (a) >= 2 distinct answers, (b) true-
  label accuracy >= 12/16, (d) median top-two margin >= 0.05 on every seed and part. (c) pooled: shuffled reads scored
  against the true labels, pooled over 8 seeds x 2 parts (256 events, 64 text-reads); pass iff pooled accuracy < 0.625
  (<= 38/64 texts, <= 152/256 events). False-fail rate under the null 0.038 exactly (lens C, counting the shared texts
  of the two parts). Per-seed shuffled accuracy and distinct counts are reported, not barred.
- RELEASED iff every seed and part passes (a), (b), (d) and the pool passes (c); a missing row is a fail.
- If K = 2 fails, K = 4 needs a new design and a new block (lens C); no move on these seeds.
- Disclosed: same reader in every arm; parts taught by label_margin_v1 are not RSTDP_BRAIN-tuned (no connection-5
  credit); the reader change voids D2-PC's reach (fresh D2-PC block owed by G5); dormant on the live home
  (READER_CODE_LIVE). Door parity re-run: tests/test_posed_order_code_door.py (all door reds pass but the 2 named
  exclusions, as for event.v1).
- Run size: 32 runs of ~3-6 min each, cloud (short run).
