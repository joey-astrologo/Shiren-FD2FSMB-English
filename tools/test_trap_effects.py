#!/usr/bin/env python3
"""Compare Trap > Step with the Floor tab, status counters, actors and inventory."""
import build_english as en
from test import TESTS, check_visuals, verify_lookups
from test_abilities import replay
from test_names import require

# Route, area, starting floor, expected exit, Floor tab label and remaining HP.
# The two Fei's Extra cases cover the disputed transition from 2F to 1F.
PITS = {
    "valley": (10, 9, 2, 2, 3415, 7),
    "extra_two": (5, 49, 2, 1, 3414, 7),
    "extra": (5, 49, 3, 2, 3414, 7),
    "pot": (6, 57, 2, 3, 3413, 8),
}
# Trap index (name ID minus 2784), then messages in controller order.
CASES = {
    "pitfall": (0, [321, 8]),
    "bear": (1, [322, 128, 128, 128, 128, 111]),
    "spring": (2, [323]),
    "poison": (4, [324, 148, 8, 160]),
    "sword": (5, [25, 325, 272]),
    "rust": (5, [25, 325, 139]),
    "sleep_gas": (6, [325, 238, 237, 62, 62, 62, 62, 109]),
    "mine": (7, [326, 8, 2399]),
    "trip": (8, [327, 95, 28]),
    "alarm": (9, [328, 241]),
    "summon": (10, [329, 233, 32, 8, 32, 8, 38, 32, 8]),
}
PHASES = (*PITS, *CASES)


def verify_visit(phase, rows):
    def values(key):
        return [v for _, k, v in rows if k == key]

    def check(key, *expected):
        actual = [tuple(map(int, v.split())) for v in values(key)]
        require(actual == list(expected), f"{phase} {key}: {actual}, expected {expected}")

    def messages(ids):
        got = list(map(int, values("message")))
        require(got == ids, f"{phase} messages: {got}, expected {ids}")
        require([int(v) for v in values("text") if int(v) in ids] == ids,
                f"{phase} queued messages did not render in order")

    lookups = [int(v.split()[0]) for v in values("lookup")]
    require(values("command")[-2:] == ["33", "8"], f"{phase} missing Step / Ignore")
    if phase in PITS:
        route, area, start, end, rule, hp = PITS[phase]
        check("trap", (224,))
        messages([321, 8] + ([314] if route == 5 else []))
        require([i for i in lookups if 3413 <= i <= 3415] == [rule], f"{phase} pitfall rule")
        # A fall may generate a new layout. Only a stay must preserve coordinates.
        locations = [tuple(map(int, v.split())) for v in values("location")]
        before, after = locations
        require(before[:3] == (route, start, area) and before[-1] == 15,
                f"{phase} wrong starting floor {before}")
        require(after[:3] == (route, end, area) and after[-1] == hp,
                f"{phase} wrong destination or damage {after}")
        if start == end:
            require(before[3:5] == after[3:5], f"{phase} changed position")
        require(list(map(int, values("area"))) == [9] + [area]*(1 + (start != end)),
                f"{phase} unexpected area load")
        return

    trap, ids = CASES[phase]
    check("trap", (224 + trap,))
    messages(ids)
    x, y = {"spring": (15, 26), "bear": (21, 17), "trip": (21, 17)}.get(phase, (20, 17))
    hp = {"pitfall": 8, "mine": 8, "poison": 8, "summon": 10}.get(phase, 15)
    check("location", (10, 1, 9, 20, 17, 15), (10, 1, 9, x, y, hp))
    check("area", (9,))

    # Bag slot, item type, upgrade, equipped weapon and shield, tile to the east.
    rice = (119, 175, 0, 255, 255, 128)
    if phase == "bear":
        check("hold", (5,))
        check("move", (4, 1, 20), (3, 2, 20), (2, 3, 20), (1, 4, 20), (0, 5, 20), (0, 6, 21))
    elif phase == "poison":
        check("power", (8,), (7,))
    elif trap == 5:
        item, weapon, shield = (3, 119, 255) if phase == "sword" else (23, 255, 119)
        check("item", (119, item, 2, weapon, shield, 128), (119, item, 1, weapon, shield, 128))
        require(764 + item in lookups, f"{phase} missing equipped item name")
    elif phase == "sleep_gas":
        check("sleep", (5, 0), (0, 5))
    elif phase == "mine":
        check("item", rice, (119, 179, 0, 255, 255, 128))
    elif phase == "trip":
        check("item", rice, (255, 175, 0, 255, 255, 119), rice)
        require(lookups[-2:] == [28, 939], "wrong item on pickup")
    elif phase == "alarm":
        check("monsters", (9, 5), (9, 0))
    elif phase == "summon":
        check("monsters", (9, 5), (13, 5))
        check("adjacent", (57, 20, 16), (57, 19, 17), (57, 21, 17), (57, 19, 16))
        require(lookups.count(508) == 4, "expected four Kid Tengu actions")


def verify(screens):
    image = en.DEVELOPMENT.read_bytes()
    for phase in PHASES:
        rows = [line.split("\t") for line in (screens / phase / "trace.tsv").read_text().splitlines()]
        verify_lookups(rows, phase, image)
        verify_visit(phase, rows)
    print("PASS  all three pitfall rules, including Fei's Extra 2F to 1F")
    print("PASS  ten traps, both rust targets, movement, turns, inventory and enemies")
    check_visuals(screens, TESTS / "trap_effects.json")


if __name__ == "__main__":
    verify(replay(PHASES, "trap-effects-", "trap_effects.lua"))
