# Owner ruling, 2026-12-05: the every-tick reservoir is THE reservoir

Luan, 2026-12-05 01:19Z, project chat, answering item 5 of the coordinator's list ("is the every-tick reservoir
'the' reservoir ... Recommended yes"): "I approve all as recommended".

## What it settles (F25, the two-pool issue)

- THE reservoir is `Brain.reservoir`, the pool `make_reservoir(seed)` builds and the default tick drives (since D14).
- The posed-problem paths read from that pool. Their separately built pools (`OwnedPartDReader` and any other door that
  constructs its own reservoir) RETIRE (P2 adopt: one mechanism survives; port any unique capability first).

## Who reads it

- **G3 (T111/T111a):** the feed (`growth/feed_readout.py::join_fed_unit`) grows THIS pool; the arm runners act on it.
- **G5 Part D (D1):** the readout reads THIS pool. PD_H ("set to the reservoir's unit count") follows its N; that is a
  change to a pre-registered control and goes through G5's own amendment, not this note.
- **G9 (T117):** arms B/D act on THIS pool; the pool-256 width check (growth_loop G9_POOL256_WIDTH,
  posed_problem PD_H) is re-derived against it.

## What it does not do

- It builds nothing and retires nothing by itself. Retiring the posed-door pools is build work with its own gate.
- No frozen pre-registration text is edited; rows that name "the reservoir" add a dated amendment citing this note.
