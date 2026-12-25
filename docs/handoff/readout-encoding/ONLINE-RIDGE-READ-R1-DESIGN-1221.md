# T131 readout-encoding row: the online ridge read on the posed path (`event.v3/vrls`, DESIGN r1, 2026-12-21)

Status: design r1, folded after lens round 1. The r1 draft (8852af1b5) was read by lens C (plan and evidence) and
lens D (code as built): both CONFIRM WITH CHANGES, and lens C rejected unless its H1 was fixed. This text folds both
lenses, G5's five pairing needs (coordinator relay 12:06Z) and N8 (coordinator 12:21Z to 12:25Z). The fold list is
at the end. r0 (`ONLINE-RIDGE-READ-DESIGN-R0-1221.md`, PR 147, frozen at 503bac424) pre-registered one gate, and it
was MET on the fresh fixtures 261019-261034 (`graded-read-1221/RESULT-VRLS-GATE-1221.md`, PR 147 at 5ee8be0fe).
This is production code behind an off-by-default bind marker. After the lenses read the build, it goes to reviewers
C and D through the coordinator. A live default change is a separate, later decision (Luan's).

Base: PR 141 (`claude/t131-compose-followups-1221`, 4595bccc7). Build branch `claude/t131-vrls-r1-1221` (PR 149).
Neither PR 134 (33a67aea1) nor PR 141 is on main (b4480db3f). Under the one-build-per-landing rule (POLICIES,
amended 2026-12-17) at most two unlanded builds may sit under a battery head, so r1 is third in its stack and lands
only after both. N8 rides on this branch (coordinator 12:24Z), so one capacity-table regen covers both edits to
capacity-table sources.

## What MET licensed, and what r1 may not claim
- MET covers one cell (i.S1C0.f16, paired), G5's TUNED fixture pool at PR 25 8e4005910 with beta 0, N = 256, and
  240 teaches in stream order.
- Not covered: the posed path's own reservoir (a reset fork of THE reservoir), the posed problems and their
  9-label vocabulary, carried arrivals and the return port, other problems and delays, shorter streams, other orders
  (RLS trailed on other orders and half streams because of the running statistics), joined lines, per-unit decay,
  and the live home.
- So r1 claims a correct build of the judged rule, nothing about how it reads posed problems. Any claim about the
  posed path needs its own pre-registered read on fresh seeds ("Owed after r1").
- G5's terms carry over: G5 pairs on its own seeds and pre-registration, with full streams in stream order. Any
  power calculation uses the off-ceiling paired SD (0.034-0.061 at F = 64 and on S1C1), never the fresh gate's SD 0,
  which was a ceiling.

## The reader (`readout/online_ridge.py::VrlsLearner`, a subclass of the incumbent, as E.S1 is)
- **Percept.** The pool's membrane `v` after the event's last turn, before the caller's reset, cut to the reader's
  born lines. An open learner is exactly as wide as the pool (`G9_POOL_WIDTH_CHANGED` otherwise), so these are all
  `PD_H` = 256 pool units. The kernel's float32 values become Python floats with `tolist()`, so no value is
  rounded. This is the point vdump read (G5 need 1).
- **No decay read.** The reader reads `v` only. It never reads the pool's decay, so a per-unit decay array changes
  nothing here, and nothing assumes the decay is a scalar (G5 need 2).
- **encode.** Refuses a wrong width or a non-finite value with a ValueError. The posed path turns that into
  `READER_CODE_PERCEPT` before the writer appends. It returns the percept as float64 and makes no spike code.
- **Statistics (as r0).**
  - Welford running mean and population sd over TEACH percepts only, each percept counted before it is
    standardized: z = (v - m)/(s + 1e-9).
  - A read standardizes with the current statistics and never moves them.
  - Before the first teach, m = 0 and s = 0.
- **Rule: RLS, as r0 judged it.** P0 = I, W0 = 0, no forgetting, no bias line, one-hot targets. On each teach:
  u = Pz, c = 1 + z'u, W += (t - Wz)u'/c, P -= uu'/c. The state is P (N x N), W (k x N), m, m2 and a teach count
  per label.
  - This changes the r1 draft, which used normal equations with a lazy solve. The merge that motivated those is
    dropped (P2 below; lens D H2).
  - RLS costs O(N^2) per teach. The draft cost an O(N^3) solve per post-teach read: about 0.14M against 6M
    multiply-adds at N = 256 (lens C M2). So RLS scales one power better (G5 need 4).
  - W is state, not a cache, so nothing needs invalidating on a restore. Lens D H4's cache items fall away.
- **Determinism (lens D H1).** Every array operation is elementwise IEEE: numpy +, -, x, / and sqrt on arrays, and
  `np.multiply.outer`. There is never `@`, dot, einsum, matmul, solve or any other BLAS or LAPACK call. Every dot
  product is `math.fsum` of the elementwise products, which is correctly rounded and independent of order. So the
  bits of P, W and every score are the same on every thread count, BLAS build and CPU.
- **Answer.** The scores are s_k = fsum_i W[k,i] z_i.
  - **Taught labels only (lens C H1).** The posed vocabulary is the 9 intents, and problems teach two. With running
    z and no bias, both taught scores can be negative. An argmax over all 9 then answers an untaught label at
    score 0: on 126 of 512 carry and 95 of 512 neuter_carry probes of the fresh dumps (0.752 and 0.815 instead of
    0.998 and 1.000; lens C scratch `vocab9`). So the answer is the argmax over the labels taught at least once,
    which is ReferenceReadout's rule (its classes are the ones seen).
  - Before the first teach, the answer is the first label (GREET).
  - **Ties (r0's `first_max`).** Every taught label whose score is within 1e-9 x the largest taught
    fsum_i |W[k,i] z_i| of the top score counts as tied, and a tie goes to the lowest index in the vocabulary.
  - Disclosed: r0's dumps order the labels (GOAL, GREET), so r0 broke ties toward GOAL; the posed order breaks them
    toward GREET. No tie fired on the fresh data (smallest top-two margin 2.3e-6, lens D), so the A/B is unaffected.
  - **Where (lens D M1).** `_label_drives` returns the scores, snapped among taught labels. A new `_pick(drives)`
    seam takes the last line of the incumbent's `_argmax_label` (its body unchanged: lowest-index max), and this
    class overrides it to pick among taught labels.
  - `respond`, `_argmax_label` and the `_g9_capture` copy are inherited. So `held_output` and the consolidate and
    shared-admit digests (brain.py `consolidate_posed`, shared admit) read this reader's scores unchanged.
- **Teaching.** Supervised: every teach event learns its label.
  - A scalar feedback is refused (`VRLS_REWARD`): the reader reads no reward.
  - A neuron mask that is not all True is refused (`VRLS_MASK`), in `interact` and, before the append, in
    `validate_effect` (lens D M2).
  - `interact` keeps `_require_effect_boundary`, accepts `_record`, `_key` and `_event_id`, and refuses an unknown
    label.
  - It remembers the percept in the incumbent's ring when `_record`, as the incumbent and `label_1a` do.
  - It returns None: it takes no pre-teach answer (lens D L9).
- **t_post.** The incumbent's default, n_in (256.0 at `PD_H`), which only times the return packet (lens D M4). The
  emission skips the pre-spike loop for this reader, because a membrane value is not a spike time. No red observes
  the skip (lens D D6): the copied neuron's traces never reach the packet, which reads only `t_post`.
- **Raising methods.** `_drive`, `_deposit` and `replay` raise. No R-STDP weight answers for this reader, and a
  replay would count a teach twice.
- **Constants (P1 case (c), lens C M5).** These are r0's judged rule, frozen at 503bac424 and MET on fresh
  fixtures: lambda = 1 (P0 = I), the 1e-9 in z and the 1e-9 tie tolerance. They are constants of default-off code with no
  live caller. Changing any of them makes a new rule, which needs its own gate.
- **Scale (G5 need 4).**
  - Memory is O(N^2): P is 65,536 floats at N = 256. The checkpoint carries P whole: measured 2026-12-22
    (reviewer D low 1, for the G11 cost row), the vrls block is 1.53 MB of JSON at N = 256 after three teaches
    (1.61 MB the whole learner), 0.39 MB at 128 and 0.10 MB at 64, so quadratic in width.
  - Work is O(N^2) per teach and O(kN) per read.
  - Being quadratic in its line count, it cannot reach the millions-of-neurons goal as one reader over a whole pool:
    at N = 1e6, P alone is 8 TB of float64.
  - Bounded pools only. No cap is added, because the posed width is fixed (`PD_H`). The G11/T142 cannot-scale row
    is raised with the coordinator.
  - **While R2 is held the size is fixed (reviewer A, 12:32Z).** Every open posed learner is PD_H = 256 wide: an
    open learner on a pool of another width is refused (`lines` in posed_problem.py, `G9_POOL_WIDTH_CHANGED`). So
    P is 65,536 float64 (0.5 MiB) whatever the pool's size, and G5's live-pool row runs at born 256 with no joins.
    The 8N^2 cost figures above belong to a later R2 grown-pool row, which cites the G11/T142 cannot-scale row.

## P2: no change to ReferenceReadout in r1 (lens D H2, lens C M1)
- **Different jobs, different numerical contracts.**
  - `instruments/memory_diagnostic.py::ReferenceReadout` is an instrument: the G1B reference readout, which
    `ci_in_readout.RoundedReadout` reuses. Its LAPACK bits sit inside CI-IN v26's frozen known answers.
    `tests/test_ci_in_readout.py` pins `RoundedReadout._solve is ReferenceReadout._solve` and its penalty.
  - vrls is a brain reader whose answers must not depend on the CPU or the thread count.
  - Under P4's reuse reading these are two jobs, so P2's "same job" premise does not hold. Moving the instrument onto
    this core would change frozen known answers, and that is not r1's to do.
- **The L1c deletion is a different case.** `readout/online_readout.py` was a sliding-window online ridge, deleted
  under P2. It forgot (a window) and did the same job as an incumbent. vrls does not forget and serves the posed
  reader.
- **Unification trigger, named and not built.** When the G1C-NEW record closes and `ci_in_readout`'s dormancy row
  retires, ReferenceReadout may move onto this core, with its own A/B.
- **Layering (lens C L1).** The module lives in `readout/` and imports only numpy, math and the incumbent. No
  instrument imports it, so GAP7's import manifest stays clean.

## E.S1's P2 fate on the posed path: owed as its own sized row (lens C H2, M8)
- r1 does not discharge it. E.S1 and the order codes read fired masks, and vrls reads v. They are label readers on
  the same posed actors, so P2 applies, and "better" needs a measurement that exists.
- **Owed by 2026-12-31: a frozen benchmark pre-registration with a P1 section.**
  - Skeleton: E.S1's Part 2 (`POSED-EVENT-READER-PREDATA-1215.md`, lines 65-75), extended to every reader code,
    with R (`RSTDP_D`) as the reference.
  - Inputs: fresh board seeds; the 11 non-compose problems, or a subset that keeps i.S0C1 and i.S1C0; a frozen
    schedule; the released forms; a hash-pinned driver.
  - Measures: held accuracy per problem per seed, margin d' = d + 0.05, multiplicity, a shuffled-label control per
    reader, and plants.
  - Every outcome is reachable:
    - ADOPT, with the loser deleted in the same landing; this includes vrls itself being deleted;
    - MERGE: one reader of tick masks and z(v);
    - a tie keeps the incumbent named pre-data;
    - INCONCLUSIVE.
  - Dated 2026-12-25: written as `POSED-READER-BENCHMARK-PREREG-1225.md` (signed by A and B 2026-12-25, so this line is paid).
- Until then every reader code is refused on the live home (`READER_CODE_LIVE`). Nothing runs additively on a live
  path, and R stays the live default.

## The posed-path integration (in lens D's checklist order)
- `READER_CODE_VRLS = "event.v3/vrls"` goes in `READER_CODES` with one tick. `_reader_learner` builds
  `VrlsLearner(labels, PD_H, seed)`.
- `_turn_features`: for this code, the last turn's features are `pool.v`, cut to the born lines. It is one
  implementation. `posed_keys` refuses this class anyway (class check, `GATE10_REFUSED`).
- **Bind** (posed_source, before the writer appends). The existing reader_code clause applies: a plain actor, no
  `teach_key`, `composite` or `composite_port`, and return rows at delay 0. For this code it also requires:
  - no `reader_teach` and no `reader_band` (`VRLS_BIND`). An `answer` (out_v1) is already refused for every code by
    the existing composite-only check ("answer: out_v1 with a finite m_out > 0 on a composite credit factory only"),
    which runs first, so the new clause does not repeat it (as built; red 5 pins that message);
  - arm `RSTDP_D` only (lens D H3, lens C M3). `RSTDP_BRAIN` teaches by a scalar reward, which has no ridge target.
    The control arms are already unbindable through `PRODUCTION_ARMS`.
  - A shuffled-label control is a driver schedule (G5 need 5).
- `validate_effect`: a teach whose `neuron_mask` is not all True is refused (`VRLS_MASK`).
- **Emission:** no pre-spikes for this code. The post spike stays at t_post.
- **`behaviour_digest`** gets a vrls branch (lens D H5, lens C H3):
  - the 6 seeded vectors (continuous and masks), each read as `twin._label_drives(twin.encode(v))` and the answer
    `twin._pick` takes from those scores;
  - once per read, the answer `twin._pick` takes from a constructed score list where every taught label scores -1
    and every untaught one 0 (lens D D1). No probe vector need reach that case, and it is the one the rule exists
    for: without it an all-nine argmax read "probe equal" across an edit of `_pick` (measured on a real actor);
  - two fixed label teaches with a full mask;
  - a second read;
  - then the vrls block, as its values in a fixed key order (taught, mean, m2, p, w). Found by red 8 as built: a
    block restored from the saved file has the file's sorted key order, so dumping the dict itself moved the digest
    across a real restart (`G9_BEHAVIOUR_CHANGED` on an unchanged actor).
  - Not covered, disclosed: the tie snap. No probe vector sits within 1e-9 of a tie, so removing the snap reads
    "probe equal"; the near-tie red (red 3) guards it in code.
- **`_source_receipt`** adds `readout.online_ridge`. Disclosed: this changes the receipt of every carrier, as every
  edit of posed_problem.py already does. No live posed carrier exists (DESIGN-POSED-CARRIER-BINDING-1205.md).
  - For the landing and first-restart note: r1 edits posed_problem.py and interaction_learning.py and adds this
    module to the receipt, so once it lands every saved posed carrier on a real home is a code crossing. The default
    strict boot refuses those carriers; the opt-in boot keeps them while their probe is equal.
- **New refusals by name:** `reader_d1` refuses this code (it has no deposit kernel, so no D1), and `widen_lines`
  refuses it (the statistics, P and W are per line; lens D M3).
  - Added 2026-12-22 (reviewer D low 1): `encode` names a percept of another width `VRLS_WIDTH` (it carried the
    incumbent's plain "stimulus has N dims"). Measured on the posed path, a pool grown by a join never reaches it:
    `lines` refuses an open reader by name (`G9_POOL_WIDTH_CHANGED`, nothing applied) and cuts a solved reader's
    read to the 256 lines it was solved at, as for the incumbent. A wider reader is the widening line in "Owed".
- **Existing refusals that already cover it**, each pinned by a red:
  - `READER_CODE_LIVE` on all three routes: a bind at apply, the replay of a bind row, and a saved carrier at boot.
    The apply message now names event.v3/vrls.
  - the capacity certificate (any `CODE_RULE`);
  - `posed_keys` (class check);
  - consolidate: `teach_cap` exists only with a `reader_teach`, which this code refuses, so `CONSOLIDATE_BELOW_CAP`;
  - composite and out_v1 forms, at bind.
- **Admit rows (lens C M3).** Both admit paths (`expanded`, `admitted_onto`) rebuild the actor through
  `PosedActor.__init__`, which re-runs the bind check on the admitted factory. So an admitted return row with a
  delay is refused for this code, as at bind.
- **`solved`** (`LINE_SET_OPS`) is accepted. It stamps the line set (rule event.v3/vrls), and a solved learner reads
  only its own lines.
- **A structure resume** (`reread_owed`) behaves as for every reader code.
- **Composite parts.** A vrls actor may be a composite's part: its answer is delivered like any plain part's. A
  composite factory itself cannot carry the marker. G5's `_pose_part` adds label_margin_v1 for the event.v2 codes;
  this code refuses that form, so a D2 part read through vrls needs its own driver row.
- **State (lens D H4).**
  - The incumbent's r2.v1 tree plus one attribute, `_vrls` = {"taught": k ints, "mean": N floats, "m2": N floats,
    "p": N rows of N floats, "w": k rows of N floats}. These are Python floats and ints, encoded by the incumbent's
    codec, which writes exact floats and refuses non-finite ones.
  - The class name joins `_state_attrs`' tuple, so its wiring is excluded as the incumbent's is.
  - `load_state_dict` decodes and checks the block before the incumbent's merge, so a refused block changes nothing.
    The checks: shapes; counts >= 0; m2 >= 0; P symmetric bit for bit (the update keeps it exactly symmetric) with a
    positive diagonal; and at zero teaches, m = m2 = 0, P = I and W = 0.
  - No cache: W is state.

## P3, GRADIENT_CLAIM, registration, forgetting
- **Registration (AGENTS.md "Adding a module").** `readout.online_ridge` goes in `__init__.py` `REGIONS["readout"]`
  and in `run_selfchecks.py`, with a brain-free `__main__` self-check. The move gate's pin moves from 394 to 395
  (`tests/test_g8_move_gate.py:368`).
- **P3.** The module is reachable from posed_problem, as event_code is. Its learning method (`interact`) is called
  from the posed effect, but every reader code is refused on the live home, so this is a dormant landing like
  E.S1's. If the method gate lists it, `EXEMPT_METHOD` gets a `wire` row with that reason. The row expires on
  2026-12-31 or at the benchmark verdict, and is renewed or retired then (lens C M6).
  - As built, the method gate does not scan `interact`, so no row was possible (lens C LOW-4). Carried instead in
    PR 150's form (reviewer D item 1, 2026-12-22): a dated line in `VrlsLearner`'s docstring (dormant, trigger =
    the first src caller, expiry 2026-12-31 or the benchmark verdict) and red 16, which pins zero src callers.
- **GRADIENT_CLAIM.** Declared unconditionally (lens C M6), in DIRECT_SOLVE wording as at
  growth/feed_readout.py:31-45: recursive least squares is an exact online solve of the ridge normal equations, not
  a gradient rule. Every def the gate enumerates is declared, and there are no phantom keys.
- **Forgetting.** None (lambda = 1), per Luan's never-forget rule. Each posed actor and problem has its own reader, so a
  second problem cannot overwrite another's. r0's shared-reader bar applies only if a shared reader is ever built.
  r1 builds none.

## Reds (`tests/test_posed_vrls_reader.py`, `tests/test_posed_vrls_reader_door.py`)
1. **Exactness.** On a seeded stream, P and W equal an independent float64 RLS (the gate's `rls()` form, copied into
   the red) within 1e-12 relative, and the answers are equal. Each plant below must fail:
   - z counted after standardizing;
   - ddof 1;
   - lambda = 10;
   - a bias line;
   - forgetting 0.999;
   - an argmax over all 9 labels.
2. **Statistics.** Counted first, population sd; a read moves nothing; the first teach gives z = 0.
3. **Vocabulary.** GREET before any teach; GREET-only teaching answers GREET; an exact tie answers GREET; a percept
   whose taught scores are both negative answers a taught label.
   - Added after the build (lens C MED-1): the 1e-9 tolerance gets its own red. On a constructed state, GOAL above
     GREET by 1e-11 (relative) is a tie and answers GREET, and by 1e-7 answers GOAL, at scale 1 and at scale 1e6
     (where an absolute 1e-9 would not tie). Planted tolerances of 0 and 1e-3 each fail it.
4. **Determinism.** P, W and score bits are identical under `threadpool_limits(1)` and `(4)`, and an AST check
   finds no `@`, dot, einsum, matmul or linalg in the module (numpy 2's vecdot, matvec and vecmat added after lens D
   D3). The thread half is a smoke check: on this host even the gate's BLAS RLS is bit-equal at 1 and 4 threads, so
   the AST half carries the claim.
5. **Refusals.** Scalar reward; a partial mask (learner and `validate_effect`); `_drive`, `_deposit` and `replay`;
   `widen_lines`; `reader_d1`; the capacity certificate; `posed_keys`; consolidate; a percept of the wrong width, a
   non-finite one or one that is not flat (lens D D5), refused before the append; the bind forms reader_teach, band, teach_key, composite, answer,
   RSTDP_BRAIN and delay != 0.
   - Added 2026-12-22 (reviewer D low 1): the width refusal is `VRLS_WIDTH`; and after a join an open vrls reader
     is refused by name (`G9_POOL_WIDTH_CHANGED`, nothing applied) while a solved one reads its own 256 lines.
6. **Live home.** `READER_CODE_LIVE` on all three routes.
7. **Checkpoint.**
   - Snapshot, restore and answer give identical scores.
   - A malformed block (wrong shape, negative m2, asymmetric P, a nonzero state at zero teaches) is refused whole,
     and the learner is unchanged.
   - Rollback: teach, read, restore the pre-teach snapshot, read: the pre-teach scores come back.
8. **Real restart (lens C M4).** As built it has two parts (lens C LOW-3 corrected this line):
   - a marked actor's carrier survives a restart in a new process with the same R2 semantic state;
   - held answers and drives (float hex) are bit-equal on a second Brain built from the saved home in the same
     process (`make_brain`). The held reads are not repeated in the child.
9. **Behaviour digest (lens C H3).** A planted forgetting factor 1 + 1e-12 restores as `G9_BEHAVIOUR_CHANGED`, and
   a 1e-12 change in a saved statistic moves the digest.
   - Added after the build (lens D D1, D2): an edited answer rule (`_pick` as an all-nine argmax, or as the lowest
     taught score) restores as `G9_BEHAVIOUR_CHANGED` with the receipt equal (both fail on the digest before the
     fold); and the source receipt names `readout.online_ridge`.
10. **Percept point.** A posed teach's percept equals the fork's `v` after the last turn; a plant that reads spikes
    instead fails.
11. **R-PLAIN-INERT.** Label teaches move no return weight at delay 0.
12. **Effect boundary.** A learner with an event sink refuses `interact` outside the R2 boundary.
13. **Incumbent unchanged.** The incumbent's answers and weights on a seeded stream equal pinned digests taken
    before the `_pick` seam.
14. **Door parity.** `test_g9_posed_actor`'s door reds re-run with every bind through `Brain.bind_part_d_reader`
    carrying the marker in arm `RSTDP_D`. Some door reds also build unmarked incumbent controls directly
    (`PosedActor(...)` on `_bind`'s factory) as resource comparisons (lens D D6). Exclusions are by name, with
    measured reasons.
    - As built: 58 of 58 pass. Counted in the pytest process (lens C LOW-1, 2026-12-22): 45 of the 58 bind a vrls
      actor, and 42 of those teach and read through it; 3 build one and never teach or read (two failure-path reds
      and a carrier-guard red); 13 bind no actor (unit-row, census and pool-refusal reds).
    - Two door reds are excluded, each with its measured reason in `EXCLUDED`:
      `test_readout_and_return_masks_freeze_actual_weights` (its partial mask is refused by `VRLS_MASK`, which red 5
      pins) and `test_learned_return_changes_brains_own_next_answer_untrained_and_random_do_not` (return rows move
      exactly 0 in arm `RSTDP_D`: the incumbent bound `RSTDP_D` without the marker fails the same assert, so the arm
      is the cause, not the marker; red 11 pins it on a vrls actor).
    - Three door reds re-run in a vrls form under their own names, because the door's patches do not reach this
      reader: the behaviour red patches `VrlsLearner._label_drives` (not the incumbent's `_drive`); the teach-leg
      red doubles the solve's W step (not the incumbent's `_deposit`); and the checkpoint-probe red drops its
      producer-arm line (`RSTDP_D` has no producer) and keeps the rest.
15. **A/B (the honesty guard; lens D, lens C M4 and M7).** `vrls-r1/ab.py.txt` builds the reader with
    `_reader_learner` and the 9 intents, maps G5's labels by name, feeds it the spent fresh dumps' V in stream order
    and reads Vh.
    - It must reproduce every `rls_v` and `rls_v_permuted` in `vrls-gate-261019/rows.jsonl` (sha256 ec673228...;
      128 fixture-modes each).
    - It must show 0 differences, prediction by prediction, from the frozen gate's `rls()` (sha256 e0a62adc...,
      loaded from PR 147 at 5ee8be0fe).
    - Each dump is checked against its npz sha256 in rows.jsonl. The dumps can be regenerated with
      `run_vrls.sh.txt` at PR 25 8e4005910 (PR 147's records).
    - As built: PASS. 256 reads (64 fixture rows x 2 modes x `rls_v` and `rls_v_permuted`) and 8,192 probes; every
      number reproduced and 0 answers differ. 6 min 56 s on one process. Output `vrls-r1/ab-out.txt` (script sha256
      45e26678..., Python 3.15.0b4t, numpy 2.5.5).
16. **Dormancy (P3, reviewer D item 1, 2026-12-22).** No module under `src/` binds `reader_code` to the vrls code (a
    keyword or default, a dict key, a subscript store or a setdefault-style call, whose value names the literal,
    `READER_CODE_VRLS`, `VrlsLearner` or `online_ridge`), and no module outside the reader's own three files
    (online_ridge.py, posed_problem.py, interaction_learning.py) names the code at all. Each form is pinned by its
    own case, and a forwarded `reader_code` parameter or another code passes. A planted src caller fails it
    (measured). It falls with the docstring's dated line when the first src caller lands.
    - **Aliases (reviewer C low, dated 2026-12-22).** C planted an alias inside the three files and the red stayed
      green: the bind check saw only the four names, and naming was allowed there. Two closures. (a) A bind also
      counts when its value names an alias: a name bound, to a fixed point, by an assignment, walrus or loop to a
      value that can carry the code (the code, a literal or comprehension holding it, a branch, a subscript, a
      pass-through builtin or a dict view; not a comparison, arithmetic or another call, so a flag such as
      `vrls = code == READER_CODE_VRLS` is no alias), or by an import of the code or the reader's module. The three
      files' module-level aliases (`READER_CODES`, online_ridge's `CODE_RULE`) carry the code anywhere, imported or
      as an attribute. (b) Inside the three files every naming of the code is pinned per enclosing def (15 today),
      so a new one, the source of any alias and a helper that takes the code by position included, turns the red.
    - Measured on the tree (no alias outside the three files; posed_problem's are `READER_CODES`, the constant,
      `VrlsLearner` and the class its dispatch picks; online_ridge's is `CODE_RULE`) and on four plants, each
      reverted: an alias in posed_problem.py (C's kind), a bind through online_ridge's existing `CODE_RULE`, a new
      instrument looping over `pp.READER_CODES`, and a posed_problem helper passing the code by position. All four
      fail it, the first three as a bind and the fourth on the pin.
    - Not seen, said plainly: a code built from strings or read from data, `getattr` by a string, and a code reached
      by an expression that is neither a bind nor an assignment (for example passed by position, from outside the
      three files, as an element of `READER_CODES`).

## N8: two posed-registry cells for G5's live-pool row (coordinator 12:21Z to 12:25Z)
- Register `i.S1C0.f16` and `i.S1C0.f64`. G5's row runs exactly these (F = 64 judged, F = 16 no-harm; PR 25
  1960a5d2 section 6). Nothing else is registered: no S1C1 cells and no F = 4.
- Port G2 2.21's varied-filler kind `if` unchanged into `readout/taught_problems.py` (r2 re-drew one filler word,
  below). It was registered on PR 105, and PR 25 holds an instruments copy. The port has:
  - `FILLERS_V`;
  - `filler_draw`, keyed without the cue;
  - `episode_if`;
  - the kind's branches in `Problem`;
  - `check_b3_if` (cue balance, clean fillers, F + 2 turns).
- **Reds.**
  - Every existing problem's episodes and labels are byte-identical: a digest over every existing id, seeds 0 and
    8000, every split and two teach epochs, pinned from the base.
  - `check_b3_if` passes on both new ids.
  - The filler words' buckets are distinct from the cue, P and Q buckets (G2 2.21's B1).
  - The registry censuses gain exactly these two ids.
- `taught_problems.py` is a capacity-table source, so one regen after both edits (with `interaction_learning.py`),
  in a dated commit. The new lines stay clear of PR 103's four hunks in that file.
- **As built (2026-12-21, `tests/test_taught_problems_if.py`).**
  - The port is G2's code with `dc.` dropped: `FILLERS_V`, `filler_draw` and `episode_if` sit after (i)'s
    vocabulary; the `if` branches sit in `Problem`; `_if_stream`, `_if_streams` and `check_b3_if` are as PR 105
    wrote them. `DELAYS`, the history control (`history_if`, `history_select`, `check_b1_if`), the G2 campaign's
    `if` arms and `c1d.lead` are not ported: nothing registered or posed uses them, and no G2 campaign arm names an
    `if` id.
  - Also not ported (lens C MED-2): PR 105's `BUCKETS_V` lives only in the test, and its `_family_buckets` join is
    not ported, so the problem generator does not see the fillers' buckets. Its census still lists 10, 12 and 36 as
    free (the docstring there now says who uses them).
  - Unchanged, measured (r1; since r2, with 2.21's words put back): the two ids' 30 teach epochs and both held-out
    splits at dev seeds 0, 8000 and 8001 hash equal to PR 25's instruments copy at 8e4005910 (G5's fixture generator;
    digest bced4e47...). The 17 earlier ids' episodes and labels hash equal to the base's (a0f0e13f..., seeds 0 and
    8000, every split, two teach epochs, refusals included).
  - `check_b3_if` passes on both ids at seeds 0 and 8000, and fires on each planted defect alone (cue-keyed
    fillers, a cue word as filler, F - 1 fillers).
  - B1: the `if` words take distinct buckets, outside every other family's table (G2's `check_b1`).
  - **Finding (routed to G2): bucket 10 is allocated twice.** G2 2.21's filler "ash" and 2.19.8's compose cue word
    "rum" both encode to bucket 10. PR 105 was built on a base without the compose kind, and the compose cue has no
    bucket table, so neither B1 saw the other. Pinned by a strict xfail. G5's fixtures used "ash", so the port keeps
    it; the fix (if any) is G2's amendment. *Superseded by r2 below.*
  - **Second finding (lens C MED-2, routed to G2 with the first):** "ash" and "axe" are also the generator's own
    first-fit words for buckets 10 and 12 (`pg.WORDS`). Pinned by a second strict xfail.
  - `check_b11` passes with the new entries (floors 8 each; reviewer B, 12:32Z).
  - Reviewer B also noted that `taught_problems.py` is not in the posed actors' source receipt, so a later edit to
    an existing problem would not cross a saved carrier's receipt; the byte-identity red above is that guard.
  - A vrls posed actor binds on each id and takes one F + 2 turn teach episode (taught count 1; pool red).
  - In this base `CAP_SOURCES` lists four files and not `taught_problems.py`, so the one regen is owed to the
    `interaction_learning.py` edit.
  - Census tests updated: the registry's id set and floors, its ordered list, and the count 17 -> 19.
