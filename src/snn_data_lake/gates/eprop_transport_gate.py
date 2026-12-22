#!/usr/bin/env python3
"""eprop_transport_gate -- a TREE-LEVEL check for weight transport, not a `.backward()` tripwire.

WHY THIS EXISTS, and why the obvious instrument is forbidden. The e-prop invariant is
review-enforced with NO GATE, and `docs/POLICIES.md` says exactly why the easy one was never built:
*"a `.backward()` tripwire would be theatre: it passed green while `faculties/jepa_world_model.py`
performed explicit weight transport on every wake tick ... Absence of `.backward()` is not evidence
of locality."* `tools/promotion_sweep.py`'s `BACKPROP_MARKERS` is that substring grep, it has no
`--assert`, and it scans only OUTSIDE the governed tier.

What the invariant forbids is WEIGHT TRANSPORT: a forward weight, read transposed, carrying error
into a weight update. Today exactly two modules police that, each scoped to itself --
`faculties/jepa_world_model.py` inside `_feedback_gz`, and `faculties/spiking_jepa.py`. NEITHER
CAN SEE A THIRD MODULE, which is how `faculties/mlp_q.py` sat in `run_selfchecks.py` passing
while performing transport, self-declared in its own docstring and absent from the policy record for
the nine days it took an audit to find it.

THE RULE IS THE ADJUDICATION, not a proxy for it. `POLICIES.md` settled four sites on one test,
stated in its own words -- **"THE DISTINGUISHING TEST IS WHAT THE TRANSPOSE FEEDS"**:

    jepa               `Wz^T gp`  -> the predictor's GRADIENT      -> VIOLATION (closed 2026-08-04)
    mlp_q              `W2^T`     -> `dh` -> updates `W1`          -> VIOLATION (retired 2026-08-14)
    predictive_coding  `w1.T`     -> `self.r1`, an ACTIVATION      -> NOT a violation
    ng_snn::fit        direct solve, no transpose at all           -> NOT a violation

So: a transposed WEIGHT whose value reaches a WEIGHT UPDATE, within one function. Nothing else.

COUNTED FIRST, four widths, per the standing invariant. Three are unadoptable and the numbers are
kept here because that is the whole point of counting before adopting:

    W1  any transpose anywhere in the governed tier             82   allowlist
    W2  transpose of a weight-ish name                          36   allowlist
    W3  `.backward()`/`bptt` substring (promotion_sweep's)       -   POLICIES calls it theatre
    W4  transposed weight REACHING a weight update               0   ADOPTED

W5 WAS BUILT, MEASURED, AND REJECTED, and it is recorded because it looked better than W4 on paper.
W5 asked a wider question -- does this function update weight A while reading a DIFFERENT weight B?
-- which catches credit assignment regardless of spelling. It scored **6 of 6** on the
reconstructions below, including the one W4 misses. On this tree it scored **59**, and among the 59
was `faculties/mlp_q.py::update` ITSELF -- the module whose transport was retired. That is not a
tuning problem, it is structural: every local rule reads its own forward weights to compute its own
error, and the shipped Kolen-Pollack rule legitimately reads a SECOND matrix `B`. Whether reading a
second matrix is transport depends on how that matrix is MAINTAINED (`B` receives the same increment
as the read-out and never reads it), which is a semantic property no static pass recovers. A gate
that reddens the fix is the shape this repo has killed proposals at twice.

THE BLIND SPOT, DISCLOSED HERE AND PRINTED IN THE GATE'S OWN OUTPUT rather than left to be
discovered. W4 keys on an explicit transpose, so it CANNOT see the spelling `mlp_q` actually used:

    w2i = self.W2[a]                                  # a row, bound to a local
    dh  = [err * w2i[j] for j in range(hidden)]        # transposed by INDEXING, not by syntax
    W1[j][k] += lr * dh[j] * z[k]

There is no `.T` anywhere in it. So of the two violations this tree has had, W4 would have caught
ONE. It is regression protection against the common spelling; it is not a proof of compliance, and
it says so on every run.

Reproduce:
    python -m snn_data_lake.gates.eprop_transport_gate            # report, exit 0
    python -m snn_data_lake.gates.eprop_transport_gate --assert   # exit 1 on a governed finding
"""

# distinct-from: plasticity/eprop_kernel.py -- that is a RUNTIME NUMERIC check on ONE network
#   (`bptt_grads` + `_cosine` against `EPROP_BPTT_COSINE_FLOOR = 0.5`): it builds a net, runs it,
#   and compares an e-prop gradient against an independent BPTT one. It proves a rule it is HANDED
#   is local; it cannot see a module nobody handed it. This is a STATIC scan over every module in
#   the tree. The two are complements, not duplicates -- eprop_kernel answers "is this rule local?",
#   this answers "is there a rule nobody checked?" -- and neither substitutes for the other.
# distinct-from: gates/method_dormancy_gate.py -- same TECHNIQUE (an AST pass over src/),
#   different QUESTION: it asks whether a learning-verb METHOD has a live call site, which is
#   dormancy. It says nothing about what the method computes, so a transported weight inside a
#   method that IS called passes it clean -- exactly how mlp_q sat in run_selfchecks passing.
# distinct-from: tools/promotion_sweep.py -- its `BACKPROP_MARKERS` is the substring grep
#   POLICIES.md calls theatre, it has no `--assert`, it is in no CI job, and it scans only OUTSIDE
#   the governed tier. This gate exists because that one cannot be made to answer the question.
# (The remaining hook matches -- learn_daemon.py, self_build_loop.py, access_consciousness.py,
#  eprop_kernel's _TinyNet -- matched on self-check boilerplate phrasing, not on this job. Read.)

import ast
import os
import re
import subprocess
import sys
import tempfile

from snn_data_lake.gates import ast_cache, rust_facts

_PKG_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_PKG = "snn_data_lake"

#: A name that plausibly holds a weight matrix. WIDE on purpose -- it only decides what is worth
#: following, and the update-target test below is what makes a finding.
#:
#: WIDENED 2026-08-15, after this predicate was measured MISSING the names it most needed. It read
#: `^_?[wW][a-z]?$` (at most ONE trailing lowercase letter) and excluded anything `.isupper()`, so:
#:   * `Wrec` / `Win` / `Wout` -- reasoning/eprop.py's ACTUAL weights -- were not weight-ish at all;
#:   * `W2` was rejected as a CONSTANT, because "W2".isupper() is True. `W2` is the name in
#:     `mlp_q`'s retired transport, i.e. the exact case this module's own docstring cites as its
#:     miss. The gate was blind to it twice over.
#: The constant exclusion still has to exist -- dropping it is most of what made W5 score 59 -- so
#: it is NARROWED rather than removed: a real constant is caps-and-underscores with two or more
#: trailing caps (`W_MAX`, `WEIGHT_MAX`). `W2`, `Wz`, `Win` are not. RE-COUNTED before adopting:
#: the shipped rule scores GOVERNED 0 / UNGOVERNED 1 under both predicates -- widening cost zero
#: findings and bought the names above.
_WEIGHTISH = re.compile(r"(^_?[wW]($|[\d_])|weight|^_?[wW][a-z]{0,4}$|^W_)", re.I)
_CONSTANTISH = re.compile(r"^[A-Z][A-Z_]{2,}$")  # W_MAX / WEIGHT_MAX -- not W2, Wz, Win


def _is_weight(name):
    return bool(name) and not _CONSTANTISH.match(name) and bool(_WEIGHTISH.search(name))


# distinct-from: faculties/second_order_access.py -- that module's "key" is a TELEMETRY key in a
# per-tick state() dict (its "NO phenomenal key, ever" is a P8 honesty constraint about what the
# brain may report). The "key" below is a lookup string into this gate's static EXEMPT allowlist.
# Same English word, unrelated jobs; nothing to reuse or consolidate in either direction.

#: `module.function` -> why this transport is not a violation of "e-prop, not backprop".
#:
#: OWNER-GRANTED ONLY. Narrowing what a mechanized gate asserts is an owner decision, never something
#: an adjudication may do on its own authority (`docs/POLICIES.md`, e-prop invariant block), so an
#: entry here records a decision that was TAKEN rather than a finding somebody found inconvenient.
#: The bar is the one the invariant sets for itself: it governs how the BRAIN learns, and its own
#: verification clause REQUIRES "an independent reverse-mode BPTT gradient" -- so backprop is obliged
#: to exist in this tree as an INSTRUMENT. A control is that instrument. A faculty is not, however
#: far off the live tick it sits: `mlp_q` was exactly one constructor argument from the tick and its
#: transport was RETIRED, not exempted.
#:
#: Follows `dormancy_gate.EXEMPT`'s pattern, including the half that makes it honest: every entry is
#: asserted to still match a REAL finding, so an exemption that blesses nothing fails loudly instead
#: of reading as coverage.
# EXEMPT IS RETIRED (FR-019 / specs/020 T070). Its one owner-granted entry now lives in
# `reasoning/gf.py::GRADIENT_CLAIM["MLP.train"]`, beside the code it describes, and is read via
# `resolve_disposition`. P2: exactly ONE hand-maintained record of a symbol's gradient
# disposition survives. The honesty property came WITH it -- see `stale_exemptions`, which keeps
# a reachable red rather than becoming vacuous once exemption is derived per-finding.


def _exempt_key(rel, fn):
    """The EXEMPT lookup string for a finding: module path plus the function it was found in."""
    return f"{rel}.{fn}"


class AmbiguousDisposition(Exception):
    """A finding's key matches several declared symbols that DISAGREE about the disposition.

    Refusing is the only honest answer. A finding carries the ENCLOSING FUNCTION name (`update`),
    while the registry keys the QUALIFIED symbol (`LatentQ.update`), so the two cannot always be put
    in correspondence. MEASURED on this tree: 4 modules carry one bare method name on two or more
    classes, and 2 of those disagree -- `faculties/latent_q` declares `LatentQ.update` LOCAL and
    `_TabularQ.update` CONTROL; `faculties/reasoning_curriculum` declares `MemorizationLearner`'s
    CONTROL and `ReasoningLearner`'s LOCAL. A resolver that picked one would be wrong in both, and
    silently -- which is worse than the gate refusing to answer.
    """


#: A declaration claims a TRANSPORT exemption when its reason names this gate. Mechanical, greppable,
#: and already true of the one live grant. MEASURED: exactly 1 of 157 declarations matches
#: (`reasoning/gf.py::MLP.train`), so the marker discriminates rather than selecting everything.
#:
#: This marker is what PORTS `stale_exempt`'s honesty property (FR-019a) rather than losing it in the
#: merge. Derived per-finding, "is this exempt?" would have no standalone record to go stale, and the
#: property would be VACUOUS -- green because nothing could ever be checked. An explicit claim can
#: still be shown to bless nothing.
TRANSPORT_EXEMPT_MARKER = "eprop_transport_gate"


