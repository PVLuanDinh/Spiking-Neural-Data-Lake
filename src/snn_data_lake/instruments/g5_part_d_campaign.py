"""G5 / T113 Part D D1's campaign instrument (evidence/g5-readout-variants.md, DATED PRE-DATA AMENDMENT
2026-10-15, A2 and A4: "The complete instrument is ABSENT and will be rebuilt on main in its own build arc").

The supervisor that turns the three registered components into one campaign:

  g5_part_d_cells    the per-(seed, cell) arms, receipts and certificates
  g5_part_d_adaptors the read-out-only DELTA / PC / SOM rules (S0C1 only)
  g5_part_d_reading  read_d1: PD-R0 opens, NOT MET halts; PD-R1/R1b, PD-R2, PD-R3

ORDER OF ONE CAMPAIGN (each step fails closed; nothing later runs after a refusal):
  1. admission: an 8-seed cohort, a disjoint ordered reserve, no spent seed. Fixture RNG seeds run freely.
     A registered block needs the lead's go AND a SOURCE_BINDING that matches the working bytes (A2:
     "Later source changes need another dated source-binding amendment before data"). AMD-6.5 binds
     the sources for the dev block 11510-11517; the confirmatory stays held (READOUT_HOLD).
  2. isolation: home.require_isolated_home() BEFORE this module imports the pool / cells graph (A2: the
     module-level PD_POOL_MODES import reaches g5_readout_cells and TUNED). Nothing above imports it.
  3. the live home is snapshotted read-only (home.lake_snapshot) and re-checked after every stage and on
     every exception path, (ok, changed) unpacked; a change raises LiveLakeMoved and is never replaced.
  4. the constructed controls run BEFORE any scientific reading (A4's list; `constructed_controls`).
  5. recording, seed by seed: all five PD_CELLS, every cell-specific arm, per-seed certificates through
     taught_problems.solved (one pair per FUTURE probe; a missing or wrong-length read refuses), solved
     reads for every arm. An instrument failure discards the WHOLE seed and takes the next reserve in
     order, written to the ledger; a halt (live lake, live home) or a terminal exception is never
     replaced. A scientific outcome (NOT MET, vacuity, H64 false, stateless S1 solve) is not a failure
     at recording time, so it can never trigger a replacement.
  6. unconditional preflight: exact accepted seed identities against the cohort and ledger, all five
     cells, exactly the cell-specific arms, the SOM0 == SOM_CTRL alias counted once, finite accuracies,
     certificates and receipts present.
  7. persistence BEFORE any verdict: full-precision JSON + sha256 (g5_readout_cells.write_records, one
     mechanism), then re-read (load_records) and checked equal to what was recorded; the read and the
     report are computed from the RE-READ records.
  8. the read: read_d1 over the accuracies with the aggregated certificate (H64 by ALL accepted seeds,
     stateless S1 by ANY), then A2's refusals: a non-material scalar shift on any accepted seed REFUSES
     PD-R1 (the BRAIN - SHUF conjunct is alignment-dependent); a vacuous label shift REFUSES PD-R3 DELTA
     (its control is the label-shifted twin). Every cell and arm is reported; AII is the detached
     capacity diagnostic and gets no verdict.

Pre-data build: this module runs no registered seed block and opens no lake. Its fixture cohort and
reserve are fixture seeds (261003-261018, DRAFT AMD-1), never recording seeds.

  python -m snn_data_lake.instruments.g5_part_d_campaign                      # self-check (cheap reds)
  python -m snn_data_lake.instruments.g5_part_d_campaign --fixture --out F [--epochs N] [--home-parent D]
"""

import hashlib
import math
import os
import sys

N_SEEDS = 8
CELLS = ("S0C0", "S0C1", "S1C0", "S1C1", "AII")  # PD_CELLS' keys; preflight asserts they agree
FIXTURE_COHORT = tuple(range(261003, 261011))  # fixture seeds (DRAFT AMD-1)
FIXTURE_RESERVE = tuple(range(261011, 261019))  # fixture seeds, the fixture reserve
D1_CONFIRMATORY = tuple(range(11410, 11418))  # D.5; HELD
D1_RESERVE = tuple(range(11418, 11426))  # D.5; HELD
#: DRAFT AMD-4 (2026-12-05): the fresh D1 dev block and its reserve A1 says is owed; claimed on the board
D1_DEV = tuple(range(11510, 11518))
D1_DEV_RESERVE = tuple(range(11518, 11526))
D1_DEV_SEEDS = frozenset((*D1_DEV, *D1_DEV_RESERVE))
#: AMD-4 review fold (reviewer A, 2026-12-05): the board claim on 11510-11525. None would mean unclaimed,
#: and admission refuses every dev seed while it is None.
DEV_BOARD_CLAIM = {
    "file": "memory/archive/sndl-board-live/SEEDS.md",
    "line": 46,
    "appended": "2026-12-05T08:26Z",
    "file_sha256": "9fddce64872dc375ff51e0c0f698ac0ae5158feb47d0e057d83b708323c47849",
}
#: AMD-4 review fold: dev seeds a dev run has used (accepted or drawn from the reserve), entered by a dated
#: commit after the run from the record's "exposed_on_use"; never admitted again
EXPOSED = (
    # D1 dev at 81c4e342 on the PC (win32|numpy2.5.5), 2026-12-15 ~15:2xZ: record g5-d1-dev-1215/g5-d1-dev.json
    # (sha256 0054e1f1...), exposed_on_use = the cohort; no reserve seed was drawn
    *range(11510, 11518),
)
#: A1's ledger: spent or exposed blocks are never a cohort or a reserve again
SPENT = (
    *range(11400, 11408),  # D1 dev, exposed (notes (b)/(d))
    *range(11456, 11464),  # PD-P1 attempt 1
    *range(11472, 11480),  # PD-P1 attempt 2, post-data
    *range(11500, 11508),  # clean PD-P1
    # D1 dev reserve: never drawn, never seen; the board marks it spent with the dev block
    *range(11518, 11526),
    # D1 confirmatory, read once 2026-12-15 (AMD-6.11; g5-d1-conf-1215/, records sha256 9dd1be65...); its
    # reserve was never drawn and is spent with it (SEEDS.md line 172)
    *range(11410, 11426),
)
#: arms read beside, never as a bar
REPORTED = ("EXPANSION_H_TEXTS", "RSTDP_D_SHUF", "RSTDP_BRAIN_LABELSHUF")

