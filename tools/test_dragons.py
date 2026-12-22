#!/usr/bin/env python3
"""Check fire, Scales, equipment resonance and Return against both HP totals."""
import build_english as en
from test import TESTS, check_visuals, verify_lookups
from test_abilities import EMPTY, replay
from test_names import require

# Name text ID and starting HP.
DRAGONS = {1: (471, 60), 2: (664, 90), 3: (724, 120), 4: (2580, 200)}
PRIESTS = {1: (459, 35), 4: (2568, 100)}
CASES = {f"dragon_{level}_{trial}": (level, trial, False)
         for level in DRAGONS for trial in ("plain", "shield", "scales", "back", "both", "pair")}
CASES.update({f"dragon_1_{trial}": (1, trial, False) for trial in ("two", "three", "guard", "finish")})
CASES.update({f"priest_{level}_{trial}": (level, trial, True)
              for level in PRIESTS for trial in ("plain", "shield", "scales", "two", "back")})


def verify_encounter(phase, rows, level, trial, priest):
    def check(key, expected):
        actual = [tuple(map(int, v.split())) for _, k, v in rows if k == key]
        require(actual == expected, f"{phase} {key} expected {expected}, got {actual}")

    name, enemy_hp = (PRIESTS if priest else DRAGONS)[level]
    pair = trial == "pair"
    gear = 27 if trial in ("shield", "pair") else 23
    slot = 119 if priest else 118
    second = (124, 4) if pair else EMPTY
    carried = EMPTY if priest else (126, 90)
    check("inventory", [(slot, gear) + second + carried])
    messages = [25]
    lookups = [25, 764 + gear]
    # Shiren HP, monster HP, shield slot, weapon slot, resonance flags.
    hp = 100
    equipped = (slot, 255, 0)
    states = [(hp, enemy_hp, 255, 255, 0), (hp, enemy_hp) + equipped]
    if pair:
        messages += [25, 2386]
        lookups += [366, 367, 368, 365, 791, 365, 768, 25, 768, 2386]
        equipped = (slot, 124, 128)
        states.append((hp, enemy_hp) + equipped)

    count = {"shield": 1, "scales": 1, "both": 1, "two": 2,
             "pair": 2, "guard": 2, "three": 3}.get(trial, 0)
    counter = trial in ("back", "both", "guard", "finish") and not priest
    breaths = 0 if priest else 2 if trial == "finish" else 1
    damage = (30, 15, 3, 1)[count]
    check("breath", [(30, count)] * breaths)
    check("reduced", [(damage,)] * breaths)
    check("return", [(16, 19, 30)] * breaths if counter else [])
    check("strike", [(141,)] if priest else [])
    check("scaled", [(70 if count else 141,)] if priest else [])
    if priest:
        messages += [32, 8]
        lookups += [32, name, 8]
        # Scales halves a factor before the final damage calculation.
        if trial == "shield":
            hp -= {1: 6, 4: 22}[level]
        elif count:  # Bronze Shield with one or two Scales
            hp -= {1: 6, 4: 24}[level]
        else:
            hp -= {1: 14, 4: 50}[level]
        states.append((hp, enemy_hp) + equipped)

    for _ in range(breaths):
        messages += [36, 8]
        lookups += [36, 451, 8]
        hp -= damage
        states.append((hp, enemy_hp) + equipped)
        if counter:
            messages += [3130, 9]
            lookups += [3130, name, 9]
            enemy_hp -= 30
            if enemy_hp == 0:
                messages += [61, 7, 56]
                lookups += [61, name, 7, 56, 451]
                hp += 44  # level gains on the same frame as the kill
            states.append((hp, enemy_hp) + equipped)

    check("health", states)
    check("message", [(i,) for i in messages])
    actual = [int(v.split()[0]) for t, k, v in rows if k == "lookup" and int(t) >= 1950]
    require(actual == lookups, f"{phase} expected lookups {lookups}, got {actual}")


def verify(out):
    image = en.DEVELOPMENT.read_bytes()
    for phase, case in CASES.items():
        rows = [s.split("\t") for s in (out / phase / "trace.tsv").read_text().splitlines()]
        verify_lookups(rows, phase, image)
        verify_encounter(phase, rows, *case)
    check_visuals(out, TESTS / "dragons.json")
    print(f"PASS  {len(CASES)} Dragon and Flame Priest encounters, damage and Return")


if __name__ == "__main__":
    verify(replay(CASES, "dragons-"))
