"""Scratch: does the interaction learner's ANSWER reach G6's left-out populations? Seed 99001 (not a G6 seed)."""

import json, sys
from snn_data_lake.substrate.home import throwaway_home

arm, ticks, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
with throwaway_home():
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.instruments import g6_legacy_adapters as la, g6_posed_binding as pb
    from snn_data_lake.instruments.sleep_pruner_census import TEACH
    from snn_data_lake.readout.interaction_learning import G0_CORRECTED, G0_HELD_OUT

    b = make_brain(seed=99001, persist=True)
    ixn = b.brain._ixn
    calls = [0]
    changed = [0]
    if arm == "answer":  # every answer the learner gives is a different, wrong label
        real = type(ixn).respond
        labels = list(ixn.responses)

        def wrong(self, *a, **k):
            r = real(self, *a, **k)
            calls[0] += 1
            if r in labels:
                changed[0] += 1
                return labels[(labels.index(r) + 1) % len(labels)]
            return labels[0]

        type(ixn).respond = wrong
    LINES = [u for u, _ in G0_HELD_OUT]
    routes = []
    replies = []
    turn = 0

    def chat():
        global turn
        if arm == "nochat":
            return
        for t, i in TEACH + tuple(G0_CORRECTED):
            b.brain.teach(t, i)
        for _ in range(4):
            m = LINES[turn % len(LINES)]
            turn += 1
            r = b.respond(m, human=True)
            routes.append(r["route"])
            replies.append(r["reply"])
            if "clarify" in r["route"]:
                r = b.respond("yes" if turn % 2 else "no", human=True)
                routes.append(r["route"])
                replies.append(r["reply"])
        if arm == "plant":  # control: the answer IS written into one of them
            a = r["reply"]
            b._episode_consolidator.store(b._episode_consolidator.encode({"what": a}))
        if arm == "answer":  # and its weights differ too, as a mask would make them
            for n in ixn.neurons:
                n.w[:] = [0.0] * len(n.w)

    def digests():
        ad = la.adapters_for(b)
        d = {}
        for p in list(pb.LEFT_OUT) + ["Brain.brain._ixn"]:
            try:
                d[p] = [ad[p].digest()[:16], len(ad[p].elements())]
            except Exception as e:
                d[p] = [type(e).__name__ + str(e)[:60], 0]
        return d

    def safe():
        try:
            return digests()
        except Exception as e:
            return {"_refused": str(e)[:90]}

    hist = []
    chat()
    prev = "asleep"
    for t in range(ticks):
        mode = b.tick()
        if mode == "awake" and prev == "asleep":
            chat()
        prev = mode
        if t % 25 == 24:
            hist.append(safe())
    faults = getattr(b, "_sleep_faults", None)
    json.dump(
        dict(
            arm=arm,
            hist=hist,
            routes=routes,
            replies=replies,
            calls=calls[0],
            changed=changed[0],
            nights=b._nights,
            eps=b._episode_consolidator is not None,
            faults=repr(faults)[:300],
        ),
        open(out, "w"),
    )
    print(arm, "done", b._nights, len(routes), hist[-1])
