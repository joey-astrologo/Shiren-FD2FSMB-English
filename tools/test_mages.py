#!/usr/bin/env python3
"""Check every Skeleton Mage family staff slot with and without Echo in Mesen."""
import struct
from typing import NamedTuple

import build_english as en
from test import TESTS, check_visuals, verify_lookups
from test_abilities import replay
from test_names import require

# CPU $C3:4C00. A zero word causes another draw. Keys are handler addresses
# in bank $C3, so a shared spell gets the same checks at either level.
SPELLS = {
    0x562A: "haste", 0x1E0C: "blowback", 0x1E1C: "swap", 0x1DED: "warp",
    0x1FFE: "confuse", 0x206F: "buy_time", 0x2048: "paralyze", 0x1DCA: "damage",
    0x1FCC: "transform", 0x1F99: "drain", 0x1E00: "sleep", 0x1DF2: "slow",
    0x1E5E: "bufoo", 0x203E: "seal", 0x1E11: "decoy", 0x5615: "blind",
    0x560A: "quarter", 0x5610: "drain_three",
}
HP = {1: 28, 2: 29, 3: 40, 4: 70}


def encounters(image):
    cases = {}
    for i, addr in enumerate(struct.unpack_from("<32H", image, 0x34C00)):
        if addr:
            level, slot = i//8 + 1, i%8
            for shield in ("bronze", "echo"):
                cases[f"mage_{level}{slot}_{shield}"] = (level, 2*i, SPELLS[addr], shield == "echo")
    require(len(cases) == 42, "unexpected Skeleton Mage staff table")
    return cases


class Actor(NamedTuple):
    kind: int
    x: int
    y: int
    hp: int
    maximum: int
    level: int
    true_level: int
    blind: int = 0
    confused: int = 0
    asleep: int = 0
    haste: int = 0
    speed: int = 1
    abilities: int = 1
    form: int = 0
    paralysis: int = 0


def verify_cast(phase, rows, level, offset, spell, echo):
    def check(key, expected):
        actual = [tuple(map(int, v.split())) for _, k, v in rows if k == key]
        require(actual == expected, f"{phase} {key} expected {expected}, got {actual}")

    shield = 31 if echo else 23
    check("inventory", [(119, shield, 255, 255, 255, 255)])
    check("cast", [(offset, 16, 19) if echo else (offset, 19, 16)])
    drain = spell in ("drain", "drain_three")
    shiren = Actor(0, 20, 17, 35, 35, 5, 5) if drain else Actor(0, 20, 17, 15, 15, 1, 1)
    caster = Actor(37, 21, 17, HP[level], HP[level], level, level, form=37)
    target = caster if echo else shiren
    other = shiren if echo else caster
    # Equipped shield, slowdown, decoy index, transformation timer, paralysis.
    effects = (119, 0, 19, 0, 0)
    slow, decoy, form, paralysis = effects[1:]
    drop = []
    messages = [25, 1]
    # The unidentified staff is called Willow Staff in this journal.
    lookups = [25, 764 + shield, 1, 1085]
    if spell == "haste":
        target = target._replace(haste=10, speed=2)
    elif spell == "swap":
        target, other = target._replace(x=other.x), other._replace(x=target.x)
    elif spell == "warp":
        target = target._replace(x=35, y=10)
    elif spell in ("damage", "blowback"):
        if spell == "blowback":
            target = target._replace(x=21, y=16) if echo else target._replace(x=15, y=18)
            damage = 5
        else:
            damage = 22 if echo else 23
        target = target._replace(hp=max(0, target.hp-damage))
        messages.append(9 if echo else 8)
        lookups.append(messages[-1])
        if not target.hp:
            messages.append(57)
            lookups.extend([57, 451])
    elif spell == "confuse":
        target = target._replace(confused=11)
    elif spell in ("buy_time", "paralyze"):
        if spell == "buy_time":
            target = target._replace(x=11, y=15)
        target = target._replace(paralysis=2)
        paralysis = 0 if echo else 15
    elif spell == "transform":
        if echo:
            target = Actor(57, 21, 17, 6, 6, 1, 1, abilities=0, form=57)
        else:
            target = target._replace(form=1)
            form = 255
    elif drain:
        new = target.level - (3 if spell == "drain_three" else 1)
        if echo:
            hp = HP[new]
            messages.extend([302, 301])
            lookups.extend([302, 741, 301, 681] if level == 3 else [302, 2597, 301, 488])
        else:
            hp = {4: 30, 2: 23}[new]
            messages.append(55)
            lookups.extend([55, 451])
        target = target._replace(hp=hp, maximum=hp, level=new, true_level=new)
    elif spell == "sleep":
        target = target._replace(asleep=3)
    elif spell == "slow":
        if echo:
            target = target._replace(speed=0)
        else:
            slow = 20
    elif spell == "bufoo":
        if echo:
            target = target._replace(hp=0)
            drop = [(224, 37, level)]  # Meat item, family, level.
        else:
            target = target._replace(form=55)
            form = 10
    elif spell == "seal":
        target = target._replace(abilities=0)
    elif spell == "decoy":
        target = target._replace(confused=15 if echo else 5, form=0)
        decoy = 16 if echo else 19
    elif spell == "blind":
        target = target._replace(blind=10)
        messages.append(153)
        lookups.append(153)
    elif spell == "quarter":
        target = target._replace(hp=max(1, target.hp//4))
    else:
        raise ValueError(f"unchecked spell {spell}")

    check("shiren", [shiren, other if echo else target])
    check("caster", [caster, target if echo else other])
    check("effects", [effects, (119, slow, decoy, form, paralysis)])
    check("drop", drop)
    check("message", [(i,) for i in messages])
    actual = [int(v.split()[0]) for t,k,v in rows if k == "lookup" and int(t) >= 1950]
    require(actual == lookups, f"{phase} expected lookups {lookups}, got {actual}")


def verify(out):
    image = en.DEVELOPMENT.read_bytes()
    for phase, case in encounters(image).items():
        rows = [s.split("\t") for s in (out/phase/"trace.tsv").read_text().splitlines()]
        verify_lookups(rows, phase, image)
        verify_cast(phase, rows, *case)
    check_visuals(out, TESTS / "mages.json")
    print("PASS  21 staff slots with Bronze and Echo Shields")


if __name__ == "__main__":
    verify(replay(encounters(en.DEVELOPMENT.read_bytes()), "mages-"))
