import sys
import snn_data_lake.plasticity.plasticity_rule_stack as M
from snn_data_lake.plasticity import homeostatic_plasticity_stack as HPS
from snn_data_lake.plasticity.r_stdp import RSTDPNeuron
code, activity, t_post = HPS._drive_code(10)
nr = RSTDPNeuron(10, lr=0.1, a_plus=1.0, a_minus=1.0, tau_plus=8.0, tau_minus=8.0, w0=0.3, seed=1)
upd = HPS._rstdp_update_fn(nr, code, t_post)
st = M.PlasticityRuleStack(1, seed=1); cons = st._cons; log = []
import inspect
two = len(inspect.signature(cons.consolidate).parameters) == 3
orig = cons.consolidate
def spy(i, w, *rest):
    prev = cons._prev[i]; src = rest[0] if (two and rest) else w
    log.append(None if prev is None else [a - b for a, b in zip(src, prev)])
    return orig(i, w, *rest)
cons.consolidate = spy
stored = list(nr.w); errs = []
for t in range(50):
    entry = upd(st.pre_gain(0), stored); ev = [e - s for e, s in zip(entry, stored)]
    out = st.stabilize(0, entry, activity)
    if log[-1] is not None and t: errs.append(max(abs(d - x) for d, x in zip(log[-1], ev)))
    stored = out
print(sys.argv[1], "max |deposit - R-STDP event| steps 2..50:", max(errs))
