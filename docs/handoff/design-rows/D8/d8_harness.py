"""D8 harness (lanes/tickets/DESIGN-ROWS-1106/D8, PREREG + A1-A5): the arms, the matched lesion, the
R1/R2 checks and the MoE PORT, over a grown-unit rate matrix S (N, L).

Ticket-folder code, not src: it builds arms from `NGSNN`'s own solver and scoring (no second readout),
and it is what T2/T3/T4/T12 exercise. No SHD row and no brain run here (T12 is planted, A5).

Arms at equal synapses (prefix section 2): with L_k = k*floor(L/k) units, the voting arm is k*m cells of
fan-in L_k/k (k disjoint head blocks, unit i -> head i % k), the k=1 arm is m cells of fan-in L_k. Both
carry L_k*m synapses. The MoE port (A2 C2, A3 B1/C1, A4 item 3) uses the same blocks as its clusters.
"""

import math

import torch

from snn_data_lake.growth.ng_snn import NGSNN
from snn_data_lake.readout.snn_moe_classifier import ROUTE_TEMP  # inherited (A4 m: CHOSEN, disclosed)


class SynapseMismatch(AssertionError):
    """T2: the arms do not carry the same synapse count."""


class LesionNoOp(AssertionError):
    """R2 / T4: a lesion that zeroes the wrong number of synapses or changes no score."""


# ---- arms --------------------------------------------------------------------------------------
def groups_of(head, k):
    """The fan-in index list of each cell group: one per head (voting), in head order."""
    return [torch.nonzero(head == h).flatten() for h in range(k)]


def synapse_count(groups, m):
    """Synapses of an arm whose cell groups have these fan-ins (each group = m cells)."""
    return sum(int(g.numel()) * int(m) for g in groups)


def assert_equal_synapses(counts):
    """T2: every arm carries the same number of synapses, else SynapseMismatch."""
    vals = sorted(set(int(v) for v in counts.values()))
    if len(vals) != 1:
        raise SynapseMismatch(f"unequal synapses across arms: {counts}")
    return vals[0]


def build_arms(model, S_tr, Y_tr, k):
    """The three readouts on the same units: vote (per-head solves), k1 (one joint solve on the L_k used
    units), tied (R1: the k1 solve sliced into heads -- voting in form, joint in learning)."""
    L = int(S_tr.shape[1])
    head = NGSNN.heads(L, k)
    used = head >= 0
    vote = model._solve_heads(S_tr, Y_tr, k)
    k1 = torch.zeros_like(vote)
    k1[used] = model._solve_beta(S_tr[:, used], Y_tr)
    tied = k1.clone()
    counts = {
        "vote": synapse_count(groups_of(head, k), Y_tr.shape[1]),
        "k1": synapse_count([torch.nonzero(used).flatten()], Y_tr.shape[1]),
        "tied": synapse_count(groups_of(head, k), Y_tr.shape[1]),
    }
    assert_equal_synapses(counts)
    return {"head": head, "vote": vote, "k1": k1, "tied": tied, "synapses": counts}


# ---- lesions ----------------------------------------------------------------------------------
def lesion_draw(gen, k, m):
    """One matched-lesion draw: the head h*_c removed for each class c (uniform, from `gen`)."""
    return torch.randint(0, k, (m,), generator=gen)


def lesion_removed(k, m, h_star):
    """Voting arm: remove cell (h*_c, c) for every class -> (k, m) bool mask (one cell per class)."""
    removed = torch.zeros(k, m, dtype=torch.bool)
    removed[h_star, torch.arange(m)] = True
    return removed


def lesion_synapses(beta, head, h_star):
    """k=1 (and tied) arm: zero the SAME synapses -- block U_{h*_c} onto class c's cell. Returns
    (lesioned beta, the number of synapses targeted)."""
    out = beta.clone()
    n = 0
    for c, h in enumerate(h_star.tolist()):
        idx = torch.nonzero(head == h).flatten()
        out[idx, c] = 0.0
        n += int(idx.numel())
    return out, n


