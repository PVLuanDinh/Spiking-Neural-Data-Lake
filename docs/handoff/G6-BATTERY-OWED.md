# G6 battery-owed log

Luan, 2026-12-05: "I don't want any battery test for now, run the full SNDL Engine build and log each part to
do a final full battery". Each line is a part built WITHOUT the operator battery. The final battery must cover
every line before anything here heads for main. Cloud checks that DID run are noted beside each line; they are
not the battery.

| part | commit | battery owed | cloud checks run |
|---|---|---|---|
| (b) mask binding, campaign_b, A13 median; (a) campaign_a + dp_floor liveness | ef80d8e | full pytest (both passes), run_selfchecks.py, every lint-job gate, ruff | G6 + governance tests, gates except p5b/native_ratchet (red on base) |
| dormancy EXEMPT row + gradient-claim declaration for g6_mask_binding | e4cc83f | dormancy_gate, gradient_claim_gate in the battery | both gates green |
| seam to (d): prepared_row, MaskedNetwork, save_winner, C18 on the planted population | 30285d3 (rebased 165f189) | full pytest, run_selfchecks.py | G6 tests incl. test_g6_p4.py |
| (a) dev_calibration reader (reads dev runs; moves no margin) | this commit | full pytest, run_selfchecks.py | none |
