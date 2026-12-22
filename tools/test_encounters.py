#!/usr/bin/env python3
"""Verify Gyazar through Kimen-Musha in private 1F controller replays."""
import build_english as en
from test import TESTS, check_visuals, verify_lookups
from test_abilities import replay
from test_names import require

# Expected message IDs and name lookups from the first message onward.
HONEY = (464, 657, 717, 2573)
RABBITS = ((214, 473), (2518, 666), (214, 726), (2384, 2582))
CASES = {
    "staff_gyazar": ([1, 9, 32, 8], [888, 454]),
    "staff_mamul": ([1, 32, 8], [888, 452]),
    "plain_pull": ([25, 3108, 46, 34, 32, 8], [787, 643, 451, 462, 451, 462, 462]),
    "anchor_pull": ([25, 3109], [787, 451]),
    "kigni": ([44, 9, 61, 300, 301], [463, 507, 507, 463, 656]),
    **{f"honey{i}": ([32, 8, 44, 9, 40, 55], [name, 451, name, name, 451])
       for i, name in enumerate(HONEY, 1)},
    "nduba": ([100, 32, 8], [466]),
    "iron2": ([32, 8], [467]),
    "iron3": ([32, 8], [467]),
    "tauros": ([226, 8, 44, 9, 32, 8], [472, 451, 472, 472]),
    **{f"rabbit{i}": ([spell], [name, 507])
       for i, (spell, name) in enumerate(RABBITS, 1)},
    "musha1": ([44, 9, 61, 7, 56, 44, 9], [451, 474, 474, 451, 451, 475]),
    "musha3": ([44, 9, 61, 7, 56, 44, 9], [451, 727, 727, 451, 451, 728]),
}


def verify_visit(phase, rows):
    def check(key, *expected):
        actual = [tuple(map(int, v.split())) for _, k, v in rows if k == key]
        require(actual == list(expected), f"{phase} {key}: {actual}, expected {expected}")

    messages, names = CASES[phase]
    queued = [int(v) for _, k, v in rows if k == "message"]
    rendered = [int(v) for _, k, v in rows if k == "text" and int(v) in messages]
    require(queued == rendered == messages,
            f"{phase} queued {queued}, rendered {rendered}, expected {messages}")
    first = next(i for i, (_, k, _) in enumerate(rows) if k == "message")
    ids = [int(v.split()[0]) for _, k, v in rows[first:] if k == "lookup"]
    require([i for i in ids if i in messages] == messages, f"{phase} message lookups {ids}")
    require([i for i in ids if i not in messages] == names, f"{phase} name lookups {ids}")
    if phase.startswith("staff_"):
        # Staff type, charges, target HP and ability flag.
        if phase == "staff_gyazar":
            check("seal", (124, 4, 35, 1), (124, 3, 33, 1))
            check("damage", (16, 2), (19, 15))
        else:
            check("seal", (124, 4, 5, 1), (124, 3, 5, 0))
            check("damage", (19, 1))
    elif phase.endswith("_pull"):
        check("roll", (86,))
        # Equipped shield, position, grabbing actor and its invisibility flag.
        start = (119, 20, 17, 255, 255)
        held = (119, 21, 16, 16, 0)
        if phase == "plain_pull":
            check("position", start, held, held)
            check("damage", (19, 6))
        else:
            check("position", start, start, (119, 19, 17, 255, 255))
            check("damage")
    elif phase == "kigni":
        check("promotion", (1, 40, 1, 60), (2, 60, 0, 60))
        check("damage", (17, 9))
    elif phase.startswith("honey"):
        rank = int(phase[-1])
        check("spawn", (13, rank, 19, 1))  # asleep before the fixture wakes it
        check("level", (10, 10), (10 - rank, 10 - rank))
    elif phase == "nduba":
        # Floor slot and type, occupant and family, bag, position and HP.
        check("reveal", (125, 231, 128, 0, 119, 255, 20, 17, 15),
              (128, 255, 9, 15, 119, 255, 20, 17, 8))
        check("damage", (19, 7))
    elif phase.startswith("iron"):
        check("damage", (19, 7))
        if phase == "iron2":
            check("reach", (0, 18, 17, 60), (1, 18, 17, 53))
        else:
            check("reach", (0, 17, 17, 60), (1, 18, 17, 60), (2, 18, 17, 53))
    elif phase == "tauros":
        check("damage", (19, 9), (16, 2), (19, 5))
    elif phase.startswith("rabbit"):
        # Bandit HP, aura, speed, coordinates and actor on the destination.
        rank = int(phase[-1])
        result = ((26, 0, 1, 17, 17, 17), (1, 128, 1, 41, 30, 17),
                  (51, 0, 1, 17, 17, 17), (1, 128, 2, 41, 30, 17))[rank - 1]
        check("target", (1, 0, 1, 17, 17, 17), result)
    elif phase.startswith("musha"):
        rank = int(phase[-1])
        check("form", (0, 23, rank, 1, 16), (1, 23, rank, 0, 128),
              (4, 23, rank, 0, 128), (5, 24, rank, 4 if rank == 1 else 7, 16))


def verify(screens):
    image = en.DEVELOPMENT.read_bytes()
    for phase in CASES:
        rows = [line.split("\t") for line in (screens / phase / "trace.tsv").read_text().splitlines()]
        verify_lookups(rows, phase, image)
        verify_visit(phase, rows)
    print("PASS  nine monster families, staff and shield controls, four Honey and rabbit ranks")
    check_visuals(screens, TESTS / "encounters.json")


if __name__ == "__main__":
    verify(replay(CASES, "encounters-", "encounters.lua"))