#: what a D1 read's bytes depend on, relative to src/snn_data_lake; "file::name" binds one top-level
#: function's source segment (the brain's pool factory, DRAFT AMD-1) so an unrelated brain edit does not
#: void the binding. This module itself is recorded in provenance, never bound: its SOURCE_BINDING
#: constant cannot carry its own hash.
BOUND_SOURCES = (
    "instruments/g5_part_d_adaptors.py",
    "instruments/g5_part_d_cells.py",
    "instruments/g5_part_d_reading.py",
    "instruments/g5_readout_cells.py",
    "readout/interaction_learning.py",
    "readout/event_code.py",  # AMD-6: E.S1, the pool label arms' reader
    "reservoir/recurrent_pool.py",
    "engine/brain.py::RESERVOIR_SEED_BASE",
    "engine/brain.py::RESERVOIR_SEED_MAX",
    "engine/brain.py::reservoir_recording_seed",
    "engine/brain.py::make_reservoir",
)
#: the behavioural pin (reviewer fold 2026-12-05): the factory pool's draws for every registered seed
REGISTERED_POOL_SEEDS = (*D1_CONFIRMATORY, *D1_RESERVE, *D1_DEV, *D1_DEV_RESERVE)
SOURCE_FILES = (*BOUND_SOURCES, "instruments/g5_part_d_campaign.py")
#: A2's committed UTF-8/LF witnesses at fbb1f38e (the amendment's source audit, not installed bytes)
WITNESS_FBB1F38E = {
    "instruments/g5_part_d_adaptors.py": "36f88414222056e38f4893316b22fed38cd93f9448654be6724eb11ee5c24cab",
    "instruments/g5_part_d_cells.py": "3369a2d80ccac1b24f0a15f04a735b391b5f9ccb5b3b5126af9e74ce200141a9",
    "instruments/g5_part_d_reading.py": "683f64fde1189956678398a76e02cf5d70689d552afe4886db289835d097407a",
    "instruments/g5_readout_cells.py": "6c2c0bf4aa71efa89b8b86628e09b94af284dbd0c23c4a802658b3791fa410b9",
    "readout/interaction_learning.py": "7859bacddc35eb9205de10289d94704f320d4332aa8cc04c1972ef03b5afbb17",
}
#: {"sources": {source: LF sha256}, "pool_pin": {seed: crc}, "pool_pin_<env>": {seed: crc} (named by
#: POOL_PIN_BY_ENV)} set by the dated source-binding amendment that
#: must precede any D1 block. None: unbound.
SOURCE_BINDING = {
    # AMD-6.5 (2026-12-14): bound after the two reviewer folds and the precheck fix (AMD-6.6);
    # AMD-6.8 (2026-12-15): recurrent_pool.py + make_reservoir re-bound after the main bd479a81 merge
    # AMD-6.11 (2026-12-15): g5_part_d_reading.py re-bound after the PD-R2 S0C1 leg change
    "sources": {
        "instruments/g5_part_d_adaptors.py": "36f88414222056e38f4893316b22fed38cd93f9448654be6724eb11ee5c24cab",
        "instruments/g5_part_d_cells.py": "ef001e50a5e470508e03604bb96a3dfccc29b3c282d2348f58345b8ae094ba36",
        "instruments/g5_part_d_reading.py": "8b172debefe0d7717463b1fb5cf35db01ac93fa1a77d2858630e86cdf56b4d53",
        "instruments/g5_readout_cells.py": "129c048e3116a169a7b1a84b76307a4570830f80c1ecd5ae0aa59a938edd5bdd",
        "readout/interaction_learning.py": "ead03e86523f50f62c22e416ace19130f818739de1682ee7dbb17ee89a2f86ce",
        "readout/event_code.py": "2e123eebb985a04d9d127685a5f1053e7bfb26629837cbfe79aa2499d2975373",
        "reservoir/recurrent_pool.py": "03e61f2a04def6f5d94d3fed2c57d60f3733465a8880dfb6c404c1e728886752",
        "engine/brain.py::RESERVOIR_SEED_BASE": "514653d3700cddfdb380ba56a30c31c43d0279418bd5a886cfcea7cdb076970d",
        "engine/brain.py::RESERVOIR_SEED_MAX": "6ad4ed12aa7e9b70dfd021bbc3c6040643b19a0d027ceae8cbac93c60799f21c",
        "engine/brain.py::reservoir_recording_seed": "ef25da061b3ad6f7d881eb6c2724930ad86e6ee1bb774c75661a373de498afc0",
        "engine/brain.py::make_reservoir": "616d06c4ed42393b4b507cc53d8ef440be4683980f86268bfede671821f78103",
    },
    "pool_pin": {
        "11410": 2667571426,
        "11411": 1830760856,
        "11412": 251179177,
        "11413": 1209691562,
        "11414": 3347589428,
        "11415": 1282717324,
        "11416": 4074521113,
        "11417": 1670302535,
        "11418": 3033985736,
        "11419": 3450416256,
        "11420": 3065907350,
        "11421": 661302383,
        "11422": 1463743368,
        "11423": 2376685523,
        "11424": 4183097036,
        "11425": 1993776052,
        "11510": 3214576453,
        "11511": 1987528265,
        "11512": 4124453716,
        "11513": 336834002,
        "11514": 144655639,
        "11515": 4132109368,
        "11516": 112669534,
        "11517": 3461884860,
        "11518": 2025497830,
        "11519": 3970964285,
        "11520": 795206401,
        "11521": 1445602659,
        "11522": 4224535204,
        "11523": 3788171530,
        "11524": 3433813433,
        "11525": 593473404,
    },
}

#: DRAFT AMD-5 (2026-12-05, coordinator's ruling on reviewers C+D's finding, PR 33 RESULT-1205.md; reversible):
#: the label-neuron arms read the pool through `SpikingInteractionLearner(labels, 256)` (rank code, t_post 256,
#: tau 8.0) fed `pool_features` at T_in = 1, i.e. BINARY features (values {0, 1}), so the rank code is mostly
#: ties broken by index. The frozen reader stays as it is; every D1 record carries INSTRUMENT_LIMIT (P8), and
#: the confirmatory block is held until the readout-encoding row decides. Dev runs continue with the caveat.
INSTRUMENT_LIMIT = (
    "AMD-5 (P8): the label arms' rank-coded reader gets binary pool features (T_in 1), so its rank code is "
    "mostly index-broken ties; results are read as this instrument's, not the reservoir's capacity"
)
#: AMD-6 (2026-12-14, pre-data; two reviewer reads under the fleet rule of 2026-12-14): the readout-encoding
#: row's decision AMD-5 waits on is named as T131's signed confirmatory reading (E.S1 no loss > 0.05 against
#: R on PD-P1 and the five Part D problems, 320 seeds, PR 46 3cfb406f). D1's POOL label arms now read
#: through E.S1 (g5_part_d_cells.LABEL_READER); the graded EXPANSION_H / EXPANSION_H_TEXTS keep R, and
#: AMD-5's limit narrows to them (INSTRUMENT_LIMIT_AMD6). The dev pause lifts; the confirmatory hold stays
#: until the dev block is read and a dated amendment re-binds the sources after it.
INSTRUMENT_LIMIT_AMD6 = (
    "AMD-6 (P8): pool label arms read through T131's event-code reader E.S1 (a fired-mask linear readout "
    "with a reward-gated deposit; no spike timing at T_in 1); EXPANSION_H and EXPANSION_H_TEXTS read "
    "through the incumbent rank-coded reader R and keep AMD-5's limit, so a contrast across the two "
    "readers (pool arms vs EXPANSION_H, the stateless-S1 certificate's two arms) is reported, not credited"
)
DEV_PAUSE = None  # AMD-6 lifted AMD-5's dev pause (2026-12-14)
#: AMD-6.11 (2026-12-15): lifted after the AMD-6 dev read (b245f390) by the dated re-bind below
READOUT_HOLD = None
#: AMD-6.11: one environment per campaign (owed by AMD-6.10). A registered block runs only in the dev
#: record's environment (g5-d1-dev-1215/g5-d1-dev.json provenance env_key).
CAMPAIGN_ENV = "win32|numpy2.5.5"


