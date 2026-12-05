"""Brain._wake_tick's sleep-replay store rotates through all three assemblies.

Red on the old index: `self._patterns[self._wake_ticks % 3]` under the gate
`self._wake_ticks % STORE_EVERY == 0` with STORE_EVERY == 3 is always `self._patterns[0]`, so
only assembly 0 was ever stored and a cue of assembly 1 or 2 was answered "0" (pooled recall
exactly 1/3). No recall-score bar is set here: the fix restores the stated intent (P3).
"""


def test_every_assembly_is_stored_within_nine_wake_ticks():
    from snn_data_lake.engine.brain import STORE_EVERY, make_brain
    from snn_data_lake.substrate import home

    with home.throwaway_home():
        brain = make_brain(seed=0)
        try:
            patterns, stored, real = brain._patterns, [], brain.attractor.store

            def spy(pattern, reps):
                stored.append(patterns.index(pattern))
                return real(pattern, reps)

            brain.attractor.store = spy
            for _ in range(400):  # the cap only bounds a brain that never wakes
                if brain._wake_ticks >= 6 * STORE_EVERY:
                    break
                brain.tick()
            assert brain._wake_ticks == 6 * STORE_EVERY
            # one store per STORE_EVERY wake ticks: each assembly once within the first nine
            assert stored == [0, 1, 2, 0, 1, 2]
            # read after TWO rounds: one clamp per assembly does not complete a 2-of-6 cue yet
            # (measured on a bare AttractorNet: pooled recall 1/3 after one round, 1.0 after two)
            answers = [
                brain.attractor.classify(p, patterns, 100 + i) for i, p in enumerate(patterns)
            ]
            assert set(answers) != {0}, answers  # not every cue is answered as assembly 0
        finally:
            brain.close()