- **r2 (2026-12-22): one filler word re-drawn, "ash" -> "auk".**
  - Why. The frozen cq cue "rum ten" (2.19.8) is the only registered use of buckets 10 and 39 and cannot move. The
    collision arrived with this port's "ash", so the i.S1C0 cells shared input bucket 10 with the cq cue: a
    cross-problem input overlap, not a change to any cq read. G5 (the compose landing's owner and the live-pool
    row's consumer) suggested re-drawing the filler here; G2 said it touches no A_ii row; the coordinator left the
    call to T131, which owns the posed registry, with the reviewers.
  - What. "auk" encodes to bucket 46, the last free bucket, is in no registered text and is not a generator word.
    It is 2.21's own B1 (filler buckets outside every other family's words) applied to this registry. The draws are
    unchanged (`filler_draw` picks by position), so every stream is PR 25's copy with "ash" read as "auk": with
    2.21's words put back the two ids hash equal to PR 25's copy (bced4e47...), and as registered they hash to a new
    pin (7e38bb23...). The bucket-10 red is now a plain red, and it still fires on 2.21's words.
  - Not changed. "axe" is still the generator's own word for bucket 12; that strict xfail stays, routed to G2 with
    the unported `_family_buckets` join. G5's instruments copy on PR 25 still holds "ash"; the live-pool row reads
    the registry's cells. Nothing counted has run on these cells.

