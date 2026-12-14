import json, sys, time
from pathlib import Path
from snn_data_lake.growth import feed_readout as fr
seed = int(sys.argv[1]); out = Path(f"/tmp/p5a2/{seed}.jsonl"); done = Path(f"/tmp/p5a2/{seed}.done")
if done.exists():
    sys.exit(0)
t = time.time()
rows = [{**fr.pool_host(), "seed": seed, "commit": sys.argv[2]}]
rows += [{**c, "commit": sys.argv[2]} for c in fr.pool_seed_cells(seed)]
out.write_text("".join(json.dumps(r, sort_keys=True, default=str) + "\n" for r in rows))
done.write_text(str(round(time.time() - t, 1)))