def _module_declarations(rel):
    """`{qualified_symbol: (disposition, reason)}` for one module path like `reasoning.gf`.

    REUSES `gradient_claim_gate.read_declaration` -- the registry has exactly one reader, and this
    gate does not get a second one (P2). Imported lazily: the transport walk runs in the stdlib tier
    and must not pay for the census on every scan.
    """
    from snn_data_lake.gates import gradient_claim_gate as gcg

    root = gcg._repo_root()
    if root is None:
        return {}
    path = os.path.join(root, "src", "snn_data_lake", *rel.split("."))
    path += ".py"
    if not os.path.exists(path):
        return {}
    try:
        with open(path, encoding="utf-8") as fh:
            tree = ast_cache.parse(fh.read(), filename=path)
    except (OSError, SyntaxError, UnicodeDecodeError):
        return {}
    return gcg.read_declaration(tree)


def resolve_disposition(rel, fn):
    """The declared disposition for a finding, read from the ONE registry. None when undeclared.

    FR-019/T067: this replaces the local `EXEMPT` dict. The finding's `fn` is a BARE name and the
    registry key is qualified, so the match is on the final dotted component -- and it REFUSES
    (raises `AmbiguousDisposition`) when several matching symbols disagree, rather than guessing.
    Several matching symbols that AGREE are not ambiguous: the answer is the same either way, and
    refusing there would make the resolver useless on the common case.
    """
    decls = _module_declarations(rel)
    hits = {sym: v for sym, v in decls.items() if sym.split(".")[-1] == fn}
    if not hits:
        return None
    dispositions = {disp for disp, _ in hits.values()}
    if len(dispositions) > 1:
        raise AmbiguousDisposition(
            f"{rel}.{fn} matches {sorted(hits)} with disagreeing dispositions "
            f"{sorted(dispositions)} -- the finding's key cannot distinguish them"
        )
    return next(iter(hits.values()))


def claims_transport_exemption(rel, fn):
    """True when the declaration for this symbol explicitly names THIS gate as its exemption."""
    try:
        found = resolve_disposition(rel, fn)
    except AmbiguousDisposition:
        return False
    return bool(found) and TRANSPORT_EXEMPT_MARKER in found[1]


def stale_exemptions(violations, extra=None):
    """Declared transport exemptions matching NO finding in the tree (FR-019a, ported from
    `stale_exempt`).

    An exemption that blesses nothing is an allowlist row nobody can see fail. `extra` plants such a
    claim so the property has a REACHABLE RED -- without it, an implementation returning `[]`
    unconditionally would satisfy every "nothing is stale" assertion ever written against it.
    """
    from snn_data_lake.gates import gradient_claim_gate as gcg

    seen = {_exempt_key(v[0], v[1]) for v in violations}
    claimed = {}
    for v in violations:
        if claims_transport_exemption(v[0], v[1]):
            claimed[_exempt_key(v[0], v[1])] = True
    # Every module carrying the marker must still produce a finding somewhere. Walk the declared
    # registry rather than the findings, or a claim whose finding VANISHED could never be seen.
    root = gcg._repo_root()
    if root is not None:
        for relpath, tree in (gcg.walk(root)[0] or {}).items():
            decls = gcg.read_declaration(tree)
            mod = relpath[:-3].replace("/", ".")
            for sym, (_disp, reason) in decls.items():
                if TRANSPORT_EXEMPT_MARKER not in reason:
                    continue
                key = _exempt_key(mod, sym.split(".")[-1])
                claimed.setdefault(key, key in seen)
                if key not in seen:
                    claimed[key] = False
    out = sorted(k for k, ok in claimed.items() if not ok)
    if extra:
        out.extend(sorted(k for k in extra if k not in seen))
    return sorted(set(out))


def _base(node):
    """`self.w1` -> 'w1'; `W2[a]` -> 'W2'; `w` -> 'w'; anything else -> None."""
    while isinstance(node, ast.Subscript):
        node = node.value
    if isinstance(node, ast.Attribute):
        return node.attr
    if isinstance(node, ast.Name):
        return node.id
    return None


def _transposed(node):
    """If `node` transposes something, the name being transposed -- else None.

    Covers `.T` / `.mT`, `.t()`, `.transpose(...)`, `.permute(...)`, `.swapaxes(...)` as methods,
    and `np.transpose(x)` / `torch.transpose(x, ...)` as functions taking the array first.
    """
    if isinstance(node, ast.Attribute) and node.attr in ("T", "mT"):
        return _base(node.value)
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
        if node.func.attr in ("t", "transpose", "permute", "swapaxes"):
            owner = _base(node.func.value)
            # `np.transpose(w)` -- the owner is the module, the array is the first argument.
            if owner in ("np", "numpy", "torch") and node.args:
                return _base(node.args[0])
            return owner
    return None


def _findings_in(fn):
    """(lineno, transposed weight, updated weight) for one function body.

    A local bound to an expression containing a transposed weight is TAINTED, and taint follows
    further assignments. A finding is a tainted value -- or a transpose used inline -- reaching an
    assignment whose target is a weight ATTRIBUTE or SUBSCRIPT (`self.W1 +=`, `W1[j][k] = ...`).
    Assigning to a bare local is not an update; it is how the value travels.
    """
    tainted, out = {}, []
    for node in ast.walk(fn):
        if not isinstance(node, (ast.Assign, ast.AugAssign)):
            continue
        direct = [t for t in (_transposed(n) for n in ast.walk(node.value)) if _is_weight(t)]
        via = [n.id for n in ast.walk(node.value) if isinstance(n, ast.Name) and n.id in tainted]
        if not (direct or via):
            continue
        source = direct[0] if direct else tainted[via[0]]
        targets = node.targets if isinstance(node, ast.Assign) else [node.target]
        for t in targets:
            name = _base(t)
            if not name:
                continue
            if isinstance(t, (ast.Attribute, ast.Subscript)) and _is_weight(name):
                out.append((node.lineno, source, name))
            elif isinstance(t, ast.Name):
                tainted[name] = source
    return out


# distinct-from: faculties/spiking_jepa.py -- serializes weight VALUES to JSON; this reads a
#   SOURCE TREE and never touches a live weight. distinct-from: readout/snn_moe_classifier.py -- its
#   "gate weights" are softmax scores over experts, not a matrix. distinct-from:
#   sleep/developmental_pruning.py -- its (class, index) pairs enumerate LIVE synapses; these
#   are AST index EXPRESSIONS as source text. distinct-from: substrate/signal_calibrator.py --
#   reads persisted calibration records. All four were read; none extracts subscript index order or
#   detects a transpose, and there is nothing to reuse in either direction.
def _index_pair(node):
    """`X[a][b]` -> ('X', 'a', 'b'), else None. `X` may be `self.X` or a bare name."""
    if not isinstance(node, ast.Subscript) or not isinstance(node.value, ast.Subscript):
        return None
    inner = node.value
    base = inner.value
    name = base.attr if isinstance(base, ast.Attribute) else getattr(base, "id", None)
    if not name:
        return None
    try:
        return name, ast.unparse(inner.slice), ast.unparse(node.slice)
    except Exception:
        return None


def index_swaps_in(tree):
    """(lineno, weight, detail) for weights READ with their index order REVERSED.

    THE SECOND TRANSPOSE SPELLING. `_transposed` above keys on an array-library transpose -- `.T`,
    `.t()`, `transpose(...)`. A pure-python loop has none of those and writes the transpose as an
    index swap instead: `reasoning/eprop.py::Net.grad_bptt` reads `self.Wrec[k][j]` to carry error
    backward while the module stores and updates `self.Wrec[j][k]`. No `.T` exists anywhere in that
    file, so the shipped rule could not see it AT ALL -- not as a finding, not as a census entry.

    THE FORWARD ORDER IS THE ONE THE MODULE ASSIGNS TO, which is what makes this narrow enough to
    adopt. A weight's storage layout is whatever `self.W[j][k] -= ...` uses; a READ in the reversed
    order is then a transpose. A module that only ever COMPARES the two orders establishes no
    forward order and cannot fire -- so `reservoir/neural_sampling.py`, which raises unless
    `weights[i][j] == weights[j][i]` to ENFORCE symmetric coupling, drops out by construction
    rather than by an allowlist entry. An earlier draft keyed on "both orders appear anywhere" and
    scored 2, with that validator as the false positive.

    Deliberately NOT gated on `_findings_in`'s terminal test (the transport must reach a weight
    update in the SAME function): `grad_bptt` RETURNS gradients and `apply()` performs the update,
    so that test would miss the one case this rule exists for.

    Counted before adopting: 1 finding on this tree.
    """
    writes, targets, out = {}, set(), []
    for node in ast.walk(tree):
        if isinstance(node, (ast.Assign, ast.AugAssign)):
            for t in node.targets if isinstance(node, ast.Assign) else [node.target]:
                got = _index_pair(t)
                if got and _is_weight(got[0]):
                    writes.setdefault(got[0], set()).add((got[1], got[2]))
                    targets.add(id(t))
    for node in ast.walk(tree):
        got = _index_pair(node)
        if not got or id(node) in targets or not _is_weight(got[0]):
            continue
        name, i, j = got
        if i != j and (j, i) in writes.get(name, ()):
            out.append((node.lineno, name, f"writes [{j}][{i}], reads [{i}][{j}]"))
    return out


# ---------------------------------------------------------------------------------------------
# THE RUST HALF (R0.2). The owner ordered the C/C++-backed libraries replaced with Rust, so weight
# transport can move into `native/` where the AST walks above cannot see it. Everything under
# `native/` is the governed tier (P4c): there is no ungoverned Rust, every finding asserts. The
# reader is `rust_facts` (syn facts as JSON); fact texts are token-spaced, so they are normalised
# (`self . w2 . t ()` -> `self.w2.t()`) before any match. ONE function, `scan_rust`, is what
# `main()`, the self-check and the tests all call.
# distinct-from: `_findings_in` / `index_swaps_in` above -- same two rules (T1 transpose reaching a
#   weight update, T2 index swap) but over rust_facts' text facts, not a Python AST; the weight
#   predicate `_is_weight` is shared, not re-derived.
# distinct-from: gates/selfcheck_cache.py, gates/policy_manifest.py, growth/growth_loop.py,
#   faculties/self_model.py, instruments/sleep_plasticity_ab.py -- read: they hash a Python AST,
#   list registry basenames, take a median, rank signals and walk a rung ladder; the `_rs_*`
#   helpers below only split and normalise Rust fact TEXT. Matched on docstring wording alone.
# ---------------------------------------------------------------------------------------------
_REPO_ROOT = rust_facts.ROOT