## Owed after r1 (not built here)
- The P2 benchmark pre-registration above, by 2026-12-31, and E.S1's fate from it.
- **A pre-registered posed read of vrls on fresh seeds**, before any claim about the posed path.
  - It sizes its margin on carry (G5 need 3). Carry is where RLS trailed the ridge on G5's leak block: 0.949 against
    0.977, with 2 of 16 seeds below 0.90.
  - Every row carries a shuffled-label control and the reader's sha (G5 need 5).
- G5's live-pool row (PR 25 section 6) pairs on its own seeds and pre-registration.
- The live default (Luan's).
- A G11/T142 cannot-scale row for quadratic readers (raised with the coordinator). Its cost note: the checkpoint
  carries P whole, 1.53 MB of JSON per actor at N = 256 (measured, "Scale"), quadratic in width.
- **Widening is owed with R2 (held).** `widen_lines` refuses this reader, `encode` names a wrong width
  (`VRLS_WIDTH`), and a grown pool is read only by a solved reader over its own lines. A widened reader (P, W and
  the statistics extended) is built with R2's row and costs the quadratic figures above.
- **The P3 expiry (lens C LOW-4, reviewer D item 1).** The method gate does not scan `interact`, so it has no gate
  row. Carried since 2026-12-22 by `VrlsLearner`'s dated docstring line and red 16: by 2026-12-31, or at the
  benchmark verdict, the reader is renewed by a dated line or retired, and the first src caller reds red 16.
- **`taught_problems.py` into the posed source receipt (reviewer D low 2, dated 2026-12-22).** The N8 ids live
  there, and the file is in neither `_source_receipt` nor `CAP_SOURCES`, so a later edit to a carried problem's
  items crosses no saved carrier. Until it is added, the byte-identity reds (every earlier id, and the two N8 ids
  against their pin) guard the registered streams. Adding it makes every registry entry a crossing for every
  carrier; the narrower form, a digest of the carried problem's own streams, is the row's call.
- **One `if` kind, one filler table (reviewer D on N8 r2, dated 2026-12-22).** N8 is no longer a straight port of
  G2 2.21 (PR 105): the registry holds "auk" where 2.21 holds "ash". If PR 105, or any branch carrying 2.21's
  code, later lands its own `if` kind with "ash", whichever lands second takes the other's filler table or names
  the split in a dated line, so the repo never holds one kind with two tables. 2.21's own text owes a dated line
  naming the bucket-10 collision with the compose cue "rum" (G2's document). No seed has read these ids, so the
  change was free when made.

## Ambition (raising-ambition, self-applied)
- Axis: reach. Rung picked: the judged rule as a posed reader, exact and machine-independent, dormant on the live
  home.
- Next rung up: one reader of spikes and `v` that also keeps word order (the MERGE outcome of the owed benchmark).
  It is ruled out for r1 because P2 says "better" needs a measurement that exists, and none compares them yet.
- Outside judge: r0's committed rows and the frozen gate (the A/B), the incumbent's own reds, and reviewers C and D.

## Folds from round 1 (lens C, lens D, G5)
- **Lens D.**
  - H1 elementwise arithmetic and fsum, with a red: "Determinism".
  - H2 no merge: "P2".
  - H3 RSTDP_D only: "Bind".
  - H4 codec: "State". Its cache items fell away with RLS.
  - H5 digest and receipt: "behaviour_digest", "_source_receipt".
  - M1 encode, snap and inherit: "Answer".
  - M2 mask check: "validate_effect".
  - M3 reader_d1 and widen refusals: "New refusals by name".
  - M4 t_post and emission skip: "t_post".
  - M5 PR 147 is not in the base: the A/B reads it by path and sha.
  - M6 p4c closed zone: scripts are `.py.txt`.
  - M7 gate forms and M8 registration pins: "P3, GRADIENT_CLAIM, registration".
  - M9 one solve per teach: moot under RLS.
  - Lows: L1 messages; L5 resource receipt (this list); L7 posed_keys; L9 interact.
- **Lens C.**
  - H1 taught labels and the factory A/B: "Answer", red 3, red 15.
  - H2 benchmark: "E.S1's P2 fate".
  - H3 restore binding: "_source_receipt", red 9.
  - M1 P2 reading: "P2".
  - M2 cost: "Rule".
  - M3 arms, admit and parts: "Bind", "Admit rows", "Composite parts".
  - M4 reds: "Reds".
  - M5 P1: "Constants".
  - M6 GRADIENT_CLAIM and P3 expiry: "P3".
  - M7 A/B data and stack depth: "Base", red 15.
  - M8: "E.S1's P2 fate". That heading said "pre-registration" until the build; it was renamed because the
    sample-size gate reads any such heading as a pre-registration, which owes a P1 section.
  - Lows: L1 layering; L2 the not-covered list; L3 L1c; L4 t_post; L5 state size; L6 messages; L7 resume; L8
    widen; L11 G5 terms and the SD warning.
- **G5.**
  - Need 1 read point: "Percept".
  - Need 2 decay: "No decay read".
  - Need 3 carry: "Owed".
  - Need 4 scale: "Scale".
  - Need 5 shuffled control and sha: "Bind", "Owed".
  - N8: "N8".

## Lens reads of the build (2026-12-21 and 22)
- **Lens C, confirm with changes.** MED-1 near-tie red: red 3. MED-2 generator words and the not-ported items: "N8".
  LOW-1 door counts and LOW-2 the exclusion's cause: red 14. LOW-3: red 8. LOW-4 the P3 expiry: "Owed". LOW-5
  wording and the heading rename: "Folds" (M8).
- **Lens D, confirm with changes.** D1 the digest reads the answer rule: `behaviour_digest`, red 9. D2 the receipt
  red: red 9. D3 the no-BLAS list and the smoke-check note: red 4. D4 red 9's wording. D5 a percept that is not flat
  is refused in `encode`, before anything is remembered: red 5. D6 wording: "t_post", red 14 and the
  `_label_drives` docstring. Lens D also reran the A/B (PASS, 0 of 8,192 answers differ).

## Reviewer reads (through the coordinator, 2026-12-22)
- **Reviewer D, confirm with changes (04:10Z).** Verified as built: the incumbent unchanged, the determinism
  claim, the gated bind, and the digest's reads. Item 1, the P3 expiry carried now: P3 and red 16. Low 1, the width
  refusal and the checkpoint cost: "New refusals by name", red 5, "Scale" and "Owed". Measured while folding it: a
  grown pool never reaches the learner's width check on the posed path (an open reader is refused by name first).
  Low 2, the taught-problems file outside the receipt: "Owed".
- **Bucket 10 (coordinator 04:11Z, from G5):** re-drawn, N8 r2. Reviewer D confirmed the fold at 9921315cb
  (04:33Z) and asked for the one-table owed line in "Owed", a doc line with no new review round.
- **Reviewer C, confirm with folds (04:58Z, at eb33823f6).** Held as built: the solve is plain recursive least squares
  and matches the self-check, D's three items are in, the door and reader reds pass, and the gates match the base.
  F1, must land before the PC battery: the rule census self-check failed on this branch (the reader's two
  GRADIENT_CLAIM entries had no census rows) and passed on its base. Folded by the sanctioned edit path,
  `rule_composer --regen-census`: exactly two rows, `online_ridge.py::VrlsLearner.interact` and `::main`, both
  DIRECT_SOLVE (rows 115 to 117, undispositioned 58 unchanged); the self-check now passes. Low, the dormancy red's
  alias gap: red 16 "Aliases". C's capacity table check was still running when C reported.
