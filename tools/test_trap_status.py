#!/usr/bin/env python3
"""Check Rice Ball through Large Mine against Shiren's state and rendered text."""
import build_english as en
from test import TESTS, check_visuals, verify_lookups
from test_abilities import replay
from test_names import require

# Trap index (name ID minus 2784) and messages in order, including recovery.
MINES = {"large": 15, "large3": 3, "large4": 4, "large40": 40}
START_HP = {**MINES, "spoil": 4, "grilled": 4, "rock20": 40}
CASES = {
    "rice": (12, [333, 234, 94]),
    "spin": (13, [331, 235, 103]),
    "hunger": (14, [332, 81]),
    "mirage": (15, [333, 236, 108]),
    "maker": (16, [325, 242]),
    "rock": (17, [333, 228, 8]),
    "rock20": (17, [333, 228, 8]),
    "spoil": (18, [332, 220, 221]),
    "grilled": (18, [332, 220, 340]),
    "slow": (19, [333, 229, 93]),
    **{name: (20, [334, 8, 57 if hp < 4 else 2399]) for name, hp in MINES.items()},
}


def recovery(phase):
    # World turn, rice timer, form, confusion, mirage and speed state.
    yield (0, 0, 0, 0, 0, 0)
    if phase == "slow":
        yield (0, 0, 0, 0, 0, 20)
        for turn in range(2, 20, 2):
            yield (turn, 0, 0, 0, 0, 86)
        yield (20, 0, 0, 0, 0, 0)
        return
    duration = 25 if phase == "mirage" else 10
    for turn in (0, *range(1, duration, 2)):
        left = duration - turn
        if phase == "rice":
            yield (turn, left, 55, 0, 0, 0)
        elif phase == "spin":
            yield (turn, 0, 0, left, 0, 0)
        else:
            yield (turn, 0, 0, 0, left, 0)
    yield (duration, 0, 0, 0, 0, 0)


def verify_visit(phase, rows, lookups):
    def values(key):
        return [int(v) for _, k, v in rows if k == key]

    def check(key, *expected):
        actual = [tuple(map(int, v.split())) for _, k, v in rows if k == key]
        require(actual == list(expected), f"{phase} {key}: {actual}, expected {expected}")

    trap, ids = CASES[phase]
    require(values("command")[4:6] == [33, 8], f"{phase} missing Step / Ignore")
    require(values("message") == ids, f"{phase} messages {values('message')}, expected {ids}")
    require([i for i in values("text") if i in ids] == ids and set(ids) <= lookups,
            f"{phase} missing or out-of-order messages")

    # HP, bag slot, item, Fullness and maximum in tenths, tile under Shiren.
    hp = START_HP.get(phase, 15)
    food = 179 if phase == "grilled" else 175
    tile = 224 + trap
    before = (hp, 119, food, 1000, 1000, tile)
    after = (hp, 119, food, 1000, 1000, 128)
    if phase == "hunger":
        check("state", before, (15, 119, 175, 900, 1000, 128), (15, 119, 175, 899, 1000, 128))
        return
    if phase == "maker":
        check("traps", (26, 3))
    elif trap == 17:
        level, roll = (20, 23) if phase == "rock20" else (1, 8)
        check("bounds", (level, level // 2 + 5, level + 8))
        check("rolled", (roll,))
        after = (hp - roll, 119, food, 1000, 1000, tile)
    elif trap == 18:
        result = 176 if phase == "spoil" else 179
        after = (hp, 119, result, 1000, 1000, 128)
        require(764 + result in lookups, f"{phase} wrong rice ball in Tools")
    elif trap == 20:
        remaining = hp // 4
        check("mine", (hp, 0))  # unprotected
        check("damage", (hp - remaining,))
        after = (remaining, 119, 179 if remaining else food, 1000, 1000, 128 if remaining else tile)
    else:
        check("status", *recovery(phase))
    check("state", before, after)


def verify(screens):
    image = en.DEVELOPMENT.read_bytes()
    for phase in CASES:
        rows = [line.split("\t") for line in (screens / phase / "trace.tsv").read_text().splitlines()]
        verify_visit(phase, rows, verify_lookups(rows, phase, image))
    print("PASS  nine traps, four recoveries, Fullness, trap placement, damage and food")
    check_visuals(screens, TESTS / "trap_status.json")


if __name__ == "__main__":
    verify(replay(CASES, "trap-status-", "trap_status.lua"))
