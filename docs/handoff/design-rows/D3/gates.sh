#!/usr/bin/env bash
# D3 phase-2 policy gates, each a separate LIGHTRUN through run.sh (lock + RAM check, full log + rc).
R=D:/AI-project/lanes/tickets/DESIGN-ROWS-1106/D3/run.sh
tag=${1:-G}
bash $R $tag-dormancy_gate -m snn_data_lake.gates.dormancy_gate --assert
bash $R $tag-method_dormancy_gate -m snn_data_lake.gates.method_dormancy_gate --assert
bash $R $tag-import_manifest -m snn_data_lake.gates.import_manifest --assert
bash $R $tag-replication_guard -m snn_data_lake.gates.replication_guard
bash $R $tag-p4c_ratchet tools/p4c_ratchet.py --assert
bash $R $tag-p5b_gate -m snn_data_lake.gates.p5b_gate --assert
bash $R $tag-p6_gate tools/p6_gate.py --assert
bash $R $tag-dependency_ledger tools/dependency_ledger.py --assert
bash $R $tag-red_reachability tools/red_reachability.py --assert
bash $R $tag-null_scale_gate -m snn_data_lake.gates.null_scale_gate --assert
bash $R $tag-eprop_transport_gate -m snn_data_lake.gates.eprop_transport_gate
bash $R $tag-gradient_claim_gate -m snn_data_lake.gates.gradient_claim_gate
bash $R $tag-determinism_gate -m snn_data_lake.gates.determinism_gate --assert
bash $R $tag-replay_gate -m snn_data_lake.gates.replay_gate --assert