#: Transpose spellings that need no argument check (ndarray / burn / nalgebra / faer).
_RS_TRANSPOSE = frozenset(
    {
        "t", "reversed_axes", "transpose", "transpose_mut", "adjoint", "ad", "tr_mul", "ad_mul",
        "gemv_tr",
    }
)  # fmt: skip
#: Spellings that transpose only for these (whitespace-free) argument texts.
_RS_TRANSPOSE_ARGS = {
    "permuted_axes": {"[1,0]", "(1,0)"},
    "permute": {"[1,0]"},
    "swap_axes": {"0,1", "1,0"},
    "swap_dims": {"0,1", "1,0"},
    "movedim": {"0,1", "1,0"},
}
_RS_CALL = re.compile(r"\.(" + "|".join([*_RS_TRANSPOSE, *_RS_TRANSPOSE_ARGS]) + r")\(")
#: Argument positions where a weight is used in the BACKWARD direction (nalgebra 0.35 src/base/blas.rs,
#: matrix.rs, ops.rs). `c.gemm_tr(alpha, a, b, beta)` = alpha * a^T * b + beta * c contracts BOTH a and b
#: over their row index, so a weight at args[1] OR args[2] counts (e^T W2 = (W2^T e)^T, PREREG ADDENDUM 7);
#: gemv_tr / gemv_ad only args[1] (args[2] is a vector); `c.tr_copy_from(&a)` / `ad_copy_from` args[0].
#: `e.tr_mul(&w)` / `ad_mul` = e^T * w transpose their RECEIVER, and the weight ARGUMENT is the same
#: e^T W product as gemm_tr's b operand: one computation, one verdict (args[0]). tr_dot is NOT here: it
#: returns a SCALAR (PREREG ADDENDUM 4), so Oja/Hebbian y = w . x is clean.
_RS_TRANSPOSE_ARG_AT = {
    "gemv_tr": (1,), "gemm_tr": (1, 2), "gemm_ad": (1, 2), "gemv_ad": (1,),
    "tr_copy_from": (0,), "ad_copy_from": (0,), "tr_mul": (0,), "ad_mul": (0,),
}  # fmt: skip
#: Spellings that WRITE their receiver from a transposed ARGUMENT (nalgebra in-place products/copies).
_RS_TRANSPOSE_WRITERS = frozenset(
    {"gemv_tr", "gemm_tr", "gemm_ad", "gemv_ad", "tr_copy_from", "ad_copy_from"}
)
_RS_ARG_CALL = re.compile(r"\.(" + "|".join(_RS_TRANSPOSE_ARG_AT) + r")\(")
_RS_PATH = re.compile(r"[*&]*((?:[A-Za-z_]\w*)(?:\.[A-Za-z_]\w*)*)([\[(]?)")
_RS_IDENT = re.compile(r"[A-Za-z_]\w*")
_RS_ITER_MUT = re.compile(r"\.(iter_mut|rows_mut|axis_iter_mut)\(")

_RUST_BLIND = (
    "macro bodies (azip!, vec![w.t()]) are opaque tokens",
    "row()/column()/index_axis element reads -- the mlp_q analogue -- are not a transpose here",
    "flow stays inside ONE fn (cross-fn flow is invisible); same-named fns in one file share taint",
    "flat w[a * N + b] indexing; a weight aliased to a differently-named local is not weight-ish",
    "a tuple `let` taints every name it binds",
    "tr_mul/ad_mul and the writers (gemv_tr, gemm_tr, gemm_ad, gemv_ad, tr_copy_from, ad_copy_from) taint "
    "through a weight-ish ARGUMENT NAME at the positions `_RS_TRANSPOSE_ARG_AT` lists (tr_mul transposes its "
    "RECEIVER; the weight argument is the same e^T W product); only the writers taint their receiver (a bare "
    "`y` that aliases a weight is invisible)",
    "taint is scoped by rsfacts' block path on lets and method calls; an ASSIGNMENT carries none, so its scope "
    "is inferred from the lets/calls inside its RHS and the nearest one before it: a shadow in a sibling block "
    "that closes right before an assignment still hides the outer name there; names inside a nested block of "
    "an RHS read the deepest inner scope; a `let` whose init holds a block is read at its START (its inner "
    "events come later), so a writer temporary discarded inside a `let` block still taints the let; only an "
    "ASSIGNMENT's RHS is cut to the value its blocks produce (their tail expressions)",
    "PROVISIONAL (R0.2 frozen at fold 5, PREREG addendum 8): the taint model is per-fn with inferred scopes, and "
    "these shapes are KNOWN FALSE GREENS (evidence/codex7-repro.log, sweep-fold5): a writer inside an inner "
    "block whose receiver is used after the block; if/else branches of one RHS (the first deepest scope is "
    "read for both); a `loop { break <transposed> }` value; an outer tainted name used after a block that "
    "shadowed it (`self.w3 += &d`). Re-panel this Rust half, or replace it with scoped dataflow, BEFORE any "
    "Rust code that updates weights lands (L5 trainers are paused, plan section 12)",
)


def _rs_norm(text):
    text = rust_facts.strip_literals(text)  # a spelling inside a literal is text, not code (shared)
    return re.sub(r"\s+", "", re.sub(r"&\s*mut\s+", "&", text))


def _rs_name(text):
    """The last field of the leading path: `self.w1` -> w1, `w1.view_mut()` -> w1, `*w` -> w."""
    m = _RS_PATH.match(_rs_norm(text))
    if not m:
        return None
    segs = m.group(1).split(".")[: -1 if m.group(2) == "(" else None]
    return segs[-1] if segs and segs[-1] != "self" else None


def _rs_operand_before(text, end):
    """The operand text that ends at `end`, call and index groups included: `self.w1.view()`."""
    i, depth = end, 0
    while i:
        c = text[i - 1]
        if c in ")]":
            depth += 1
        elif c in "([":
            if not depth:
                break
            depth -= 1
        elif not depth and not (c.isalnum() or c in "_.:"):
            break
        i -= 1
    return text[i:end]


def _rs_args_after(text, start):
    depth = 1
    for i in range(start, len(text)):
        depth += (text[i] == "(") - (text[i] == ")")
        if not depth:
            return text[start:i]
    return text[start:]


def _rs_transposes(text):
    """Names of the weight-ish operands transposed anywhere in `text`."""
    text = _rs_norm(text)
    out = []
    for m in _RS_CALL.finditer(text):
        wanted = _RS_TRANSPOSE_ARGS.get(m.group(1))
        if wanted is not None and _rs_args_after(text, m.end()) not in wanted:
            continue
        name = _rs_name(_rs_operand_before(text, m.start()))
        if _is_weight(name):
            out.append(name)
    for m in _RS_ARG_CALL.finditer(text):
        if src := _rs_transposed_arg(m.group(1), _rs_split_top(_rs_args_after(text, m.end()))):
            out.append(src)
    return out


def _rs_transposed_arg(method, args):
    """The first weight-ish operand `method` uses backward: `gemm_tr(1.0, &e, &self.w2, 0.0)` -> w2."""
    for at in _RS_TRANSPOSE_ARG_AT[method]:
        if at < len(args) and _is_weight(name := _rs_name(args[at])):
            return name
    return None


def _rs_idents(text):
    """(name, inside a nested `{}` block) for every identifier of normalised `text`."""
    depth, out = 0, []
    for tok in re.findall(r"[A-Za-z_]\w*|[{}]", text):
        if tok in "{}":
            depth += 1 if tok == "{" else -1
        else:
            out.append((tok, depth > 0))
    return out


def _rs_taint(taint, name, scope):
    """The binding of `name` visible from block path `scope` (None = any): the latest one made in that
    block or one around it, as `rust_facts.pyo3_exports` resolves a `let`."""
    live = [src for s, src in taint.get(name, ()) if scope is None or s == scope[: len(s)]]
    return live[-1] if live else None


def _rs_carried(text, taint, scope, inner=None):
    """The transposed weight `text` carries (directly or through a tainted local), else None. A name
    reads the binding visible at `scope`; one inside a nested block reads `inner` (default `scope`)."""
    inner = scope if inner is None else inner
    hits = _rs_transposes(text) + [
        src
        for n, nested in _rs_idents(_rs_norm(text))
        if (src := _rs_taint(taint, n, inner if nested else scope))
    ]
    return hits[0] if hits else None


def _rs_bind(taint, pat, src, scope):
    """Bind every name in `pat` at block path `scope` (None = flat): the bindings of that block and of the
    blocks inside it (closed by now) die; those of enclosing blocks stay and are hidden only inside it."""
    scope = () if scope is None else scope
    for n in _RS_IDENT.findall(pat):
        if n in ("mut", "ref", "_"):
            continue
        taint[n] = [b for b in taint.get(n, ()) if b[0][: len(scope)] != scope] + [(scope, src)]


def _rs_value(text):
    """Normalised `text` with every `{ stmts; tail }` block cut to `{ tail }`: the names and spellings
    that make the block's VALUE, not the statements it discards (Codex r6 transport 2)."""
    out, depth, start, tail = [], 0, 0, 0
    for i, c in enumerate(text):
        if c == "{":
            if not depth:
                out.append(text[start:i])
                tail = i + 1
            depth += 1
        elif c == "}":
            depth -= 1
            if not depth:
                out.append("{" + _rs_value(text[tail:i]) + "}")
                start = i + 1
        elif c == ";" and depth == 1:
            tail = i + 1
    return "".join([*out, text[start:]])


def _rs_assign_scope(r, scoped):
    """(outer, inner) block paths for an assignment, which rsfacts gives none: outer = the common prefix
    of the lets/calls inside its RHS span and the nearest one before it; inner = the deepest inside."""
    start, end = (r["line"], r["col"]), (r["end_line"], r["end_col"])
    inside = [s for p, s in scoped if start < p < end]
    paths = inside + [s for p, s in scoped if p < start][-1:]
    outer = os.path.commonprefix(paths) if paths else None
    return outer, (max(inside, key=len) if inside else outer)


