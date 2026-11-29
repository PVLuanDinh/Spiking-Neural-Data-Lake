"""Reservoir rebuild gate (D14; P4d's gate specification: "a reservoir rebuild check in the
`lake_rebuild_gate` pattern with a planted-divergence red").

Contract (P4d "reservoir state in the lake, rebuilt at start"): drive the brain's reservoir pool
(`engine.brain.make_reservoir`), write its carrier into the ONE lake through the brain's own codec
(`reservoir_carrier` -> `home.save_state`), then rebuild a pool from nothing but the lake
(`home.load_state` -> `restore_reservoir`). The rebuilt pool's whole-continuation fingerprint must
equal the live one AND both must continue identically on the same further percepts.

Reds and control, all fired in --self-check, in the same run:
  * PLANTED DIVERGENCE: one byte of the lake record's kernel capture is flipped at SWEEP evenly
    spaced offsets. Every flip must either be REFUSED by the rebuild or provably change nothing
    (an identical continuation: archive metadata the restore does not read); at least one must be
    refused, and a flip that rebuilds into a DIFFERENT continuation fails the gate. The counts are
    printed. A flipped fired-mask bit (state the fingerprint covers) must be refused outright.
  * LAKE-TRACKING control: one more percept and re-flush must CHANGE the rebuilt fingerprint and
    still match the live pool (an equality that survives a changed lake would be vacuous).

Bare invocation (run_selfchecks) == --self-check on a throwaway home; `--root <home>` asserts the
rebuild of a QUIESCED home's record (never the running daemon's). A CI/selfcheck instrument, never
on a tick.
"""

from __future__ import annotations

import os
import random
import sys

GRADIENT_CLAIM = {
    "_flip_sweep": (
        "NOT_A_RULE",
        "Flips one byte of a copied lake-record blob to plant a divergence; writes no weight.",
    ),
}

SWEEP = 64
PROBE_SEED, PERCEPTS, CONTINUE = 11, 9, 12


def _stream(seed, n):
    """n percepts of 64 uniform [0, 1) values (stdlib: this gate imports no numpy itself)."""
    rng = random.Random(seed)
    return [[rng.random() for _ in range(64)] for _ in range(n)]


def _continuation(pool, xs):
    return [pool.percept(x).tobytes() for x in xs]


def rebuild_from_lake(seed):
    """(pool, ticks) rebuilt from the current home's reservoir record; ValueError if refused."""
    from snn_data_lake.engine.brain import RESERVOIR_STATE, restore_reservoir
    from snn_data_lake.substrate.home import load_state

    rec = load_state(RESERVOIR_STATE, default=None)
    if rec is None:
        raise ValueError("REFUSED: the lake holds no reservoir record")
    return restore_reservoir(rec, seed)


def _flip_sweep(rec, seed, live_cont, xs):
    """(refused, inert, diverged) over SWEEP single-byte flips of the kernel capture."""
    from snn_data_lake.engine.brain import restore_reservoir

    blob = bytes.fromhex(rec["kernel_hex"])
    counts = [0, 0, 0]
    for i in range(0, len(blob), max(1, len(blob) // SWEEP)):
        b = bytearray(blob)
        b[i] ^= 0x01
        try:
            pool, _ = restore_reservoir(dict(rec, kernel_hex=b.hex()), seed)
        except ValueError:
            counts[0] += 1
            continue
        counts[1 if _continuation(pool, xs) == live_cont else 2] += 1
    return tuple(counts)


def self_check() -> int:
    from snn_data_lake.engine.brain import (
        RESERVOIR_STATE,
        make_reservoir,
        reservoir_carrier,
        restore_reservoir,
    )
    from snn_data_lake.substrate.home import load_state, save_state, throwaway_home

    seed = 0
    with throwaway_home():
        live = make_reservoir(seed)
        for x in _stream(PROBE_SEED, PERCEPTS):
            live.percept(x)
        save_state(RESERVOIR_STATE, reservoir_carrier(live, seed, PERCEPTS))
        try:
            rebuilt, ticks = rebuild_from_lake(seed)
        except ValueError as e:
            print(f"reservoir_rebuild_gate self-check FAILED (green path): {e}")
            return 1
        xs = _stream(PROBE_SEED + 1, CONTINUE)
        clean = live.fingerprint()
        if ticks != PERCEPTS or rebuilt.fingerprint() != clean:
            print("reservoir_rebuild_gate self-check FAILED (green path): rebuild differs")
            return 1
        rec = load_state(RESERVOIR_STATE)
        twin, _ = restore_reservoir(rec, seed)  # a second rebuild, kept unadvanced for the sweep
        live_cont = _continuation(live, xs)
        if _continuation(rebuilt, xs) != live_cont:
            print("reservoir_rebuild_gate self-check FAILED: rebuilt pool continues differently")
            return 1

        # RED 1: planted divergence -- flipped bytes of the lake record's kernel capture.
        refused, inert, diverged = _flip_sweep(rec, seed, _continuation(twin, xs), xs)
        if diverged or not refused:
            print(
                f"reservoir_rebuild_gate self-check FAILED: byte flips refused {refused}, "
                f"inert {inert}, DIVERGED {diverged}"
            )
            return 1
        planted = dict(rec, fired=[not rec["fired"][0]] + rec["fired"][1:])
        try:
            restore_reservoir(planted, seed)
            print("reservoir_rebuild_gate self-check FAILED: a flipped fired bit was rebuilt")
            return 1
        except ValueError:
            pass

        # RED 2 / lake-tracking control: one more percept, re-flushed, must move the rebuild.
        live.percept(_stream(PROBE_SEED + 2, 1)[0])
        save_state(RESERVOIR_STATE, reservoir_carrier(live, seed, PERCEPTS + 1))
        grown, _ = rebuild_from_lake(seed)
        if grown.fingerprint() == clean or grown.fingerprint() != live.fingerprint():
            print(
                "reservoir_rebuild_gate self-check FAILED: a changed lake did not move the rebuild"
            )
            return 1

    print(
        "reservoir_rebuild_gate self-check OK: lake rebuild == live (fingerprint + continuation); "
        f"planted byte flips refused {refused}, inert {inert}, diverged 0 of "
        f"{refused + inert}; flipped fired bit refused; lake-tracking control moved the rebuild"
    )
    return 0


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv and argv[0] == "--root":
        # Explicit-root assert (quiesced home or backup ONLY -- never the running daemon's).
        os.environ["NORD_HOME"] = argv[1]
        seed = int(argv[2]) if len(argv) > 2 else 0
        try:
            pool, ticks = rebuild_from_lake(seed)
        except ValueError as e:
            print(f"reservoir_rebuild_gate --root: {e}")
            return 1
        print(
            f"reservoir_rebuild_gate --root: rebuilt {ticks} ticks, fingerprint {pool.fingerprint()}"
        )
        return 0
    return self_check()


if __name__ == "__main__":
    sys.exit(main())
