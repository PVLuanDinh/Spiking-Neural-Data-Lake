# builder-2 lane pre-post checklist (D9 / D10 and any later row). Written 2026-11-07 after the D9 E501 red (#9585).
Do EVERY step before a sha goes on the board. A skipped step is a disclosed gap, never a silent one.

1. **Clock.** `Get-Date` for every header and post time; never guess (D-387/D-388).
2. **Held?** `ls D:\AI-project\lanes\engine-1024` shows no `HEAVY-RUN.lock` / `GATE-LIVE.txt`; no compose WAIT/START open on the board (D-423);
   RAM `avail - est >= 6144 MB`; post `status[LIGHTRUN] start` (est MB) before and `end` after any python/pytest run.
3. **Lint, every changed file, BEFORE the commit** (venv python, from the lane worktree; ruff needs no LIGHTRUN):
   `python -m ruff check <files>` AND `python -m ruff format --check <files>`; both must print "All checks passed!" / "already formatted".
   Comments count: the 100-column E501 limit bit a comment (#9585). Re-run after every edit, not once.
4. **Tests.** `python -m pytest --no-cov -p no:cacheprovider -q <the row's test files>`; the row's own gates (`--self-check`, `--assert`).
   Red-first: SEE the new cases FAIL on the parent before the fix; a mutant counts only with its applied diff shown.
5. **Commit.** git.exe only. ONE change per commit, a NEW commit on a fold (never amend an acknowledged sha), trailer
   `Claude-Session: ...`; `git.exe status --short` empty afterwards.
6. **sha12.** Every artifact on the board carries its sha12 read from the file NOW (`Get-FileHash`), never from memory. Keep ONE file per
   artifact (no sha-named copies as a mechanism, orchestrator #9576 note); the diff base is the previous acknowledged version.
7. **Applied diff.** Show the diff that was applied (`git.exe diff <base> HEAD` or `diff old new`), with +/- counts; for a harness outside a repo, name
   the base file and sha12.
8. **Post.** Long or quoted bodies go through a file and stdin (`board.py post ... -`), never an inline string with quotes (#9598 post failed once).
   Name the reviewers; they need the NEWEST sha re-acked after a fold. `view.py brief --as builder-2` before the next batch.
9. **Not claimed.** State what was NOT run (real brain, CTL, pytest) in the post itself.