def _rust_t1(f):
    """(line, fn, rule, detail) for transposed weights reaching a weight update, per fn, by line."""
    order = ("fors", "lets", "assigns", "mcalls")  # same position: a let binds before its update
    by_fn = {}
    for rank, kind in enumerate(order):
        for r in f.get(kind, []):
            if r.get("cfg_test"):  # test-only Rust == tests/, which the Python half never scans
                continue
            # an assignment is evaluated at its END, after the events inside its RHS (Codex r5 N5-3)
            pos = (r["end_line"], r["end_col"]) if kind == "assigns" else (r["line"], r["col"])
            by_fn.setdefault(r["fn"], []).append((*pos, rank, kind, r))
    out = []
    for fn, events in by_fn.items():
        taint, wbound = {}, set()
        events.sort(key=lambda e: e[:3])
        scoped = [(e[:2], tuple(e[4]["scope"])) for e in events if e[3] in ("lets", "mcalls")]
        for _line, _col, _rank, kind, r in events:
            line, scope = r["line"], tuple(r["scope"]) if "scope" in r else None
            if kind == "fors":
                if _RS_ITER_MUT.search(_rs_norm(r["iter"])) and _is_weight(_rs_name(r["iter"])):
                    wbound |= set(_RS_IDENT.findall(r["pat"]))
            elif kind == "lets":
                _rs_bind(taint, r["pat"], _rs_carried(r["init"], taint, scope), scope)
            elif kind == "assigns":
                scope, inner = _rs_assign_scope(r, scoped)
                rhs = _rs_value(_rs_norm(r["rhs"]))
                src, name = _rs_carried(rhs, taint, scope, inner), _rs_name(r["lhs"])
                if name in wbound or _is_weight(name):
                    if src:
                        out.append((line, fn, "T1", f"{src} transposed -> updates {name}"))
                elif _RS_IDENT.fullmatch(_rs_norm(r["lhs"])):
                    keep = src or r["op"] != "="
                    _rs_bind(
                        taint, name, (_rs_taint(taint, name, scope) or src) if keep else None, scope
                    )
            else:
                name = _rs_name(r["recv"])
                weight_recv = name in wbound or _is_weight(name)
                if r["name"] in _RS_TRANSPOSE_WRITERS and (
                    src := _rs_transposed_arg(r["name"], r["args"])
                ):
                    if weight_recv:
                        out.append((line, fn, "T1", f"{src} transposed -> updates {name}"))
                        continue  # one finding per update site (the carried-taint check below)
                    elif name:
                        _rs_bind(taint, name, src, scope)
                if not weight_recv:
                    continue
                args = ",".join(r["args"])
                if r["name"] in rust_facts.INPLACE_UPDATE_METHODS:
                    src = _rs_carried(args, taint, scope)
                    if src:
                        out.append((line, fn, "T1", f"{src} transposed -> updates {name}"))
                if r["name"] == "transpose_mut" or (
                    r["name"] == "swap_axes" and _rs_norm(args) in _RS_TRANSPOSE_ARGS["swap_axes"]
                ):
                    _rs_bind(taint, name, name, scope)
    return out


def _rs_split_top(text):
    parts, depth, start = [], 0, 0
    for i, c in enumerate(text):
        depth += (c in "([{") - (c in ")]}")
        if c == "," and not depth:
            parts.append(text[start:i])
            start = i + 1
    return [*parts, text[start:]]


def _rs_pair(expr, index):
    """(weight, a, b) for `w[[a,b]]`, `w[(a,b)]` and `w[a][b]`, else None."""
    ex, idx = _rs_norm(expr), _rs_norm(index)
    if re.fullmatch(r"\[.*\]|\(.*\)", idx) and len(parts := _rs_split_top(idx[1:-1])) == 2:
        return _rs_name(ex), *parts
    m = re.fullmatch(r"(.+)\[([^\[\]]+)\]", ex)
    return (_rs_name(m.group(1)), m.group(2), idx) if m else None


def _rust_t2(f):
    """(line, fn, rule, detail) for weights READ in the reverse of the order they are WRITTEN."""
    lhs = {
        (a["fn"], a["line"], _rs_norm(a["lhs"]))
        for a in f.get("assigns", [])
        if not a.get("cfg_test")
    }
    sites = []
    for ix in f.get("index", []):
        if ix.get("cfg_test"):  # test-only Rust is out of scope, as in T1
            continue
        got = _rs_pair(ix["expr"], ix["index"])
        if got and _is_weight(got[0]):
            text = _rs_norm(ix["expr"]) + "[" + _rs_norm(ix["index"]) + "]"
            sites.append((ix["fn"], ix["line"], got, (ix["fn"], ix["line"], text) in lhs))
    writes = {(w, a, b) for _fn, _ln, (w, a, b), is_write in sites if is_write}
    return [
        (line, fn, "T2", f"{w} writes [{b},{a}], reads [{a},{b}]")
        for fn, line, (w, a, b), is_write in sites
        if not is_write and a != b and (w, b, a) in writes
    ]


def scan_rust(root=None):
    """(status, findings) for `native/` under `root` (default: the repo). Every finding is governed.

    A finding is (file, line, fn, rule, detail). `RustFactsUnavailable` with `.rs` present is NOT
    caught here: the caller turns it into a red, never a skip.
    """
    base = _REPO_ROOT if root is None else root
    files = rust_facts.rust_files(base)
    if not files:
        return "native/ ABSENT (0 .rs files)", []
    found = []
    for f in rust_facts.facts(files):
        rel = os.path.relpath(f["file"], base).replace(os.sep, "/")
        found += [(rel, ln, fn, rule, d) for ln, fn, rule, d in _rust_t1(f) + _rust_t2(f)]
    return f"native/ PRESENT ({len(files)} .rs files)", sorted(found)


# The constructed fixture the self-check and the tests share (injected, never forked), in plan
# section 11's layout. RED plants the two pre-registered defects; the GREEN twin fixes both and
# keeps the controls: a transpose feeding an ACTIVATION, and `.t()` on a non-weight.
_RUST_RED = """\
impl Net {
    pub fn learn(&mut self, err: &A, x: &A, lr: f64) {
        let dh = self.w2.t().dot(err);
        self.w1.scaled_add(-lr, &outer(&dh, x));
        self.w[[i, j]] += d;
    }
    pub fn back(&mut self, lr: f64) {
        let g = self.w[[j, i]];
        self.v += lr * g;
    }
    pub fn forward(&self, x: &A) -> A {
        let h = self.w.t().dot(x);
        let u = x.t().dot(x);
        h
    }
}
"""
_RUST_GREEN = _RUST_RED.replace("self.w2.t()", "self.fb.t()").replace(
    "self.w[[j, i]]", "self.w[[i, j]]"
)


# Fold round 1: four reproduced misses, one fn each (distinct names: taint is per fn name). RED
# plants three T1 (in-place `transpose_mut`, `gemv_tr` with the weight as its ARGUMENT, a same-line
# shadow AFTER the update) and the fourth fn holds a transpose spelling in a STRING, which must stay
# silent in both arms.
_RUST_FOLD_RED = """\
impl Net {
    pub fn in_place(&mut self, lr: f64) {
        self.w2.transpose_mut();
        self.w1.scaled_add(-lr, &self.w2);
    }
    pub fn as_arg(&mut self, e: &A, lr: f64) {
        y.gemv_tr(1.0, &self.w2, e, 0.0);
        self.w1.scaled_add(-lr, &y);
    }
    pub fn same_line(&mut self, e: &A) {
        let d = self.w2.t().to_owned(); self.w1 += &d; let d = e.clone();
    }
    pub fn in_text(&mut self, w: &mut f64) {
        let s = "w2.t()"; *w += s.len() as f64;
    }
}
"""
_RUST_FOLD_GREEN = _RUST_FOLD_RED.replace("self.w2", "self.fb")
_RUST_FOLD3_RED = """\
impl Net {
    pub fn gemm_tr(&mut self, e: &A, lr: f64) {
        y.gemm_tr(1.0, &self.w2, &e, 0.0); self.w1.scaled_add(-lr, &y);
    }
    pub fn gemm_ad(&mut self, e: &A, lr: f64) {
        y.gemm_ad(1.0, &self.w2, &e, 0.0); self.w1.scaled_add(-lr, &y);
    }
    pub fn gemv_ad(&mut self, e: &A, lr: f64) {
        y.gemv_ad(1.0, &self.w2, e, 0.0); self.w1.scaled_add(-lr, &y);
    }
    pub fn tr_copy(&mut self, e: &A, lr: f64) {
        y.tr_copy_from(&self.w2); self.w1.scaled_add(-lr, &y);
    }
    pub fn ad_copy(&mut self, e: &A, lr: f64) {
        self.w1.ad_copy_from(&self.w2);
    }
    pub fn oja_scalar(&mut self, e: &A, lr: f64) {
        let y = x.tr_dot(&self.w); self.w += y * lr;
    }
}
"""
_RUST_FOLD3_GREEN = _RUST_FOLD3_RED.replace("self.w2", "self.fb")
#: Fold 4 (Codex r5 N5-2/N5-3/N5-4): exactly 3 T1 (carried, block_rhs, tr_operand). The GREEN twin swaps
#: the forward weight for the fixed feedback matrix. Its two fold-4 controls were the mechanism's own
#: limitations asserted as controls and moved to fold 5 as reds (PREREG ADDENDUM 7, re-panel B).
_RUST_FOLD4_RED = """\
impl Net {
    pub fn carried(&mut self, x: &A, lr: f64) {
        let d = self.w2.t().to_owned(); self.w1.gemm_tr(1.0, &x, &d, 0.0);
    }
    pub fn block_rhs(&mut self, x: &A, lr: f64) {
        self.w1 = {
            let mut y = self.fb.clone();
            y.tr_copy_from(&self.w2);
            y
        };
    }
    pub fn tr_operand(&mut self, x: &A, lr: f64) {
        y.gemm_tr(1.0, &self.w2, &x, 0.0); self.w1.scaled_add(-lr, &y);
    }
}
"""
_RUST_FOLD4_GREEN = _RUST_FOLD4_RED.replace("self.w2", "self.fb")
#: Fold 5 (regressions against e913fa84): the weight at args[2] of gemm_tr is used backward (b_operand,
#: b_receiver; re-panel A TA-1/TA-2 under PREREG ADDENDUM 7); a `let` in an inner scope hides the tainted
#: outer name only inside that scope (closure_shadow = Codex r6 transport 1, block_shadow = PB-T2a,
#: block_shadow_after = PB-T2b, loop_shadow, match_shadow); a writer counts at an assignment only if its
#: receiver flows into the assigned VALUE (flowing_temp; Codex r6 transport 2). no_weight_operand,
#: block_shadow_clean (PB-T2c) and discarded_temp stay silent.
_RUST_FOLD5_RED = """\
impl Net {
    pub fn b_operand(&mut self, e: &A, lr: f64) {
        y.gemm_tr(1.0, &e, &self.w2, 0.0); self.w1.scaled_add(-lr, &y);
    }
    pub fn b_receiver(&mut self, e: &A, lr: f64) {
        self.w1.gemm_tr(1.0, &e, &self.w2, 0.0);
    }
    pub fn no_weight_operand(&mut self, e: &A, x: &A, lr: f64) {
        y.gemm_tr(1.0, &x, &e, 0.0); self.w1.scaled_add(-lr, &y);
    }
    pub fn closure_shadow(&mut self, e: &A, lr: f64) {
        let d = self.w2.t().to_owned();
        self.w1 = d.mapv(|v| {
            let d = 0.0;
            v
        });
    }
    pub fn block_shadow(&mut self, e: &A, lr: f64) {
        let d = self.w2.t().to_owned();
        self.w1 = d.clone() + {
            let d = e.clone();
            d
        };
    }
    pub fn block_shadow_after(&mut self, e: &A, lr: f64) {
        let d = self.w2.t().to_owned();
        self.w1 = {
            let d = e.clone();
            d
        };
        self.w1.scaled_add(-lr, &d);
    }
    pub fn loop_shadow(&mut self, e: &A, k: usize, lr: f64) {
        let d = self.w2.t().to_owned();
        for i in 0..k {
            let d = e.clone();
        }
        self.w1.scaled_add(-lr, &d);
    }
    pub fn match_shadow(&mut self, e: &A, k: usize, lr: f64) {
        let d = self.w2.t().to_owned();
        match k {
            0 => {
                let d = e.clone();
            }
            _ => {}
        }
        self.w1.scaled_add(-lr, &d);
    }
    pub fn block_shadow_clean(&mut self, e: &A, lr: f64) {
        let d = e.clone();
        self.w1 = d.clone() + {
            let d = e.clone();
            d
        };
    }
    pub fn flowing_temp(&mut self, e: &A, lr: f64) {
        self.w1 = {
            let mut y = self.fb.clone();
            y.tr_copy_from(&self.w2);
            let z = y.clone();
            z
        };
    }
    pub fn discarded_temp(&mut self, e: &A, lr: f64) {
        self.w1 = {
            let mut y = self.fb.clone();
            y.tr_copy_from(&self.w2);
            self.fb.clone()
        };
    }
}
"""
_RUST_FOLD5_GREEN = _RUST_FOLD5_RED.replace("self.w2", "self.fb")


