#!/usr/bin/env python3
"""Verify the last nine monster families, including Match Cave companion actions."""
import build_english as en
from test import TESTS, check_visuals, verify_lookups
from test_abilities import replay
from test_monster_actions import attack, hit
from test_names import require

# Family ID, maximum HP, normal dialogue and low-HP dialogue.
TALK = {
    "dog": (208, 60, 3112, 3123),
    "hen": (214, 85, 3113, 3124),
    "cat": (215, 40, 3114, 3125),
}
CAT_HIT = [44, 2839, 507, 9]
CASES = {
    **{f"snake{i}": [2525, 2831 + (i - 1) * 32, 8] for i in range(1, 5)},
    **{f"boar{i}": [2526, 2837 + (i - 1) * 32, 8] for i in range(1, 5)},
    "beam": [2525, 2831, 8],
    "ten": [2526, 2837, 8],
    "eleven": [2526, 2837, 8],
    "rat": attack(2834) + hit(2834) + [3110, 2834],
    "water": attack(2835),
    "valley": attack(2835),
    "detour": attack(2836),
    "giant": attack(2932),
    **{name: [1673, normal] for name, (_, _, normal, _) in TALK.items()},
    **{name + "low": [1673, low] for name, (_, _, _, low) in TALK.items()},
    "keyaki": [1673, 3115],
    "seal": [3122, 2832, 312, 507],
    "glare": [3121, 2838, 53, 507],
    "growth": CAT_HIT * 3 + [38, 2839],
    "cap": CAT_HIT * 2,
}


def verify_visit(phase, rows):
    def check(key, *expected):
        actual = [tuple(map(int, v.split())) for _, k, v in rows if k == key]
        require(actual == list(expected), f"{phase} {key}: {actual}, expected {expected}")

    ids = CASES[phase]
    # Dialogue 1673 resolves the speaker's line via a second text lookup.
    messages = [i for i in ids if i < 400 or i in (1673, 2525, 2526, 3110, 3121, 3122)]
    queued = [int(v) for _, k, v in rows if k == "message"]
    rendered = [int(v) for t, k, v in rows if k == "text" and int(t) >= 1750]
    lookups = [int(v.split()[0]) for t, k, v in rows if k == "lookup" and int(t) >= 1750]
    require(queued == rendered == messages,
            f"{phase} queued {queued}, rendered {rendered}, expected {messages}")
    require(lookups == ids, f"{phase} lookups {lookups}, expected {ids}")

    # Position samples contain turn, Shiren XY, monster XY, monster terrain and Shiren HP.
    if phase.startswith(("snake", "boar")):
        rank = int(phase[-1])
        snake = phase.startswith("snake")
        amount = 5 * (rank + 1) if snake else 10 * rank
        check("damage", (19, amount))
        end = (21, 16, 16, 17) if snake else (20, 17, 19, 16)
        check("position", (0, 20, 17, 16, 17, 1, 200), (1, *end, 1, 200 - amount))
    elif phase in ("beam", "ten", "eleven"):
        check("damage", (19, 10))
        start = (0, 22, 15, 11, 15, 1, 200)
        if phase == "beam":
            check("position", start, (1, 32, 15, 11, 15, 1, 190))
        elif phase == "ten":
            check("position", (0, 21, 15, 11, 15, 1, 200), (1, 21, 15, 20, 16, 1, 190))
        else:
            check("position", start, (1, 22, 15, 12, 15, 1, 200), (2, 22, 15, 21, 16, 1, 190))
    elif phase == "rat":
        # Native sleep flags and the separate timed Sleep effect.
        rooms = {10: 5, 11: 5, 12: 3, 13: 5, 14: 3, 15: 5, 17: 2, 18: 5}
        before = [(i, room, int(i in (10, 11, 13, 17, 18)), 138) for i, room in rooms.items()]
        after = [(i, room, 0, 138) for i, room in rooms.items()]
        check("sleep", *before, *after)
        check("damage", (19, 3), (16, 2))
    elif phase in ("water", "valley", "detour", "giant"):
        family, rank, hp, route, amount = {
            "water": (211, 1, 35, 21, 13),
            "valley": (211, 1, 35, 10, 13),
            "detour": (212, 1, 7, 21, 1),
            "giant": (212, 4, 100, 10, 29),
        }[phase]
        check("spawn", (family, rank, hp, hp, route))
        check("damage", (19, amount))
        if phase == "water":
            check("tile", (176, 16))
            first = (1, 20, 17, 18, 17, 176, 200)
        elif phase == "giant":
            check("tile", (1, 16))
            first = (1, 20, 17, 18, 17, 1, 200)
        else:
            check("tile", (176, 128))
            first = (1, 20, 17, 18, 16, 1, 200)
        check("position", (0, 20, 17, 17, 17, 1, 200), first,
              (2, 20, 17, 19, 17, 1, 200), (3, 20, 17, 19, 17, 1, 200 - amount))
    elif ids[0] == 1673:
        if phase == "keyaki":
            family, hp, maximum = 217, 51, 51
        else:
            family, maximum, _, _ = TALK[phase.removesuffix("low")]
            hp = maximum // 4 + int(not phase.endswith("low"))
        check("spawn", (family, 1, hp, maximum, 10))
        check("talk", (4, hp))
        check("damage")
    elif phase == "seal":
        check("adjusted", (21, 32, 32, 22))
        check("roll", (0,))
        check("damage")
        # Ally HP, max, attack, then target HP, ability, defense and Mirage.
        sealed = (32, 32, 22, 200, 0, 0, 0)
        check("stats", (32, 32, 22, 200, 1, 15, 0), sealed, sealed, sealed)
    elif phase == "glare":
        check("adjusted", (21, 57, 57, 14))
        check("roll", (0,))
        check("damage")
        check("stats", (57, 57, 14, 200, 1, 15, 0), (57, 57, 14, 200, 1, 15, 10),
              (57, 57, 14, 200, 1, 15, 9))
    elif phase in ("growth", "cap"):
        check("adjusted", (21, 12, 12, 11))
        if phase == "growth":
            check("damage", (17, 4), (17, 5), (17, 5))
            expected = [(12, 11, 200), (14, 12, 196), (14, 12, 196),
                        (16, 13, 191), (18, 14, 186), (20, 15, 186)]
        else:
            check("damage", (17, 34), (17, 32))
            expected = [(99, 49, 200), (100, 50, 166), (100, 50, 166), (100, 50, 134)]
        check("stats", *((hp, 12, power, target, 1, 15, 0) for hp, power, target in expected))


def verify(screens):
    image = en.DEVELOPMENT.read_bytes()
    for phase in CASES:
        rows = [line.split("\t") for line in (screens / phase / "trace.tsv").read_text().splitlines()]
        verify_lookups(rows, phase, image)
        verify_visit(phase, rows)
    print(f"PASS  {len(CASES)} encounters from Staring Snake through Keyaki")
    check_visuals(screens, TESTS / "monster_final.json")


if __name__ == "__main__":
    verify(replay(CASES, "monster-final-", "monster_final.lua"))
