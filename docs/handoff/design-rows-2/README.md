# Design-row texts, batch 2 (ARC8-ROW-ORDER item 1a)

Copied 2026-12-10 for the 1a default-path restatements (D14 s8 / D-411 item 2).
**Uncertified, never to main.** Read-only copy: no brain, test, battery or measurement was run to make it.

Source root: `D:\AI-project\lanes\tickets\` (outside the repo). Row folder map:
D3 = `DESIGN-ROWS-1106/D3`, D4 = `D4-DYNAMICS`, D5-PRE = `D5-PRE`, D5-TRACE = `D5-TRACE`, D6 = `D6-INT8`,
D11 = `D11-RECFLAG`, D14 = `D14-RESERVOIR-DEFAULT`. There is no separate D5 folder; D5 lives as D5-PRE and D5-TRACE.

Selection: PREREG, A-section/amendment, RESULT/RECORD/VERDICT/EVIDENCE/KP1 files (.md, .json, and A-section .txt),
plus D6 `e2_out/*.json`, D11 `golden*.json`, D3 `logs/*-summary.txt`. Left out: .py, logs, stdout dumps, binaries,
versioned drafts (`*.vN.<sha12>.md`), D14 `qwen-c6/` prompts, and the other D14 folders (D14-FIX-RESEARCH,
D14-ENCODER-*, D14-D4B-DIAG-1127).

Edits: the Windows home path was replaced with `~` in D4/PREREG.md, D5-TRACE/PREREG.md and D11/PREREG.md, so those
three hash differently from their source. All other files are byte copies. Scanned for secrets and owner names: none.

## Files (sha256 of the copy, then source)
- `9395315fe64f12aef2a3c116f125e4f927831174d83ebc40c4bb20f76dec1190` D11/PREREG.md <- lanes/tickets/D11-RECFLAG/PREREG.md
- `ca2a78de967ed71ed1a839ad158b616a3f0ea6525f3f7395adb91824fc7ea9ce` D11/golden.json <- lanes/tickets/D11-RECFLAG/golden.json
- `6a5ac7a8e0fbbea84b7885965cbf7b2099948434041cf87b3014e60be1e3a483` D11/golden_aa.json <- lanes/tickets/D11-RECFLAG/golden_aa.json
- `7ded701c3182503ff65b99533bea84a271fb91430dde9702508345f4e75294ac` D14/A9-CARRIED-DRAFT.md <- lanes/tickets/D14-RESERVOIR-DEFAULT/A9-CARRIED-DRAFT.md
- `227aaaebb4fe4a421246b7748f652699b03c8589957a5b1af77571785a6c9e85` D14/A9-DRAFT.md <- lanes/tickets/D14-RESERVOIR-DEFAULT/A9-DRAFT.md
- `e31485ac2f620ab8dab08fe1bcfed01083846575658ecb34a6e134ed1297364c` D14/A9-KP1-CERT-NOTE.md <- lanes/tickets/D14-RESERVOIR-DEFAULT/A9-KP1-CERT-NOTE.md
- `44a9944187e186888150799e2f9bec25caaad9c7b8727260343c00471c05d2c8` D14/D14-EVIDENCE.md <- lanes/tickets/D14-RESERVOIR-DEFAULT/D14-EVIDENCE.md
- `f4a44f7e723cd937c53c8fc76fdbeca2390cd1c7e57bc2aca90b100edafbb5d5` D14/PREREG-A43-DRAFT.md <- lanes/tickets/D14-RESERVOIR-DEFAULT/PREREG-A43-DRAFT.md
- `6979f63239f659882c51e81121e8c55334d0e98d81ad92d7284012a46cad8638` D14/PREREG-A43-FINAL.txt <- lanes/tickets/D14-RESERVOIR-DEFAULT/PREREG-A43-FINAL.txt
- `2e180ee58a38fae486edbe3fbaf1d3a3a16a7d869f041320824746ca88f7deaf` D14/PREREG-A44-FINAL.txt <- lanes/tickets/D14-RESERVOIR-DEFAULT/PREREG-A44-FINAL.txt
- `d7dae6c5e260abb264fb595b5bf19c7f2ae447417a345800aea94effde7b72c4` D14/PREREG-A45-FINAL.txt <- lanes/tickets/D14-RESERVOIR-DEFAULT/PREREG-A45-FINAL.txt
- `fbe5638e83927ce5abf81650b9e9b016bf5e191d0378c8aa20e38aa015c4e0d4` D14/PREREG-A46-FINAL.txt <- lanes/tickets/D14-RESERVOIR-DEFAULT/PREREG-A46-FINAL.txt
- `90b961ac486dcb71a0690d5d834706ff1d4738b7e8a4bbe372d5e75878313ae1` D14/PREREG-A47-FINAL.txt <- lanes/tickets/D14-RESERVOIR-DEFAULT/PREREG-A47-FINAL.txt
- `da2fa5f19afca0e75cba0d14d7e8bf8d2935b5f54283d5628a0621ea0a5476a4` D14/PREREG-A48-FINAL.txt <- lanes/tickets/D14-RESERVOIR-DEFAULT/PREREG-A48-FINAL.txt
- `7ba20218addfbb0f48a828913fea4010958aa86bbca742a7e33cf2a2a0ce0970` D14/PREREG-INDEX.md <- lanes/tickets/D14-RESERVOIR-DEFAULT/PREREG-INDEX.md
- `367353268863c9fd215e5d652f51559434868723d680830393d5c1daed1bd961` D14/PREREG.md <- lanes/tickets/D14-RESERVOIR-DEFAULT/PREREG.md
- `3a88288e022bd19a1513d4b3e01a11d36f8a2f0c9eaf2e45aecf573d0b6229ec` D3/PREREG.md <- lanes/tickets/DESIGN-ROWS-1106/D3/PREREG.md
- `03c4f45b88b83515b6b1f3a1fc2d9273aff727071ce30c7ced88ed647b42e069` D3/logs/B6-summary.txt <- lanes/tickets/DESIGN-ROWS-1106/D3/logs/B6-summary.txt
- `ba0084223f32cf2f077c3d5beb0d579d0e34fe68d6059ec5d4bb0307111f901b` D3/logs/D18-summary.txt <- lanes/tickets/DESIGN-ROWS-1106/D3/logs/D18-summary.txt
- `3d7c61db563fff7e005d9c306225ac3519742e40b525e2ec0d642a33f5e69ebb` D3/logs/E-summary.txt <- lanes/tickets/DESIGN-ROWS-1106/D3/logs/E-summary.txt
- `f63160562116fe20d8ac141de195d4c04f0710ac64ad80467411646b961daf45` D4/A7-DRAFT.md <- lanes/tickets/D4-DYNAMICS/A7-DRAFT.md
- `060dbc2f12c17fd73adcf7687b42b79497a8e1346be86f3458d12b7055dae48a` D4/A9-DRAFT-run2-pins.txt <- lanes/tickets/D4-DYNAMICS/A9-DRAFT-run2-pins.txt
- `eded16acea194bfb375a2f28b34e0d3b7e498a1ab525107b6b1a9fb2e7aea8de` D4/PREREG.md <- lanes/tickets/D4-DYNAMICS/PREREG.md
- `86ed02076fc5ce2869712ec933bd193492d09c217f4a0d53ab4352a6ff7621d7` D4/RUN2-RECORD.md <- lanes/tickets/D4-DYNAMICS/RUN2-RECORD.md
- `92fb49b7387ca676c4c1296d299e17c69a5f10734c1a0e2bbeecaebd5acb107b` D4/RUN3-RECORD.md <- lanes/tickets/D4-DYNAMICS/RUN3-RECORD.md
- `80b0ac6256f4c94439462208d43a9bc890839f9b67ba6f2f0b1eb98f2d048b38` D4/RUN4-RECORD.md <- lanes/tickets/D4-DYNAMICS/RUN4-RECORD.md
- `78a3541fe7a31d53116c8ab9a485ef0e1f8493023c97705879fd2752e25fd75f` D4/tickcost_out/run1/verdict.json <- lanes/tickets/D4-DYNAMICS/tickcost_out/run1/verdict.json
- `22950d5409444e8b9b3a96f82ae92b3a98bdbef79375107c5950d29f3c1d0e24` D4/tickcost_out/run2/verdict.json <- lanes/tickets/D4-DYNAMICS/tickcost_out/run2/verdict.json
- `9b66d8069f2ba9963c158ac22cb2c254dd956639141a31898c7d603ed7b36407` D4/tickcost_out/run3/verdict.json <- lanes/tickets/D4-DYNAMICS/tickcost_out/run3/verdict.json
- `fb8eb4446fb04dd6630376043bf6627f458d44d4a6ed07c288f1682041022000` D4/tickcost_out/run4/verdict.json <- lanes/tickets/D4-DYNAMICS/tickcost_out/run4/verdict.json
- `ccb08814818c777ed82dbc6f3eb5651b2b4fcc23afc901925390394a3246b66f` D5-PRE/PREREG.md <- lanes/tickets/D5-PRE/PREREG.md
- `022a7d2b0469e694797d1b1d2f69efb9161f6d7aea8d7a8126764ec1de2b4bd6` D5-TRACE/PREREG.md <- lanes/tickets/D5-TRACE/PREREG.md
- `ce185579dce2e3d08e797023bddd73dce00cb1d5dd1af20f902ef5030c1fb414` D6/PREREG.md <- lanes/tickets/D6-INT8/PREREG.md
- `2e3ad562075e7da9745e78d4080f11165f53c3e00158ca5cee9061d991a9cb53` D6/e2_out/e2_d6.json <- lanes/tickets/D6-INT8/e2_out/e2_d6.json
- `15f9ae6728ceb4948a7f6ace612b113696d1b2595e64a458117eb2f97fb1b033` D6/e2_out/e2_incumbent.json <- lanes/tickets/D6-INT8/e2_out/e2_incumbent.json
- `31f6a102e67ea0e8cf2794327704f492cf36596de0fe1534a7f766775d818d8e` D6/e2_out/e3.json <- lanes/tickets/D6-INT8/e2_out/e3.json
- `4c2445a990a20795882ec20659be482aac84cc339b0e47628efd7f79f6a51063` D6/e2_out/e3.run1-reused-keys.json <- lanes/tickets/D6-INT8/e2_out/e3.run1-reused-keys.json
- `80842dcf67182488b1014f074089938880506d070069ad0d61d275262cdbd2d6` D6/e2_out/e3_tree_d6.json <- lanes/tickets/D6-INT8/e2_out/e3_tree_d6.json
- `6537cbc2c996f132eef4a9bb90a7d3f992f90d827b202e00941644b88c57f06e` D6/e2_out/e3_tree_incumbent.json <- lanes/tickets/D6-INT8/e2_out/e3_tree_incumbent.json
