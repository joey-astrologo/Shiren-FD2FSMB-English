#!/usr/bin/env python3
"""Exercise Spinning Polygon through Teasing Monkey in private Mesen replays."""
import build_english as en
from test import TESTS, check_visuals, verify_lookups
from test_abilities import replay
from test_monster_actions import attack, hit
from test_names import require


def theft(kind, rank, name):
    # Umbrella takes staves, Parasol takes pots, the last two take either.
    if (kind, rank) in (("staff", 2), ("pot", 1)):
        return [2523, name]
    item = [888] if kind == "staff" else [956, 1181, 1182]
    return [2524, name] + item * 2


CASES = {
    **{f"polygon{i}": attack(name) + hit(name) + [211, name, 80 if i < 3 else 79]
       for i, name in enumerate((490, 683, 743, 2599), 1)},
    **{f"ant{i}": attack(name) for i, name in enumerate((492, 685, 745, 2601), 1)},
    "roid": (attack(493) + hit(493)) * 2,
    **{f"drem{i}": hit(name) + [8] for i, name in enumerate((494, 687, 747, 2603), 1)},
    "haboon": attack(495),
    "sneak": attack(2829),
    "monkey": [],
    "close": hit(2830),
    **{f"puffer{i}": attack(name) + hit(name) + [2521, name, 2522, 451]
       for i, name in enumerate((2826, 2858, 2890, 2922), 1)},
    **{f"{kind}{i}": attack(name) + hit(name) + theft(kind, i, name)
       for kind in ("staff", "pot")
       for i, name in enumerate((2827, 2859, 2891, 2923), 1)},
    "bronze4": [25, 787, 38, 2923, 2524, 2923, 888, 888],
    "todo4": [25, 800, 38, 2923, 174, 2923],
}


def verify_visit(phase, rows):
    def check(key, *expected):
        actual = [tuple(map(int, v.split())) for _, k, v in rows if k == key]
        require(actual == list(expected), f"{phase} {key}: {actual}, expected {expected}")

    # Ignore the opening journal and shield choice, then require every substitution.
    start = 1950 if phase in ("bronze4", "todo4") else 1750
    ids = CASES[phase]
    messages = [i for i in ids if i < 400 or 2521 <= i <= 2524]
    queued = [int(v) for _, k, v in rows if k == "message"]
    rendered = [int(v) for t, k, v in rows if k == "text" and int(t) >= start]
    lookups = [int(v.split()[0]) for t, k, v in rows if k == "lookup" and int(t) >= start]
    require(queued == rendered == messages,
            f"{phase} queued {queued}, rendered {rendered}, expected {messages}")
    require(lookups == ids, f"{phase} lookups {lookups}, expected {ids}")

    rank = int(phase[-1]) if phase[-1].isdigit() else 1
    if phase.startswith("polygon"):
        # Fullness is in tenths. Separate the spell from the normal turn cost.
        current, maximum = [(898, 1000), (698, 1000), (950, 950), (900, 900)][rank - 1]
        check("hunger", (2, 998, 1000), (2, current, maximum), (3, current - 1, maximum))
    elif phase.startswith("ant"):
        amount = (14, 24, 27, 40)[rank - 1]
        check("spawn", (41, rank, 18, 1 if rank < 3 else 2))
        check("damage", (19, amount))
        start_pos = (0, 20, 17, 18, 17, 1, 200)
        if rank < 3:
            check("position", start_pos, (1, 20, 17, 19, 17, 1, 200),
                  (2, 20, 17, 19, 17, 1, 200 - amount))
        else:
            check("position", start_pos, (1, 20, 17, 19, 17, 1, 200 - amount))
    elif phase == "roid":
        check("spawn", (42, 1, 17, 2))
        check("traps", (128, 128, 128), (246, 128, 128), (246, 128, 128), (246, 128, 246))
        check("position", (0, 20, 17, 17, 17, 1, 200), (1, 20, 17, 17, 17, 1, 200),
              (4, 20, 17, 19, 17, 1, 200), (7, 20, 17, 19, 17, 1, 160))
    elif phase.startswith("drem"):
        check("roll", (0,))
        check("damage", (16, 2 if rank == 1 else 1), (19, 5 * rank))
        check("position", (0, 20, 17, 21, 17, 1, 200),
              (1, 21 - rank, 17, 21, 17, 1, 201 - 5 * rank))
        floor = [128] * 4
        floor[4 - rank] = 119
        check("food", (119, 175, 128, 128, 128, 128), (255, 175, *floor))
    elif phase.startswith("puffer"):
        hp = 200 - (10, 23, 31, 44)[rank - 1]
        check("hp", (hp, 200), (hp - rank * 2, 200 - rank * 2))
    elif phase.startswith(("staff", "pot")):
        kind = 124 if phase.startswith("staff") else 192
        before = (255, 119, 128, kind, 4)
        after = (255, 255, 119, kind, 0 if rank == 4 else 3)
        if phase in ("staff2", "pot1"):
            check("item", before, before)
        else:
            check("item", before, after, after)
    elif phase in ("todo4", "bronze4"):
        held = (119, 125, 128, 124, 4)
        dropped = (119, 255, 125, 124, 0)
        if phase == "todo4":
            check("item", held, held)
        else:
            check("item", held, dropped, dropped)
    elif phase == "close":
        check("damage", (16, 2))
        check("position", (0, 20, 17, 21, 17, 1, 200), (1, 20, 17, 22, 16, 1, 200),
              (2, 20, 17, 23, 15, 113, 200))
    else:
        # Same starting gap. Turn, Shiren XY, enemy XY, terrain and Shiren HP.
        initial = (0, 20, 17, 17, 17, 1, 200)
        approach = (1, 20, 17, 18, 17, 1, 200)
        if phase == "haboon":
            check("damage", (19, 5))
            check("position", initial, approach, (2, 20, 17, 19, 17, 1, 200),
                  (3, 20, 17, 19, 17, 1, 195))
        elif phase == "sneak":
            check("damage", (19, 9))
            check("position", initial, approach, (2, 20, 17, 18, 17, 1, 200),
                  (3, 19, 17, 18, 17, 1, 191))
        elif phase == "monkey":
            check("damage")
            check("position", initial, (1, 20, 17, 16, 17, 1, 200),
                  (2, 20, 17, 15, 18, 113, 200), (3, 19, 17, 16, 17, 1, 200))


def verify(screens):
    image = en.DEVELOPMENT.read_bytes()
    for phase in CASES:
        rows = [line.split("\t") for line in (screens / phase / "trace.tsv").read_text().splitlines()]
        verify_lookups(rows, phase, image)
        verify_visit(phase, rows)
    print(f"PASS  {len(CASES)} encounters from Spinning Polygon through Teasing Monkey")
    check_visuals(screens, TESTS / "monster_moves.json")


if __name__ == "__main__":
    verify(replay(CASES, "monster-moves-", "monster_moves.lua"))
