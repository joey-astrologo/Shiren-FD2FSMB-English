#!/usr/bin/env python3
"""Verify Hiding through Todo using item links, status, messages and Mesen screens."""
import build_english as en
from test import TESTS, check_visuals, verify_lookups
from test_abilities import replay
from test_names import require

# Pot name text ID and queued messages in order.
CASES = {
    "hide": (945, [230]),
    "control": (945, [32, 8]),
    "divide": (946, [203]),
    "last": (946, [203]),
    "strong": (947, [203]),
    "cap": (947, [203]),
    "back": (949, [209, 64, 155, 157]),
    "weak": (951, [203]),
    "zero": (951, [203]),
    "hand": (952, [203, 2747]),
    "free": (952, [203, 2747, 2748]),
    "hand1": (952, [203, 2746]),
    "worn": (952, [203, 2747]),
    "stuck": (952, [203, 2749]),
    "bottom": (953, [203]),
    "monster": (954, [209] + [32, 8] * 4),
    "change": (955, [203]),
    "todo": (957, [209, 258]),
    "plain": (957, [209, 259]),
}
UPSTAIRS = {"strong": 4, "cap": 5, "weak": 4, "zero": 0, "hand": 3}


def verify_visit(phase, rows):
    def check(key, *expected):
        actual = [tuple(map(int, v.split())) for _, k, v in rows if k == key]
        require(actual == list(expected), f"{phase} {key}: {actual}, expected {expected}")

    name, messages = CASES[phase]
    commands = [int(v) for t, k, v in rows if k == "command" and 1860 <= int(t) < 2000]
    menu = [34, 26 if messages[0] == 209 else 27, 2, 1, 18]
    require(commands == ([] if phase == "control" else menu), f"{phase} commands {commands}")
    queued = [int(v) for _, k, v in rows if k == "message"]
    rendered = [int(v) for t, k, v in rows if k == "text" and int(t) >= 2020
                and int(v) not in (365, 366, 367, 368)]  # item rows and menu labels
    expected = messages + ([384] if phase == "bottom" else [])  # Empty
    require(queued == messages and rendered == expected,
            f"{phase} queued {queued}, rendered {rendered}, expected {messages}, {expected}")
    if phase != "control":
        lookups = [int(v.split()[0]) for t, k, v in rows if k == "lookup" and int(t) >= 2020]
        first = lookups.index(messages[0])
        require(lookups[first+1] == name, f"{phase} pot name missing in {lookups}")

    # Three inventory slots followed by pot type, free space and contents head.
    equipped = phase in ("worn", "stuck")
    kind = name - 764
    space = 1 if phase in ("last", "hand1") else 4
    start = (119, 255 if phase == "todo" else 125, 124 if equipped else 255, kind, space, 255)
    after = (119, 125 if equipped else 255, 255, kind, space - 1, 124 if equipped else 125)
    if phase == "control":
        after = start
    elif phase in ("hide", "monster"):
        after = (125, 255, 255, 255, 4, 255)
    elif phase in ("back", "plain"):
        after = (119, 125, 255, kind, 3, 255)
    elif phase == "divide":
        after = (119, 255, 255, kind, 2, 125)
    elif phase == "bottom":
        after = (119, 255, 255, kind, 3, 255)
    check("bag", start, after, *([after] if phase in UPSTAIRS else []))

    # Item slot, type, flags, upgrade or count, identification, next link, first seal.
    power = {"weak": 7, "cap": 5}.get(phase, 3)
    sword = (125, 3, 104 if phase == "stuck" else 40, power, 1, 255, 28)
    if phase == "divide":
        check("item", sword, (125, 3, 40, 3, 1, 118, 28), (118, 3, 40, 3, 1, 255, 28))
    elif phase in UPSTAIRS:
        check("floor", (2,))
        check("item", sword, sword, (125, 3, 40, UPSTAIRS[phase], 1, 255, 28))
    elif phase == "bottom":
        check("item", sword, (125, 255, 40, 3, 1, 255, 28))
    elif phase == "change":
        check("item", sword, (125, 18, 128, 19, 0, 255, 0))
    elif phase in ("todo", "plain"):
        check("tile", (125 if phase == "todo" else 128,), (128,))
        check("item", sword, sword)
    elif phase == "back":
        check("health", (3, 2, 25), (15, 8, 0))
    elif phase == "monster":
        check("spawn", (21, 17, 56, 1), (19, 16, 56, 1), (19, 17, 56, 1), (21, 16, 1, 1))
        check("hp", (7,))
    elif name == 945:
        # Turn, Shiren XY, adjacent Mamul XY and Shiren HP.
        hit = (1, 20, 17, 19, 17, 14)
        end = [(1, 20, 17, 18, 17, 15), (20, 20, 17, 22, 31, 15)]
        check("position", (0, 20, 17, 19, 17, 15), *([hit, hit] if phase == "control" else end))
    else:
        check("item", sword, sword)

    if name == 952:
        # Turn, hand trapped flag, pot slot, timer and equipped weapon.
        if phase in ("hand1", "stuck"):
            weapon = 125 if phase == "stuck" else 255
            check("hand", (0, 0, 0, 0, weapon), (1, 0, 0, 0, weapon))
        else:
            extra = {"hand": [(0, 0, 119, 97, 255)],
                     "free": [(99, 1, 119, 1, 255), (100, 0, 119, 1, 255)]}
            check("hand", (0, 1, 119, 100, 255), (1, 1, 119, 99, 255), *extra.get(phase, []))


def verify(screens):
    image = en.DEVELOPMENT.read_bytes()
    for phase in CASES:
        rows = [line.split("\t") for line in (screens / phase / "trace.tsv").read_text().splitlines()]
        verify_lookups(rows, phase, image)
        verify_visit(phase, rows)
    print(f"PASS  {len(CASES)} pot scenarios from Hiding through Todo")
    check_visuals(screens, TESTS / "pot_effects.json")


if __name__ == "__main__":
    verify(replay(CASES, "pot-effects-", "pot_effects.lua"))
