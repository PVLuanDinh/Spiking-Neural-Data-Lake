"""Training core: many small brains in one batch (training-core-1227/DESIGN.md r1). The engine calls it for
trials alone, and only under the pose setting `core` (`Brain._g9_trial_core`, WIRING-NOTE-r2 step 1).

Within one attempt only the reader's weights change, so a text's fired mask is a constant: `forward` gives one mask
per text, `lessons` runs the ordered lessons over the masks. Tensors are float64 and brains are the first axis; the
same code runs on a processor or a GPU (the device is the inputs').

`lessons` does not walk the lessons one by one. A lesson whose target already leads by the margin changes nothing, so
each brain jumps to its next lesson that does; the batch takes as many steps as its busiest brain has changes.

Same as the engine, byte for byte: every weight change is the engine's own sum in the engine's own order, and a
choice too near to its tie for a plain sum is redone with the engine's own sums. Every exp() is handed in from Python.
Rules covered: reader event.v1/raw, label_margin_v1, the ratchet band, equal pulse, one pool tick, one turn, no
return arrival heard. `from_actor` REFUSES anything else by name. A weight of -0.0 may come back as 0.0.

B brains, T texts, N units, L labels, n reader lines, S lessons."""

import copy
import itertools
import math
import random
from dataclasses import dataclass, fields, replace

import torch

TIE = 1e-9  # the least distance from a tie at which a plain sum decides
CHECK = 16  # steps between two looks at whether every brain is done (a look makes a GPU wait)


class CoreRefused(ValueError):
    """The state uses a rule this core does not have."""


def _need(ok, why):
    if not ok:
        raise CoreRefused(why)


def _none(bad, why):
    """Refuses the batch and names its bad brains; the caller leaves them to the engine."""
    if bool(bad.any()):
        raise CoreRefused(f"{why}: brains {bad.nonzero().flatten().tolist()}")


@dataclass
class Batch:
    """The inputs, brains first. Padding: a unit with window 0 never fires, a feed value of 0.0 adds nothing,
    a text with no lesson is never read, `order` holds -1 after a brain's last lesson."""

    ranks: torch.Tensor  # [B,T,K] int64, the frozen code's spike ranks
    w_in: torch.Tensor  # [B,N,K] f64
    threshold: torch.Tensor  # [B,N] f64
    window: torch.Tensor  # [B,N] int64
    feed_unit: torch.Tensor  # [B,F] int64, the feed as a list: this unit
    feed_line: torch.Tensor  # [B,F] int64, drives this line
    feed_value: torch.Tensor  # [B,F] f64
    base: torch.Tensor  # [B,T,n] f64, the text's own drive of each line
    w: torch.Tensor  # [B,L,n] f64, the reader's weights
    order: torch.Tensor  # [B,S] int64, the text of each lesson
    target: torch.Tensor  # [B,T] int64
    silent: torch.Tensor  # [B] int64, the label whose spike the units hear; -1: none
    psp: torch.Tensor  # [P] f64, psp[k] = exp(-k / tau), psp[0] = 0.0
    gain: float  # the pool's g
    scale: float  # 2 ** frac_bits
    fire_at: int  # the pool's threshold in fixed point
    heard_until: int  # the last step at which a unit's spike still reaches the pool
    kernel: float  # c, a line's drive per weight
    step: float  # lr * e, the weight change of one deposit
    margin: float  # m_r, per active line
    band: float

    def to(self, device):
        moved = {
            f.name: v.to(device) if isinstance(v := getattr(self, f.name), torch.Tensor) else v
            for f in fields(self)
        }
        return Batch(**moved)


@dataclass
class Trace:
    count: torch.Tensor  # [B] lessons with a deposit (at the band one may move no weight)
    lesson: torch.Tensor  # [B,D] their positions in `order`, -1 after the last
    answer: torch.Tensor  # [B,D] the answer before it; any other lesson's was its target
    gap: torch.Tensor  # [B] the smallest distance of any choice to its tie
    redone: list  # brains redone with exact sums
    returns: torch.Tensor  # [B] lessons after which the reader said `silent`
    clipped: torch.Tensor  # [B] weights the band capped, over all deposits
    before: torch.Tensor  # [B,n] the last changed label's weights just before its last deposit


