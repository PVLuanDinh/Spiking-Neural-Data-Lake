"""Fixture measurement (design section 10 (e), lens A fold 6/7, lens B F-4/(3)): PORT under o2 on one fixture
seed (10580-10583, SEEDS.md line 182), item floor OFF (1) so the relays' item counts are seen; cap 8."""
import json, sys, time
from snn_data_lake.instruments import g4_t2_cascade as x
seed = int(sys.argv[1])
t0 = time.time()
r = x.run_cell(seed, "PORT", x.planted_record(), budget=2, readout="o2", o2_cap_epochs=8, o2_min_items=1)
r["wall_s"] = round(time.time() - t0, 1)
print(json.dumps(r, sort_keys=True, default=str))
