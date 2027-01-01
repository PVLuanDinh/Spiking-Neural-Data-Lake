# Row (b) block: four seeds interrupted (2026-12-06)

The block was launched once at 00:04Z (4 detached setsid workers, runner at 0aec80ec). Seeds 49395-49398 completed
at 00:07:52-00:08:08Z. Each worker then opened its next seed (49399, 49400, 49401, 49402) as an empty `.part` file
and was killed when the cloud container was reclaimed after this session went idle (the container rebooted at
00:46:27Z; `setsid` does not survive a container restart). No row of those four seeds was written or seen.

Following the part M precedent (C+D, Dec 5, `wg_conf_interrupted/`), the four empty `.part` files are moved here and
the four seeds are run once more, in board order, with the same runner. The block is now run while this session
stays active, so the container is not reclaimed mid-run.

## C+D conditions (2026-12-06 00:48Z, no objection to this handling)

1. **Moved files.** The re-run rows are the only rows for 49399-49402. The moved files, each 0 bytes, sha256
   e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 (the empty file):
   `49399.part`, `49400.part`, `49401.part`, `49402.part`.
2. **Pre-reboot originals (not re-run), sha256 recorded at 00:50Z; `wg_wide_read.py` checks them at read:**
   - 49395.jsonl bf45ce7ec969a0fe5ce4db19151bef690535a2c3aeb99c30f0a533e806119182
   - 49396.jsonl 91c10a1e1f38390bb54980f54ffa292b18e70389b0c7a8edf86599c802259711
   - 49397.jsonl abb8ae3a7297cb48cd5cf7642a4944445738e32ed18f2a0f5bb5a1eafadf7111
   - 49398.jsonl 9b2c2ce36ffe08a66a614b07020d3acbae41835b70eb538e821f7581bb808fd6
3. **Environment.** The container restarted at 00:46:27Z between the two launches. Both launches used the same
   worker script settings (OMP_NUM_THREADS=1, OPENBLAS_NUM_THREADS=1, MKL_NUM_THREADS=1), the same venv
   (Python 3.14.6 free-threading build, numpy 2.5.5) and the same checkout at 0aec80ec. Every row carries the pinned
   hash set; the reader refuses any other.
4. **A second interruption** of any seed: not re-run again; named in the result and counted under the registered
   crashed-seed rule (its `.part` refuses it, so the in-order look prefix stops at that seed).