# ---- forward ---------------------------------------------------------------------------------------------------
def _guard(terms, largest):
    """How near to its tie a choice may be before it is redone exactly: at least 4 times a plain sum's error."""
    return max(TIE, 4 * terms**2 * 2.0**-53 * largest)


def unit_fires(ranks, w_in, threshold, window, psp, last=None):
    """ranks [B,T,K], units [B,N,...] -> fired bool [B,T,N]: the drive reaches the threshold at a step of the window
    (up to step `last`). A drive near its threshold is summed again as the engine sums it."""
    B, T, K = ranks.shape
    N, dev = w_in.shape[1], ranks.device
    fired = torch.zeros((B, T, N), dtype=torch.bool, device=dev)
    if not N:
        return fired
    near, wt = fired.clone(), w_in.transpose(1, 2)
    guard, steps = _guard(K, float(w_in.abs().max())), int(window.max())
    steps = steps if last is None else min(steps, last)
    for t in range(1, steps + 1):
        over = torch.bmm(psp[(t - ranks).clamp(min=0)], wt) - threshold[:, None, :]
        on = (t <= window)[:, None, :]
        fired |= on & (over >= 0)
        near |= on & (over.abs() <= guard)
    kernel = psp.tolist() if bool(near.any()) else None
    for i, t, n in near.nonzero().tolist():
        rank, end = ranks[i, t].tolist(), min(steps, int(window[i, n]))
        heard = [(w, r) for w, r in zip(w_in[i, n].tolist(), rank, strict=True) if w != 0.0]
        fired[i, t, n] = any(
            sum(w * kernel[max(k - r, 0)] for w, r in heard) >= float(threshold[i, n])
            for k in range(1, end + 1)
        )
    return fired


def forward(b):
    """-> mask uint8 [B,T,n]: a line fires when its text's own drive and the feed of the units that fired in time,
    1 each, reach the pool's threshold in fixed point."""
    B, T, n = b.base.shape
    fired = unit_fires(b.ranks, b.w_in, b.threshold, b.window, b.psp, b.heard_until)
    add = torch.zeros((B, T, n), dtype=torch.float64, device=b.base.device)
    largest = float(b.base.abs().max())
    if b.feed_unit.shape[1]:
        index = b.feed_unit[:, None, :].expand(B, T, -1)
        part = fired.gather(2, index) * b.feed_value[:, None, :]
        add.scatter_add_(2, b.feed_line[:, None, :].expand(B, T, -1), part)
        largest = max(largest, float(b.feed_value.abs().max()))
    z = b.gain * (b.base + add) * b.scale
    edge = b.fire_at - 0.5
    mask = (torch.round(z) >= b.fire_at).to(torch.uint8)
    guard = _guard(b.w_in.shape[1] + 1, largest) * b.gain * b.scale
    # a line near the half is summed again as the engine sums it
    for i, t, line in ((z - edge).abs() <= guard).nonzero().tolist():
        mine = (b.feed_line[i] == line) & fired[i, t].gather(0, b.feed_unit[i])
        fed = sum(b.feed_value[i][mine].tolist(), 0.0)
        mask[i, t, line] = round(b.gain * (float(b.base[i, t, line]) + fed) * b.scale) >= b.fire_at
    return mask