def _rust_fixture(red, fold=0):
    """fold: 0 = round-0 arm, 1 = fold-1, 3 = fold-3 (implicit-transpose writers + tr_dot control),
    4 = fold-4 (carried taint into a writer, writer inside a block RHS, the transposed operand only),
    5 = fold-5 (regressions against e913fa84: both gemm_* operands, inner-scope shadows, value flow)."""
    planted, fixed = {
        0: (_RUST_RED, _RUST_GREEN),
        1: (_RUST_FOLD_RED, _RUST_FOLD_GREEN),
        3: (_RUST_FOLD3_RED, _RUST_FOLD3_GREEN),
        4: (_RUST_FOLD4_RED, _RUST_FOLD4_GREEN),
        5: (_RUST_FOLD5_RED, _RUST_FOLD5_GREEN),
    }[int(fold)]
    return {
        "sndl-core/src/lib.rs": "pub mod plasticity;\n",
        "sndl-core/src/plasticity.rs": planted if red else fixed,
        "sndl-python/src/lib.rs": "#[pyfunction]\nfn add(a: f64, b: f64) -> f64 { a + b }\n",
    }


# ---------------------------------------------------------------------------------------------
# W6 -- THE SYMMETRIC SPELLING (REPORT-ONLY). Added 2026-10-06, owner decision 17a: "err @ W_out" IS
# weight transport. A hidden learning signal formed by multiplying an ERROR by a FORWARD weight
# (`lsig = err @ self.W_out`, `L_j = Wout[j] * err[t]`) is exactly what the invariant forbids, and
# W4 cannot see it: the transpose is implicit in the matmul shape and the result is RETURNED as a
# gradient, so no weight update is reached inside the function. W6 therefore keys on the PRODUCT
# itself. Disclosed blinds: operand NAMES decide (error-ish / weight-ish), like W4, and it cannot
# tell a transported copy from a maintained feedback matrix except by name (B, *fb*, *feedback*).
# It also fires on a BPTT reference (reasoning/eprop.py::grad_bptt) -- report, never exempt here.
# It does NOT drive `--assert`: what the gate asserts is the owner's call (POLICIES e-prop block).
# ---------------------------------------------------------------------------------------------
_ERRISH = re.compile(r"^_?(err|error|delta|dy|resid|residual)(\d|_|$)", re.I)
_FEEDBACKISH = re.compile(r"fb|feedback|random", re.I)


_MODULES = ("np", "numpy", "torch", "F", "functional", "jnp")
_PRODUCT_CALLS = ("matmul", "mm", "dot", "einsum", "linear")


def _opname(node):
    """The array being multiplied, looking through `.T` / `.t()` / `.transpose()` / `torch.transpose(w, ...)`
    and indexing."""
    if isinstance(node, ast.Attribute) and node.attr in ("T", "mT"):
        return _opname(node.value)
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
        if node.func.attr in ("t", "transpose", "permute", "swapaxes"):
            owner = node.func.value
            if (
                _base(owner) in _MODULES and node.args
            ):  # `torch.transpose(w, 0, 1)`: the array is arg 0
                return _opname(node.args[0])
            return _opname(owner)
    if isinstance(node, ast.Subscript):
        return _opname(node.value)
    return _base(node)


def _operand_pairs(node):
    """Operand pairs of `a @ b`, `a * b`, `f(a, b)` and `a.f(b)` for matmul/mm/dot/einsum/linear.

    Keyword operands count (`matmul(input=a, other=b)`, `linear(input=a, weight=b)`), and a method
    call pairs its RECEIVER with its arguments (`err.matmul(W)`).
    """
    if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.MatMult, ast.Mult)):
        yield node.left, node.right
    elif isinstance(node, ast.Call):
        name = getattr(node.func, "attr", getattr(node.func, "id", ""))
        if name not in _PRODUCT_CALLS:
            return
        args = [a for a in node.args if not isinstance(a, ast.Constant)]
        args += [k.value for k in node.keywords if not isinstance(k.value, ast.Constant)]
        if isinstance(node.func, ast.Attribute) and _base(node.func.value) not in _MODULES:
            args.insert(0, node.func.value)  # the receiver is the left operand
        for i, a in enumerate(args):
            for b in args[i + 1 :]:
                yield a, b


def _err(name, tainted):
    return bool(name) and (name in tainted or bool(_ERRISH.match(name)))


def _scope_stmts(scope):
    """The statements of ONE lexical scope in source order, not descending into nested functions."""
    out, stack = [], list(ast.iter_child_nodes(scope))
    while stack:
        n = stack.pop()
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
            continue
        if isinstance(n, ast.stmt):
            out.append(n)
        stack.extend(ast.iter_child_nodes(n))
    return sorted(out, key=lambda n: (n.lineno, n.col_offset))


def _own_exprs(stmt):
    """The expressions a statement evaluates itself (not its nested statements' or nested functions')."""
    stack = [c for c in ast.iter_child_nodes(stmt) if not isinstance(c, ast.stmt)]
    while stack:
        n = stack.pop()
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
            continue  # its own scope
        yield n
        stack.extend(c for c in ast.iter_child_nodes(n) if not isinstance(c, ast.stmt))


def _carries(node, tainted):
    """Does this expression DIRECTLY carry an error-named or tainted value (not through a call)?

    `x = err`, `x = -err`, `x = err * 2`, `x = err[:, 0]`, `a, b = err, 1`. A call is not followed
    (`h = tanh(err)`), which is also what keeps `y = nrn.learn(residual)` from tainting `y`.
    """
    if isinstance(node, (ast.Name, ast.Attribute)):
        return _err(_base(node), tainted)
    if isinstance(node, ast.Subscript):
        return _carries(node.value, tainted)
    if isinstance(node, ast.BinOp):
        return _carries(node.left, tainted) or _carries(node.right, tainted)
    if isinstance(node, ast.UnaryOp):
        return _carries(node.operand, tainted)
    if isinstance(node, (ast.Tuple, ast.List)):
        return any(_carries(e, tainted) for e in node.elts)
    if isinstance(node, ast.IfExp):
        return _carries(node.body, tainted) or _carries(node.orelse, tainted)
    return False


def signal_sites_in(tree):
    """(lineno, error, weight) for every error x forward-weight product in `tree`.

    PER-FUNCTION LEXICAL SCOPE, IN EXECUTION ORDER (Codex panel, 2026-10-06): taint is not shared between
    functions, a product is judged with the taint in force at ITS statement (a forward product written
    before the transport is not flagged), and a clean reassignment clears it.

    ERROR-TAINT PROPAGATES within a scope (R2's refutation): training/eprop_lm_alif.py carries the signal
    DOWN its layers -- `lsig[l+1] = ... @ wout`, then `up = Ps * lsig[l+1]`, then
    `lsig[l] = up @ model.W_ff[l+1]`. `up` is not error-named. A name bound from a W6 hit or
    DIRECTLY from an error-named / tainted value (`_carries`: names, arithmetic, subscripts, tuples -- never a
    call, which is also why `y = nrn.learn(residual)` in faculties/percept_surprise does not taint `y`) is
    tainted. A tuple unpack carries per destination, a lambda is its own scope, and a clean (annotated)
    reassignment clears the name.
    """
    out = set()

    def _hits(exprs, tainted, found):
        hit = False
        for sub in exprs:
            for a, b in _operand_pairs(sub):
                for e, w in ((_opname(a), _opname(b)), (_opname(b), _opname(a))):
                    if _err(e, tainted) and _is_weight(w) and not _FEEDBACKISH.search(w):
                        found.add((sub.lineno, e, w))
                        hit = True
        return hit

    scopes = [tree] + [
        n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
    ]
    for lam in (
        n for n in ast.walk(tree) if isinstance(n, ast.Lambda)
    ):  # a lambda is a fresh scope
        _hits(ast.walk(lam.body), set(), out)
    for scope in scopes:
        tainted = set()
        for stmt in _scope_stmts(scope):
            exprs = list(_own_exprs(stmt))
            if isinstance(stmt, ast.AugAssign) and isinstance(stmt.op, (ast.Mult, ast.MatMult)):
                # `lsig *= Wout[j]` is the product `lsig * Wout[j]` spelled in place
                exprs.append(ast.copy_location(ast.BinOp(stmt.target, stmt.op, stmt.value), stmt))
            hit = _hits(exprs, tainted, out)
            if (
                not isinstance(stmt, (ast.Assign, ast.AugAssign, ast.AnnAssign))
                or stmt.value is None
            ):
                continue
            targets = stmt.targets if isinstance(stmt, ast.Assign) else [stmt.target]
            snapshot, added, cleared = set(tainted), set(), set()
            for t in targets:
                pairs = [(t, stmt.value)]
                if (
                    isinstance(t, ast.Tuple)
                    and isinstance(stmt.value, (ast.Tuple, ast.List))
                    and len(t.elts) == len(stmt.value.elts)
                ):  # `a, b = err, x`: each destination takes ITS source only
                    pairs = list(zip(t.elts, stmt.value.elts, strict=True))
                for dst, src in pairs:
                    # every destination is judged against the PRE-assignment taint, then all changes apply together
                    own = hit if len(pairs) == 1 else _hits(ast.walk(src), snapshot, set())
                    carry = own or _carries(src, snapshot)
                    for d in dst.elts if isinstance(dst, ast.Tuple) else [dst]:
                        name = _base(d)
                        if carry and name:
                            added.add(name)
                        elif (
                            name and not isinstance(stmt, ast.AugAssign) and isinstance(d, ast.Name)
                        ):
                            cleared.add(name)  # a clean reassignment clears the taint
            tainted -= cleared
            tainted |= added
    return sorted(out)


