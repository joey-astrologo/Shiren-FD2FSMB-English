#!/usr/bin/env python3
"""Check sword status thresholds, timers and Dotanuki resonance in Mesen."""
from itertools import groupby

import build_english as en
from test import TESTS, check_visuals, verify_lookups
from test_abilities import replay
from test_names import require

# Sleep (28) and Daze (29) use separate five-bit rolls on the same hit.
LIMITS = (0, 2, 4, 8, 12, 16, 24, 32, 32)
VISION_LIMITS = (0, 3, 6, 10, 16, 24, 32, 32, 32)
STATUS = {}
VISION = {}


def trial(slots, mode, *rolls):
    """S and D are seal slots, N is an unsealed sword. Supply two rolls per swing."""
    name = f"weapon_1_1_status_{slots}_{'_'.join(map(str, rolls))}_{mode}"
    STATUS[name] = (slots, mode, rolls)


for letter in "SD":
    for count, limit in enumerate(LIMITS[1:], 1):
        trial(letter*count, "hit", limit-1, limit-1)
        if limit < 32:
            trial(letter*count, "fail", limit, limit)

trial("SD", "miss", 0, 0)
trial("SD", "expire", 1, 1)
trial("SD", "long", 1, 1)
trial("SD", "fade", 1, 1, 2, 2)
trial("DS", "again", 1, 1, 1, 1)
trial("SD", "again", 1, 1, 1, 2)
trial("SD", "again", 1, 1, 2, 1)
trial("SSD", "hit", 3, 2)
trial("DDS", "hit", 2, 3)
trial("SD", "fail", 2, 2)
for mode, letter in (("alert", "S"), ("clear", "D")):
    trial("N", mode, 3, 3)
    trial("N", mode+"fail", 4, 4)
    trial(letter, mode, 7, 7)
    trial(letter*5, mode, 31, 31)


def vision_trial(slots, mode, blind, mirage):
    name = f"weapon_1_1_vision_{slots}_{blind}_{mirage}_{mode}"
    VISION[name] = (slots, mode, (blind, mirage))


for letter in "BM":
    for count, limit in enumerate(VISION_LIMITS[1:], 1):
        vision_trial(letter*count, "hit", limit-1, limit-1)
        if limit < 32:
            vision_trial(letter*count, "fail", limit, limit)

vision_trial("BM", "miss", 0, 0)
vision_trial("BM", "expire", 2, 2)
vision_trial("MB", "hit", 2, 2)
vision_trial("BM", "fail", 3, 3)
vision_trial("BBM", "hit", 5, 3)
vision_trial("MMB", "hit", 3, 5)
vision_trial("BM", "fixed", 2, 2)
for mode in ("long", "short"):
    vision_trial("BM", mode, 2, 2)
    vision_trial("BM", mode, 2, 3)
    vision_trial("BM", mode, 3, 2)