# ---- lessons ---------------------------------------------------------------------------------------------------
def lessons(b, mask):
    """The ordered lessons -> (weights [B,L,n], Trace). The answer to a text is the label with the largest drive;
    unless the target leads every other label by margin x active lines, the target's weights on the active lines go
    up by `step` and, if the answer was wrong, the answer's go down by it; the band caps both."""
    B = b.w.shape[0]
    T, S, dev = int(b.order.max()) + 1, b.order.shape[1], b.w.device
    mask, target = mask[:, :T], b.target[:, :T]  # the taught texts come first
    m = mask.double()
    active = m.sum(2)
    k, largest = int(active.max()), max(b.band, float(b.w.abs().max())) * b.kernel
    # a drive is a sum, then up to S changes to it, each itself a sum of k steps once the band is near
    each = largest + k * b.step * b.kernel
    tie = max(_guard(k, largest), 4 * k * (k * largest + S * each) * 2.0**-53)
    used = torch.zeros((B, T + 1), dtype=torch.bool, device=dev)
    used.scatter_(1, torch.where(b.order < 0, T, b.order), True)
    used = used[:, :T]
    _none((used & (active == 0)).any(1), "ZERO_SPIKE: a taught text fires no line")
    # a window of lessons past the end reads text T, which never needs one
    order = torch.cat([b.order, b.order.new_full((B, T), -1)], 1)
    order = torch.where(order < 0, T, order)
    need, w, silent = b.margin * active, b.w.clone(), b.silent
    gram = torch.bmm(m, m.transpose(1, 2))  # active lines two texts share
    d = torch.bmm(m, w.transpose(1, 2) * b.kernel)  # [B,T,L]
    gap = torch.full((B,), math.inf, dtype=torch.float64, device=dev)
    pos = torch.zeros(B, dtype=torch.int64, device=dev)
    returns, row, ahead = (
        torch.zeros_like(pos),
        torch.arange(B, device=dev),
        torch.arange(T, device=dev),
    )
    # `still`: the brains not done yet; everything above is cut to them as others finish
    clipped, before = torch.zeros_like(pos), torch.zeros_like(w[:, 0])
    still, log, k, reach = row, [], 0, float(w.abs().max())
    out = (w, gap, returns, clipped, before)
    w, gap, returns, clipped, before = (x.clone() for x in out)
    while True:
        # which texts need a deposit now, and each text's distance to that choice's tie
        y = target[:, :, None]
        lead = d.gather(2, y).squeeze(2) - d.scatter(2, y, -math.inf).amax(2)
        gap = torch.minimum(gap, torch.where(used, (lead - need).abs(), math.inf).amin(1))
        due = torch.cat([~(lead >= need), torch.zeros_like(used[:, :1])], 1)
        window = order.gather(1, pos[:, None] + ahead)
        on, first = due.gather(1, window).to(torch.uint8).max(1)
        on = on.bool()
        text = window.gather(1, first[:, None]).squeeze(1).clamp(max=T - 1)
        at, pos = pos + first, torch.where(on, pos + first + 1, (pos + T).clamp(max=S))
        tgt = target[row, text]
        top = d[row, text].topk(2, dim=1)
        # an exact tie goes to the lowest label in the engine; topk's pick is only used away from a tie
        answer = top.indices[:, 0]
        gap = torch.where(on, torch.minimum(gap, top.values[:, 0] - top.values[:, 1]), gap)
        log.append((still, torch.where(on, at, -1), answer))
        line, pair = m[row, text], gram[row, text]
        k += 1
        reach += b.step
        for who, sign, act in ((tgt, 1.0, on), (answer, -1.0, on & (answer != tgt))):
            old = w[row, who]
            new = old + (sign * b.step) * (line * act[:, None])
            before = torch.where(act[:, None], old, before)
            if reach > b.band:  # until then no weight can have met the band
                cap = old.abs().clamp(min=b.band)
                clipped += (new.abs() > cap).sum(1)
                new = torch.minimum(torch.maximum(new, -cap), cap)
                d[row, :, who] += b.kernel * torch.bmm(m, (new - old)[:, :, None]).squeeze(2)
            else:
                d[row, :, who] += (sign * b.step * b.kernel) * (pair * act[:, None])
            w[row, who] = new
        # what the reader says after the lesson is what the units could hear
        says, loud = d[row, text], silent.clamp(min=0)[:, None]
        other = says.scatter(1, loud, -math.inf).amax(1)
        returns += on & (silent >= 0) & (says.gather(1, loud).squeeze(1) - other >= -tie)
        if k % CHECK == 0:
            done = pos >= S
            finished = int(done.sum())
            if finished * 4 >= len(still):
                for whole, part in zip(out, (w, gap, returns, clipped, before), strict=True):
                    whole[still[done]] = part[done]
                if finished == len(still):
                    break
                go = (~done).nonzero().flatten()
                w, gap, returns, d, m, gram = (x[go] for x in (w, gap, returns, d, m, gram))
                clipped, before = clipped[go], before[go]
                need, used, order, target = (x[go] for x in (need, used, order, target))
                silent, pos, still = (x[go] for x in (silent, pos, still))
                row = row[: len(go)]
            reach = float(w.abs().max())
    w, gap, returns, clipped, before = out
    lesson = torch.full((B, k), -1, dtype=torch.int64, device=dev)
    answer = lesson.clone()
    for i, (who, at, said) in enumerate(log):
        lesson[who, i], answer[who, i] = at, said
    order_ = (lesson < 0).to(torch.int8).argsort(dim=1, stable=True)
    count = (lesson >= 0).sum(1)
    most = int(count.max())
    lesson, answer = lesson.gather(1, order_)[:, :most], answer.gather(1, order_)[:, :most]
    answer = torch.where(lesson < 0, -1, answer)
    redone = (gap <= tie).nonzero().flatten().tolist()
    trace = Trace(count, lesson, answer, gap, redone, returns, clipped, before)
    for i in redone:
        _redo(b, mask, w, trace, i)
    return w, trace


