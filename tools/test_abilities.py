#!/usr/bin/env python3
"""Compare monster messages with inventory, money and status in Mesen."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import tempfile

import build_english as en
from test import TESTS, check_visuals, verify_lookups
from test_names import BLANK, play, require

# Gaze name text ID and starting HP.
REFLECTIONS = {"echo": (489, 30), "super_echo": (682, 51), "hyper_echo": (742, 60),
               "ultra_echo": (2598, 85), "echo_seal": (489, 30)}
MESSAGES = {
    "gaze": [25, 47, 44, 9, 303],
    "gaze_chain": [25, 47, 172, 303, 47, 26, 87, 303, 38],
    "gaze_herb": [25, 47, 24, 63, 160, 356, 303],
    "gaze_staff": [25, 47, 1, 303],
    **{phase: [25, 47, 4] for phase in REFLECTIONS},
    "clarity": [27, 32, 8, 2381],
    "both": [27, 32, 8, 25, 2381],
    "calm": [27, 2381],
    "herb_hit": [27, 20, 63, 160, 356],
    "antidote": [25, 20, 63, 187, 356],
    "drainproof": [27, 20, 63, 2381, 356],
    "poison_drop": [27, 22, 28],
    "dizzy": [27, 4, 32, 8, 103],
    "clear_mind": [27, 216],
    "sleepy": [27, 106, 62, 62, 62, 109],
    "alert": [27, 2380],
    "frenzy": [27, 256, 44, 9, 32, 8, 57],
    "misfire": [27, 2422, 28],
    "confusion_drop": [27, 2422, 28],
    "sleep_drop": [27, 2422, 28],
    "seed_drop": [27, 2422, 28],
    "disarm": [25, 32, 8, 38, 22, 28, 25, 32, 8],
    "stuck": [25, 98, 138, 32, 8, 38, 22, 28],
    "no_grip": [27, 25, 22],
    "grip": [27, 25, 2381],
    "grip_seal": [27, 25, 2381],
    "katana": [25, 22],
    "wrist": [27, 22],
    "arrows": [25, 22],
    "theft": [25, 43] + [32, 8]*2,
    "guarded": [25] + [174, 32, 8]*3,
    "gitan": [43],
    "rice": [38, 267],
    "weed": [20, 8, 20, 8, 22, 20, 8, 268, 24, 92, 20, 8],
    "pot": [20, 269, 32, 8] + [20, 269]*3 + [38, 20, 8],
    "curse": [25, 32, 8, 38, 2398, 13],
    "purify": [25, 32, 8, 38, 2398, 26, 2397, 2398],
    "bless": [27, 25, 212],
    "rust": [25] + [174, 174, 52, 139]*2 + [52, 139],
    "leather": [25] + [174, 174, 52, 169]*2 + [52, 169],
    "coat": [27, 25, 52, 215],
    "chrome": [25, 26, 2468, 174, 52, 169],
    "strip": [25, 26, 2468, 174, 52, 2513] + [174]*5 + [52, 139],
}
# Check arguments in order. Both thefts use ID 43, with a different
# actor and a different item formatter. The pot is still unidentified.
POT_NAME = [2676, 1181, 1182]
# For a missed throw, check the name in the message, Floor menu,
# pickup message and second bag slot.
DAIKON_DROPS = {"poison_drop": 61, "misfire": 62, "confusion_drop": 62,
                "sleep_drop": 63, "seed_drop": 52}
DAIKON_GEAR = {
    "calm": 160,
    "herb_hit": 152, "antidote": 24, "drainproof": 172, "poison_drop": 170,
    "dizzy": 152, "clear_mind": 160, "sleepy": 152, "alert": 173, "frenzy": 152,
    "misfire": 170, "confusion_drop": 152, "sleep_drop": 152, "seed_drop": 152,
}
LOOKUPS = {
    "gaze": [25, 787, 47, 489, 44, 451, 489, 9, 303],
    "gaze_chain": [25, 787, 47, 489, 172, 787, 303, 47, 489, 26, 851, 87, 787,
                   303, 38, 489, 365, 787],
    "gaze_herb": [365, 825, 25, 787, 47, 489, 24, 825, 63, 160, 356, 303],
    "gaze_staff": [365, 1096, 25, 787, 47, 489, 1, 1096, 303],
    **{phase: [25, 787 if phase == "echo_seal" else 795, 47, name, 4, name]
       for phase, (name, hp) in REFLECTIONS.items()},
    "clarity": [27, 924, 32, 489, 8, 2381, 365, 924, 365, 851],
    "both": [27, 924, 32, 489, 8, 25, 795, 2381, 365, 924, 365, 795],
    "calm": [27, 924, 2381],
    "herb_hit": [27, 916, 20, 825, 451, 63, 160, 356],
    "antidote": [25, 788, 20, 825, 451, 63, 187, 788, 356],
    "drainproof": [27, 936, 20, 825, 451, 63, 2381, 356],
    "dizzy": [27, 916, 4, 451, 32, 661, 8, 103],
    "clear_mind": [27, 924, 216],
    "sleepy": [27, 916, 106, 62, 62, 62, 109],
    "alert": [27, 937, 2380],
    "frenzy": [27, 916, 256, 451, 44, 451, 2577, 9, 32, 2577, 8, 57, 451],
    **{phase: [27, 764 + DAIKON_GEAR[phase], 22 if kind == 61 else 2422,
               764 + kind, 365, 764 + kind, 28, 764 + kind, 365, 764 + DAIKON_GEAR[phase],
               365, 764 + kind] for phase, kind in DAIKON_DROPS.items()},
    "disarm": [25, 787, 32, 470, 38, 470, 22, 787, 28, 787, 365, 787, 25, 787, 32, 470, 365, 787],
    "stuck": [25, 3117, 787, 98, 3117, 787, 138, 32, 470, 38, 470, 22, 3117, 787,
              28, 3117, 787, 365, 787],
    "no_grip": [27, 916, 25, 787, 22, 787, 365, 916],
    "grip": [27, 926, 25, 787, 2381, 365, 926, 365, 787],
    "grip_seal": [27, 916, 25, 787, 2381, 365, 916, 365, 787],
    "katana": [767, 25, 767, 22, 767],
    "wrist": [916, 27, 916, 22, 916],
    "arrows": [1185, 780, 25, 780, 22, 1185, 780],
    "theft": [787, 851, 25, 787, 43, 461, 451, 851, 787],
    "guarded": [800, 851, 25, 800] + [174, 461]*3 + [800, 851],
    "gitan": [43, 456, 451, 993],
    "rice": [38, 679, 267, 851, 939],
    "weed": [20, 828, 451, 22, 828, 268, 851, 365, 828, 24, 828, 92],
    "pot": ([20, 828, 451, 269] + POT_NAME)*4 + [38, 689, 20, 828, 451, 8]
           + POT_NAME + [365, 828]*4,
    "curse": [25, 787, 32, 487, 2398, 3117, 787, 13, 3117, 787, 365, 787],
    "purify": [25, 787, 2398, 3117, 787, 26, 850, 2397, 2398, 3117, 787, 365, 787],
    "bless": [27, 919, 25, 787, 212, 487, 365, 919, 365, 787],
    "rust": [25, 787] + [52, 460, 139]*3 + [365, 787],
    "leather": [25, 786] + [52, 460, 169, 786]*3 + [365, 786],
    "coat": [27, 916, 25, 787, 52, 460, 215, 365, 916, 365, 787],
    "chrome": [25, 787, 26, 872, 2468, 787, 52, 460, 169, 787, 365, 787],
    "strip": [25, 787, 26, 872, 2468, 787, 52, 713, 2513, 1350, 52, 713, 139, 365, 787],
}
# Three (slot, type) pairs per snapshot, for bag entries 1 and 2 and
# the monster's held item. Check the same scroll transfers to the thief.
EMPTY = (255, 255)
SCROLL = (119, 87) + EMPTY*2
STOLEN = (118, 23) + EMPTY + (125, 87)
INVENTORY = {
    "theft": [(118, 23, 125, 87, 126, 89), STOLEN, STOLEN],
    "guarded": [(118, 36, 125, 87, 126, 89)]*3,
    "gitan": [(118, 87) + EMPTY + (slot, 229) for slot in (126, 117)],
    "rice": [SCROLL, (119, 175) + EMPTY*2],
    "weed": [SCROLL, (119, 64) + EMPTY*2, EMPTY*3],
    "pot": [(119, 180) + EMPTY*2]*6,
}


def check_gaze(phase, records):
    def check(key, expected):
        actual = records(key)
        require(actual == expected, f"{phase} {key} expected {expected}, got {actual}")

    # Each cast sets Shiren's one-action flag, confuses Gaze, or is blocked.
    states = [(0, 0)]
    rolls, choices, slots = [76], [], []
    first = 23
    second = {"gaze_herb": 61, "gaze_staff": 124, "both": 31}.get(phase, 87)
    # Equipped slots, HP, Power, slowdown, Gaze HP, remaining charges, ability flag.
    if phase in REFLECTIONS:
        first = 23 if phase == "echo_seal" else 31
        states += [(0, 10), (0, 9)]
        result = (119, 255, 15, 8, 0, REFLECTIONS[phase][1], 0, 1)
    elif phase in ("clarity", "both"):
        first = 160
        rolls = [95, 84] if phase == "both" else [253, 42]
        result = (125 if phase == "both" else 255, 119, 6, 8, 0, 30, 0, 1)
    else:
        states += [(1, 0), (0, 0)] * (2 if phase == "gaze_chain" else 1)
        if phase == "gaze":
            choices = [0]
            result = (119, 255, 15, 8, 0, 28, 0, 1)
        elif phase == "gaze_chain":
            rolls += [55, 104]
            choices, slots = [16, 32], [0, 1]
            result = (255, 255, 15, 8, 0, 30, 0, 1)
        else:
            choices, slots = [16], [1]
            result = {"gaze_herb": (119, 255, 10, 7, 20, 30, 0, 1),
                      "gaze_staff": (119, 255, 15, 8, 0, 30, 3, 0)}[phase]
    for key, values in (("roll", rolls), ("choice", choices), ("slot", slots)):
        check(key, [(v,) for v in values])
    check("hypnosis", states)
    before = (119, first, 125, second) + EMPTY
    consumed = (119, first) + EMPTY*2
    if phase == "gaze_chain":
        # After removal, after reading, and after returning to the bag.
        check("inventory", [before, before, consumed, consumed])
        check("outcome", [result]*3)
    else:
        check("inventory", [before, consumed if phase == "gaze_herb" else before])
        check("outcome", [result])


def check_daikon(phase, records):
    def check(key, expected):
        actual = records(key)
        require(actual == expected, f"{phase} {key} expected {expected}, got {actual}")

    gear = DAIKON_GEAR[phase]
    drop = DAIKON_DROPS.get(phase)
    poison = phase in ("herb_hit", "antidote", "drainproof", "poison_drop")
    check("inventory", [(119, gear) + EMPTY*2])
    check("throw", [(16,)])
    check("projectile", [(61,)] if poison else [])
    # Level 1 and Misfire bypass the higher levels' hit roll.
    check("aim", [] if poison or gear == 170 else [(96 if drop else 95,)])
    check("landing", [(drop,)] if drop and not poison else [])

    # Equipped shield/bracer, floor slot/type, second bag slot/type.
    worn = (119, 255) if gear == 24 else (255, 119)
    vacant = (128, 255)
    items = [EMPTY + vacant + EMPTY]
    if drop:
        items += [worn + (118, drop) + EMPTY, worn + vacant + (118, drop)]
    else:
        items.append(worn + vacant + EMPTY)
    check("items", items)

    # HP, Power, slowdown, confusion, sleep, frenzy and Shiren's X.
    states = [(15, 8, 0, 0, 0, 0, 20)]
    if poison and not drop:
        states.append((10, 7 if phase == "herb_hit" else 8, 20, 0, 0, 0, 20))
    elif phase == "dizzy":
        states += [(15, 8, 0, turns, 0, 0, 20) for turns in range(5, 0, -1)]
        states += [(2, 8, 0, turns, 0, 0, 20) for turns in (1, 0)]
    elif phase == "sleepy":
        states += [(15, 8, 0, 0, turns, 0, 20) for turns in (3, 2, 1, 0)]
    elif phase == "frenzy":
        states += [(15, 8, 0, 0, 0, turns, x) for turns, x in
                   ((15, 20), (14, 19), (13, 18), (12, 18))]
        states.append((0, 8, 0, 0, 0, 12, 18))
    check("condition", states)


# Single-item encounters. Type, flags, amount, first seal, equipped slot
# (weapon, shield, bracer, arrows), and the landing row on the test floor.
DROPS = {
    "disarm": (23, 5, 2, 0, 1, 17),
    "stuck": (23, 5 | 0x40, 2, 0, 1, 17),
    "katana": (3, 5, 2, 0, 0, 17),
    "wrist": (152, 2, 0, 6, 2, 18),
    "arrows": (16, 0, 17, 0, 3, 17),
}
# Bracer type, flags and first two seals, with the same shield and attack roll.
BRACERS = {
    "no_grip": (152, 2, 6, 0),
    "grip": (162, 2, 34, 0),
    "grip_seal": (152, 2 | 0x20, 6, 34),
}


def check_armor(phase, records):
    def check(key, expected):
        actual = records(key)
        require(actual == expected, f"{phase} {key} expected {expected}, got {actual}")

    # Each location records Shiren's coordinates and four equipment slots,
    # then any floor coordinates containing the tracked item.
    empty = (255,)*4
    start = (20, 17) + empty
    if phase in BRACERS:
        kind, flags, first, second = BRACERS[phase]
        protected = phase != "no_grip"
        gear = [(119, kind, flags, 0, a, first, second, 125, 23, 6, 2, b, 0, 0)
                for a, b in ((0, 0), (1, 0), (1, 1))]
        bracer = (20, 17, 255, 255, 119, 255)
        both = (20, 17, 255, 125, 119, 255)
        check("roll", [(51,)])
        check("disarm", [] if protected else [(125,)])
        check("floor", [] if protected else [(23, 6, 2, 1, 0, 0)])
        check("gear", gear + [gear[-1] if protected else gear[-1][:7] + (255,)])
        check("location", [start, bracer, both, both if protected else bracer + (15, 16)])
        return

    kind, flags, amount, seal, slot, y = DROPS[phase]
    equipped = list(empty)
    equipped[slot] = 119
    equipped = tuple(equipped)
    floor = (kind, flags, amount, 1, seal, 0)
    known = (119,) + floor + (255,)
    gear = [(119, kind, flags, amount, 0, seal, 0, 255), known, EMPTY]
    locations = [start, (20, 17) + equipped, start + (15, y)]
    rolls = [(63,)]
    if phase in ("disarm", "stuck"):
        rolls = [(105,), (124,), (0,)]
        # Recover the identified shield, including its +2 and any curse.
        gear.append(known)
        locations.append((15, 17) + empty)
        if phase == "disarm":
            rolls.append((68,))
            gear.append(known)
            locations.append((15, 17) + equipped)
    check("roll", rolls)
    check("disarm", [(119,)])
    check("floor", [floor])
    check("gear", gear)
    check("location", locations)


def gear_states(phase):
    # Each bag entry has a slot, type, flags, signed upgrade, identification
    # byte and two seals. Only the slot is present for an empty entry.
    if phase in ("bless", "coat"):
        kind, seal = (155, 9) if phase == "bless" else (152, 6)
        return [(119, kind, 2, 0, bracer, seal, 0, 125, 23, 6, 2, shield, 0, 0)
                for bracer, shield in ((0, 0), (1, 0), (1, 1))]
    if phase == "leather":
        return [(119, 22, 5, 2, known, 1, 3, 255) for known in (0, 1, 1, 1, 1, 1)]

    def bronze(plus=2, *, known=1, flags=5, gold=0, scroll=None):
        second = (125, scroll, 0, 0, 0, 0, 0) if scroll else (255,)
        return (119, 23, flags, plus, known, gold, 0) + second

    scroll = {"purify": 86, "chrome": 108, "strip": 108}.get(phase)
    start = [bronze(known=0, scroll=scroll), bronze(scroll=scroll)]
    cursed = bronze(flags=5 | 0x40)
    # The fusion flag survives removal of the Gold seal.
    plated = bronze(flags=5 | 0x20, gold=3)
    return start + {
        "curse": [cursed, cursed],
        "purify": [bronze(flags=5 | 0x40, scroll=86), bronze(), cursed],
        "rust": [bronze(1), bronze(0), bronze(-1), bronze(-1)],
        "chrome": [plated, plated, plated],
        "strip": [plated, bronze(flags=5 | 0x20), bronze(1, flags=5 | 0x20)],
    }[phase]


def replay(phases=MESSAGES, prefix="abilities-", script="abilities.lua"):
    out = Path(tempfile.mkdtemp(dir=en.DEVELOPMENT.parent, prefix=prefix))
    print(out, flush=True)
    seed = play(out, "new", "new", BLANK)
    screens = out / "screens"
    screens.mkdir()

    def encounter(phase):
        play(screens, phase, phase, seed, FD2_ABILITIES=str(TESTS / script))
        print(f"Completed {phase}", flush=True)

    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(encounter, phases))
    return screens


def verify(out):
    image = en.DEVELOPMENT.read_bytes()
    for phase, expected in MESSAGES.items():
        lines = (out / phase / "trace.tsv").read_text().splitlines()
        rows = [line.split("\t") for line in lines]
        verify_lookups(rows, phase, image)
        ids = (int(v.split()[0]) for t, k, v in rows if k == "lookup" and int(t) >= 1620)
        for index in LOOKUPS[phase]:
            require(index in ids, f"{phase} missing or misplaced lookup {index}")
        actual = [int(v) for _, k, v in rows if k == "message"]
        require(actual == expected, f"{phase} unexpected messages {actual}")

        def records(kind):
            return [tuple(map(int, v.split())) for _, k, v in rows if k == kind]

        if phase in DAIKON_GEAR:
            check_daikon(phase, records)
        elif phase.startswith("gaze") or phase in REFLECTIONS or phase in ("clarity", "both"):
            check_gaze(phase, records)
        elif phase in DROPS or phase in BRACERS:
            check_armor(phase, records)
        elif phase in INVENTORY:
            inventory = records("inventory")
            require(inventory == INVENTORY[phase], f"{phase} unexpected items {inventory}")
        else:
            gear = records("gear")
            require(gear == gear_states(phase), f"{phase} unexpected equipment {gear}")
            if phase in ("curse", "purify"):
                require(records("command").count((40,)) == 2, f"{phase} missing curse skull")
        if phase in ("theft", "guarded", "gitan"):
            positions = records("monster")
            require(positions[0] == (21, 17), f"{phase} bad starting position")
            if phase == "guarded":
                require(positions == [(21, 17)]*3, "guarded Theftodo moved")
            else:
                require(positions[1] == (35, 10), f"{phase} thief did not warp away")
        if phase == "gitan":
            require(records("balance") == [(1000,), (24,)], "incorrect Gitan balance")
            require(records("purse")[-1] == (976,), "Gamara carried the wrong amount")
        if phase == "pot":
            # Free spaces followed by the entire linked list. A fifth hit
            # deals damage and must leave the four existing Weeds alone.
            contents = [(4,)]
            for n in range(1, 5):
                contents.append((4-n,) + contents[-1][1:] + (118-n, 64))
            require(records("contents") == contents + [contents[-1]], "wrong pot contents")
        print(f"PASS  {phase} messages, arguments and item state", flush=True)
    check_visuals(out, TESTS / "abilities.json")


if __name__ == "__main__":
    verify(replay())
