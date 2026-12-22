#!/usr/bin/env python3
"""Verify Bandit projectile selection, arrow effects, misses and pickups."""
import build_english as en
from test import TESTS, check_visuals, verify_lookups
from test_abilities import EMPTY, replay
from test_names import require

# Name ID, initial HP and the four entries indexed by the low two bits.
BANDITS = {
    1: (507, 5, ()),
    2: (700, 10, (16, 16, 17, 18)),
    3: (760, 30, (17, 17, 19, 20)),
    4: (2616, 35, (19, 19, 20, 20)),
}
BOMBS = ("shield", "blast", "back", "both", "guard", "control", "combo", "double")
POISON = ("anti", "proof", "fused")
CASES = {}


def cases(level, slot, *trials):
    for trial in trials:
        CASES[f"bandit_{level}{slot}_{trial}"] = (level, slot, trial)


cases(1, 0, "plain", "near")
for rank in (2, 3, 4):
    for slot in range(4):
        cases(rank, slot, "plain")
    cases(rank, 0, "walk", "far")
for rank, slot in ((3, 2), (4, 0)):
    cases(rank, slot, *BOMBS)
for rank, slot in ((3, 3), (4, 2)):
    cases(rank, slot, *POISON)
for rank, slot in ((2, 0), (2, 2), (2, 3), (4, 0), (4, 2)):
    cases(rank, slot, "miss")


def verify_encounter(phase, rows, level, slot, trial):
    def check(key, expected):
        actual = [tuple(map(int, value.split())) for _, k, value in rows if k == key]
        require(actual == expected, f"{phase} {key} expected {expected}, got {actual}")

    name, enemy_hp, table = BANDITS[level]
    gear = {"miss": 170, "anti": 24, "proof": 172, "shield": 35}.get(trial, 23)
    bracer = {"control": 152, "combo": 170, "double": 170}.get(trial)
    second = (125, bracer) if bracer else EMPTY
    check("inventory", [(119, gear) + second + EMPTY])
    equip = 27 if gear >= 150 else 25
    messages = [equip]
    lookups = [equip, 764 + gear]
    hp, power = 100, 8
    x = {"near": 19, "far": 14}.get(trial, 15)
    equipped = (119, 255) if equip == 25 else (255, 119)
    # HP, Bandit HP, Power, shield and bracer slots, Bandit X and Y.
    states = [(hp, enemy_hp, power) + slots + (x, 17) for slots in (EMPTY, equipped)]

    def record():
        states.append((hp, enemy_hp, power) + equipped + (x, 17))

    arrows = [(128, 255, 255, 0)]
    if bracer:
        messages.append(27)
        lookups += [366, 367, 368, 365, 787, 365, 764 + bracer, 27, 764 + bracer]
        equipped = (119, 125)
        record()
        arrows = [(128, 125, bracer, 0)]
        if trial == "control":
            arrows *= 2

    if trial in ("walk", "far") or (level == 1 and trial == "plain"):
        x += 1
        record()
    if trial == "near":
        messages += [32, 8]
        lookups += [32, name, 8]
        hp -= 2
        record()

    check("distance", [] if level == 1 else [(6,), (5,)] if trial == "far" else [(5,)])
    check("aim", [] if level == 1 else [(127 if trial == "walk" else 128,)])
    kind = table[slot] if table and trial != "walk" else None
    check("choice", [(4*(level-1) + slot, kind)] if kind else [])
    check("projectile", [(kind,)] if kind else [])
    miss = trial in ("miss", "combo", "double")
    check("landing", [(kind,)] if miss and kind != 18 else [])
    if kind and not miss:
        messages.append(190)
        lookups += [190, 764 + kind, 451]

    # Direct hits call the shield reduction routine. A Bomb Arrow that
    # explodes on landing skips it, but Return still hits the Bandit.
    bomb = kind == 19
    count = {"shield": 1, "blast": 1, "both": 1, "guard": 2, "control": 1}.get(trial, 0)
    damage = (20, 10, 2)[count]
    counter = trial in ("back", "both", "guard", "control", "combo", "double")
    targets = [19, 9] if bracer else [19] if bomb else []
    check("direct", [(19,)] if bomb and not miss else [])
    check("shell", [(target, 16, 20) for target in targets])
    check("blast", [(count,)] if count else [])
    check("impact", [(target, damage if target == 19 else 20) for target in targets])
    check("return", [(16, 19, 20)] if counter else [])

    if kind and (bomb or not miss):
        messages.append(8)
        lookups.append(8)
        if not bomb:
            damage = {"anti": {3: 15, 4: 20}, "proof": {3: 22, 4: 27}}.get(
                trial, {2: 1, 3: 14, 4: 19})[level]
        hp -= damage
        if kind == 20:
            if trial in ("anti", "fused"):
                messages.append(187)
                lookups += [187, 764 + gear]
            elif trial == "proof":
                messages.append(2381)
                lookups.append(2381)
            else:
                messages.append(160)
                lookups.append(160)
                power -= 1
        record()
        if counter:
            messages += [3130, 9]
            lookups += [3130, name, 9]
            enemy_hp -= 20
            record()
        if bracer:  # Nearby actor 9 also took splash damage.
            messages.append(9)
            lookups.append(9)
    elif miss and kind != 18:
        # Recover the same one-arrow stack through Floor → Take.
        item = 764 + kind
        messages += [22, 28]
        lookups += [22, item, 366, 367, 368, 365, 1185, item, 28, item,
                    366, 367, 368, 365, 934, 365, 1185, item]
        arrows = [(118, 255, kind, 1), (128, 118, kind, 1)]

    check("arrows", arrows)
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
    check_visuals(out, TESTS / "bandits.json")
    print(f"PASS  {len(CASES)} Bandit encounters, projectile effects and pickups")


if __name__ == "__main__":
    verify(replay(CASES, "bandits-"))
