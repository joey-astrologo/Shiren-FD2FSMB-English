#!/usr/bin/env python3
"""Compare Bigpot through Massacre messages with Mesen game state."""
import build_english as en
from test import TESTS, check_visuals, verify_lookups
from test_abilities import replay
from test_names import require

# Scroll name ID and messages following "Read ...".
CASES = {
    **{f"big{size}": (853, [18]) for size in (4, 9, 10)},
    "air1": (854, [9, 9]),
    "air20": (854, [9, 9]),
    "lock": (855, [132, 83, 42, 78]),
    "rewind": (856, [137]),
    "trap": (857, [140]),
    "broke": (858, [64, 30]),
    "hungry": (858, [64, 75]),
    "drained": (858, [64, 157]),
    "fast": (859, [355, 32, 8, 32, 8]),
    "sleep": (860, [32, 8, 32, 8]),
    "power": (861, [32, 8, 44, 9, 32, 8]),
    "control": (855, [132, 32, 8, 44, 9, 32, 8]),
    "wipe": (862, [7]),
}


def verify_visit(phase, rows):
    def check(key, *expected):
        actual = [tuple(map(int, v.split())) for _, k, v in rows if k == key]
        require(actual == list(expected), f"{phase} {key}: {actual}, expected {expected}")

    name, events = CASES[phase]
    menu = 2760 if phase == "rewind" else 1860
    commands = [int(v) for t, k, v in rows if k == "command" and menu <= int(t) < menu+60]
    require(commands == [14, 2, 1, 18], f"{phase} commands {commands}")
    queued = [int(v) for _, k, v in rows if k == "message"]
    rendered = [int(v) for t, k, v in rows if k == "text" and int(t) > menu
                and int(v) not in (365, 366, 367, 368)]  # bag and main menu
    require(queued == rendered == [26, *events],
            f"{phase} queued {queued}, rendered {rendered}, expected {[26, *events]}")
    lookups = [int(v.split()[0]) for t, k, v in rows if k == "lookup" and int(t) > menu]
    start = lookups.index(26)
    require(lookups[start:start+2] == [26, name], f"{phase} Read name in {lookups}")

    # The scroll is consumed. The second item moves into the first bag slot.
    other = 175 if phase == "lock" else 180
    size = int(phase[3:]) if name == 853 else 4
    end = min(size+1, 10) if name == 853 else size
    check("bag", (119, 125, name-764, other, size), (125, 255, 255, other, end))
    if name == 853:
        require(944 in lookups[start+2:], f"{phase} missing Holding Pot")
        return
    if phase == "lock":
        check("mouth", (1,))
        check("food", (1, 0, 125, 175), (2, 1, 125, 175), (2, 1, 255, 255))
        return
    if phase == "rewind":
        check("location", (2, 43, 27, 15, 0), (2, 43, 27, 5, 47), (2, 43, 27, 15, 0))
        return
    if phase == "trap":
        check("traps", (3, 0), (27, 3))
        return
    if name == 858:
        # HP, Power, Fullness in tenths, Gitan.
        power = 1 if phase == "drained" else 8
        food = 0 if phase == "hungry" else 1000
        coins = 0 if phase == "broke" else 80
        check("condition", (5, power, food, coins), (15, 8, 1000, coins or 7030))
        return

    # Check every generated monster before and immediately after the read,
    # including the ones outside the player's room.
    rooms = [5, 1, 3, 5, 3, 5, 5, 2, 5]
    hp = [5, 100, 6, 5, 6, 5, 6, 5, 5]
    if name == 854:
        rooms[3], hp[3] = 1, 100
    before = [(i, room, life, 0 if room == 1 else 140, 1)
              for i, (room, life) in enumerate(zip(rooms, hp), 10)]
    after = []
    bonus = 10 if phase == "air20" else 0
    for i, room, life, sleep, speed in before:
        if phase == "fast":
            speed = 2
        elif room == 1:
            if phase == "sleep":
                sleep, speed = 21, 2
            elif phase == "wipe":
                life = 0
            elif name == 854:
                life -= {13: 41, 11: 33}[i] + bonus
        after.append((i, room, life, sleep, speed))
    check("monster", *before, *after)

    # Turn, Shiren HP, adjacent Mamul HP, sleep, speed, Powerup, EXP, occupied square.
    first = (0, 150, 100, 0, 1, 0, 0, 11)
    if name == 854:
        check("damage", (13, 41+bonus), (11, 33+bonus))
        check("battle", first, (0, 150, 67-bonus, 0, 1, 0, 0, 11))
    elif phase == "fast":
        check("damage", (19, 1), (19, 1))
        check("battle", first, (0, 150, 100, 0, 2, 0, 0, 11), (1, 148, 100, 0, 2, 0, 0, 11))
    elif phase == "sleep":
        check("damage", (19, 1), (19, 1))
        check("battle", first, (0, 150, 100, 21, 2, 0, 0, 11), (1, 150, 100, 20, 2, 0, 0, 11),
              (21, 150, 100, 0, 2, 0, 0, 11), (22, 148, 100, 0, 2, 0, 0, 11))
    elif phase == "wipe":
        check("damage")
        check("battle", first, (0, 150, 0, 0, 1, 0, 2, 128), (1, 150, 0, 0, 1, 0, 2, 128))
    else:
        boost = int(phase == "power")
        damage = 5 if boost else 3
        check("damage", (19, 1), (11, damage), (19, 2))
        check("battle", first, (0, 150, 100, 0, 1, boost, 0, 11),
              (2, 148, 100-damage, 0, 1, boost, 0, 11))


def verify(screens):
    image = en.DEVELOPMENT.read_bytes()
    for phase in CASES:
        rows = [line.split("\t") for line in (screens / phase / "trace.tsv").read_text().splitlines()]
        verify_lookups(rows, phase, image)
        verify_visit(phase, rows)
    print(f"PASS  {len(CASES)} scroll scenarios from Bigpot through Massacre")
    check_visuals(screens, TESTS / "scroll_effects.json")


if __name__ == "__main__":
    verify(replay(CASES, "scroll-effects-", "scroll_effects.lua"))