def scan_signals(brain_modules=None, extra_roots=()):
    """[(where, lineno, error, weight, tier)] -- tier is governed / ungoverned / root."""
    if brain_modules is None:
        from snn_data_lake.gates.dormancy_gate import BRAIN_MODULES

        brain_modules = BRAIN_MODULES
    out = []
    for root, tier in [(_PKG_DIR, None)] + [(r, "root") for r in extra_roots]:
        for dirpath, _dirs, files in os.walk(root):
            if "__pycache__" in dirpath:
                continue
            for f in sorted(files):
                if not f.endswith(".py"):
                    continue
                path = os.path.join(dirpath, f)
                rel = os.path.relpath(path, root).replace(os.sep, ".")[:-3]
                try:
                    with open(path, encoding="utf-8", errors="replace") as fh:
                        tree = ast_cache.parse(fh.read())
                except (OSError, SyntaxError):
                    continue
                t = tier or ("governed" if f"{_PKG}.{rel}" in brain_modules else "ungoverned")
                where = rel if tier is None else f"training/{f}"
                out.extend((where, ln, e, w, t) for ln, e, w in signal_sites_in(tree))
    return sorted(out)


def scan(brain_modules=None):
    """(violations, census, swaps).

    A violation is (module, function, lineno, source, target, governed) -- the array-library
    transpose reaching a weight update. A swap is (module, lineno, weight, detail, governed) -- the
    SAME offence spelled by index order, from `index_swaps_in`. Both are collected in ONE walk of
    the package rather than by a second traversal.
    """
    if brain_modules is None:
        from snn_data_lake.gates.dormancy_gate import BRAIN_MODULES

        brain_modules = BRAIN_MODULES
    violations, census, swaps = [], 0, []
    for dirpath, _dirs, files in os.walk(_PKG_DIR):
        if "__pycache__" in dirpath:
            continue
        for f in sorted(files):
            if not f.endswith(".py"):
                continue
            path = os.path.join(dirpath, f)
            rel = os.path.relpath(path, _PKG_DIR).replace(os.sep, ".")[:-3]
            try:
                with open(path, encoding="utf-8", errors="replace") as fh:
                    tree = ast_cache.parse(fh.read())
            except (OSError, SyntaxError):
                continue
            census += 1
            governed = f"{_PKG}.{rel}" in brain_modules
            for node in ast.walk(tree):
                if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    continue
                for lineno, src, tgt in _findings_in(node):
                    violations.append((rel, node.name, lineno, src, tgt, governed))
            for lineno, name, detail in index_swaps_in(tree):
                swaps.append((rel, lineno, name, detail, governed))
    return violations, census, swaps


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    do_assert = "--assert" in argv
    violations, census, swaps = scan()
    gov_swaps = [s for s in swaps if s[4]]
    ung_swaps = [s for s in swaps if not s[4]]
    exempt = [v for v in violations if claims_transport_exemption(v[0], v[1])]
    gov = [v for v in violations if v[5] and not claims_transport_exemption(v[0], v[1])]
    ungov = [v for v in violations if not v[5] and not claims_transport_exemption(v[0], v[1])]
    stale = stale_exemptions(violations)

    print("=" * 78)
    print("E-PROP TRANSPORT GATE -- a transposed weight may not reach a weight update")
    print("=" * 78)
    print(f"scanned {census} modules under src/{_PKG}/")
    print()
    print("--- GOVERNED TIER (asserted) ---")
    for rel, fn, lineno, src, tgt, _g in gov:
        print(f"  {rel}.{fn}:{lineno}   {src} transposed -> updates {tgt}")
    if not gov:
        print("  (none)")
    print()
    print("--- OUTSIDE THE GOVERNED TIER (reported, not asserted) ---")
    for rel, fn, lineno, src, tgt, _g in ungov:
        print(f"  {rel}.{fn}:{lineno}   {src} transposed -> updates {tgt}")
    if not ungov:
        print("  (none)")
    print()
    print(
        "--- EXEMPT (owner-granted, read from GRADIENT_CLAIM; each must match a real finding) ---"
    )
    for rel, fn, lineno, src, tgt, g in exempt:
        tier = "governed" if g else "ungoverned"
        print(f"  {rel}.{fn}:{lineno}   {src} transposed -> updates {tgt}   [{tier}]")
        print(f"      {resolve_disposition(rel, fn)[1]}")
    if not exempt:
        print("  (none)")
    print()
    if stale:
        print("--- STALE EXEMPT (asserted) ---")
        for k in stale:
            print(f"  {k}   blesses NOTHING -- no finding in the tree matches this key")
        print()
    print("--- INDEX-SWAP TRANSPOSE (the loop spelling; governed half asserted) ---")
    for rel, lineno, name, detail, g in swaps:
        print(f"  {'GOVERNED  ' if g else 'ungoverned'} {rel}:{lineno}   {name}: {detail}")
    if not swaps:
        print("  (none)")
    print()
    root_training = os.path.normpath(os.path.join(_PKG_DIR, "..", "..", "training"))
    sig = scan_signals(extra_roots=[root_training] if os.path.isdir(root_training) else [])
    print("--- W6 SYMMETRIC SPELLING: error x forward weight (REPORT-ONLY, not asserted) ---")
    for where, lineno, e, w, tier in sig:
        print(f"  {tier:10s} {where}:{lineno}   {e} x {w}")
    if not sig:
        print("  (none)")
    print(
        "  W6 governed/ungoverned/root: "
        + "/".join(
            str(sum(1 for s_ in sig if s_[4] == t)) for t in ("governed", "ungoverned", "root")
        )
    )
    print(
        "  W6 taint follows plain aliases and arithmetic (x = err, -err, err * 2, err[:, 0], a, b = err, 1,"
    )
    print("  s += err) in ONE function, in execution order. It does NOT follow calls (tanh/relu),")
    print(
        "  comprehensions (list/dict/set), a walrus, a for-loop target, a starred unpack past the first"
    )
    print("  slot, loop-carried flow, a may-taint cleared on one branch, or a value")
    print(
        "  handed to another function (by design). F.linear(err, W) with W in the non-transposed layout"
    )
    print("  may be a false positive.")
    print(
        "  Name-driven hits are possible too: a lambda parameter or a `with ... as err2` target named like an"
    )
    print("  error fires on the name alone (harmless while W6 is report-only).")
    print(
        "  W6 reads NAMES: a renamed error variable or a neutral weight name is invisible to it, and it"
    )
    print(
        "  also fires on an error carried into an ACTIVATION (the predictive_coding class). It is a floor,"
    )
    print(
        "  not the count, and it must not be promoted to --assert without a weight-update-target test."
    )
    print()
    print(
        f"GOVERNED: {len(gov)}   UNGOVERNED: {len(ungov)}   EXEMPT: {len(exempt)}   "
        f"SWAP gov/ung: {len(gov_swaps)}/{len(ung_swaps)}"
    )
    print()
    # Printed on EVERY run, not buried in the docstring: a gate that reports 0 and does not say what
    # it cannot see gets read as a proof of compliance, which this is not.
    print("  BLIND SPOT, stated so a green is not over-read. The FIRST rule keys on an EXPLICIT")
    print("  transpose, and the transport retired from faculties/mlp_q.py was spelled by")
    print("  SINGLE-ROW INDEXING -- 'w2i = W2[a]' then 'dh = err * w2i[j]' -- with no '.T' and no")
    print("  reversed index PAIR, so neither rule here catches that spelling. The wider rule that")
    print("  would was built, scored 59 findings including mlp_q's own SHIPPED fix, and was")
    print("  rejected -- see this module's docstring.")
    print()
    print("  WHAT THE SECOND RULE CLOSED, 2026-08-15: an explicit transpose is an ARRAY-LIBRARY")
    print("  spelling, and reasoning/eprop.py hand-rolls reverse-mode BPTT in pure math/random")
    print("  loops with NO numpy and NO '.T' anywhere. That file was invisible to this walk")
    print("  entirely -- not a finding, not a census entry. INDEX-SWAP now sees it. It is not a")
    print("  violation (Net.grad_bptt is the independent gradient the invariant's own cosine")
    print("  clause REQUIRES) and it is ungoverned, so it REPORTS; but a module hand-rolling")
    print("  backprop in loops no longer passes this gate silently on the day it is promoted.")
    print()
    print("--- RUST: native/ (ALL governed, asserted) ---")
    try:
        rust_status, rust_found = scan_rust()
        rust_down = None
    except rust_facts.RustFactsUnavailable as exc:
        rust_status, rust_found, rust_down = "native/ UNAVAILABLE", [], exc
    print(f"  {rust_status}")
    for rel, ln, fn, rule, detail in rust_found:
        print(f"  {rel}:{ln}   {fn}  [{rule}] {detail}")
    if rust_down:
        print(f"  RustFactsUnavailable: {rust_down}")
    print(f"  RUST findings: {len(rust_found)}")
    print("  RUST BLIND SPOTS: " + "; ".join(_RUST_BLIND))
    print("  rust_facts BLIND SPOTS: " + "; ".join(rust_facts.BLIND_SPOTS))
    print("  tools/rsfacts is gate tooling, out of scope for brain rules (named, not scanned).")
    print()
    failed = bool(gov) or bool(stale) or bool(gov_swaps) or bool(rust_found) or bool(rust_down)
    if gov:
        print("gate FAIL: weight transport on a governed module")
    elif gov_swaps:
        print("gate FAIL: index-swap weight transport on a governed module")
    elif rust_found:
        print("gate FAIL: Rust weight transport in native/")
    elif rust_down:
        print(
            "gate FAIL: the Rust half could not run (RustFactsUnavailable) -- a red, never a skip"
        )
    elif stale:
        # A stale row is a failure in its own right, not a nit. An allowlist entry that matches
        # nothing reads as coverage of a risk nobody is carrying, and it is how an exemption
        # outlives the decision that justified it.
        print("gate FAIL: a declared exemption blesses nothing -- re-derive it or delete it")
    else:
        print("gate OK")
    return 1 if (do_assert and failed) else 0