def check_lesion(S, beta_before, beta_after, n_targeted, expected):
    """R2: the lesion must target exactly `expected` synapses (L_k/k * m) and change >= 1 row's scores."""
    if int(n_targeted) != int(expected):
        raise LesionNoOp(f"lesion targeted {n_targeted} synapses, expected {expected}")
    if torch.equal(S @ beta_before, S @ beta_after):
        raise LesionNoOp("lesion changed no score on any row (silent units or a no-op mask)")


# ---- scoring ----------------------------------------------------------------------------------
def linear_block_scores(S, beta, head, k):
    """ONE block-sum routine for every linear arm (R1): sum_h S[:, U_h] @ beta[U_h], in head order."""
    out = torch.zeros(S.shape[0], beta.shape[1], dtype=S.dtype)
    for g in groups_of(head, k):
        out = out + S[:, g] @ beta[g]
    return out


def decide_from_scores(model, S, scores, head):
    """argmax, with `decide`'s abstain-to-prior on rows where no used unit fires."""
    pred = scores.argmax(dim=1)
    silent = S[:, head >= 0].abs().sum(dim=1) == 0
    if model.prior_class_ is not None:
        pred = torch.where(silent, torch.full_like(pred, int(model.prior_class_)), pred)
    return pred


def accuracy(pred, y):
    return float((pred == y).float().mean().item())


def correct(pred, y):
    return (pred == y).float()