class CampaignRefused(RuntimeError):
    """The campaign may not run, or its records may not be read: no verdict is produced."""


# --------------------------------------------------------------------------------------------------
# 1. admission and source identity
# --------------------------------------------------------------------------------------------------
def _source_bytes(root, rel):
    import ast

    path, _, name = rel.partition("::")
    with open(os.path.join(root, path), "rb") as f:
        raw = f.read()
    if not name:
        return raw
    text = raw.decode("utf-8")
    for node in ast.parse(text).body:
        if isinstance(node, ast.FunctionDef) and node.name == name:
            return ast.get_source_segment(text, node).encode("utf-8")
        if isinstance(node, ast.Assign) and any(
            isinstance(t, ast.Name) and t.id == name for t in node.targets
        ):
            return ast.get_source_segment(text, node).encode("utf-8")
    raise CampaignRefused(f"{rel}: no top-level function or constant {name!r} to bind")


def source_identity():
    """source -> raw and LF-normalised sha256 of the working bytes, beside A2's fbb1f38e witness."""
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    out = {}
    for rel in SOURCE_FILES:
        raw = _source_bytes(root, rel)
        lf = hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest()
        out[rel] = {
            "raw": hashlib.sha256(raw).hexdigest(),
            "lf": lf,
            "witness_fbb1f38e": WITNESS_FBB1F38E.get(rel),
            "matches_witness": WITNESS_FBB1F38E.get(rel) == lf,
        }
    return out


def binding_ok(binding=None):
    """The bound source hashes match the working bytes (checked at admission, before any import of the
    pool graph). The behavioural pin is checked after isolation (`pool_pin_ok`)."""
    binding = SOURCE_BINDING if binding is None else binding
    if not binding:
        return False
    sources = binding.get("sources", {})
    ident = source_identity()
    return set(sources) == set(BOUND_SOURCES) and all(
        ident[f]["lf"] == h for f, h in sources.items()
    )


def pool_pin(seeds=REGISTERED_POOL_SEEDS):
    """seed -> crc32 of the brain factory pool's draws (pre, w, w_in) via recurrent_pool._crc_arrays.
    Imports the pool graph: call only after the home is isolated."""
    from snn_data_lake.engine.brain import make_reservoir
    from snn_data_lake.reservoir.recurrent_pool import _crc_arrays

    out = {}
    for s in seeds:
        p = make_reservoir(s)
        out[str(s)] = _crc_arrays({"pre": p.pre, "w": p.w, "w_in": p.w_in})
    return out


#: AMD-6.7 (2026-12-15, pre-data): the linux pin refused on the PC (win32) before any recording. The CAUSE IS
#: NOT YET MEASURED: `pre`/`w` come from random.Random (platform-stable) and `w_in` from numpy's default_rng
#: (stable per numpy version), so the likely cause is the environment (numpy build), not the OS. The pin is
#: therefore keyed by the ENVIRONMENT (`env_key`: platform + numpy version), each value naming a key of
#: SOURCE_BINDING. An environment with no bound pin refuses.
#: AMD-6.9 (2026-12-15): win32|numpy2.5.5 measured on the PC (11510 arrays equal the cloud's) -> the same pin;
#: admission still checks all 32 seeds (pool_pin_ok) and refuses on any difference.
#: AMD-6.10 (2026-12-15, pre-data): the PC's pin_diff at 1c22b6ee named ONE differing seed, 11515, and only its
#: numpy `w_in` (pre/w equal the cloud's). win32 gets its own complete pin: the linux pin with 11515's win32
#: crc. Cause unmeasured (candidate: the platform libm in numpy's normal-tail path); one environment per
#: campaign stands, so no D1 block mixes linux and win32 pools.
SOURCE_BINDING["pool_pin_win32"] = {**SOURCE_BINDING["pool_pin"], "11515": 1635786979}
POOL_PIN_BY_ENV = {"linux|numpy2.5.5": "pool_pin", "win32|numpy2.5.5": "pool_pin_win32"}


def env_key():
    import numpy

    return f"{sys.platform}|numpy{numpy.__version__}"


def platform_pin(binding=None, env=None):
    """-> the bound pool pin for this environment (or `env`), or None when none is bound."""
    binding = SOURCE_BINDING if binding is None else binding
    key = POOL_PIN_BY_ENV.get(env or env_key())
    if key is None or not binding:
        return None
    return binding.get(key)


def _complete_pin(want):
    """A pin covers exactly the registered seeds with plain-int crc32 values (A+B fold 2026-12-15)."""
    return (
        isinstance(want, dict)
        and set(want) == {str(s) for s in REGISTERED_POOL_SEEDS}
        and all(type(v) is int and 0 <= v < 2**32 for v in want.values())
    )


def pool_pin_ok(binding=None, env=None):
    """The factory pools' draws equal this environment's bound pin, which must be complete. An explicit
    test binding of the pre-AMD-6.7 form {"pool_pin": ...} with no `env` reads that pin."""
    if binding is not None and env is None and "pool_pin" in binding:
        want = binding.get("pool_pin")
    else:
        want = platform_pin(binding, env)
    return _complete_pin(want) and pool_pin([int(s) for s in want]) == want


def pin_diff(binding=None, env=None):
    """The seeds whose factory draws differ from this environment's bound pin -> {seed: {want, got}}
    (the refusal's diagnostic; AMD-6.9 follow-up). Imports the pool graph: call after isolation."""
    want = platform_pin(binding, env) or {}
    got = pool_pin([int(s) for s in want])
    return {s: {"want": want[s], "got": got[s]} for s in want if got[s] != want[s]}


