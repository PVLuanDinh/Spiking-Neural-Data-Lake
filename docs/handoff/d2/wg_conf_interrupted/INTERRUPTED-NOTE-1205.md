# Part M interrupted seeds (2026-12-05 22:31Z; C+D ruling 22:25Z: re-run once)

The stop came from the harness's 30-minute background-job limit. I stopped the workers at 22:24Z, before that limit fired and before any reader ran. Runner commit 43d9dbcc (wg_measure.py 71c6e8000749).

Original launch (22:13Z): 4 workers, `python wg_measure.py confirm 0.8125 4 <seeds>`, worker w taking seeds 49081+w, step 4. Remaining seeds relaunched at 22:25Z as 4 setsid workers (same command and environment). The one re-run was launched at 22:31Z: `setsid nohup python wg_measure.py confirm 0.8125 4 49089 49090 49092 49095`.

Moved here unread (all four were empty, so condition 4's row comparison has nothing to compare):

- 49089.part bytes=0 mtime=2026-12-05T22:20:56Z sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
- 49090.part bytes=0 mtime=2026-12-05T22:20:41Z sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
- 49092.part bytes=0 mtime=2026-12-05T22:21:35Z sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
- 49095.part bytes=0 mtime=2026-12-05T22:23:17Z sha256=e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855

Once only: a second interruption of the same seed makes that seed VOID, named in the result.
