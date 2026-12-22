#!/usr/bin/env python3
"""Verify Gaibara through Surprise with private Mesen replays."""
import build_english as en
from test import TESTS, check_visuals, verify_lookups
from test_abilities import replay
from test_names import require

# Item name ID and queued messages in order.
CASES = {
    "gaibara": (958, [203, 206]),
    "silly": (959, [203, 206]),
    "tough": (960, [203]),
    "stress": (961, [203, 206, 8]),
    "bless": (963, [203]),
    "curse": (964, [203]),
    "blessblank": (963, [203]),
    "curseblank": (964, [203]),
    "purify": (964, [203]),
    "bracer": (964, [203]),
    "heal": (965, [203, 64]),
    "full": (965, [203]),
    "dry": (966, [2494]),
    "refill": (966, [2495]),
    "trap": (966, [2496, 2502]),
    "sword": (966, [2497, 2500]),
    "boost": (966, [2497, 2501]),
    "store": (967, [207]),
    "loot": (967, [206]),
    "swarm": (967, [206] + [32, 8] * 3),
}

# Item kind, flags, upgrade or scroll data, first seal.
SWORD = (3, 40, 3, 28)
BLESSED = (3, 168, 3, 28)
CURSED = (3, 104, 3, 28)
BLANK = (104, 0, 255, 0)
PROTECTED = {"blessblank": BLANK, "curseblank": BLANK,
             "purify": (86, 0, 0, 0), "bracer": (155, 0, 0, 9)}


def verify_visit(phase, rows):
    def check(key, *expected):
        actual = [tuple(map(int, v.split())) for _, k, v in rows if k == key]
        require(actual == list(expected), f"{phase} {key}: {actual}, expected {expected}")

    name, messages = CASES[phase]
    queued = [int(v) for _, k, v in rows if k == "message"]
    rendered = [int(v) for t, k, v in rows if k == "text" and int(t) >= 2020
                and int(v) not in (365, 366, 367, 368)]  # inventory and menu
    expected = messages + ([384] if name == 965 else [])  # Empty
    require(queued == messages and rendered == expected,
            f"{phase} queued {queued}, rendered {rendered}, expected {messages}, {expected}")
    commands = [int(v) for t, k, v in rows if k == "command" and 1860 <= int(t) < 2000]
    require(commands == [34, 27, 2, 1, 18], f"{phase} commands {commands}")
    names = [int(v.split()[0]) for t, k, v in rows if k == "lookup" and 1770 <= int(t) < 1860]
    target = PROTECTED.get(phase, SWORD)
    require(name in names and 764 + target[0] in names, f"{phase} bag lookups {names}")

    # First two slots, pot kind, capacity remaining and contents head.
    kind = name - 764
    start = (119, 125, kind, 4, 255)
    filled = (119, 255, kind, 3, 125)
    if name <= 961:
        lost = phase == "tough"
        check("bag", start, filled, (255, 255, 255, 3 if lost else 4, 255))
        check("item", SWORD, SWORD, (255, *SWORD[1:]) if lost else SWORD)
        check("bounce", *([(119,)] if lost else []))
        check("landing", (128 if lost else 125, 240))
        check("hp", (15,), (15,), (8 if phase == "stress" else 15,))
        return

    check("hp", (2 if phase == "heal" else 15,), (10 if phase == "swarm" else 15,))
    if name in (963, 964):
        check("bag", start, filled)
        before, after = {"bless": (CURSED, BLESSED), "curse": (BLESSED, CURSED)}.get(
            phase, (target, target))
        check("item", before, after)
        icons = [int(v) for t, k, v in rows if k == "command" and int(t) == 2500]
        require(icons == [{"bless": 42, "curse": 40}.get(phase, 53)], f"{phase} icons {icons}")
    elif name == 965:
        check("bag", start, (119, 255, kind, 3, 255))
        check("item", SWORD, (255, *SWORD[1:]))
    elif name == 966:
        check("bag", start, start)
        check("item", SWORD, SWORD)
        # Route, terrain, floor object and water held, before, immediately and after.
        if phase in ("dry", "refill"):
            route = 10 if phase == "dry" else 21
            end = (route, 176, 128, 0 if phase == "dry" else 4)
            check("water", (route, 176, 128, 0), end, end)
        else:
            end = (10, 1, 128, 3)
            check("water", (10, 1, 204 if phase == "trap" else 128, 4), end, end)
            if phase == "sword":
                check("stats", (2, 2, 9), (2, 2, 1), (2, 2, 1))
            elif phase == "boost":
                check("stats", (3, 2, 17), (3, 35, 34), (3, 35, 17))
    else:
        check("item", SWORD, SWORD)
        if phase == "store":
            check("bag", start, start)
            return
        check("bag", start, (125, 255, 255, 8, 255))
        # Check generation separately from the items that landed on the floor.
        if phase == "loot":
            check("roll", (0,))
            check("spawn")
            check("drop", (2,), (151,), (171,), (103,))
            check("floor", (20, 16, 151), (21, 16, 103), (20, 17, 171), (21, 17, 2))
        else:
            check("roll", (1,))
            check("spawn", (21, 17, 1, 1), (20, 16, 1, 1), (21, 16, 56, 1), (22, 16, 1, 1))
            check("drop", (43,), (227,), (103,), (192,), (225,))
            check("floor", (20, 16, 192), (21, 16, 225), (22, 16, 103), (21, 17, 227))


def verify(screens):
    image = en.DEVELOPMENT.read_bytes()
    for phase in CASES:
        rows = [line.split("\t") for line in (screens / phase / "trace.tsv").read_text().splitlines()]
        verify_lookups(rows, phase, image)
        verify_visit(phase, rows)
    print(f"PASS  {len(CASES)} pot scenarios from Gaibara through Surprise")
    check_visuals(screens, TESTS / "pot_final.json")


if __name__ == "__main__":
    verify(replay(CASES, "pot-final-", "pot_final.lua"))