def _redo(b, mask, w, trace, i):
    """Brain i again, one lesson at a time with the engine's exact sums."""
    lines = [[j for j, v in enumerate(r) if v] for r in mask[i].tolist()]
    weights, target = b.w[i].tolist(), b.target[i].tolist()
    c, silent, changed, returns, clipped, before = b.kernel, int(b.silent[i]), [], 0, 0, None

    def read(on):
        return [math.fsum(r[j] * c for j in on) for r in weights]

    def add(label, on, by):
        nonlocal clipped, before
        r = weights[label]
        before = list(r)
        for j in on:
            cap, x = max(b.band, abs(r[j])), r[j] + by
            clipped += abs(x) > cap
            r[j] = math.copysign(cap, x) if abs(x) > cap else x

    for s, t in enumerate(b.order[i].tolist()):
        if t < 0:
            break
        on, y = lines[t], target[t]
        d = read(on)
        answer = max(range(len(d)), key=d.__getitem__)
        if answer == y and d[y] - max(v for k, v in enumerate(d) if k != y) >= b.margin * len(on):
            continue
        add(y, on, b.step)
        if answer != y:
            add(answer, on, -b.step)
        after = read(on)
        returns += max(range(len(after)), key=after.__getitem__) == silent
        changed.append((s, answer))
    wide = max(len(changed), trace.lesson.shape[1])
    for name, k in (("lesson", 0), ("answer", 1)):
        old = getattr(trace, name)
        new = old.new_full((old.shape[0], wide), -1)
        new[:, : old.shape[1]] = old
        new[i] = new.new_tensor([x[k] for x in changed] + [-1] * (wide - len(changed)))
        setattr(trace, name, new)
    trace.count[i], trace.returns[i], trace.clipped[i] = len(changed), returns, clipped
    if before is not None:
        trace.before[i] = w.new_tensor(before)
    w[i] = w.new_tensor(weights)


def exam(b, w, mask):
    """The readers' answers to every text of `mask`, learning off -> label [B,T]. A near tie is read exactly."""
    d = torch.bmm(w * b.kernel, mask.double().transpose(1, 2))
    top = d.topk(2, dim=1)
    answer = top.indices[:, 0]
    tie = _guard(w.shape[2], float(w.abs().max()) * b.kernel)
    for i, t in (top.values[:, 0] - top.values[:, 1] <= tie).nonzero().tolist():
        on = mask[i, t].nonzero().flatten().tolist()
        if on:  # a text of padding fires nothing
            exact = [math.fsum(r[j] * b.kernel for j in on) for r in w[i].tolist()]
            answer[i, t] = max(range(len(exact)), key=exact.__getitem__)
    return answer


def run(b):
    """Masks, lessons and answers of a batch -> (weights, answers to every text [B,T], Trace, refused): `refused` are
    the brains whose units would have heard the reader's own spike; theirs must be taught by the engine."""
    mask = forward(b)
    w, trace = lessons(b, mask)
    return w, exam(b, w, mask), trace, trace.returns.nonzero().flatten().tolist()


# ---- from and to the engine ------------------------------------------------------------------------------------
def _at_next_lesson(actor, count):
    """A view of the actor with the learner its next lesson meets: a new attempt starts the reader over, by the
    engine's own `_new_fit`. Refuses lessons that run past the attempt. The actor itself is not changed."""
    binding = actor.factory.get("engine_binding") or {}
    fit = (binding.get("growth_fix") or {}).get("fit_epochs")
    if fit is not None:
        size = sum(map(len, binding["schedule"][:fit]))
        _need(actor.teaches % size + count <= size, "LESSONS: they run into the next attempt")
    view = copy.copy(actor)
    view.reader = copy.copy(actor.reader)
    if count:  # without a lesson the reader is read as it stands
        view._new_fit()
    return view


