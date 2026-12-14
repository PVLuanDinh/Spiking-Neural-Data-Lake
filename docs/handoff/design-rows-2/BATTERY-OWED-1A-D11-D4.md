# Battery-owed lines: 1a default-path restatements for D11 and D4 (2026-12-10, cloud, UNCERTIFIED)

Docs-only commits. No code, test or measurement was run. Reviewers C+D confirm before anything cites these texts.

- D11 (d7cb4a97, D11/PREREG.md "Default-path restatement (1a), 2026-12-10"): reach PARTIAL (the tick is reached on main
  6380fd80; D11 is unlanded); status NOT MEASURED. Owed:
  - the D14 KP1 re-count on main (other thread, Luan's PC);
  - D11's own arm B on the default tick after D11 is rebased onto main and lands;
  - the full battery.
- D4 (7ce038ff, D4/PREREG.md "Default-path restatement (1a), 2026-12-10"): reach PARTIAL (`_propagate` is reached; D4 is
  unlanded and K is parked); status NOT MEASURED. Owed:
  - the D14 KP1 re-count on main (other thread);
  - D4's R1 on a default-driven pool after K is un-parked and lands;
  - Phase B (`models=` wire), with no s7 try left without an owner ruling;
  - the full battery.