def admit(cohort, reserve, lead_go=False, binding=None):
    """Refuse anything but an 8-seed cohort with a disjoint, ordered reserve and no spent seed. Fixture
    seeds run freely; a registered block needs the lead's go and a matching source binding."""
    cohort, reserve = list(cohort), list(reserve)
    if len(cohort) != N_SEEDS or len(set(cohort)) != N_SEEDS:
        raise CampaignRefused(f"the cohort must be {N_SEEDS} distinct seeds, got {cohort}")
    if len(set(reserve)) != len(reserve) or set(cohort) & set(reserve):
        raise CampaignRefused("the reserve must be distinct seeds disjoint from the cohort")
    spent = sorted(set(cohort + reserve) & (set(SPENT) | set(EXPOSED)))
    if spent:
        raise CampaignRefused(f"spent or exposed seeds {spent} are never run again (A1 ledger)")
    fixture = set(FIXTURE_COHORT) | set(FIXTURE_RESERVE)
    if set(cohort + reserve) <= fixture:
        return "fixture"
    dev = set(cohort + reserve) & D1_DEV_SEEDS
    if dev and not set(cohort + reserve) <= D1_DEV_SEEDS:
        raise CampaignRefused("a dev block never mixes with other seeds (AMD-4)")
    if dev and (cohort != list(D1_DEV) or reserve != list(D1_DEV_RESERVE)[: len(reserve)]):
        raise CampaignRefused(
            "a dev run is cohort 11510-11517 with its reserve drawn in order (AMD-4)"
        )
    if dev and DEV_PAUSE is not None:
        raise CampaignRefused(DEV_PAUSE)
    if dev and DEV_BOARD_CLAIM is None:
        raise CampaignRefused("11510-11525 are not claimed on the board yet (AMD-4): no dev run")
    if not dev and READOUT_HOLD is not None:
        raise CampaignRefused(READOUT_HOLD)
    if not dev and env_key() != CAMPAIGN_ENV:
        raise CampaignRefused(
            f"one environment per campaign (AMD-6.11): this block runs only in {CAMPAIGN_ENV!r}, "
            f"not {env_key()!r}"
        )
    if not lead_go:
        raise CampaignRefused("a registered seed block needs the lead's written go")
    if not binding_ok(binding):
        raise CampaignRefused(
            "no source binding matches the working bytes: a dated source-binding amendment is owed "
            "before any D1 block (A2 / A4)"
        )
    return "dev" if dev else "registered"


# --------------------------------------------------------------------------------------------------
# 5. recording one seed, and the ordered whole-seed reserve
# --------------------------------------------------------------------------------------------------
def record_seed(seed, epochs, log=print):
    """Every PD_CELL for one seed: pd_cell's arms and receipts, solved reads for every arm and the
    per-seed certificate. A missing or wrong-length read refuses (CellHalt), never defaults to False."""
    from snn_data_lake.instruments import g5_part_d_cells as pc
    from snn_data_lake.instruments import taught_problems as tp

    if tuple(pc.PD_CELLS) != CELLS:
        raise pc.CellHalt(f"PD_CELLS {tuple(pc.PD_CELLS)} is not the campaign's {CELLS}")
    out = {}
    for cell in CELLS:
        rec = pc.pd_cell(seed, cell, epochs=epochs, log=log)
        problem = tp.PROBLEMS[pc.PD_CELLS[cell]]
        n = problem.presentations(seed, "future")
        for arm in pc._arms_of(cell):
            reads = rec["_reads"].get(arm)
            if reads is None or len(reads) != n:
                raise pc.CellHalt(f"{cell} seed {seed}: arm {arm} has no full read ({n} probes)")
        rec["_solved"] = {
            arm: tp.solved(problem, seed, "future", reads) for arm, reads in rec["_reads"].items()
        }
        rec["_cert"] = pc.cert_for(cell, seed, epochs=epochs, reads=rec["_reads"])
        out[cell] = rec
    return out


def record_cohort(cohort, reserve, recorder, unmoved, log=print):
    """(records, ledger). A seed that fails on the instrument is discarded WHOLE and replaced by the next
    reserve seed in order; the ledger keeps (cohort seed, failed seed, replacement, reason). A live-lake
    or live-home violation, a terminal exception or an exhausted reserve stops the campaign."""
    from snn_data_lake.instruments.g5_readout_cells import LiveLakeMoved
    from snn_data_lake.substrate.home import LiveHomeRefused

    spare = list(reserve)
    records, ledger = {}, []
    for seed in cohort:
        s = seed
        while True:
            try:
                rec = recorder(s)
                unmoved(f"seed {s}")
                break
            except (LiveLakeMoved, LiveHomeRefused):
                raise
            except BaseException as e:
                unmoved(f"seed {s}, a stage that raised")  # a violation outranks what it hides
                if not isinstance(e, Exception) or not spare:
                    raise
                nxt = spare.pop(0)
                reason = f"{type(e).__name__}: {e}"
                log(f"  seed {s} FAILED on the instrument ({reason}); replaced WHOLE by {nxt}")
                ledger.append([seed, s, nxt, reason])
                s = nxt
        records[s] = rec
    return records, ledger


def accepted_seeds(cohort, reserve, ledger):
    """The seed identities the ledger licenses: each cohort slot's last replacement, the reserve drawn
    strictly in order."""
    final = {c: c for c in cohort}
    for k, (slot, failed, nxt, _reason) in enumerate(ledger):
        if slot not in final or final[slot] != failed or k >= len(reserve) or reserve[k] != nxt:
            raise CampaignRefused(f"ledger entry {k} does not follow the ordered reserve rule")
        final[slot] = nxt
    return [final[c] for c in cohort]


# --------------------------------------------------------------------------------------------------
# 6. preflight
# --------------------------------------------------------------------------------------------------
def _arms(cell):
    from snn_data_lake.instruments.g5_part_d_cells import _arms_of

    return set(_arms_of(cell))


def preflight(records, accepted):
    """Unconditional, before any hypothesis read: CampaignRefused on the first incomplete thing."""
    if len(accepted) != N_SEEDS or sorted(records) != sorted(accepted):
        raise CampaignRefused(
            f"records carry seeds {sorted(records)}, the ledger licenses {sorted(accepted)}"
        )
    for s in accepted:
        if set(records[s]) != set(CELLS):
            raise CampaignRefused(
                f"seed {s}: cells {sorted(records[s])}, all five {CELLS} are required"
            )
        for cell in CELLS:
            r, want = records[s][cell], _arms(cell)
            got = {k for k in r if not k.startswith("_")}
            if got != want:
                raise CampaignRefused(
                    f"seed {s} {cell}: missing {sorted(want - got)}, unregistered {sorted(got - want)}"
                )
            for arm in got:
                v = r[arm]
                if not isinstance(v, float) or not math.isfinite(v) or not 0.0 <= v <= 1.0:
                    raise CampaignRefused(
                        f"seed {s} {cell} {arm}: accuracy {v!r} is not a finite rate"
                    )
            if "SOM0" in want and r["SOM0"] != r["SOM_CTRL"]:
                raise CampaignRefused(
                    f"seed {s}: SOM0 and SOM_CTRL are one control (alias counted once)"
                )
            if set(r.get("_reads", {})) != want or set(r.get("_solved", {})) != want:
                raise CampaignRefused(f"seed {s} {cell}: reads or solved reads are incomplete")
            cert = r.get("_cert", {})
            if cell == "S0C1" and not isinstance(cert.get("expansion_solves_s0c1_at_64"), bool):
                raise CampaignRefused(f"seed {s}: the H64 expansion certificate is missing")
            if cell in ("S1C0", "S1C1") and not isinstance(cert.get("stateless_solved_s1"), bool):
                raise CampaignRefused(f"seed {s} {cell}: the stateless-S1 certificate is missing")
            rc = r.get("_receipts", {})
            sc = rc.get("scalar", {})
            if not isinstance(sc.get("material"), bool) or not isinstance(
                rc.get("label_vacuous"), bool
            ):
                raise CampaignRefused(f"seed {s} {cell}: the vacuity / scalar receipts are missing")
            readers = rc.get("readers")
            if not isinstance(readers, dict) or readers != expected_readers(cell):
                raise CampaignRefused(
                    f"seed {s} {cell}: the label arms' reader map is missing or not AMD-6's"
                )
            if not rc.get("labels") or not rc.get("features"):
                raise CampaignRefused(
                    f"seed {s} {cell}: the vocabulary / feature receipts are missing"
                )


