# G11 / T142: PC run at 2,560 to 1e6 units (2026-12-14), report-only

Status: report-only, one seed, the owner's PC (win32, 3.15.3t), tree 04157dbe, reps 5. Not a claim; the
pre-registration is a DRAFT (PREREG-G11-DRAFT.md). Data: PC-RUN-1214.json (copied byte-for-byte from the run).

- Every size was constructed, 1e6 included. At 1e6: reservoir build 13.2 s, one join 29.5 s, percept 0.57 s,
  save 8.5 s, reader teach 1.05 s, answer 0.69 s.
- No SUPERLINEAR finding (bar 1.5). Highest: quiet percept top-pair exponent 1.28, percept 1.24, join 1.14.
- DENSE (cost follows existing, not active, units): reader answer time and peak bytes, reader teach time and bytes
  per item, reservoir join, quiet percept. Same set as the cloud DEV look.
- RESTORE_REFUSED at every resized size ("reservoir record bound to another ['params_crc', 'input_crc']"): the
  pre-registered finding. `restore_reservoir` rebuilds `make_reservoir(seed)` at 256 units and checks the record's
  binding, so a pool of any other size cannot come back from its own record. Reported, not worked around (plan row
  G11). Reservoir restore time is therefore not measured; kernel and reader restores are.
- Reading for scale: one join at 1e6 costs ~30 s, so growing one unit at a time past 1e6 is not feasible on this
  path once T117a wires joins into the grower; the restore must store or re-derive the resized pool before any
  growth past 256 can survive a restart (P4b).
