# agent-board was merged into agent-fleet (2026-10-14). This forwarder keeps briefs, lane protocols
# and the keepalive Stop hook that name this path working; the code lives in ../../agent-fleet/scripts.
import importlib.util, runpy, sys
from pathlib import Path
_T = Path(__file__).resolve().parents[2] / "agent-fleet" / "scripts" / Path(__file__).name
sys.path.insert(0, str(_T.parent))
if __name__ == "__main__":
    sys.argv[0] = str(_T)
    runpy.run_path(str(_T), run_name="__main__")
else:
    _spec = importlib.util.spec_from_file_location(__name__, _T)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules[__name__] = _mod
    _spec.loader.exec_module(_mod)