def from_actor(actor, lessons_, more=()):
    """One brain's Batch (B 1) from a live `PosedActor` and [(text, label)] in teaching order; `more`: texts only
    read, [(text, label)]. -> (Batch, the texts in the order of its text axis).
    Not seen here, so the caller's to check: every lesson's neuron mask is all True and its label unshifted."""
    from snn_data_lake.growth.grown_code import _psp
    from snn_data_lake.instruments import inseparable_mapping as im
    from snn_data_lake.readout import inseparable_problem as ip
    from snn_data_lake.readout import posed_problem as pp
    from snn_data_lake.reservoir.recurrent_pool import N_IN, drive

    actor = _at_next_lesson(actor, len(lessons_))
    f, reader, pool = actor.factory, actor.reader, actor.reader.drive._pool
    learner, people = reader.learner, actor.population
    _need(reader.code == pp.READER_CODE_EVENT, f"READER: {reader.code!r}")
    _need(f.get("reader_teach") == pp.READER_TEACH_RULE, f"READER_TEACH: {f.get('reader_teach')!r}")
    _need(
        not {"teach_key", "composite", "answer", "path"} & set(f),
        "FACTORY: a composite or cold-taught reader, or a changed path",
    )
    _need(reader.arm == "RSTDP_BRAIN", f"READER: arm {reader.arm!r}")
    _need(learner.naca is None and learner.stack is None, "LEARNER: naca or stack")
    _need(learner._g9_reader_band is not None, "BAND: none")
    _need(
        not reader.joined and not reader.masked and reader.solved is None,
        "READER_STATE: joined or solved",
    )
    _need(
        pool.t_in == 1 and pool.window == 0 and pool.form == "carried", "POOL: more than one tick"
    )
    _need(
        len(pool._spec.registry(pool.lam)) == 1 and not pool._left_idx.size,
        "POOL: unit kinds or left units",
    )
    _need(reader.born == pool.n, "POOL: wider than the reader")
    # a unit whose scope leaves this problem out, a memory unit too, adds exactly 0.0 to its feed
    scopes = people.unit_scopes() if people.scopes else [None] * len(actor.units)
    hears = [j for j, s in enumerate(scopes) if s is None or f["problem_id"] in s]
    units = [actor.units[j] for j in hears]
    _need(not any(u.cell for u in units), "UNITS: a memory unit is heard")
    _need(all(u.active and not u.pre for u in units), "UNITS: linked or silenced")
    ids = [u.unit_id for u in units]
    _need(ids == sorted(ids), "UNITS: not in unit id order")
    _need(set(ids) <= set(people.equal_pulse or ()), "PULSE: not the equal pulse")
    silent = -1
    if actor.port is not None:
        # a group's units hear its parts' answers, which this reader never gives: silent in its lessons
        heard = {r["source"] for r in actor.port.rows} & set(learner.responses)
        _need(len(heard) == 1 and not actor.port.pending, "RETURN: a return spike is on its way")
        silent = learner.responses.index(heard.pop())
    neuron, tau = learner.neurons[0], learner.tau
    rates = {(m.lr, m.a_plus, m.tau_plus) for m in learner.neurons}
    _need(len(rates) == 1 and learner.t_post == 1.0, "LEARNER: more than one rate")

    label = dict(more) | dict(lessons_)
    texts = list(dict.fromkeys([t for t, _ in lessons_] + [t for t, _ in more]))
    _need(all(label[t] == y for t, y in (*lessons_, *more)), "TEXTS: one text, two labels")
    _need(
        silent < 0 or learner.responses[silent] not in label.values(),
        "RETURN: the heard label is taught",
    )
    at = {t: i for i, t in enumerate(texts)}
    feed = [
        (k, i, float(r[j])) for i, r in enumerate(actor.feed) for k, j in enumerate(hears) if r[j]
    ]

    def base(text):
        code = im.code(text)
        return drive(pool.w_in, [*code, *[0.0] * (N_IN - len(code))]).tolist()

    def real(x, *shape):
        return torch.tensor(x, dtype=torch.float64).reshape(1, *shape)

    def whole(x, *shape):
        return torch.tensor(x, dtype=torch.int64).reshape(1, *shape)

    K, N, scale = ip.N_IN, len(units), 2**pool.frac_bits
    d1 = neuron.a_plus * math.exp(-learner.t_post / neuron.tau_plus)
    return Batch(
        ranks=whole([ip.ranks(t) for t in texts], len(texts), K),
        w_in=real([u.w_in for u in units], N, K),
        threshold=real([u.threshold for u in units], N),
        window=whole([u.window for u in units], N),
        feed_unit=whole([x[0] for x in feed], len(feed)),
        feed_line=whole([x[1] for x in feed], len(feed)),
        feed_value=real([x[2] for x in feed], len(feed)),
        base=real([base(t) for t in texts], len(texts), pool.n),
        w=real([m.w for m in learner.neurons], len(learner.neurons), pool.n),
        order=whole([at[t] for t, _ in lessons_], len(lessons_)),
        target=whole([learner.responses.index(label[t]) for t in texts], len(texts)),
        silent=torch.tensor([silent]),
        psp=torch.tensor([_psp(k, tau) for k in range(K + 2)], dtype=torch.float64),
        gain=float(pool.g),
        scale=float(scale),
        fire_at=round(pool.THR * scale),
        heard_until=math.ceil(f["t_post_g"]) - 1,
        kernel=learner.kernel,
        step=neuron.lr * 1.0 * d1,
        margin=f["m_r"],
        band=learner._g9_reader_band,
    ), texts