# ---------------------------------------------------------------------------------------------
# Self-check. The gate lands GREEN, which is normally the shape that makes a gate untrustworthy --
# `POLICIES.md`'s rule for exactly this case is *"if a gate lands green, ship the reconstruction of
# the defect it was built for"*, as `tools/red_reachability.py` does with the pre-fix
# consciousness_probe (RETIRED at T081, 2026-09-16). So the reds below are the tree's OWN adjudicated history, reconstructed.
# ---------------------------------------------------------------------------------------------
_CASES = (
    (
        "jepa PRE-FIX -- Wz^T gp into the predictor's own gradient (closed 2026-08-04)",
        "class J:\n"
        "    def _feedback_gz(self, gp):\n"
        "        gz = gp + self.Wz.T @ gp\n"
        "        self.Wp = self.Wp - self.lr * gz\n",
        True,
    ),
    (
        "the same, spelled .t() -- an import style may not evade a rule",
        "class J:\n"
        "    def step(self, gp):\n"
        "        self.Wp = self.Wp - self.lr * (self.Wz.t() @ gp)\n",
        True,
    ),
    (
        "predictive_coding LIVE -- w1.T feeds an ACTIVATION, adjudicated NOT a violation",
        "class P:\n"
        "    def infer_step(self, s_e0, s_e1, lr):\n"
        "        g1 = self.w1.T @ s_e0\n"
        "        self.r1 = self.r1 + lr * (g1 - s_e1)\n",
        False,
    ),
    (
        "predictive_coding's weight rule -- local Hebbian outer product, no transpose in it",
        "class P:\n"
        "    def learn_step(self, lr_w):\n"
        "        self.w1 += lr_w * outer(self.cum_e0 / self.n_steps, self.r1)\n",
        False,
    ),
    (
        "a forward matmul through a transposed weight -- reads, never updates",
        "class F:\n    def forward(self, x):\n        return x @ self.W_in.T\n",
        False,
    ),
    (
        "transposing an INPUT, not a weight",
        "class F:\n    def fit(self, x):\n        self.W = self.W + self.lr * (x.T @ x)\n",
        False,
    ),
)

#: The disclosed miss, kept as a CASE rather than as prose so it is re-run rather than remembered.
#: Deliberately NOT asserted: pinning it would forbid the improvement that fixes it. It is printed.
_BLIND = (
    "mlp_q PRE-FIX -- transposed by INDEXING, no '.T' in the source",
    "class M:\n"
    "    def update(self, err, a, h):\n"
    "        w2i = self.W2[a]\n"
    "        dh = [err * w2i[j] for j in range(len(h))]\n"
    "        self.W1[0][0] += self.lr * dh[0]\n",
)


def _fires(source):
    return any(
        _findings_in(fn)
        for fn in ast.walk(ast.parse(source))
        if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef))
    )


# The Rust half's check: planted and fixed trees, then the live one, all through `scan_rust`.
# distinct-from: gates/doc_budget_gate.py, substrate/binlog.py, substrate/home.py -- read by
#   title: a different gate's own `_selfcheck`, a file-changed flag and a sidecar-writer census;
#   none builds or scans a Rust tree.
def _check_rust_half():
    counts, fold, fold3, fold4, fold5 = {}, {}, {}, {}, {}
    for into, kwargs in (
        (counts, {}),
        (fold, {"fold": 1}),
        (fold3, {"fold": 3}),
        (fold4, {"fold": 4}),
        (fold5, {"fold": 5}),
    ):
        for name, planted in (("planted", True), ("fixed", False)):
            with tempfile.TemporaryDirectory() as d:
                for rel, text in _rust_fixture(planted, **kwargs).items():
                    path = os.path.join(d, "native", *rel.split("/"))
                    os.makedirs(os.path.dirname(path), exist_ok=True)
                    with open(path, "w", encoding="utf-8") as fh:
                        fh.write(text)
                subprocess.run(["git", "init", "-q", d], check=True)
                into[name] = [f[3] for f in scan_rust(d)[1]]
    assert sorted(counts["planted"]) == ["T1", "T2"], (
        f"the Rust RED must give exactly [T1, T2] through scan_rust, got {counts['planted']}"
    )
    assert not counts["fixed"], f"the Rust GREEN twin must give 0, got {counts['fixed']}"
    assert fold["planted"] == ["T1", "T1", "T1"], (
        f"the fold-1 Rust RED must give exactly [T1, T1, T1] through scan_rust, got {fold['planted']}"
    )
    assert not fold["fixed"], f"the fold-1 Rust GREEN twin must give 0, got {fold['fixed']}"
    assert fold3["planted"] == ["T1"] * 5, (
        f"the fold-3 Rust RED must give exactly 5 T1 through scan_rust, got {fold3['planted']}"
    )
    assert not fold3["fixed"], f"the fold-3 Rust GREEN twin must give 0, got {fold3['fixed']}"
    assert fold4["planted"] == ["T1"] * 3, (
        f"the fold-4 Rust RED must give exactly 3 T1 through scan_rust, got {fold4['planted']}"
    )
    assert not fold4["fixed"], f"the fold-4 Rust GREEN twin must give 0, got {fold4['fixed']}"
    assert fold5["planted"] == ["T1"] * 8, (
        f"the fold-5 Rust RED must give exactly 8 T1 through scan_rust, got {fold5['planted']}"
    )
    assert not fold5["fixed"], f"the fold-5 Rust GREEN twin must give 0, got {fold5['fixed']}"
    status, live = scan_rust()
    assert not live, f"governed Rust weight transport in native/: {live}"
    print(f"  RED    Rust {counts['planted']}; green twin {len(counts['fixed'])}; live: {status}")
    print(f"  RED    Rust fold-1 {fold['planted']}; green twin {len(fold['fixed'])}")
    print(f"  RED    Rust fold-3 {fold3['planted']}; green twin {len(fold3['fixed'])}")
    print(f"  RED    Rust fold-4 {fold4['planted']}; green twin {len(fold4['fixed'])}")
    print(f"  RED    Rust fold-5 {fold5['planted']}; green twin {len(fold5['fixed'])}")