def expected_readers(cell):
    """AMD-6: arm -> {reader, refused} every accepted record must carry: E.S1 on pool paths, R on graded
    paths, and zero refusals (a refusal is an instrument failure, replaced in pd_cell)."""
    from snn_data_lake.instruments import g5_part_d_cells as pdc

    zero = {"read": 0, "probe": 0, "teach": 0}
    return {
        a: {
            "reader": "SpikingInteractionLearner"
            if pdc.PD_MODES[a] in pdc.GRADED_MODES
            else "EventCodeLearner",
            "refused": dict(zero),
        }
        for a in pdc._arms_of(cell)
        if a in pdc.LABEL_ARMS
    }


def record_citable(path):
    """AMD-1 C1's mechanical expiry: a persisted D1 record may be cited only while every bound source it
    recorded still hashes the same. Growth into the pool (T117a) changes recurrent_pool.py or the brain
    factory, so it expires every earlier record; so does any other bound change (fail closed). Returns
    (citable, changed sources). A record with no recorded source identity is not citable."""
    from snn_data_lake.instruments.g5_readout_cells import load_records

    recorded = load_records(path)["recorded"]["provenance"].get("source") or {}
    now = source_identity()
    changed = sorted(f for f in BOUND_SOURCES if recorded.get(f, {}).get("lf") != now[f]["lf"])
    return not changed, changed


# --------------------------------------------------------------------------------------------------
# 8. certificates, the read and the report
# --------------------------------------------------------------------------------------------------
def aggregate_cert(records):
    """H64 by ALL accepted seeds; stateless S1 by ANY accepted seed across S1C0/S1C1 (A2 D.4)."""
    return {
        "expansion_solves_s0c1_at_64": all(
            r["S0C1"]["_cert"]["expansion_solves_s0c1_at_64"] is True for r in records.values()
        ),
        "stateless_solved_s1": any(
            r[c]["_cert"]["stateless_solved_s1"] is True
            for r in records.values()
            for c in ("S1C0", "S1C1")
        ),
    }


def verdict(records, log=print):
    """read_d1 over the accuracies, then A2's two refusals. A ReadHalt is returned as a HALT verdict."""
    from snn_data_lake.instruments.g5_part_d_reading import ReadHalt, read_d1

    dev = sorted(set(records) & D1_DEV_SEEDS)
    if dev:
        raise CampaignRefused(f"dev seeds {dev} decide no hypothesis: no PD-R0..R3 verdict (AMD-4)")
    cert = aggregate_cert(records)
    acc = {
        s: {c: {a: v for a, v in r.items() if not a.startswith("_")} for c, r in cells.items()}
        for s, cells in records.items()
    }
    try:
        v = read_d1(acc, cert, log=log)
    except ReadHalt as e:
        log(f"D1 HALT: {e}")
        return {"halted": True, "HALT": str(e), "cert": cert}
    if not v["halted"]:
        if not all(r["S0C1"]["_receipts"]["scalar"]["material"] for r in records.values()):
            v["PD-R1"] = "REFUSED"
            log(
                "PD-R1 REFUSED: the scalar time-shift is not material on every seed (f_material < .20)"
            )
        if any(r["S0C1"]["_receipts"]["label_vacuous"] for r in records.values()):
            v["PD-R3"]["DELTA"] = "REFUSED"
            log("PD-R3 DELTA REFUSED: its control's label shift is vacuous on a seed")
    v["cert"] = cert
    return v


def dev_diagnostic(records, log=print):
    """AMD-4: what a dev run writes instead of a verdict -- the certificate and the per-arm report,
    marked as a diagnostic, with no PD-R key."""
    report(records, log=log)
    log(f"AMD-6 readers: pool label arms E.S1, graded arms R; {INSTRUMENT_LIMIT_AMD6}")
    return {
        "dev_diagnostic": True,
        "decides": "no hypothesis (AMD-4)",
        "cert": aggregate_cert(records),
    }


def report(records, log=print):
    """Every cell and arm: per-seed held-out accuracy, solved count, memory span, receipts."""
    seeds = sorted(records)
    for cell in CELLS:
        first = records[seeds[0]][cell]["_receipts"]
        note = "  (detached capacity diagnostic; no verdict)" if cell == "AII" else ""
        log(f"{cell}: memory span {first['memory_span']} tick(s){note}")
        for arm in sorted(_arms(cell)):
            vals = [records[s][cell][arm] for s in seeds]
            solved = sum(records[s][cell]["_solved"][arm] for s in seeds)
            tag = "  (reported)" if arm in REPORTED else ""
            tag = "  (alias of SOM0, counted once)" if arm == "SOM_CTRL" else tag
            log(f"  {arm:<24} mean {sum(vals) / len(vals):.4f}  solved {solved}/{len(seeds)}{tag}")
        fm = [records[s][cell]["_receipts"]["scalar"]["f_material"] for s in seeds]
        lf = [records[s][cell]["_receipts"]["label_f"] for s in seeds]
        log(f"  scalar f_material min {min(fm):.3f}  label f min {min(lf):.3f}")


#: AMD-1 C2: the only wording a D1 result may claim
D1_CLAIM = "readouts on pools from the brain's factory at seeds 11410-11425"
D1_EXPIRES = "when growth into the pool (T117a) lands on main; re-read under its own amendment"