def attempt(actor, lessons_):
    """The lessons [(text, label)] on one live `PosedActor`, computed only: nothing is changed. What `install` needs.
    Refuses, beside `from_actor`, what a lesson of the engine would do that `install` doesn't."""
    from snn_data_lake.readout import posed_problem as pp

    learner, port = actor.reader.learner, actor.port
    _need(learner.delta_sink is None, "SINK: the reader's weight changes are listened to")
    _need("_g9_key_capture" not in learner.__dict__, "CAPTURE: the reader's keys are recorded")
    _need(actor._g10_routing_capture is None, "CAPTURE: the routing is recorded")
    _need(not actor._quiet(), "QUIET: an early end is not covered yet")
    _need(port is None or actor.factory.get("trace") == pp.TRACE_PER_EVENT, "TRACE: a stale one")
    b, texts = from_actor(actor, lessons_)
    w, trace = lessons(b, forward(b))
    _need(not int(trace.returns[0]), "RETURN: the units would hear this reader")
    pool, heard = copy.deepcopy(actor.reader.drive._pool), {}
    for text in texts:  # what the ring, the traces and the return rows keep of a text
        heard[text] = _hear(actor, pool, text)
    return w, trace, heard


def answers(actor, texts):
    """The reader's answers to `texts` with learning off, each from a reset state -> {text: label}. Nothing is
    changed. Refuses, beside `from_actor`, what a held read of the engine would record or refuse."""
    from snn_data_lake.readout.posed_problem import reservoir_fork

    learner = actor.reader.learner
    _need("_g9_key_capture" not in learner.__dict__, "CAPTURE: the reader's keys are recorded")
    _need(actor._g10_routing_capture is None, "CAPTURE: the routing is recorded")
    drive, taught_on = actor.reader.drive, actor.reader.drive._pool
    try:  # as `read_held`: THE reservoir now, not the fork the lessons were heard on
        drive._pool = reservoir_fork(actor.reader.reservoir_of())
        b, order = from_actor(actor, (), [(text, learner.responses[0]) for text in texts])
    finally:
        drive._pool = taught_on
    mask = forward(b)
    _need(bool(mask.any(2).all()), "TEXT: one fires no line")
    said = exam(b, b.w, mask)[0].tolist()
    return {text: learner.responses[k] for text, k in zip(order, said, strict=True)}


def _hear(actor, pool, text):
    """The engine's own reading of one text with no return spike on its way -> (features, unit crossings)."""
    pool.reset_carriers()
    pool.count = 0
    port, units = actor.port, actor.units
    afferents = {} if port is None else port.context(units, actor.clock)
    turns = [[text, "probe", None]]
    features, _, crossing = actor._turn_features(pool, turns, actor.reader.learner.tau, afferents)
    return features, crossing