def _selfcheck():
    print("E-PROP TRANSPORT GATE self-check")
    for label, source, should_fire in _CASES:
        got = _fires(source)
        assert got == should_fire, (
            f"{label}: expected {'a finding' if should_fire else 'no finding'}, got the opposite. "
            "These cases are this tree's own adjudicated history -- if one flips, either the rule "
            "changed or an adjudication did, and both need POLICIES.md updated in the same commit"
        )
        print(f"  {'RED  ' if should_fire else 'green'}  {label}")

    blind_label, blind_source = _BLIND
    still_blind = not _fires(blind_source)
    print(f"  {'BLIND' if still_blind else 'FIXED'}  {blind_label}")
    if not still_blind:
        print("    ^ this now FIRES. The docstring and main()'s printed disclosure both say it")
        print("      does NOT -- update them in this commit, then delete this branch.")

    # INDEX-SWAP, proven both ways on constructed sources -- the rule ships with the reconstruction
    # of the defect it was built for, and with the false positive an earlier draft produced.
    _swap_red = (
        "class N:\n"
        "    def apply(self, d, lr):\n"
        "        self.Wrec[j][k] -= lr * d[j][k]\n"
        "    def back(self, dv):\n"
        "        s = self.Wrec[k][j] * dv[k]\n"
        "        return s\n"
    )
    _swap_green = (  # reservoir/neural_sampling.py's symmetry VALIDATOR, reconstructed
        "def check(weights, n):\n"
        "    for i in range(n):\n"
        "        for j in range(i + 1, n):\n"
        "            if weights[i][j] != weights[j][i]:\n"
        "                raise ValueError('weights must be symmetric')\n"
    )
    assert index_swaps_in(ast.parse(_swap_red)), (
        "the INDEX-SWAP red did not fire: a weight written [j][k] and read [k][j] is the loop "
        "spelling of a transpose, and it is the whole reason this rule exists"
    )
    print("  RED    a weight written [j][k] and read [k][j] -- the loop-spelled transpose")
    assert not index_swaps_in(ast.parse(_swap_green)), (
        "the INDEX-SWAP rule fired on a SYMMETRY VALIDATOR. Comparing both orders to ENFORCE "
        "W[i][j] == W[j][i] is a modelling requirement, not transport; an earlier draft keyed on "
        "'both orders appear' and scored this as a false positive"
    )
    print("  green  a symmetry validator comparing both orders -- enforces, never transports")

    # W6, proven both ways on constructed sources, then on the KNOWN POSITIVE in the real tree.
    for label, src, red in (
        (
            "symmetric `err @ W_out`",
            """def f(err, net):
    return err @ net.W_out
""",
            True,
        ),
        (
            "symmetric `err @ w.T`",
            """def f(err, w):
    return err @ w.T
""",
            True,
        ),
        (
            "scalar `Wout[j] * err[t]`",
            """def f(self, err, j, t):
    return self.Wout[j] * err[t]
""",
            True,
        ),
        (
            "fixed random feedback `delta @ B.T`",
            """def f(delta, B):
    return delta @ B.T
""",
            False,
        ),
        (
            "a forward matmul `x @ W.T`",
            """def f(x, W):
    return x @ W.T
""",
            False,
        ),
    ):
        assert bool(signal_sites_in(ast.parse(src))) == red, f"W6 case flipped: {label}"
        print(f"  {'RED  ' if red else 'green'}  W6 {label}")
    for label, src in (
        (
            "a renamed error variable `e2 @ W_out`",
            """def f(e2, W_out):
    return e2 @ W_out
""",
        ),
        (
            "a neutral weight name `err @ M`",
            """def f(err, M):
    return err @ M
""",
        ),
        (
            "error through a call `h = tanh(err); h @ W_out`",
            """def f(err, W_out):
    h = tanh(err)
    return h @ W_out
""",
        ),
        (
            "a walrus `(h := err) @ W_out`",
            """def f(err, W_out):
    return (h := err) @ W_out
""",
        ),
        (
            "a conditional reassignment `x = err; if c: x = 0; x @ W_out` (a clean branch clears the may-taint)",
            """def f(err, W_out, c):
    x = err
    if c:
        x = 0
    return x @ W_out
""",
        ),
        (
            "a cross-function chain `h = a(err); h @ W_out` (taint stays inside one function, by design)",
            """def a(e):
    return e


def f(err, W_out):
    h = a(err)
    return h @ W_out
""",
        ),
        (
            "a sink in another function `lin(err, W)` whose body is `x @ W_out` (by design)",
            """def lin(x, W_out):
    return x @ W_out


def f(err, W_out):
    return lin(err, W_out)
""",
        ),
        (
            "error through a comprehension `h = [e * 2 for e in err]; h @ W_out`",
            """def f(err, W_out):
    h = [e * 2 for e in err]
    return h @ W_out
""",
        ),
        (
            "a for-loop target `for e in errs: e @ W_out`",
            """def f(errs, W_out):
    for e in errs:
        r = e @ W_out
    return r
""",
        ),
        (
            "a for-loop tuple target `for a, b in zip(err, xs): a @ W_out`",
            """def f(err, xs, W_out):
    for a, b in zip(err, xs):
        r = a @ W_out
    return r
""",
        ),
        (
            "a starred unpack past the first slot `a, *b = 1, err, 2; b @ W_out`",
            """def f(err, W_out):
    a, *b = 1, err, 2
    return b @ W_out
""",
        ),
        (
            "a dict comprehension `{k: v for k, v in err.items()}; @ W_out`",
            """def f(err, W_out):
    h = {k: v for k, v in err.items()}
    return h @ W_out
""",
        ),
        (
            "a set comprehension `{e for e in err}; @ W_out`",
            """def f(err, W_out):
    h = {e for e in err}
    return h @ W_out
""",
        ),
    ):
        still = not signal_sites_in(ast.parse(src))
        print(f"  {'BLIND ' if still else 'FIXED'}  W6 {label} -- disclosed, not asserted")
    for label, src in (
        (
            "layer chain `up = P * lsig; lsig[0] = up @ W_ff[1]`",
            """def f(err, wout, W_ff, P):
    lsig = [0, 0]
    lsig[1] = err @ wout
    up = P * lsig[1]
    lsig[0] = up @ W_ff[1]
""",
        ),
        (
            "`F.linear(err, W_out.t())`",
            """def f(err, W_out):
    return F.linear(err, W_out.t())
""",
        ),
    ):
        assert len(signal_sites_in(ast.parse(src))) >= (2 if "chain" in label else 1), (
            f"W6 case flipped: {label}"
        )
        print(f"  RED    W6 {label}")
    for label, src, n_expected in (
        (
            "method receiver `err.matmul(W_out)`",
            """def f(err, W_out):
    return err.matmul(W_out)
""",
            1,
        ),
        (
            "method receiver `err.mm(W_out)`",
            """def f(err, W_out):
    return err.mm(W_out)
""",
            1,
        ),
        (
            "method receiver `err.dot(Wout)`",
            """def f(err, Wout):
    return err.dot(Wout)
""",
            1,
        ),
        (
            "keyword operands `torch.matmul(input=err, other=W_out)`",
            """def f(err, W_out):
    return torch.matmul(input=err, other=W_out)
""",
            1,
        ),
        (
            "keyword operands `F.linear(input=err, weight=W_out)`",
            """def f(err, W_out):
    return F.linear(input=err, weight=W_out)
""",
            1,
        ),
        (
            "functional transpose `err @ torch.transpose(W_out, 0, 1)`",
            """def f(err, W_out):
    return err @ torch.transpose(W_out, 0, 1)
""",
            1,
        ),
        (
            "taint stays inside one function: exactly 1 site, the forward product elsewhere is clean",
            """def back(err, W_out):
    x = err @ W_out
    return x


def fwd(x, W):
    return x @ W.T
""",
            1,
        ),
        (
            "taint is in execution order: exactly 1 site, the product BEFORE the transport is clean",
            """def f(x, err, W, W_out):
    h = x
    before = h @ W
    h = err @ W_out
    return before, h
""",
            1,
        ),
        (
            "a clean reassignment clears the taint: exactly 1 site",
            """def f(x, err, W, W_out):
    h = err @ W_out
    h = x
    return h @ W
""",
            1,
        ),
        (
            "alias `x = err; x @ W_out`",
            """def f(err, W_out):
    x = err
    return x @ W_out
""",
            1,
        ),
        (
            "alias chain `x = err; y = x; y @ W_out`",
            """def f(err, W_out):
    x = err
    y = x
    return y @ W_out
""",
            1,
        ),
        (
            "scaled `x = err * 2; x @ W_out`",
            """def f(err, W_out):
    x = err * 2
    return x @ W_out
""",
            1,
        ),
        (
            "negated `x = -err; x @ W_out`",
            """def f(err, W_out):
    x = -err
    return x @ W_out
""",
            1,
        ),
        (
            "sliced `x = err[:, 0]; x @ W_out`",
            """def f(err, W_out):
    x = err[:, 0]
    return x @ W_out
""",
            1,
        ),
        (
            "annotated `x: int = err; x @ W_out`",
            """def f(err, W_out):
    x: int = err
    return x @ W_out
""",
            1,
        ),
        (
            "aug-assign `s = 0; s += err; s @ W_out`",
            """def f(err, W_out):
    s = 0
    s += err
    return s @ W_out
""",
            1,
        ),
        (
            "a tuple unpack carries per destination: `a, b = err, x; b @ W.T` is clean",
            """def f(err, x, W):
    a, b = err, x
    return b @ W.T
""",
            0,
        ),
        (
            "a tuple unpack still carries its own destination: `a, b = err, x; a @ W_out`",
            """def f(err, x, W_out):
    a, b = err, x
    return a @ W_out
""",
            1,
        ),
        (
            "a call is not followed: `x = err; h = reset(x); h @ W.T` is clean",
            """def f(err, W):
    x = err
    h = reset(x)
    return h @ W.T
""",
            0,
        ),
        (
            "a lambda is its own scope: `x = err; lambda x: x @ W.T` is clean",
            """def f(err, W):
    x = err
    h = lambda x: x @ W.T
    return h
""",
            0,
        ),
        (
            "a clean ANNOTATED reassignment clears: `h = err; h: object = x; h @ W.T`",
            """def f(err, x, W):
    h = err
    h: object = x
    return h @ W.T
""",
            0,
        ),
        (
            "a tuple unpack reads the PRE-assignment taint: `a = err; a, b = x, a; b @ W` carries a into b",
            """def f(err, x, W):
    a = err
    a, b = x, a
    return b @ W
""",
            1,
        ),
        (
            "a product in one destination's source does not taint its sibling: `a, b = err @ W_out, x; b @ W.T`",
            """def f(err, x, W_out, W):
    a, b = err @ W_out, x
    return b @ W.T
""",
            1,
        ),
        (
            "an augmented product `lsig = err; lsig *= Wout[j]`",
            """def f(err, Wout, j):
    lsig = err
    lsig *= Wout[j]
    return lsig
""",
            1,
        ),
        (
            "tuple unpack `a, b = err, 1; a @ W_out`",
            """def f(err, W_out):
    a, b = err, 1
    return a @ W_out
""",
            1,
        ),
    ):
        got = len(signal_sites_in(ast.parse(src)))
        assert got == n_expected, (
            f"W6 scoping/spelling case flipped ({got} != {n_expected}): {label}"
        )
        print(f"  {'RED  ' if n_expected else 'green'}  W6 {label}")
    _loop = """def f(err, W_out, Wrec, T):
    for t in range(T):
        s = err @ W_out
        dv = dv_prev * Wrec
        dv_prev = s
"""
    print(
        "  BLIND   W6 a LOOP-CARRIED taint (the value is tainted only on the NEXT iteration) -- disclosed, "
        + (
            "not asserted"
            if len(signal_sites_in(ast.parse(_loop))) == 1
            else "FIXED: update the caveat"
        )
    )
    # THE CALIBRATION IS A FROZEN RECONSTRUCTION, never the live kernel: the day the owner-approved
    # conversion replaces `err @ self.W_out` with a fixed feedback matrix, a self-check that demanded the live
    # hit would red `--assert` for the very change the rule exists to ask for (Codex panel, 2026-10-06).
    _kernel = """class _TinyNet:
    def eprop_grads(self, err, step):
        lsig = err @ self.W_out  # broadcast learning signal
        return lsig
"""
    assert signal_sites_in(ast.parse(_kernel)), (
        "W6 did not fire on the frozen reconstruction of eprop_kernel's `err @ self.W_out`"
    )
    print("  RED    W6 fires on a frozen reconstruction of eprop_kernel's symmetric spelling")
    # THE SCANNER, calibrated on its own known-positive FIXTURE (independent of the live kernel): a stub
    # scan_signals returning [] must fail here, not just a stub detector.
    with tempfile.TemporaryDirectory() as fx:
        with open(os.path.join(fx, "fixture_learner.py"), "w", encoding="utf-8") as fh:
            fh.write("""def f(err, net):
    return err @ net.W_out
""")
        found = scan_signals(extra_roots=[fx])
    assert any(w == "training/fixture_learner.py" and t == "root" for w, _l, _e, _w, t in found), (
        "scan_signals did not report the planted fixture learner -- the scanner is uncalibrated"
    )
    print(
        "  RED    W6 scan_signals finds a planted fixture learner (the scanner itself, not the detector)"
    )
    sig = scan_signals()
    assert sig == sorted(sig), (
        "W6 findings must be globally sorted (filesystem order is not an ordering)"
    )
    k = sum(1 for s_ in sig if s_[0] == "plasticity.eprop_kernel")
    print(
        f"  report W6 live tree (a FLOOR): {len(sig)} package site(s), {k} in plasticity/eprop_kernel.py "
        "(0 there is the expected state AFTER the 17a conversion, not a failure)"
    )

    violations, census, _swaps = scan()

    # The EXEMPT allowlist, proven BOTH ways. An exemption nobody can see fail is the shape this
    # gate exists to refuse, so its red is constructed here rather than asserted into existence.
    assert not stale_exemptions(violations), (
        f"declared exemptions blessing nothing: {stale_exemptions(violations)} -- each must match a "
        "real finding, or it is coverage of a risk nobody is carrying"
    )
    n_claimed = sum(1 for v in violations if claims_transport_exemption(v[0], v[1]))
    print(
        f"  green  registry exemptions: {n_claimed} entry(ies), every one still matching a "
        "real finding"
    )

    try:
        planted = stale_exemptions(
            violations, extra={"nonexistent.module.function": "a row that blesses nothing"}
        )
        assert planted == ["nonexistent.module.function"], (
            f"the STALE-EXEMPT red did not fire: expected the planted key, got {planted}. An "
            "allowlist whose staleness check cannot fire is an allowlist that never expires"
        )
    finally:
        pass
    print("  RED    a planted exemption matching no finding -- staleness check fires")

    gov = [v for v in violations if v[5] and not claims_transport_exemption(v[0], v[1])]
    assert not gov, f"governed weight-transport findings: {gov}"
    _check_rust_half()
    print(f"self-check OK: {len(_CASES)} constructed cases, {census} modules scanned, 0 governed")


if __name__ == "__main__":
    if "--selfcheck" in sys.argv:
        _selfcheck()
        raise SystemExit(0)
    rc = main()
    _selfcheck()
    raise SystemExit(rc)
