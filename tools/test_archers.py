#!/usr/bin/env python3
"""Verify the two archer families, multi-target shots and recovered ammunition."""
import build_english as en
from test import TESTS, check_visuals, verify_lookups
from test_abilities import EMPTY, replay
from test_names import require

# Family number, then (name ID, starting HP, arrow item) by rank.
ARCHERS = {
    "bowya": (4, ((455, 7, 16), (648, 25, 17), (708, 5, 18), (2564, 5, 19))),
    "kid": (46, ((497, 25, 17), (690, 25, 18), (750, 5, 19), (2606, 5, 20))),
}
EXTRA = {
    17: ("line",),
    18: ("line",),
    19: ("back", "both", "guard", "shield", "blast", "two", "three"),
    20: ("anti", "proof", "fused", "wide"),
}
CASES = {
    f"{foe}_{level}_{trial}": (foe, level, trial)
    for foe, (_, ranks) in ARCHERS.items()
    for level, (_, _, kind) in enumerate(ranks, 1)
    for trial in ("hit", "drop", "miss") + EXTRA.get(kind, ())
}


def verify_encounter(phase, rows, foe, level, trial):
    def values(key):
        return [tuple(map(int, value.split())) for _, k, value in rows if k == key]

    def check(key, expected):
        actual = values(key)
        require(actual == expected, f"{phase} {key} expected {expected}, got {actual}")

    family, ranks = ARCHERS[foe]
    name, enemy_hp, kind = ranks[level-1]
    item = 764 + kind
    gear = {"miss": 170, "proof": 172, "anti": 24, "shield": 35}.get(trial, 23)
    check("inventory", [(119, gear) + EMPTY + EMPTY])
    equip = 27 if gear >= 150 else 25
    messages = [equip]
    lookups = [equip, 764 + gear]
    hp, power = 100, 8
    equipped = (119, 255) if equip == 25 else (255, 119)
    states = [(hp, enemy_hp, power) + slots + (15, 17) for slots in (EMPTY, equipped)]

    def record():
        states.append((hp, enemy_hp, power) + equipped + (15, 17))

    check("aim", [(64 if foe == "bowya" else 127,)])
    miss = trial in ("drop", "miss")
    bomb = kind == 19
    counter = trial in ("back", "both", "guard")
    pierce = trial == "line" and kind == 18
    recover = miss and kind in (16, 17, 20)
    shots = 2 if foe == "kid" and bomb and not (miss or counter) else 1
    check("projectile", [(kind,)] * (shots + int(recover)))
    if trial == "miss":
        # Misfire forces a zero threshold independently of the random roll.
        rolls = values("accuracy")
        require(len(rolls) == 1 and rolls[0][:2] == (19, 0) and 0 <= rolls[0][2] < 128,
                f"{phase} expected a forced miss, got {rolls}")
    else:
        targets = [19] * shots + ([17] if pierce else [])
        check("accuracy", [(actor, 112, 112 if miss else 111) for actor in targets])

    check("landing", [(kind,)] * (1 + int(recover)) if miss and kind != 18 else [])
    check("direct", [(19,)] * shots if bomb and not miss else [])
    count = {"shield": 1, "blast": 1, "both": 1, "guard": 2, "two": 2, "three": 3}.get(trial, 0)
    loss = (20, 10, 2, 1)[count]
    check("shell", [(19, 16, 20)] * shots if bomb else [])
    check("blast", [(count,)] * shots if count else [])
    check("impact", [(19, loss)] * shots if bomb else [])
    check("return", [(16, 19, 20)] if counter else [])

    arrows = [(128, 255, 255, 0)]
    line = []
    if recover:
        # Floor → Take → Equip → L twice. Slot 118 moves from the floor to
        # the bag and lands one square northeast after the only arrow fires.
        arrows = [(118, 255, kind, 1), (128, 118, kind, 1)]
        messages += [22, 28, 25, 22, 181]
        lookups += [22, item, 366, 367, 368, 365, 1185, item, 28, item,
                    366, 367, 368, 365, 764 + gear, 365, 1185, item, 25, item, 22, item, 181]
    elif not miss or bomb:
        for _ in range(shots):
            if not miss:
                messages.append(190)
                lookups += [190, item, 2891 if trial == "wide" else 451]
            messages.append(8)
            lookups.append(8)
            if bomb:
                hp -= loss
            else:
                hp -= 7 if foe == "kid" and level == 2 else 2 if trial == "proof" else 1
            if kind == 20:
                if trial in ("anti", "fused"):
                    messages.append(187)
                    lookups += [187, 764 + gear]
                elif trial == "proof":
                    messages.append(2381)
                    lookups.append(2381)
                else:
                    power -= 1
                    messages.append(160)
                    lookups.append(160)
            if trial == "line":
                line = [(5, family, level)] * 2
                if pierce:
                    messages += [190, 9]
                    lookups += [190, item, 507, 9]
                    line[1] = (3, family, level)
                    if foe == "kid":
                        # Mini Tank kills the Bean Bandit and becomes Old Man Tank.
                        line[1] = (0, 34, 1)
                        enemy_hp = 30
                        messages += [61, 300, 301]
                        lookups += [61, 507, 300, name, 301, 485]
            record()
        if counter:
            messages += [3130, 9, 61, 7]
            lookups += [3130, name, 9, 61, name, 7]
            enemy_hp = 0
            record()

    check("line", line)
    check("arrows", arrows)
    check("ammo", [(118, 118, 128), (255, 255, 118)] if recover else [])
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
    check_visuals(out, TESTS / "archers.json")
    print(f"PASS  {len(CASES)} Bowya and Kid Tank encounters, arrow hits, misses and recovery")


if __name__ == "__main__":
    verify(replay(CASES, "archers-"))