def matched_D(model, S, y, arms, k, draws, seed, mode="soft"):
    """The primary statistic for one seed: D = mean drop(k1) - mean drop(vote) over `draws` matched
    lesions (the same h* draws for both arms). mode "soft": vote by the soft vote with the cell REMOVED
    (A1), k1 by its linear score with the synapses zeroed. mode "linear": both arms by the ONE
    block-sum routine (A2 attribution / R1). `arms["vote_key"]` picks which beta is the voting arm."""
    head, m = arms["head"], int(arms["k1"].shape[1])
    vkey = arms.get("vote_key", "vote")
    vb, k1b = arms[vkey], arms["k1"]
    gen = torch.Generator().manual_seed(int(seed))
    if mode == "soft":
        v0 = model._decide_with(S, vb, k)
    else:
        v0 = decide_from_scores(model, S, linear_block_scores(S, vb, head, k), head)
    k0 = decide_from_scores(model, S, linear_block_scores(S, k1b, head, k), head)
    acc_v0, acc_k0 = accuracy(v0, y), accuracy(k0, y)
    expected = (int((head >= 0).sum()) // k) * m
    dv, dk = [], []
    for _ in range(int(draws)):
        h_star = lesion_draw(gen, k, m)
        k1_les, n = lesion_synapses(k1b, head, h_star)
        check_lesion(S, k1b, k1_les, n, expected)
        if mode == "soft":
            v1 = model._decide_with(S, vb, k, removed=lesion_removed(k, m, h_star))
        else:
            v_les, _ = lesion_synapses(vb, head, h_star)
            v1 = decide_from_scores(model, S, linear_block_scores(S, v_les, head, k), head)
        kk = decide_from_scores(model, S, linear_block_scores(S, k1_les, head, k), head)
        dv.append(acc_v0 - accuracy(v1, y))
        dk.append(acc_k0 - accuracy(kk, y))
    drop_v, drop_k = sum(dv) / len(dv), sum(dk) / len(dk)
    return {
        "intact_vote": acc_v0,
        "intact_k1": acc_k0,
        "drop_vote": drop_v,
        "drop_k1": drop_k,
        "D": drop_k - drop_v,
    }


# ---- the MoE PORT (A2 C2; A3 B1/C1; A4 items 3-4) -----------------------------------------------
def moe_gates(S, head, k, top_k, bias=None):
    """Gate per row: softmax over the top_k experts of score_h = mean rate of U_h / ROUTE_TEMP + bias_h
    (the module's top-k softmax, :189-196). Non-selected experts gate 0. The load-balance bias is INERT in
    the primary port (top_k = k: every expert is hit every step, A4 item 3), so it is zero here."""
    groups = groups_of(head, k)
    score = torch.stack([S[:, g].mean(dim=1) for g in groups], dim=1) / max(ROUTE_TEMP, 0.01)
    if bias is not None:
        score = score + bias
    top = torch.topk(score, int(top_k), dim=1).indices
    mask = torch.zeros_like(score, dtype=torch.bool).scatter_(1, top, True)
    z = torch.where(mask, score, torch.full_like(score, -math.inf))
    return torch.softmax(z, dim=1)  # (N, k)


def moe_features(S, head, k, gates):
    """Gate-weighted block features [g_1*S[:,U_1] | ... | g_k*S[:,U_k]] laid back on the unit axis."""
    out = torch.zeros_like(S)
    for h, g in enumerate(groups_of(head, k)):
        out[:, g] = gates[:, h : h + 1] * S[:, g]
    return out


def moe_fit(model, S_tr, Y_tr, head, k, top_k):
    """The refit: ONE joint `_solve_beta` (ridge on one-hot) over the gated block features -- the same
    solver the other arms use, NOT the module's softmax-CE fixed point (A3 C1, disclosed)."""
    used = head >= 0
    G = moe_features(S_tr, head, k, moe_gates(S_tr, head, k, top_k))
    beta = torch.zeros(S_tr.shape[1], Y_tr.shape[1], dtype=S_tr.dtype)
    beta[used] = model._solve_beta(G[:, used], Y_tr)
    return beta


def moe_scores(S, beta, head, k, top_k, h_star=None, renorm=False):
    """combined = sum_h g_h * (S[:,U_h] @ beta[U_h]) (sum combination, :219-222). A lesion DROPS expert
    h*_c's class-c term (A3 B1); `renorm` re-normalizes class c's surviving gates (secondary)."""
    gates = moe_gates(S, head, k, top_k)
    terms = [S[:, g] @ beta[g] for g in groups_of(head, k)]  # each (N, m)
    m = beta.shape[1]
    out = torch.zeros(S.shape[0], m, dtype=S.dtype)
    for c in range(m):
        gc = gates.clone()
        if h_star is not None:
            gc[:, int(h_star[c])] = 0.0
            if renorm:
                gc = gc / gc.sum(dim=1, keepdim=True).clamp_min(1e-12)
        for h in range(k):
            out[:, c] = out[:, c] + gc[:, h] * terms[h][:, c]
    return out


def moe_matched_D(model, S, y, beta_moe, arms, k, top_k, draws, seed, renorm=False):
    """D for the MoE arm against the same k1 arm and the same h* draws as `matched_D`."""
    head, m, k1b = arms["head"], int(arms["k1"].shape[1]), arms["k1"]
    gen = torch.Generator().manual_seed(int(seed))
    m0 = decide_from_scores(model, S, moe_scores(S, beta_moe, head, k, top_k), head)
    k0 = decide_from_scores(model, S, linear_block_scores(S, k1b, head, k), head)
    acc_m0, acc_k0 = accuracy(m0, y), accuracy(k0, y)
    dm, dk = [], []
    for _ in range(int(draws)):
        h_star = lesion_draw(gen, k, m)
        k1_les, _ = lesion_synapses(k1b, head, h_star)
        mm = decide_from_scores(
            model, S, moe_scores(S, beta_moe, head, k, top_k, h_star, renorm), head
        )
        kk = decide_from_scores(model, S, linear_block_scores(S, k1_les, head, k), head)
        dm.append(acc_m0 - accuracy(mm, y))
        dk.append(acc_k0 - accuracy(kk, y))
    drop_m, drop_k = sum(dm) / len(dm), sum(dk) / len(dk)
    return {"intact_moe": acc_m0, "intact_k1": acc_k0, "drop_moe": drop_m, "D": drop_k - drop_m}


# ---- planted streams (T12; A5: 8 seeds 0-7, synthetic rates only) --------------------------------
def _interleave(blocks):
    """Lay k blocks of u units each onto the unit axis so that unit i belongs to head i % k."""
    k, (n, u) = len(blocks), blocks[0].shape
    S = torch.zeros(n, k * u)
    for h, B in enumerate(blocks):
        S[:, h::k] = B
    return S


def stream_block_specialized(seed, n, k=4, noise=0.03):
    """T12(i), the must-adopt stream. Block h owns classes {2h, 2h+1}; on a row ONE block is active
    (baseline 0.5 on its units) and its class is A XOR B of two binary features (units [A,A,B,B] at
    +0.5); the other blocks show DECOY features at baseline 0. XOR is not linearly separable within a
    block, so neither a joint linear readout nor a per-head linear vote can solve it; the block's mean
    rate (the router's input) moves with A+B, so gated features carry the A*B product a router can use."""
    g = torch.Generator().manual_seed(int(seed))
    act = torch.randint(0, k, (n,), generator=g)
    blocks = []
    y = torch.zeros(n, dtype=torch.long)
    for h in range(k):
        A = torch.randint(0, 2, (n,), generator=g).float()
        B = torch.randint(0, 2, (n,), generator=g).float()
        on = (act == h).float()
        units = torch.stack([A, A, B, B], dim=1) * 0.5 + on.unsqueeze(1) * 0.5
        units = (units + noise * torch.randn(n, 4, generator=g)).clamp(0, 1)
        blocks.append(units)
        xor = (A != B).long()
        y = torch.where(act == h, 2 * h + xor, y)
    return _interleave(blocks), y, k, 2 * k


def stream_redundant(seed, n, k=4, m=4, clean=0.05, noisy=0.6):
    """T12(ii), the must-NOT-adopt stream. Every block carries every class (a one-hot code on its m
    units); block 0 is clean, the others noisy -- a joint solve leans on block 0, independent heads
    each stay competent, so the redundancy is one voting can keep and a jointly-solved router cannot."""
    g = torch.Generator().manual_seed(int(seed))
    y = torch.randint(0, m, (n,), generator=g)
    onehot = torch.nn.functional.one_hot(y, m).float() * 0.8 + 0.1
    blocks = []
    for h in range(k):
        sd = clean if h == 0 else noisy
        blocks.append((onehot + sd * torch.randn(n, m, generator=g)).clamp(0, 1))
    return _interleave(blocks), y, k, m


def solver_model(y_tr, m):
    """An unfitted NGSNN used only for its solver/scoring, with `decide`'s prior from the train labels."""
    model = NGSNN(device="cpu", seed=0)
    yl = y_tr.tolist()
    model.prior_class_ = max(set(yl), key=yl.count)
    model.m = int(m)
    return model


def t12_seed(seed, kind, n=400, draws=32):
    """One planted seed: intact accuracies of k1 / vote / MoE (primary: top_k = k) and D_vote, D_moe."""
    make = stream_block_specialized if kind == "specialized" else stream_redundant
    S_tr, y_tr, k, m = make(1000 + seed, n)
    S_te, y_te, _, _ = make(2000 + seed, n)
    Y_tr = torch.nn.functional.one_hot(y_tr, m).float()
    model = solver_model(y_tr, m)
    arms = build_arms(model, S_tr, Y_tr, k)
    rv = matched_D(model, S_te, y_te, arms, k, draws, seed, mode="soft")
    beta_moe = moe_fit(model, S_tr, Y_tr, arms["head"], k, k)
    rm = moe_matched_D(model, S_te, y_te, beta_moe, arms, k, k, draws, seed)
    return {
        "intact_k1": rv["intact_k1"],
        "intact_vote": rv["intact_vote"],
        "intact_moe": rm["intact_moe"],
        "D_vote": rv["D"],
        "D_moe": rm["D"],
    }


def paired_se(xs):
    """Sample SD of per-seed differences / sqrt(n) (A5)."""
    n = len(xs)
    mu = sum(xs) / n
    var = sum((x - mu) ** 2 for x in xs) / (n - 1)
    return math.sqrt(var / n)


def moe_bar_fires(rows):
    """The P2 bar (A2 C2): MoE D >= vote D - 1 paired SE AND MoE intact >= vote intact - 1 paired SE."""
    dd = [r["D_moe"] - r["D_vote"] for r in rows]
    di = [r["intact_moe"] - r["intact_vote"] for r in rows]
    mean = lambda xs: sum(xs) / len(xs)  # noqa: E731
    return mean(dd) >= -paired_se(dd) and mean(di) >= -paired_se(di)