def result_text(path, v):
    """The D1 result record template (AMD-1 C1/C2): the claim in its exact words, the records' sha256,
    the fixed expiry and a reminder that record_citable(path) must pass before any citation."""
    if v.get("dev_diagnostic"):
        raise CampaignRefused("a dev diagnostic is no D1 result and carries no claim (AMD-4)")
    with open(path + ".sha256") as f:
        digest = f.read().strip()
    lines = [
        "# G5 Part D1 result",
        f"claim: {D1_CLAIM}",
        f"expires: {D1_EXPIRES}",
        f"records: {os.path.basename(path)} sha256 {digest}",
        "citable only while g5_part_d_campaign.record_citable(records) returns (True, [])",
        f"verdict: {v}",
    ]
    return "\n".join(lines) + "\n"


# --------------------------------------------------------------------------------------------------
# the campaign
# --------------------------------------------------------------------------------------------------
def _canonical(obj):
    import json

    return json.loads(json.dumps(obj, sort_keys=True))


def _int_keys(records):
    return {int(s): cells for s, cells in records.items()}


def constructed_controls():
    """A4's constructed controls, run before any scientific reading: the harness's own reds
    (g5_readout_cells: reading NOT MET on tied/noisy, PA4/PA8/PA10), the adaptors' (PC neuter, SOM0
    BMU-only, read-only scan), the cells' (wrong width, same rows, PRODNEUTER == NOTUNE), the reader's
    (seven seeds, missing arm and rule, H64 false, stateless S1) and this module's own."""
    from snn_data_lake.instruments import (
        g5_part_d_adaptors,
        g5_part_d_cells,
        g5_part_d_reading,
        g5_readout_cells,
    )

    g5_readout_cells.main([])
    g5_part_d_adaptors.self_check()
    g5_part_d_cells.self_check()
    g5_part_d_reading.self_check()
    self_check()
    return True


def run_campaign(
    cohort,
    reserve,
    out_path,
    *,
    epochs=None,
    live_home=None,
    lead_go=False,
    recorder=None,
    controls=None,
    log=print,
):
    """One D1 campaign; returns the verdict dict. `recorder` and `controls` are test seams."""
    kind = admit(cohort, reserve, lead_go)
    from snn_data_lake.substrate import home

    isolated = home.require_isolated_home(live_home)  # before the pool / cells graph is imported
    if kind in ("registered", "dev") and not pool_pin_ok():
        if platform_pin() is None:
            raise CampaignRefused(
                f"no behavioural pool pin is bound for environment {env_key()!r} (AMD-6.7): measure "
                "pool_pin() there and bind it by a dated pre-data line first"
            )
        want, diff = platform_pin(), pin_diff()
        raise CampaignRefused(
            "the factory pools' draws no longer match the binding's behavioural pin "
            f"(env {env_key()!r}; {len(diff)} of {len(want)} seeds differ: {diff})"
        )
    from snn_data_lake.instruments.g5_readout_cells import (
        LiveLakeMoved,
        load_records,
        write_records,
    )

    live = live_home if live_home is not None else home._default_live_home()
    before = home.lake_snapshot(live)

    def unmoved(stage):
        ok, changed = home.live_lake_untouched(live, before)
        if not ok:
            raise LiveLakeMoved(f"the live home changed during {stage}: {changed[:3]}")

    if epochs is None:
        from snn_data_lake.instruments.g5_part_d_cells import PD_EPOCHS

        epochs = PD_EPOCHS
    recorder = recorder or (lambda s: record_seed(s, epochs, log=log))
    try:
        (controls or constructed_controls)()
        unmoved("the constructed controls")
        records, ledger = record_cohort(cohort, reserve, recorder, unmoved, log=log)
        accepted = accepted_seeds(list(cohort), list(reserve), ledger)
        preflight(records, accepted)
        provenance = {
            "kind": kind,
            "cohort": list(cohort),
            "reserve": list(reserve),
            "accepted": accepted,
            "epochs": epochs,
            "isolated_home": isolated,
            "live_home": os.path.abspath(live),
            "source": source_identity(),
            "source_binding": SOURCE_BINDING,
            "controls_ran_first": True,
            # AMD-1 C1: every D1 record names its own expiry, so a later citation can be refused
            "expires": D1_EXPIRES,
            "instrument_limit": INSTRUMENT_LIMIT,
            "instrument_limit_amd6": INSTRUMENT_LIMIT_AMD6,
            # AMD-6.7: the environment whose pool pin admitted this run (one environment per campaign)
            "platform": sys.platform,
            "env_key": env_key(),
            "pool_pin_key": POOL_PIN_BY_ENV.get(env_key()),
        }
        if kind == "dev":
            # AMD-4: every dev seed the run touched is EXPOSED from now on
            provenance["dev_board_claim"] = DEV_BOARD_CLAIM
            provenance["exposed_on_use"] = sorted({*accepted, *(r[1] for r in ledger)})
        payload = {"records": records, "provenance": provenance}
        digest = write_records(out_path, payload, [], ledger)
        unmoved("persistence")
        back = load_records(out_path)
        if back != _canonical({"recorded": payload, "cells": [], "replaced": ledger}):
            raise CampaignRefused("the persisted records do not re-read as recorded")
        reread = _int_keys(back["recorded"]["records"])
        preflight(reread, accepted)
        log(f"records {out_path} sha256 {digest}; ledger {ledger or 'no replacement'}")
        if kind == "dev":
            v = dev_diagnostic(reread, log=log)
        else:
            report(reread, log=log)
            v = verdict(reread, log=log)
        unmoved("the read")
    except (LiveLakeMoved, home.LiveHomeRefused):
        raise
    except BaseException:
        unmoved("a stage that raised")
        raise
    return v


# --------------------------------------------------------------------------------------------------
# SELF-CHECK: this module's constructed reds (no pool, no Brain, no seed block, decoy homes only)
# --------------------------------------------------------------------------------------------------
_UP = (0.30, 0.25, 0.35, 0.28, 0.32, 0.27, 0.31, 0.26)


def fake_records(seeds=FIXTURE_COHORT, gaps=None, material=True, label_vacuous=False):
    """Fabricated records of the exact shape record_seed produces (accuracies, reads, solved, cert,
    receipts), every arm at a base rate unless `gaps` raises it. For the reds only; never data."""
    gaps = (
        {
            ("S0C0", "RSTDP_D"): 1.0,
            ("S1C0", "RSTDP_D"): 1.0,
            ("S1C1", "RSTDP_D"): 1.0,
            ("S0C1", "RSTDP_BRAIN"): 1.0,
            ("S0C1", "RSTDP_D"): 1.0,
            ("S0C1", "DELTA"): 2.0,
        }
        if gaps is None
        else gaps
    )
    out = {}
    for k, s in enumerate(seeds):
        out[s] = {}
        for cell in CELLS:
            arms = _arms(cell)
            r = {a: 0.1 + 0.01 * (k % 3) + _UP[k % 8] * gaps.get((cell, a), 0.0) for a in arms}
            r["_reads"] = {a: [["A", "B"]] for a in arms}
            r["_solved"] = {a: False for a in arms}
            r["_cert"] = {
                "expansion_solves_s0c1_at_64": True if cell == "S0C1" else None,
                "stateless_solved_s1": False,
            }
            r["_receipts"] = {
                "label_f": 0.0 if label_vacuous else 1.0,
                "label_vacuous": label_vacuous,
                "scalar": {"material": material, "f_material": 1.0 if material else 0.0},
                "labels": ["A", "B"],
                "features": {"carry": "x"},
                "memory_span": 1,
                "readers": expected_readers(cell),
            }
            out[s][cell] = r
    return out