def verify_encounter(phase, rows, slots, mode, rolls):
    def values(key):
        return [tuple(map(int, v.split())) for _, k, v in rows if k == key]

    def check(key, expected):
        actual = values(key)
        require(actual == expected, f"{phase} {key} expected {expected}, got {actual}")

    alert, clear = mode.startswith("alert"), mode.startswith("clear")
    paired = alert or clear
    vision = "_vision_" in phase
    if vision:
        codes = {"B": 30, "M": 31}
        limits = [VISION_LIMITS[slots.count(letter)] for letter in "BM"]
        effects = (("Blind", 188, 15), ("Mirage", 53, 10))
        current = {"long": [22, 16], "short": [3, 5], "fixed": [0, 255]}.get(mode, [0, 0])
    else:
        codes = {"S": 28, "D": 29}
        limits = [LIMITS[slots.count("S") + 2*alert], LIMITS[slots.count("D") + 2*clear]]
        effects = (("Sleep", 59, 3), ("Daze", 4, 10))
        current = [8, 16] if mode == "long" else [0, 0]
    check("gear", [(119, 5 if paired else 3, 6, 1, 1, 30)])
    check("seal", [(codes[letter],) for letter in slots if letter != "N"])
    check("pair", [(125, 173, 0x50)] if alert else [(125, 160, 0x30)] if clear else [])
    check("roll", [(16, 120, 120 if mode == "miss" else 119)] * (len(rolls)//2))

    # Verify both independent rolls, the order of messages and the counters
    # immediately after each routine. A miss skips both routines entirely.
    messages = [25, 27, 2386] if paired else [25]
    lookups = []
    thresholds, draws, timers = [], [], []
    history = [tuple(current)]
    hits = []
    if mode == "miss":
        messages.append(37)
        lookups += [37, 451]
    else:
        for start in range(0, len(rolls), 2):
            hits.append((16, 20 if paired else 19))
            messages += [44, 9]
            lookups += [44, 451, 452, 9]
            for i, (_, message, turns) in enumerate(effects):
                limit, roll = limits[i], rolls[start+i]
                thresholds.append((i+1, limit))
                if limit:
                    draws.append((i+1, limit, roll))
                    if roll < limit:
                        messages.append(message)
                        lookups += [message, 452]
                        # CPU $4E:9C00 leaves a fixed Mirage timer intact.
                        if current[i] != 255:
                            current[i] = turns+1
                timers.append(tuple(current))
            history.append(tuple(current))
            current = [n if n == 255 else max(0, n-1) for n in current]
            history.append(tuple(current))
    if vision:
        # In this seeded room the frightened Mamul retreats northeast.
        locations = [(21, 17)]
        if mode not in ("miss", "fail"):
            locations.append((22, 16) if current[1] else (21, 17))
        check("location", locations)
    if mode == "expire":
        history.extend(tuple(max(0, n-t) for n in current) for t in range(1, max(current)+1))
    check("limit", thresholds)
    check("chance", draws)
    check("timers", timers)

    # Two counters can tick on different frames of the same turn.
    def changes(states, index):
        return [n for n, _ in groupby(s[index] for s in states)]

    conditions = values("condition")
    for i, (label, _, _) in enumerate(effects):
        observed, expected = changes(conditions, i), changes(history, i)
        require(observed == expected, f"{phase} {label} expected {expected}, got {observed}")

    hp = 200
    states = [(255, hp, 200), (119, hp, 200)]
    for _, damage in hits:
        hp -= damage
        states.append((119, hp, 200))
    check("state", states)
    # An awake Mamul gets a normal counterattack. Its roll is left alone.
    if mode.endswith("fail") or mode in ("miss", "expire"):
        if values("message")[-1:] == [(38,)]:
            messages.append(38)
            lookups += [38, 452]
        else:
            messages += [32, 8]
            lookups += [32, 452, 8]
            counter = values("damage")[len(hits):]
            require(counter in ([(19, 1)], [(19, 2)]), f"{phase} unexpected counter {counter}")
            hits.extend(counter)
    check("damage", hits)
    check("message", [(n,) for n in messages])
    swing = 2760 if paired else 2170
    actual = [int(v.split()[0]) for t, k, v in rows if k == "lookup" and int(t) >= swing]
    require(actual == lookups, f"{phase} expected lookups {lookups}, got {actual}")


def verify(out, cases=STATUS, reference="weapon_status.json"):
    image = en.DEVELOPMENT.read_bytes()
    for phase, case in cases.items():
        rows = [s.split("\t") for s in (out / phase / "trace.tsv").read_text().splitlines()]
        verify_lookups(rows, phase, image)
        verify_encounter(phase, rows, *case)
    check_visuals(out, TESTS / reference)
    print(f"PASS  {len(cases)} sword encounters for {reference}")


if __name__ == "__main__":
    verify(replay(STATUS, "weapon-status-", "weapons.lua"))
    verify(replay(VISION, "vision-", "weapons.lua"), VISION, "vision.json")
