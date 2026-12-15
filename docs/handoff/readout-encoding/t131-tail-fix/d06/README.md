# d0-6 restricted read rows (spent block 50070-50089)

- cloud-rows.tar.gz: seeds 50070-50075 (24 runs; cloud, as counted there), build tail_fix_r.py.txt sha256 c52ea75b.
  Nothing in them has been read.
- pc_jobs.txt: seeds 50076-50089 (56 runs) for Luan's PC, behind the growth block.
  Each line is `SEED CAND DATA`. Run from the repo root with T131_RESTRICT=1 T131_TWIN=same T131_HELDOUT=1 PYTHONUTF8=1
  and PYTHONPATH=src: `python docs/handoff/readout-encoding/t131-tail-fix/tail_fix_r.py.txt SEED CAND DATA OUTDIR`.
