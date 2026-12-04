import sys
p, mode = sys.argv[1], sys.argv[2]
s = open(p, newline="").read(); crlf = "\r\n" in s; s = s.replace("\r\n", "\n")
def rep(old, new):
    global s
    assert s.count(old) == 1, (mode, old[:60]); s = s.replace(old, new)
EI_SIG = "    def apply(self, i, weights, drive):\n"
EI_BODY = "        return [w * f for w in weights], inhibition\n"
EI_CALL = "            w, ctx[\"ei_inhibition\"] = self._ei.apply(i, w, drive)\n"
if mode in ("kei", "kei_sham"):
    rep(EI_SIG, "    def apply(self, i, weights, drive, activity):\n")
    rep(EI_CALL, "            w, ctx[\"ei_inhibition\"] = self._ei.apply(i, w, drive, activity)\n")
    if mode == "kei":
        rep(EI_BODY, "        # K-EI (A_ii repair Addendum 0 r2): remove the same drive along the activity (minimum-norm), not\n"
            "        # multiplicatively along the row\n"
            "        da = sum(a * a for a in activity)\n"
            "        if da == 0.0:  # no drive direction: nothing to remove\n"
            "            return list(weights), inhibition\n"
            "        c = (1.0 - f) * drive / da\n"
            "        return [w - c * a for w, a in zip(weights, activity)], inhibition\n")
    else:
        rep(EI_BODY, "        # identity sham r2 (A_ii repair Addendum 0): K-EI's signature, the original body -- bit-identical\n" + EI_BODY)
elif mode in ("kbf", "kbf_sham"):
    rep("    def consolidate(self, i, weights):\n", "    def consolidate(self, i, weights, entry):\n")
    rep("        self.calls += 1\n        self._ensure(i, weights)\n", "        self.calls += 1\n        self._ensure(i, entry)  # K-BF r2: seed from the entry row (first deposit 0)\n")
    rep("            s.deposit(\n                weights[k] - prev[k]\n            )  # inject this step's plasticity event into the fast beaker\n",
        "            # K-BF (A_ii repair Addendum 0 r2): the fast beaker receives only the R-STDP event (the row as it\n"
        "            # ENTERED the composition, minus prev); the base and E/I corrections ride on the returned weight\n"
        "            s.deposit(entry[k] - prev[k])\n")
    rep("            out.append(s.weight)  # effective weight = fast beaker (deep-anchored at rest)\n",
        "            out.append(s.weight + (weights[k] - entry[k]))  # fast beaker + this step's corrections\n")
    arg = "weights" if mode == "kbf" else "w"
    note = "" if mode == "kbf" else "  # identity sham: entry == the corrected row"
    rep("            w = self._cons.consolidate(i, w)  # deep-anchored effective weights\n",
        f"            w = self._cons.consolidate(i, w, {arg})  # deep-anchored effective weights{note}\n")
elif mode == "kcomp":
    rep("        ctx = self._post_ctx(i, weights, activity)  # base: bounded + rate-homeostatic\n",
        "        # K-COMP (A_ii repair Addendum 0 r2): Benna-Fusi consolidates the deposited row FIRST, then the base\n"
        "        # sandwich, then E/I; the cascade's reference is then the row returned, so the next deposit is the\n"
        "        # R-STDP event only. No stage's math changes; only the order and the reference.\n"
        "        w = list(weights)\n"
        "        if self._cons is not None:\n"
        "            w = self._cons.consolidate(i, w)  # deep-anchored effective weights\n"
        "        ctx = self._post_ctx(i, w, activity)  # base: bounded + rate-homeostatic\n")
    rep("        if self._cons is not None:\n            w = self._cons.consolidate(i, w)  # deep-anchored effective weights\n        if self._meta",
        "        if self._cons is not None:\n            self._cons._prev[i] = list(w)  # reference = the row returned (and stored)\n        if self._meta")
elif mode == "kcomp_sham":
    rep("        ctx = self._post_ctx(i, weights, activity)  # base: bounded + rate-homeostatic\n",
        "        # identity sham (A_ii repair Addendum 0 r2): K-COMP's comment only; the paired original is the real control\n"
        "        ctx = self._post_ctx(i, weights, activity)  # base: bounded + rate-homeostatic\n")
s = s.replace("\n", "\r\n") if crlf else s
open(p, "w", newline="").write(s)