def _refused(fn, what):
    try:
        fn()
    except CampaignRefused:
        return
    raise AssertionError(f"{what} was not refused")


def self_check():
    """The campaign's reds at gate cost. Returns True; raises on the first failure."""
    import copy
    import tempfile

    from snn_data_lake.instruments.g5_part_d_cells import CellHalt, scalar_receipt
    from snn_data_lake.instruments.g5_readout_cells import (
        BrainProducer,
        LiveLakeMoved,
        circular_shift,
        load_records,
    )
    from snn_data_lake.substrate import home

    quiet = []
    # the scalar receipt: wrong replay HALTS; the sub-tolerance ramp replays exactly yet is not material
    m = [float(v) for v in [0.0] * 20 + [1.0] * 20]
    assert scalar_receipt(m, circular_shift(m), ["A"] * 40)["material"] is True
    for bad in (m, circular_shift(m)[:-1], [*circular_shift(m)[:-1], math.nan]):
        try:
            scalar_receipt(m, bad, ["A"] * len(bad))
        except CellHalt:
            pass
        else:
            raise AssertionError("a wrong / short / non-finite delivered replay did not halt")
    ramp = [0.5 + i * 1e-9 for i in range(40)]
    rr = scalar_receipt(ramp, circular_shift(ramp), ["A"] * 40)
    assert rr["f_exact"] == 1.0 and rr["f_material"] == 0.0 and rr["material"] is False, rr
    # BrainProducer.agree: the modulator's and the nucleus's RPE are one number
    BrainProducer.agree(0.25, 1.0, 0.75)
    try:
        BrainProducer.agree(0.30, 1.0, 0.75)
    except AssertionError:
        pass
    else:
        raise AssertionError("a perturbed expectation passed BrainProducer.agree")
    # admission
    _refused(lambda: admit(FIXTURE_COHORT[:7], FIXTURE_RESERVE), "a seven-seed cohort")
    _refused(lambda: admit(FIXTURE_COHORT, FIXTURE_COHORT[:1]), "a reserve overlapping the cohort")
    _refused(lambda: admit(range(11400, 11408), D1_RESERVE, lead_go=True), "a spent block")
    _refused(lambda: admit(D1_CONFIRMATORY, D1_RESERVE), "a registered block without the go")
    _refused(
        lambda: admit(D1_CONFIRMATORY, D1_RESERVE, lead_go=True, binding={"sources": {}}),
        "an unbound registered block",
    )
    assert admit(FIXTURE_COHORT, FIXTURE_RESERVE) == "fixture"
    # preflight: a clean record passes; every incompleteness refuses
    accepted = list(FIXTURE_COHORT)
    preflight(fake_records(), accepted)

    def mutate(fn):
        r = fake_records()
        fn(r)
        return lambda: preflight(r, accepted)

    s0 = FIXTURE_COHORT[0]
    _refused(mutate(lambda r: r.pop(s0)), "seven seeds")
    _refused(mutate(lambda r: r[s0].pop("AII")), "a missing cell")
    _refused(mutate(lambda r: r[s0]["S0C1"].pop("RSTDP_BRAIN_SHUF")), "a missing arm")
    _refused(mutate(lambda r: [r[s]["S0C1"].pop("DELTA") for s in r]), "a missing entire rule")
    _refused(mutate(lambda r: r[s0]["S0C0"].__setitem__("DELTA", 0.5)), "an adaptor arm off S0C1")
    _refused(mutate(lambda r: r[s0]["S0C1"].__setitem__("SOM_CTRL", 0.9)), "SOM0 != SOM_CTRL")
    _refused(mutate(lambda r: r[s0]["S1C0"].__setitem__("RSTDP_D", math.nan)), "a non-finite rate")
    _refused(mutate(lambda r: r[s0]["S0C1"]["_cert"].pop("expansion_solves_s0c1_at_64")), "no H64")
    _refused(
        mutate(lambda r: r[s0]["S1C1"]["_cert"].__setitem__("stateless_solved_s1", None)),
        "no S1 cert",
    )
    _refused(mutate(lambda r: r[s0]["S0C1"]["_receipts"].pop("scalar")), "a missing scalar receipt")
    _refused(
        lambda: preflight(fake_records(), [*accepted[:7], 1]), "a seed the ledger never licensed"
    )
    # the read: clean MET; H64 false -> NOT READ; a stateless S1 solve -> HALT; the two refusals
    v = verdict(fake_records(), log=quiet.append)
    assert v["PD-R0"] and v["PD-R1"] is True and v["PD-R3"]["DELTA"] == "REPLACES", v
    h64 = fake_records()
    h64[s0]["S0C1"]["_cert"]["expansion_solves_s0c1_at_64"] = False
    assert verdict(h64, log=quiet.append)["PD-R2"]["S0C1"] is None
    s1 = fake_records()
    s1[FIXTURE_COHORT[5]]["S1C0"]["_cert"]["stateless_solved_s1"] = True
    assert verdict(s1, log=quiet.append)["halted"] is True
    assert verdict(fake_records(material=False), log=quiet.append)["PD-R1"] == "REFUSED"
    assert (
        verdict(fake_records(label_vacuous=True), log=quiet.append)["PD-R3"]["DELTA"] == "REFUSED"
    )
    assert verdict(fake_records(gaps={}), log=quiet.append) == {
        "halted": True,
        "PD-R0": False,
        "cert": aggregate_cert(fake_records()),
    }
    # the ledger: the reserve is drawn strictly in order
    assert accepted_seeds([1, 2], [9, 8], [[2, 2, 9, "x"]]) == [1, 9]
    _refused(
        lambda: accepted_seeds([1, 2], [9, 8], [[2, 2, 8, "x"]]), "an out-of-order reserve draw"
    )
    # the whole campaign on decoy homes with a fabricated recorder: an instrument failure is replaced
    # WHOLE by the next reserve; a live-home change and a terminal exception are never replaced
    fake = fake_records(seeds=(*FIXTURE_COHORT, *FIXTURE_RESERVE))
    with tempfile.TemporaryDirectory() as decoy, tempfile.TemporaryDirectory() as scratch:
        with open(os.path.join(decoy, "brain_lake.bin"), "wb") as f:
            f.write(b"live")
        with home.throwaway_home(live_home=decoy):

            def recorder(s):
                if s == FIXTURE_COHORT[2]:
                    raise CellHalt("planted instrument failure")
                return copy.deepcopy(fake[s])

            out = os.path.join(scratch, "d1.json")
            v = run_campaign(
                FIXTURE_COHORT,
                FIXTURE_RESERVE,
                out,
                epochs=1,
                live_home=decoy,
                recorder=recorder,
                controls=lambda: None,
                log=quiet.append,
            )
            assert v["PD-R0"] is True, v
            back = load_records(out)
            assert back["replaced"] == [
                [
                    FIXTURE_COHORT[2],
                    FIXTURE_COHORT[2],
                    FIXTURE_RESERVE[0],
                    "CellHalt: planted instrument failure",
                ]
            ], back["replaced"]
            assert sorted(back["recorded"]["provenance"]["accepted"]) == sorted(
                [*FIXTURE_COHORT[:2], FIXTURE_RESERVE[0], *FIXTURE_COHORT[3:]]
            )
            with open(out, "ab") as f:  # a tampered record no longer matches its sha256 sidecar
                f.write(b" ")
            try:
                load_records(out)
            except ValueError:
                pass
            else:
                raise AssertionError("a tampered record re-read as valid")

            def toucher(s):
                with open(os.path.join(decoy, "brain_lake.bin"), "ab") as f:
                    f.write(b"!")
                return copy.deepcopy(fake[s])

            def toucher_raising(s):
                toucher(s)
                raise CellHalt("an instrument failure that hides a live-home write")

            for rec in (toucher, toucher_raising):
                try:
                    run_campaign(
                        FIXTURE_COHORT,
                        FIXTURE_RESERVE,
                        out,
                        live_home=decoy,
                        recorder=rec,
                        controls=lambda: None,
                        log=quiet.append,
                    )
                except LiveLakeMoved:
                    pass
                else:
                    raise AssertionError("a live-home change was not a halt")

            def interrupted(s):
                raise KeyboardInterrupt

            try:
                run_campaign(
                    FIXTURE_COHORT,
                    FIXTURE_RESERVE,
                    out,
                    live_home=decoy,
                    recorder=interrupted,
                    controls=lambda: None,
                    log=quiet.append,
                )
            except KeyboardInterrupt:
                pass
            else:
                raise AssertionError("a terminal exception was replaced from the reserve")
    print(
        "g5_part_d_campaign self-check OK: a wrong / short / non-finite scalar replay halts and the "
        "sub-tolerance ramp (exact f 1, f_material 0) is refused while a material shift opens; a "
        "perturbed expectation fails agree; admission refuses seven seeds, an overlapping reserve, a "
        "spent block and an unbound or un-gone registered block; preflight refuses every incomplete "
        "record; H64 false is NOT READ, a stateless S1 solve HALTS, vacuous shifts REFUSE PD-R1 / DELTA; "
        "on decoy homes an instrument failure is replaced whole in reserve order, a live-home change and a "
        "terminal exception are not, and a tampered record does not re-read"
    )
    return True