def install(actor, lessons_, ids, done):
    """`attempt`'s answer put into the actor: every value the engine's own lessons, with these event ids, leave
    (WIRING-NOTE-r2 section 3), by the engine's own functions where it has one."""
    from snn_data_lake.readout.interaction_learning import _REPLAY_CAP

    w, trace, heard = done
    actor._new_fit()  # a later attempt's new learner, also when no lesson changes a weight
    learner, port = actor.reader.learner, actor.port
    at = [learner.responses.index(label) for _, label in lessons_]
    n = int(trace.count[0])
    changed = list(zip(trace.lesson[0, :n].tolist(), trace.answer[0, :n].tolist(), strict=True))
    last = {}  # label -> its last deposit
    for s, answer in changed:
        for li, sign in {at[s]: 1.0, answer: 1.0 if answer == at[s] else -1.0}.items():
            last[li] = (s, sign)
        final = li
    for neuron, row in zip(learner.neurons, w[0].tolist(), strict=True):
        neuron.w = row
    for li, (s, _) in last.items():
        neuron = learner.neurons[li]
        neuron.e, neuron.t_post = [0.0] * learner.n_in, None
        neuron.t_pre = [None] * learner.n_in
        for i, t in enumerate(learner.encode(heard[lessons_[s][0]][0])):
            if t is not None:
                neuron.pre_spike(i, float(t))
        neuron.post_spike(learner.t_post)
    if changed:
        neuron, before = learner.neurons[final], trace.before[0].tolist()
        moved = [x - p for x, p in zip(neuron.w, before, strict=True)]
        learner._last = (final, list(neuron.e), moved, last[final][1])
        learner._g9_reader_clipped += int(trace.clipped[0])
        actor.busy = actor.teaches + changed[-1][0] + 1
    for s, _ in changed[-_REPLAY_CAP:]:
        text, label = lessons_[s]
        learner._remember(heard[text][0], label, text, ids[s])
    delay = max((r["delay"] for r in port.rows), default=0) if port else 0
    lasts = max(float(learner.t_post) + delay, max((u.window for u in actor.units), default=0))
    last_at = {}  # text -> the clock at its last lesson: a row keeps its unit's last crossing only
    for text, _ in lessons_:
        last_at.pop(text, None)
        last_at[text] = actor.clock
        actor.clock = actor.clock + lasts + 1.0
    if port is not None:
        for text, clock in last_at.items():
            for k, row in enumerate(port.rows):
                if (t := heard[text][1][row["target"]]) is not None:
                    port.post[k] = clock + t
        port.eligibility.clear()
        port.clock, port.last_event_id = actor.clock, ids[-1]
    _hear(actor, actor.reader.drive._pool, lessons_[-1][0])  # the pool as the last lesson leaves it
    actor.teaches += len(lessons_)
    actor.return_neutered, actor.last_event_id = False, ids[-1]


def stack(ones):
    """Many brains' Batches as one, each axis padded to the longest. A label can't be padding: it would answer."""
    _need(len({b.w.shape[1] for b in ones}) == 1, "STACK: the brains differ in labels")
    out = {}
    for f in fields(Batch):
        parts = [getattr(b, f.name) for b in ones]
        if f.name == "psp":
            _need(all(torch.equal(p, parts[0]) for p in parts), "STACK: the brains differ in psp")
            out["psp"] = parts[0]
        elif not isinstance(parts[0], torch.Tensor):
            _need(len(set(parts)) == 1, f"STACK: the brains differ in {f.name}")
            out[f.name] = parts[0]
        else:
            shape = [max(p.shape[k] for p in parts) for k in range(1, parts[0].dim())]
            whole = parts[0].new_full(
                (sum(p.shape[0] for p in parts), *shape), -1 if f.name == "order" else 0
            )
            i = 0
            for p in parts:
                whole[(slice(i, i + p.shape[0]), *(slice(k) for k in p.shape[1:]))] = p
                i += p.shape[0]
            out[f.name] = whole
    return Batch(**out)


def with_units(b, units, feeds):
    """One brain's Batch with more units. `feeds`: each one's feed, a drive per line (`ordinal_law_column`)."""
    N = b.w_in.shape[1]
    feed = [(N + j, i, float(v)) for j, col in enumerate(feeds) for i, v in enumerate(col) if v]
    _need(max(u.window for u in units) < len(b.psp), "UNITS: a window longer than the code")
    new = {
        "w_in": [u.w_in for u in units],
        "threshold": [u.threshold for u in units],
        "window": [u.window for u in units],
        "feed_unit": [x[0] for x in feed],
        "feed_line": [x[1] for x in feed],
        "feed_value": [x[2] for x in feed],
    }
    return replace(
        b,
        **{k: torch.cat([(old := getattr(b, k)), old.new_tensor([v])], 1) for k, v in new.items()},
    )


