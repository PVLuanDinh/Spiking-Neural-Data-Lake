# T131 run kit (FkK64 block 50070-50089, growth block 50090-50109)

Luan chose on 2026-12-08 05:54Z that long runs go on their computer, because the cloud box was reclaimed whenever
the thread idled. Both blocks were approved by Luan (18:31Z and 21:17Z Dec 6).

- Scripts are byte copies of the cloud builds (sha256 in SHA256SUMS): tail_fix_k.py.txt = d0-5 build (FkK64 block),
  tail_fix_g.py.txt = growth build with dated line g1-1 (same as t131-tail-fix/tail_fix.py.txt at 37fcddca).
- cloud-done.tar.gz holds the runs that finished in the cloud before the move (tb3 135 of 460, tg 14 of 1,240).
  Cloud runs were stopped at 05:55Z Dec 8; runs that were in flight there re-run on the machine from the start.
- **Platform disclosure:** these blocks mix cloud (Linux) and machine (Windows) rows. Each row's platform is
  recorded by where it ran (the tarball list = cloud). Dev blocks only; the reviewers read with that disclosed.
- Run from the repo root (checkout of this branch at the kit commit, `src` on PYTHONPATH, native module built):
  extract cloud-done.tar.gz into OUTROOT, then `python docs/handoff/readout-encoding/t131-run-kit/run_kit.py.txt OUTROOT 4`.
