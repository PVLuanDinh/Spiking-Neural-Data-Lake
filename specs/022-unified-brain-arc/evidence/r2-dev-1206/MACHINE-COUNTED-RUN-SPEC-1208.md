# R2/T103 machine counted run, real perception tier: run spec (2026-12-08, written before any run)

## Claim, stated before the run starts (A 2026-12-07 23:20Z)

This run is the REAL-TIER LIVE-CLAIM READ. The live brain perceives through the e-prop checkpoints and real frames.
This run is the counted read on that tier and the owner's machine, and only this run backs a live-restart claim. It is
its own counted read and its own claim. It is not a replication of the cloud T103 reading, which ran the synthetic
stdlib tier on another platform. It is not a synthetic cross-platform check. If the preflight shows that the machine
boots the stdlib tier, the run does not start. It then comes back to the reviewers.

## Tree (B 23:20Z; proof in machine-15000-diff/PROOF-RECORDING-ONLY-1207.md)

Tree a2d0791e = a92ccd42 with ONLY src/snn_data_lake/instruments/replay_hydration.py replaced by blob 7b8f5def (PR 55).
On the machine:

    git fetch origin claude/project-thread-rxmtbu
    git worktree add --detach lanes\r2-machine-counted-1208\tree a92ccd42
    cd lanes\r2-machine-counted-1208\tree
    git checkout FETCH_HEAD -- src/snn_data_lake/instruments/replay_hydration.py
    git hash-object src/snn_data_lake/instruments/replay_hydration.py    # must print 7b8f5def...
    git commit -m "R2 machine counted tree (a92ccd42 + instrument 7b8f5def)" --no-verify
    git rev-parse HEAD^{tree}                                             # must print a2d0791e...

Then copy the machine's built `_native*.pyd` into `src\snn_data_lake\`. The native crate is equal from 6fd1344e up to
the landing head. Base checkout: the existing e1b3ae3c checkout (`--base-src <it>\src`). The driver must be the PR 55
head's `specs/022-unified-brain-arc/evidence/r2-dev-1206/r2_resumable_campaign.py` (orchestration only, with the
required `--label`). Copy it OUTSIDE the tree. The aggregate is `t103_aggregate.py` from the same head (it takes
`--platform`).

## Assets: both heads boot the same files

Set these four for the WHOLE run, to absolute paths of the real assets on the machine. Both heads read the environment
first, so the base build (which resolves models\ against its working directory) boots the same files as the R2 head.
Unequal tiers across heads would refuse every seed.

    SNN_EPROP_CKPT        = <abs>\models\eprop_nmnist.pt
    SNN_PERCEPTION_PACK   = <abs>\models\nmnist_pack.npz
    SNN_EPROP_AUDIO_CKPT  = <abs>\models\eprop_shd.pt
    SNN_SHD_PACK          = <abs>\models\shd_pack.npz

Run every command with `python -P` and `PYTHONPATH=<tree>\src`. Do NOT use `python -I`: it ignores PYTHONPATH and loads
the editable install.

## Preflight (dev seed, not counted, nothing read as a result)

    python -P <driver> <OUT>\preflight --seeds 15000 --base-src <base>\src

Pass only if every row's `perception` reads tier "eprop-snn" and real true, on both heads. If the audio pack carries
frames, audio must read true as well. The used-asset shas must be equal across heads. The `--read` of the preflight
must show no `perception_refused`. Its r2 job time sets the projection below. Stop and report if any check fails.

B (2026-12-08 00:11Z, MEDIUM): this preflight is also the first real-tier machine dev run. Its `--read` verdict must
be PASS on EVERY criterion, beside the perception checks. Any criterion failure stops the run and goes back to both
reviewers. It is not counted and is never retried on a counted seed. The per-criterion values are reported together
with the projection. (B's LOW is A's item 1 below.)

Added by A (2026-12-08 00:11Z, before queueing):
1. The live brain's own assets. Hash the files the live brain actually loads, read-only, in its own models\ directory.
   The preflight compares them with the run's used-asset shas. If any differ, the claim names the assets it ran on and
   does NOT back a live-restart claim.
2. Scratch homes only. The instrument gives every job process a fresh private NORD_HOME under the job's scratch
   directory in `<OUT>` (`run_seed`, `_create_private_home`). The preflight checks that no job path resolves to the
   owner's live home or to its brain_lake.bin: the live NORD_HOME, the default home and every per-role home in the
   preflight's stderr and logs. Stop if one does.
3. Lock. Take HEAVY-RUN.lock for the counted blocks once the PR 14 battery releases it. Record its start and stop in
   the driver logs (driver-log.jsonl).

## Seeds (A and B CONFIRMED 2026-12-08 00:11Z)

Seed board, BEFORE the preflight: the machine session appends to SEEDS.md (the board on the owner's machine, R2's block
line 35) the line "R2/T103 machine counted run, real tier: P1 15020-15027, P2 15040-15047, P3 15060-15067, dev 15000
preflight; spec MACHINE-COUNTED-RUN-SPEC-1208.md at PR 55 <this commit>". Board confirmation goes through the
coordinator.

