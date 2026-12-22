#!/usr/bin/env python3
"""Check each Tank shell, blast reduction, splash damage and Return in Mesen."""
import build_english as en
from test import TESTS, check_visuals, verify_lookups
from test_abilities import EMPTY, replay
from test_names import require

# Name text ID, initial HP and shells fired in this turn.
TANKS = {1: (485, 30, 1), 2: (678, 40, 1), 3: (738, 45, 2), 4: (2594, 55, 3)}
BLAST = {"plain": 0, "shield": 1, "blast": 1, "back": 0, "both": 1, "pair": 2,
         "two": 2, "three": 3, "guard": 2}
CASES = {f"tank_{level}_{trial}": (level, trial) for level in TANKS for trial in BLAST}


def verify_encounter(phase, rows, level, trial):
    def check(key, expected):
        actual = [tuple(map(int, v.split())) for _, k, v in rows if k == key]
        require(actual == expected, f"{phase} {key} expected {expected}, got {actual}")

    name, enemy_hp, shots = TANKS[level]
    pair = trial == "pair"
    gear = 35 if trial in ("shield", "pair") else 23
    counter = trial in ("back", "both", "guard")
    count = BLAST[trial]
    damage = (20, 10, 2, 1)[count]
    check("inventory", [(119, gear) + ((125, 3) if pair else EMPTY) + EMPTY])
    messages = [25]
    lookups = [25, 764 + gear]
    # Shiren HP, Tank HP, shield, sword, second resonance byte.
    hp = 100
    equipped = (119, 255, 0)
    states = [(hp, enemy_hp, 255, 255, 0), (hp, enemy_hp) + equipped]
    if pair:
        messages += [25, 2386]
        lookups += [366, 367, 368, 365, 799, 365, 767, 25, 767, 2386]
        equipped = (119, 125, 1)
        states.append((hp, enemy_hp) + equipped)

    # On this seed the second equip leaves actor 9 in the blast area.
    # The extra damage line is splash damage, even without Return.
    targets = [19, 9] if pair else [19]
    check("shell", [(target, 16, 20) for target in targets] * shots)
    check("blast", [(count,)] * shots if count else [])
    check("impact", [(target, damage if target == 19 else 20) for target in targets] * shots)
    check("return", [(16, 19, 20)] * shots if counter else [])

    for _ in range(shots):
        messages.append(8)
        lookups.append(8)
        hp -= damage
        states.append((hp, enemy_hp) + equipped)
        if pair:
            messages.append(9)
            lookups.append(9)
        if counter:
            messages += [3130, 9]
            lookups += [3130, name, 9]
            enemy_hp = max(0, enemy_hp - 20)
            if enemy_hp == 0:
                messages += [61, 7, 56]
                lookups += [61, name, 7, 56, 451]
                hp += 63  # Cranky Tank awards 3,100 EXP on the final hit.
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
    check_visuals(out, TESTS / "tanks.json")
    print(f"PASS  {len(CASES)} Tank encounters, blast damage and Return")


if __name__ == "__main__":
    verify(replay(CASES, "tanks-"))
