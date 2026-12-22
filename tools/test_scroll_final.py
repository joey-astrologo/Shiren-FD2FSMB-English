#!/usr/bin/env python3
"""Compare Time Bomb through Introduction Letter with v2.48 game state in Mesen."""
import build_english as en
from test import TESTS, check_visuals, verify_lookups
from test_abilities import replay
from test_names import require

# Name ID and the gameplay messages, in order.
CASES = {
    "bomb": (875, [28, 31, 8, 2399]),
    "readbomb": (875, [26, 2740]),
    "haven": (876, [28, 31]),
    "control": (882, [28, 31, 32, 8]),
    "readhaven": (876, [26, 85]),
    "gather": (877, [26, 124, 32, 8, 32, 8, 32, 8]),
    "wake": (878, [26, 151]),
    "rice": (879, [26, 21]),
    "back": (880, [26]),
    "foe": (882, [26, 116]),
    "item": (883, [26, 115]),
    "aura": (884, [26, 3107]),
    "letter": (885, [26, 2732]),
    "loose": (885, []),
    "stored": (885, []),
    "cursed": (885, []),
    "written": (868, []),
}


def verify_visit(phase, rows):
    def check(key, *expected):
        actual = [tuple(map(int, v.split())) for _, k, v in rows if k == key]
        require(actual == list(expected), f"{phase} {key}: {actual}, expected {expected}")

    name, events = CASES[phase]
    queued = [int(v) for _, k, v in rows if k == "message"]
    # Separate the Return result parchment from the dungeon messages.
    rendered = [int(v) for t, k, v in rows if k == "text" and int(t) > 1602
                and int(v) not in (365, 366, 367, 368) and (phase != "back" or int(t) < 2600)]
    require(queued == rendered == events,
            f"{phase} queued {queued}, rendered {rendered}, expected {events}")

    if phase in ("loose", "stored", "cursed", "written"):
        stored = phase == "stored"
        active = phase in ("loose", "cursed")
        bag = (125, 255, 121, 180) if stored else (119, 125, name-764, 180)
        check("bag", bag, bag)
        # The fifth character occupies the curse byte on a written Blank Scroll.
        flags = 64 if phase == "cursed" else 0
        if phase == "written":
            codes = {c: n for n, c in en.LATIN.items()}
            spelling = tuple(codes[c] for c in "LETTER")
            check("spelling", spelling, spelling)
            flags = spelling[4]
        contents = 119 if stored else 255
        check("stock", (4, 9, flags, contents, 255), (4, 10, flags, contents, 4 if active else 255))
        check("roll", (211,))
        check("override", (int(active),))
        if not active:
            check("eligible")
            check("letter")
        else:
            check("eligible", (8,))
            check("letter", (1,))
        return

    placed = phase in ("bomb", "haven", "control")
    menu = 2170 if placed else 1860
    commands = [int(v) for t, k, v in rows if k == "command" and menu <= int(t) < menu+60]
    require(commands == [14, 2, 1, 18], f"{phase} commands {commands}")
    lookups = [int(v.split()[0]) for t, k, v in rows if k == "lookup" and int(t) > 1602]
    for action in ([28, 31] if placed else [26]):
        require((action, name) in zip(lookups, lookups[1:]), f"{phase} name in {lookups}")

    # Bag slots followed by the item types in records 119 and 125.
    before = (119, 125, name-764, 3 if phase == "rice" else 175)
    after = (125, 255, name-764 if phase in ("haven", "control") else 255,
             179 if phase == "bomb" else 175)
    if phase == "back":
        check("bag", before, after, after)
        check("location", (9, 20, 17), (8, 29, 17))
        require(any(k == "text" and v == "1293" for _, k, v in rows), "missing Return result")
        return
    check("bag", before, after)
    if placed:
        # Turn, pickup flag, ground item, remaining fuse, HP, and rice ball type.
        flag = 0 if phase == "control" else 128
        initial = [(0, 0, 128, 0, 15, 175), (2, flag, 128, 0, 15, 175)]
        if phase == "bomb":
            countdown = [(turn, flag, 119, 7-turn, 15, 175) for turn in range(2, 7)]
            check("ground", *initial, *countdown, (7, flag, 128, 0, 8, 179))
            check("damage", (19, 7))
        else:
            protected = phase == "haven"
            check("ground", *initial, (2, flag, 119, 0, 15, 175),
                  (3, flag, 119, 0, 15 if protected else 13, 175))
            check("adjacent", (20, 17, 128 if protected else 11, 0))
            if protected:
                check("damage")
            else:
                check("damage", (19, 2))
    elif phase == "gather":
        check("monsters", (9, 0, 15), (12, 3, 15), (12, 3, 11))
        check("damage", (19, 1), (19, 1), (19, 2))
    elif phase == "wake":
        check("sleep", *((i, int(before_read and i in (10, 11, 13, 17, 18)), 140 if i == 12 else 0)
                         for before_read in (True, False) for i in range(10, 19)))
    elif phase in ("foe", "item", "aura"):
        active = tuple(int(phase == test) for test in ("foe", "item", "aura"))
        check("flags", (1, 0, 0, 0), (1, *active), (2, 0, 0, 0))
        if phase == "aura":
            check("auras", (9,), (0,))


def verify(screens):
    image = en.DEVELOPMENT.read_bytes()
    for phase in CASES:
        rows = [line.split("\t") for line in (screens / phase / "trace.tsv").read_text().splitlines()]
        verify_lookups(rows, phase, image)
        verify_visit(phase, rows)
    print(f"PASS  {len(CASES)} scroll scenarios from Time Bomb through Introduction Letter")
    check_visuals(screens, TESTS / "scroll_final.json")


if __name__ == "__main__":
    verify(replay(CASES, "scroll-final-", "scroll_final.lua"))