Use the RESERVE half of each part's licensed block: P1 15020-15027, P2 15040-15047, P3 15060-15067. These seeds have
never been read, and the pinned tree licenses them (`R2_CONFIRMATORY_GO=P1|P2|P3`). The alternative is the cloud's own
seeds (15010-17 / 15030-37 / 15050-57). Equality criteria carry no variance, so reuse biases nothing. But fresh seeds
keep "never read before" true for this claim, and no tree change is needed either way.

## Jobs, rules, time

- P1: `R2_CONFIRMATORY_GO=P1`, seeds 15020-15027, r2 + base (`--base-src`), 16 jobs.
- P2: `R2_CONFIRMATORY_GO=P2`, seeds 15040-15047, r2 + base, 16 jobs.
- P3: `R2_CONFIRMATORY_GO=P3`, seeds 15060-15067, r2 only, 8 jobs.
- Command, per driver: `python -P <driver> <OUT>\P1 --seeds 15020,15021 --base-src <base>\src`. Run up to 4 drivers per
  block in parallel, two seeds each, as RAM allows. `--job r2|base` splits the heads.
- The cloud rules hold (A+B 2026-12-07 11:30Z). A partial job reruns whole. A completed job is never rerun. Nothing is
  read until every job of the block has a row. The driver's resume byte check runs before the read. Every rerun is
  listed.
- Time: the cloud stdlib tier took about 12 min per P1/P2 r2 job, about 1 min per base job and about 3 min per P3 job,
  roughly 1 h for all 40 jobs on 4 cores with 4 drivers. The real tier adds e-prop encoding per wake tick, at a factor
  not yet measured. Projection: preflight r2 time x 16 + P3 time x 8, divided by the parallel drivers. Expect about
  1-4 h. Report the measured projection before the counted blocks start.

## Output

`D:\AI-project\spiking-neural-data-lake\lanes\r2-machine-counted-1208\{preflight,P1,P2,P3}\`, out of git. The records
(rows.jsonl gzipped with sha256, per_seed.json, verdict.json, driver logs, resume-check.out) go to a new draft branch
`claude/r2-machine-counted-1208-<platform key>`. Use one RESULT file per block in the shape of counted-P1-cloud, naming
the platform key, the perception record and tree a2d0791e.

## Read (once per block, after all its jobs and the resume check)

    set R2_CONFIRMATORY_GO=P1
    python -P <driver> <OUT>\P1 --read --seeds 15020,...,15027 --base-src <base>\src --label "counted P1, machine platform (win32), real tier eprop-snn"

Do the same for P2, and for P3 without `--base-src`. Then:

    python <PR55>\...\t103_aggregate.py --platform "machine platform (win32), real tier eprop-snn" <OUT>\P1 <OUT>\P2 <OUT>\P3

The aggregate refuses blocks whose perception records differ. A P3 sidecar NOT-APPLICABLE.json names the P1/P2 reds
that are not run in P3, as in the cloud reading. The result goes to A+B. The live-restart claim may cite this reading
only (same platform: Windows/UCRT).

DATED 2026-12-11: this run's claim covers tree a2d0791e (a92ccd42, no one-grower T5) only. Carrying T103 to the
landing head or to live needs RS4 on the machine tier at the landing head, and any counted R2 run at a PR 23 pin uses
the A12.6 instrument, not 7b8f5def (OWED-RECONCILE-1206.md, dated 2026-12-11).

DATED 2026-12-11 ~14:21Z, before launch (A+B merged ruling): this run stays FROZEN as specified, on tree a2d0791e with
instrument blob 7b8f5def, and its claim covers that tree only. Label (B): its K1g positive control (K1g_POS,
half-rotation) is the "pre-A12.6 control". It counts toward nothing c7-related in any later reading, and the P3 RESULT
file and the aggregate reading say so by name. Separately, after the landing fixes, RS4 runs at the landing head on
win32 with the A12.6 instrument as a dev-seed gate in its own queue entry. That run, not this one, carries T103 to the
landing branch.

CORRECTION, DATED 2026-12-11 ~14:30Z (reported from Luan's machine through the coordinator; the record there is not in
git): the 14:21Z line above wrongly says "before launch". This run ALREADY RAN on Dec 8 with exactly these blocks
(P1 15020-15027, P2 15040-15047, P3 15060-15067). SEEDS.md line 126 on the machine records 15010-15067 as SPENT as of
Dec 9, by A+B ruling: P1 PASS, P2 RED c3, P3 NOT MET. P3 was rerun under A12.6 and A12.7 on Dec 10, and the instrument
refuses these seeds under A12.5 SPENT_SEEDS. Nothing from this spec is queued and it is not to be run again. Any new
counted R2 run needs a fresh seed block, an A+B ruling and its own spec. RS4 at the landing head stays the separate dev
gate. The "pre-A12.6 control" label above applies to the Dec 8 result as recorded on the machine.