# --------------------------------------------------------------------------------------------------
# L2 cells for the engine-test ladder (dated amendment AMD-L2, 2026-12-15): NOT a D1 cell, no D1 block
# --------------------------------------------------------------------------------------------------
#: G2 2.21's varied-filler delay cells (PR 105, DELAYS (4, 16, 64)); F = 1 is D1's own "S1C0" / "S1C1".
L2_CELLS = {f"{c}.f{f}": f"i.{c}.f{f}" for c in ("S1C0", "S1C1") for f in (4, 16, 64)}
#: the state arms, plus the two pd_cell's scalar receipt reads (RSTDP_BRAIN, RSTDP_BRAIN_SHUF)
L2_ARMS = (
    "RSTDP_D",
    "RSTDP_BRAIN",
    "RSTDP_BRAIN_SHUF",
    "RSTDP_D@reset",
    "RSTDP_D@neuter_carry",
    "RSTDP_D@neuter_reset",
)


def pd_cell_f(seed, cell, log=print, **kw):
    """One L2 (seed, cell) record through `g5_part_d_cells.pd_cell`, unchanged: the cell is registered in
    PD_CELLS and given L2_ARMS in-process only, and both are restored on return or raise. That module is a
    D1 bound source and is never edited (record_citable). Not thread-safe: one cell at a time per process."""
    from snn_data_lake.instruments import g5_part_d_cells as pc

    if cell not in L2_CELLS:
        raise ValueError(f"REFUSED: {cell!r} is not an L2 cell {sorted(L2_CELLS)}")
    if cell in pc.PD_CELLS:
        raise RuntimeError(f"REFUSED: {cell!r} is already in PD_CELLS")
    arms_of = pc._arms_of
    pc.PD_CELLS[cell] = L2_CELLS[cell]
    pc._arms_of = lambda c: list(L2_ARMS) if c == cell else arms_of(c)
    try:
        return pc.pd_cell(seed, cell, log=log, **kw)
    finally:
        pc._arms_of = arms_of
        del pc.PD_CELLS[cell]


def main(argv=None):
    import sys

    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        self_check()
        return 0
    out = argv[argv.index("--out") + 1] if "--out" in argv else None
    epochs = int(argv[argv.index("--epochs") + 1]) if "--epochs" in argv else None
    if "--seeds" in argv:
        i = argv.index("--seeds")
        cohort = range(int(argv[i + 1]), int(argv[i + 2]) + 1)
        j = argv.index("--reserve") if "--reserve" in argv else None
        reserve = range(int(argv[j + 1]), int(argv[j + 2]) + 1) if j is not None else ()
    elif "--fixture" in argv:
        cohort, reserve = FIXTURE_COHORT, FIXTURE_RESERVE
    else:
        print(
            "usage: --fixture --out F [--epochs N] [--home-parent D] | --seeds A B --reserve C D --out F --lead-go"
        )
        return 2
    try:
        admit(cohort, reserve, "--lead-go" in argv)
    except CampaignRefused as e:
        print(f"REFUSED: {e}")
        return 2
    if out is None:
        print("REFUSED: --out is required (records persist before any verdict)")
        return 2
    from snn_data_lake.substrate import home

    parent = argv[argv.index("--home-parent") + 1] if "--home-parent" in argv else None
    with home.throwaway_home(parent=parent):
        v = run_campaign(cohort, reserve, out, epochs=epochs, lead_go="--lead-go" in argv)
    if v.get("dev_diagnostic"):
        # the 2026-12-15 PC dev run raised here after recording (exit 1, empty .result.md): a dev run has no
        # result record, so it ends on its records alone
        print(f"D1 dev diagnostic recorded in {out}; no verdict, no result record (AMD-4)")
        return 0
    with open(out + ".result.md", "w") as f:
        f.write(result_text(out, v))
    print(f"D1 verdict: {v}  (result record {out}.result.md)")
    return 0


if __name__ == "__main__":
    import sys

    sys.exit(main())