# ---- the growth search -----------------------------------------------------------------------------------------
def columns(texts, labels, seed, problem_id, ordinals, count, kind, n_out):
    """`growth_loop.column_batch` for several batches of one problem at once -> [its units, per ordinal]. What each
    candidate unit hears is read once for all texts and all ordinals; the draws, the score of a unit and the choice
    are the engine's own."""
    from snn_data_lake.growth import growth_loop as gl
    from snn_data_lake.growth.candidate_lifecycle import contribution
    from snn_data_lake.growth.grown_code import GrownUnit, _psp
    from snn_data_lake.readout import inseparable_problem as ip
    from snn_data_lake.readout.interaction_learning import text_features

    ranks = [ip.ranks(t) for t in texts]
    lines = [
        sorted((i for i, v in enumerate(text_features(t, ip.N_IN)) if v), key=r.__getitem__)
        for t, r in zip(texts, ranks, strict=True)
    ]
    _need(kind not in gl.MATCHED_SOURCES, f"COLUMN: {kind} is not built in the training core")
    m, every = len(lines[0]), kind in gl.FLOOR_SOURCES
    _need(all(len(x) == m for x in lines), "COLUMN: one word count per text")
    _need(not every or m <= gl.COLUMN_V2_WORDS, "COLUMN: too many words")
    if every:
        sets = [c for k in range(1, m + 1) for c in itertools.combinations(range(m), k)]
    tries = 1 if kind == "column.random.v1" else len(sets) if every else 20

    drawn = []  # per ordinal, per candidate: [(the lines of a word combination, a text that has it)]
    for ordinal in ordinals:
        rng, cands = random.Random(f"col:{gl.candidate_stream_key(seed, problem_id, ordinal)}"), []
        for n_try in range(tries):
            positions = sets[n_try] if every else sorted(rng.sample(range(m), rng.randint(1, m)))
            met = {}
            for n in rng.sample(range(len(texts)), len(texts)):
                met.setdefault(tuple(lines[n][j] for j in positions), n)
            cands.append(list(met.items()))
        drawn.append(cands)

    def shape(on, n):
        window = max(ranks[n][i] for i in on) + 1
        drive = [_psp(window - ranks[n][i], gl.COLUMN_TAU) for i in on]
        return (
            tuple(1.0 if i in on else 0.0 for i in range(ip.N_IN)),
            sum(drive) - min(drive) / 2,
            window,
        )

    made = {c: shape(*c) for cands in drawn for cand in cands for c in cand}
    kinds = list(dict.fromkeys(made.values()))
    psp = torch.tensor([_psp(k, gl.COLUMN_TAU) for k in range(ip.N_IN + 2)], dtype=torch.float64)
    heard = unit_fires(
        torch.tensor([ranks]),
        torch.tensor([[k[0] for k in kinds]], dtype=torch.float64),
        torch.tensor([[k[1] for k in kinds]], dtype=torch.float64),
        torch.tensor([[k[2] for k in kinds]]),
        psp,
    )[0].T.double()
    row, scores, out = {k: i for i, k in enumerate(kinds)}, {}, []
    for ordinal, cands in zip(ordinals, drawn, strict=True):
        y = list(labels)
        if kind in ("column.shuffled.v1", "column.shuffled.v2"):
            y = random.Random(f"shuf:{seed}").sample(y, len(y))
        if kind == "column.shuffled.v3":
            y = random.Random(f"shuf:{seed}:{problem_id}:{ordinal}").sample(y, len(y))
            scores = {}
        names = sorted(set(y))
        residual = [[float(v == c) - y.count(c) / len(y) for c in names] for v in y]

        def score(k, scores=scores, residual=residual):
            if k not in scores:
                scores[k] = contribution(heard[row[k]].tolist(), residual)
            return scores[k]

        best = None
        for cand in cands:
            batch = [made[cand[k % len(cand)]] for k in range(count)]
            total = 0.0 if tries == 1 else sum(map(score, batch))
            if best is None or total > best[0]:
                best = (total, batch)
        out.append(
            [
                GrownUnit(k, *shape_, 1 if k < count - 1 else -1, (0.0,) * n_out)
                for k, shape_ in enumerate(best[1])
            ]
        )
    return out
