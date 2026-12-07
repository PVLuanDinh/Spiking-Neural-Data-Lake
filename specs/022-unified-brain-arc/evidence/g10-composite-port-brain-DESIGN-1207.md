# G10 alpha: a composite on a multi-problem-port Brain (lifts the r1 refusal) -- DESIGN r0 (text only)

2026-12-07, G3. For reviewers A+B (step 3 of the 04:58Z order). Nothing built, nothing run.

## 0. Facts on build 52dbc85e (checked)

- F1. `PosedActor.__init__` refuses any composite given a population ("composite: no shared-population join
  (alpha route r1)", posed_problem.py ~1606).
- F2. On a port Brain every bind after the first goes through `Brain._g9_port_join` (brain.py 6504) and the
  bind value carries "population": True (brain.py ~6840). Replay requires ("population" in value) ==
  multi_problem_port (brain.py 6372). So a composite cannot bind on a port Brain at all (probe 2026-12-07).
- F3. `_g9_port_join` already checks, before any write: no refused actor, every solved problem has its
  freeze row, and every NEW unit is silent on every solved problem's taught texts (held-read conditions,
  refusals counted); then appends units (ids above every held id), feed columns and return rows.
- F4. `GrownPopulation._join` requires ONE return source vocabulary, sign set, rule and wiring per
  population. A composite's keyed sources are `part:label` (composite_sources), not the plain labels, so a
  composite fails this check as written.
- F5. Under the port, every actor's read uses the WHOLE population: `_turn_features` reads `self.units` and
  `self.feed` (population fields). So a unit joined by one problem drives every other actor's pool lines
  through its feed column whenever it fires. Held silence (F3) is what keeps solved problems' keys fixed.
- F6. Chat deposits onto port units are off (R-CHAT-OFF); a composite is never published
  (PUBLISH_COMPOSITE_REFUSED). Neither changes here.

## 1. Two forms

- (P) PRIVATE: on a port Brain a composite binds with its own population, never joined. Bind value carries
  "population": "private" (new literal; replay accepts True or "private" on a port home, nothing on a
  port-off home). Smallest change; retention reads as in the free check (held by construction).
  Scale: one population per composite does not scale to millions of neurons (A+B 04:50Z). Stepping stone
  only.
- (S) SHARED (recommended target): the composite's unit joins the one population through `_g9_port_join`.
  Changes:
  - S1 vocabulary: the population's return vocabulary becomes the union of plain labels and the keyed
    `part:label` sources of every bound composite; the per-population rule/sign/wiring checks stay single.
    A keyed source exists only on composite target rows (rows are per target unit, so a plain actor's unit
    never gets a keyed row). Red: a plain actor's rows are byte-identical before and after a composite join.
  - S2 held silence (F3, unchanged rule): the composite unit must be silent on every solved problem's
    taught texts at join. Its afferents are delivered part answers, so on a plain problem's held episode
    (no part events) it receives no keyed arrival; its feed-only drive must stay below threshold. Checked by
    the existing join silence check; refusal counted.
  - S3 the composite's own reads keep their part events / part_turns path; the delivered-answer buffer stays
    per actor (an episode view, never population state).
  - S4 freeze: a composite's solve row carries the freeze set of ITS unit (as any port solve row); the
    parts' freeze sets stay; every-part-solved rule unchanged.
  - S5 replay: bind value "population": True for the composite as for any port bind (no new literal);
    one-way door: a home that holds a composite bound under (S) refuses an older build (version marker
    in the composite factory, e.g. "composite_port": "shared_v1"); a port-off home is unchanged.
  - S6 the composite keeps out_v1, unit_error_v1, reader_teach and the band as built; out deposits write only
    the composite's own unit (owner check at deposit: unit id in the actor's segment, red).
  - S7 F5 threat, named: once the composite unit fires on its own episodes, it feeds every actor's pool lines
    on THOSE episodes only (other actors' episodes give it no keyed arrival). Retention (a) re-cut on the
    port Brain measures exactly this.

## 2. Reds (before build, own commit)

1. A composite binds on a port Brain under (S); population holds parts' units + Q's unit; ids ordered.
2. Plain actors' rows, weights and held digests byte-identical across the composite join (S1).
3. A composite unit that fires on a solved plain problem's taught text is refused at join (S2), counted.
4. Composite out deposit never writes another actor's unit (S6).
5. Restart replays the shared composite bind (fresh process) with identical held digests (S5); an older
   build refuses the home (one-way door).
6. Port-off homes: byte-identical behaviour (R-SINGLE-IDENTICAL kept).
7. Free-check field list re-read on the port Brain after P and P' teach: every field Q's cold held read
   touches; any move is reported (this is no longer held by construction, so it becomes the (a) run's
   question, not a red).

## 3. Scale line

(S) adds no per-composite structure beyond its unit, feed column and keyed rows; the vocabulary union grows
with parts x labels per composite (rows exist only on the composite's own targets). Held silence is checked
per join over every solved problem's taught texts: O(solved problems x items x new units) per join, the
existing join cost.

## 4. Questions for A+B

- Q1. Build (S) directly (recommended), or (P) first as a stepping stone?
- Q2. S1 vocabulary union as stated (keyed sources only on composite targets)?
- Q3. One-way door marker "composite_port": "shared_v1" in the composite factory?
- Q4. After the build, (a) r1 re-cut on the port Brain with: real taught ii.twin (label arm, solves at 116 on
  dev) and ii.xor still planted until a selective unit exists (cone branch K or unit-source row)? Or wait
  for both parts real?
