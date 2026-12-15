# Never-forget judged read: run spec (2026-12-11)

- **Seeds:** 50428-50451 (24 fresh), SEEDS.md line 151, board commit 044a458.
- **Pre-data:** NEVER-FORGET-POSED-PREDATA-R0-1211.md, frozen at bf3bc75f, with amendment 1, its dated line 1 and
  dated line 2. Line 2 (A's shifted sign test) supersedes line 1. Dated line 3 adds the both-arms exclusion and the floors for (ii'); it is reader-only, and the driver is unchanged.
- **Pins (BUILD-SHA256.txt):** nf_driver.py.txt, nf_read.py.txt, tests/test_never_forget_share_stack.py. Check all
  three hashes before the first seed. If any differs, do not run.
- **Platform:** Luan's PC, queued by the battery thread under HEAVY-RUN.lock, with GATE-LIVE.txt up.
- **Process count:** set from one seed's peak commit, staying under 70% of available memory.
- **Cost:** about 97 min per seed per process on the cloud box.

Commands (repository root of a worktree at this commit; free-threaded python; PYTHONPATH = that worktree's src):

```
python docs/handoff/readout-encoding/never-forget/nf_driver.py.txt run SEED OUT
python docs/handoff/readout-encoding/never-forget/nf_read.py.txt OUT
```

- **run:** once per seed, SEED in 50428-50451. Each seed writes OUT/seed_SEED.json; a seed in progress is
  seed_SEED.json.part. A seed with no finished json is re-run from the start. Never edit the driver mid-run.
- **read:** once, after all 24 finished jsons exist. It refuses restricted or unpinned rows, and refuses if its double
  read differs.
- Rows and the read output go back on a branch for the T131 thread. The result goes to the coordinator for A and B
  first. Nothing goes to Luan before they sign.
