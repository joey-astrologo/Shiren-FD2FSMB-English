#!/usr/bin/env python3
"""Verify Ghost Musha through Impasse Dragon in private 1F controller replays."""
import build_english as en
from test import TESTS, check_visuals, verify_lookups
from test_abilities import replay
from test_names import require


def hit(name):
    return [44, 451, name, 9]


def attack(name):
    return [32, name, 8]


def defeat(name, level=True):
    return hit(name) + [61, name, 7] + ([56, 451] if level else [])


# Ordered message and substitution IDs. Only messages are below 400 here.
CASES = {
    "ghost1": [266, 475, 507, 300, 507, 301, 700],
    "ghost3": [266, 728, 507, 300, 507, 301, 700],
    "threshold4": hit(2585) + [302, 2585, 301, 477],
    "above4": hit(2585) + attack(2585) * 2,
    "chicken": defeat(477),
    "owl": defeat(478),
    "spare": hit(478) + attack(478),
    "gator1": attack(479),
    "gator2": attack(672) * 2,
    "gator3": attack(732) * 3,
    "gator4": attack(2588) * 3 + [38, 2588],
    "peetan3": hit(733) + [3, 733],
    "peetan4": hit(2589) + [3, 2589],
    "drop1": defeat(480, level=False) + [28, 938],
    "drop3": defeat(733) + [28, 942],
    "drop4": defeat(2589) + [28, 1134, 1181, 1182],
    "front": hit(481) + attack(481),
    "rear": defeat(481),
    "bell1": [213, 482],
    "bell4": [213, 2591],
    "chorus4": (attack(2591) + (hit(2591) + attack(2591)) * 4
                + hit(2591) + [213, 2591] + attack(2576)),
    "leap": hit(483) + attack(483),
    "solo": attack(483),
}


def verify_visit(phase, rows):
    def check(key, *expected):
        actual = [tuple(map(int, v.split())) for _, k, v in rows if k == key]
        require(actual == list(expected), f"{phase} {key}: {actual}, expected {expected}")

    expected = CASES[phase]
    messages = [i for i in expected if i < 400]
    queued = [int(v) for _, k, v in rows if k == "message"]
    rendered = [int(v) for t, k, v in rows if k == "text" and int(t) >= 1750]
    ids = [int(v.split()[0]) for t, k, v in rows if k == "lookup" and int(t) >= 1750]
    require(queued == rendered == messages,
            f"{phase} queued {queued}, rendered {rendered}, expected {messages}")
    require(ids == expected, f"{phase} lookups {ids}, expected {expected}")

    if phase.startswith("ghost"):
        # Possessor HP, both squares, then host family, rank and HP.
        hp = 4 if phase == "ghost1" else 7
        check("host", (hp, 16, 17, 56, 1, 5), (0, 128, 17, 56, 2, 10))
        check("damage")
    elif phase == "threshold4":
        check("spawn", (25, 4, 36, 105, 2))
        check("damage", (16, 1))
        check("create", (21, 17, 26, 1))
        # Turn, family, rank, HP, coordinates and speed.
        check("form", (0, 26, 1, 4, 21, 17, 2), (1, 26, 1, 4, 23, 15, 2))
    elif phase == "above4":
        check("spawn", (25, 4, 37, 105, 2))
        check("damage", (16, 1), (19, 48), (19, 52))
        check("create")
        check("form", (0, 25, 4, 36, 21, 17, 2), (1, 25, 4, 36, 21, 17, 2))
    elif phase == "chicken":
        check("spawn", (26, 1, 4, 4, 2))
        check("damage", (16, 4))
        check("reward", (0, 128, 6))
    elif phase == "owl":
        check("damage", (16, 1))
        check("room", (1, 1, 1), (1, 0, 0))
    elif phase == "spare":
        check("damage", (16, 1), (19, 5))
        check("room", (1, 1, 4), (1, 1, 3))
    elif phase.startswith("gator"):
        hits = ((2,), (11, 12), (26, 27, 31), (30, 30, 35))[int(phase[-1]) - 1]
        check("damage", *((19, amount) for amount in hits))
        check("round", (1, 160 - sum(hits)))
    elif phase.startswith("peetan"):
        rank = int(phase[-1])
        speed = rank - 1
        check("spawn", (29, rank, 10, 10, speed))
        check("damage", (16, 1))
        check("location", (1, 15, 26, 16, 9), (2, 15 + speed, 26, 16, 9))
    elif phase.startswith("drop"):
        item = {"drop1": 174, "drop3": 178, "drop4": 192}[phase]
        check("drop", (126, item, 255))
        check("bag", (126, item, 128))
    elif phase in ("front", "rear"):
        check("spawn", (30, 1, 30, 30, 1))
        if phase == "front":
            check("facing", (4,))
            check("damage", (16, 1), (19, 27))
            check("hp", (29,))
        else:
            check("facing", (0,))
            check("damage", (16, 30))
            check("hp", (0,))
    elif phase in ("bell1", "bell4", "chorus4"):
        helpers = {
            "bell1": [(18, 16, 56, 1)],
            "bell4": [(18, 16, 203, 4), (19, 16, 213, 4)],
            "chorus4": [(18, 16, 2, 4), (19, 16, 16, 4), (20, 16, 38, 4)],
        }[phase]
        if phase == "chorus4":
            check("call")  # no forced decision
        else:
            check("call", (0,))
        if len(helpers) > 1:
            check("count", (len(helpers),))
        check("create", *helpers)
        check("helper", *reversed(helpers))  # allocated in descending slot order
    elif phase == "leap":
        # Occupants west to east, dragon X and Shiren HP.
        check("line", (17, 16, 19, 128, 19, 160), (17, 128, 19, 16, 21, 160))
        check("damage", (16, 2), (19, 5))
    elif phase == "solo":
        check("line", (128, 16, 19, 128, 19, 160), (128, 16, 19, 128, 19, 155))
        check("damage", (19, 5))


def verify(screens):
    image = en.DEVELOPMENT.read_bytes()
    for phase in CASES:
        rows = [line.split("\t") for line in (screens / phase / "trace.tsv").read_text().splitlines()]
        verify_lookups(rows, phase, image)
        verify_visit(phase, rows)
    print(f"PASS  {len(CASES)} encounters from Ghost Musha through Impasse Dragon")
    check_visuals(screens, TESTS / "monster_actions.json")


if __name__ == "__main__":
    verify(replay(CASES, "monster-actions-", "monster_actions.lua"))
