#!/usr/bin/env python3
"""Check Time Bomb through Gamara Switch, including the letter drop threshold."""
import build_english as en
from test import TESTS, check_visuals, verify_lookups
from test_abilities import replay
from test_names import require

# Starting and remaining Gitan for this particular suspended journal and RNG.
# The two consecutive starts straddle the *post-loss* check at CPU $47:7970.
BALANCES = {
    0: 0, 255: 159, 256: 95, 65535: 16222, 65536: 4063,
    196852: 12499, 196853: 12500, 199999: 12318, 200000: 12319, 200704: 12511,
}


def drops_letter(start, end):
    # Only the high-balance branch reaches the 16-bit comparison.
    return start >= 65536 and (end & 0xFFFF) >= 12500


# Trap index (name ID minus 2784) and expected messages, in order.
CASES = {
    "bomb": (21, [325, 224, 8, 2399]),
    "nopick": (24, [333, 261, 299]),
    "vanish": (25, [2728, 2720, 2721]),
    "roadvanish": (25, [2728, 2720]),
    "monster": (26, [2728, 2723, 38, 32, 8]),
    "rage": (27, [2728, 2725, 32, 8]),
    "hextrap": (28, [2728, 2726, 2392]),
    "blind": (29, [2728, 153, 110]),
    **{f"g{start}": (30, [333, 2729 if start else 2731] + ([2730, 28] if drops_letter(start, end) else []))
       for start, end in BALANCES.items()},
}


def verify_visit(phase, rows, lookups):
    def values(key):
        return [int(v) for _, k, v in rows if k == key]

    def check(key, *expected):
        actual = [tuple(map(int, v.split())) for _, k, v in rows if k == key]
        require(actual == list(expected), f"{phase} {key}: {actual}, expected {expected}")

    kind, ids = CASES[phase]
    check("trap", (224 + kind,))
    require(values("command")[4:6] == [33, 8], f"{phase} missing Step / Ignore")
    require(values("message") == ids, f"{phase} messages {values('message')}, expected {ids}")
    require([i for i in values("text") if i in ids] == ids and set(ids) <= lookups,
            f"{phase} missing or out-of-order text")
    if kind == 21:
        # World turn, fuse, bomb coordinates, HP and food.
        check("fuse", (0, 0, 0, 0, 15, 175),
              *((t, 4 - t, 20, 17, 15, 175) for t in range(4)), (4, 0, 20, 17, 8, 179))
    elif kind == 24:
        # No Pickup flag, position, bag slot, ground slot and food type.
        check("floor", (0, 20, 17, 255, 119, 175), (1, 20, 17, 255, 119, 175),
              (1, 21, 17, 255, 119, 175))
    elif kind in (25, 29):
        # World turn, Vanish, Blind. Actual level and HP stay at 1 and 15/15.
        turns = [(0, 0, 0)]
        if kind == 29:
            turns += [(0, 0, 25), (1, 0, 24), (23, 0, 2), (25, 0, 0)]
        else:
            turns += [(0, 100, 0), (1, 99, 0)]
            if phase == "roadvanish":
                require({2424, 2416, 2417} <= lookups, "missing alternate stats")
            else:
                turns += [(95, 5, 0), (100, 0, 0)]
        check("status", *((*turn, 1, 15, 15) for turn in turns))
    elif kind == 26:
        check("actors", (9,), (12,))
        # Ground slot and type, then occupant slot and family, before and after.
        check("square", (119, 175, 128, 255), (125, 97, 128, 255), (126, 16, 128, 255),
              (128, 255, 7, 56), (128, 255, 8, 1), (128, 255, 9, 57))
        check("hp", (13,))
    elif kind == 27:
        check("aura", (10, 0, 1), (11, 0, 1), (13, 0, 1),
              (10, 128, 0), (11, 128, 0), (13, 0, 1))
        check("hp", (13,))
    elif kind == 28:
        check("rice", (119, 175, 0), (119, 175, 64), (119, 175, 64))
        require(939 in lookups, "missing Big Rice Ball name")
    elif kind == 30:
        start = int(phase[1:])
        end = BALANCES[start]
        check("gitan", (start,), (end,))
        require(values("check") == ([end & 0xFFFF] if start >= 65536 else []), f"{phase} drop check")
        if drops_letter(start, end):
            check("letter", (118, 19, 16))
            check("bag", (118, 121, 128))
            require(885 in lookups, f"{phase} missing Introduction Letter name")
        else:
            check("letter")
            require(885 not in lookups, f"{phase} unexpected Introduction Letter")


def verify(screens):
    image = en.DEVELOPMENT.read_bytes()
    for phase in CASES:
        rows = [line.split("\t") for line in (screens / phase / "trace.tsv").read_text().splitlines()]
        verify_visit(phase, rows, verify_lookups(rows, phase, image))
    print("PASS  eight traps, recovery, room effects, Gitan balances and Introduction Letter pickup")
    check_visuals(screens, TESTS / "trap_final.json")


if __name__ == "__main__":
    verify(replay(CASES, "trap-final-", "trap_final.lua"))
