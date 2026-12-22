#!/usr/bin/env python3
"""Export English player reference data from the verified v2.48 tables."""
import csv
import hashlib
import json
import re
import struct
from pathlib import Path

import fusion_guide as fusion
from storefronts import ICONS

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "docs" / "data.js"
TEXT = ROOT / "text"
# The v2.48 changelog lists these ten items as exclusive to the unused-item dungeon.
EXHIBITS = {818, *range(835, 842), 875, 952}
GEAR = {"Sword": 3, "Shield": 5, "Bracer": 6}
RANGES = [(16, "Sword"), (22, "Arrows"), (40, "Shield"), (86, "Herb"),
          (124, "Scroll"), (147, "Staff"), (174, "Bracer"), (180, "Food"),
          (208, "Pot"), (216, "Sword"), (224, "Shield"), (225, "Meat"),
          (228, "Feather"), (230, "Other")]
DUNGEONS = {1: "Impasse Valley", 2: "Food God Shrine", 3: "Scroll Cave",
            4: "Final Problem", 5: "Fei's Extra", 6: "Pot Cave", 7: "10K Road",
            19: "No-Pickup Cave", 16: "Golden Room", 15: "Demon Cave"}


def tsv(name):
    with (TEXT / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def lines(name):
    return json.loads((TEXT / name).read_text(encoding="utf-8"))


def label(text, key):
    return re.sub(r"\{[^}]+\}", "", text[str(key)])


def word(image, offset):
    return struct.unpack_from("<H", image, offset)[0]


def resonance(image, names):
    """Decode the two groups of effect flags in the v2.48 BNE2 definitions."""
    menu = lines("menus.json")
    special = {1: "Defense down", 2: "Seal attack", 3: "Daze attack",
               4: "Heal on hit", 5: "Sleep attack"}
    rows = []
    for i in range(0, 80*3, 3):
        ids = image[0x4DA000+i:0x4DA003+i]
        if ids == b"\xfe"*3:
            continue
        a, b = word(image, 0x4DA100+i), word(image, 0x4DA200+i)
        effects = []
        if a & 15:
            effects.append(label(menu, 4047+(a & 15)))
        for bit, gear in ((16, "Sword"), (32, "Shield")):
            if a & bit:
                effects.append(gear + (" +10" if a & 128 else " +5" if a & 64 else " +3"))
        effects.extend(label(menu, 4064+j) for j in range(8) if a & (256 << j))
        effects.extend(label(menu, 4072+j) for j in range(6) if b & (1 << j))
        if b >> 12:
            effects.append(special[b >> 12])
        rows.append([*(names[n] if n != 255 else "" for n in ids), ", ".join(effects)])
    return rows


def encounters(image, families):
    # CPU $C2:0B4B counts zero-delimited groups in the weight table.
    # The first group is 1F. The three parallel arrays use the same index.
    tables = {}
    for dungeon, title in DUNGEONS.items():
        start = word(image, 0x4D6800 + 2*dungeon)
        floors = []
        for floor in range(1, image[0x4D67C0+dungeon]+1):
            end = image.index(0, 0x520001+start, 0x530000)-0x520000
            group = []
            for i in range(start, end):
                family, rank = image[0x500000+i], image[0x510000+i]
                if family not in families or not 1 <= rank <= 4:
                    raise ValueError(f"Unknown monster on {title} {floor}F")
                group.append(families[family][rank-1])
            floors.append(group)
            start = end
        tables[title] = floors
    return tables


def build():
    image = fusion.DEFAULT_ROM.read_bytes()
    if hashlib.sha1(image).hexdigest() != fusion.PATCHED_SHA1:
        raise ValueError("Expected the Japanese v2.48 NP baseline")
    seals, dungeon = lines("seals.json"), lines("dungeon.json")
    source = tsv("items.tsv")
    names = {int(row["id"])-764: row["name"].strip() for row in source}
    spells = {int(row["id"]): row["spell"] for row in tsv("spells.tsv")}
    items, abilities, increments = [], [], {}
    for group, (category, count) in enumerate(zip(GEAR, (48, 42, 35), strict=True)):
        kind = GEAR[category]
        for i in range(1, count+1):
            name, effect = fusion.seal_text(image, seals, kind, i)
            cost = 0x4DA400 + group*256 + 4*i
            abilities.append([name, category, effect, *struct.unpack_from("<HH", image, cost)])
    for row in source:
        n = int(row["id"])-764
        category = next(c for end, c in RANGES if n < end)
        if names[n].startswith("New Item "):
            continue
        kind = GEAR.get(category)
        innate = []
        if kind:
            innate = [fusion.seal_text(image, seals, kind, s)[0]
                      for s in image[0x4D7000+n:0x4D7800:256] if s]
        price = struct.unpack_from("<HH", image, 0x4D8400+4*n)
        if category in ("Sword", "Shield", "Staff", "Pot"):
            # Buy and sell increments are independent. Some pots have zero for both.
            increments[names[n]] = struct.unpack_from("<HH", image, 0x4D8800+4*n)
        items.append([names[n], category, row["description"], *price, ", ".join(innate),
                      image[0x4D7900+n] if kind else None, spells.get(n+764, ""), n+764 in EXHIBITS])
    families = {int(r["family"],16): [r[f"level{n}"] for n in range(1,5)]
                for r in tsv("bestiary.tsv")}
    matches = fusion.weapon_weaknesses(image)
    tips = {int(row["family"], 16): row["tactics"] for row in tsv("wiki_monsters.tsv")}
    monsters, tactics, meat = [], [], []
    for key, ranks in families.items():
        # Item headings, reserved entries and the stopped Urchin's display alias.
        if key in (*range(0x2F,0x38), 0x3A, 0x3B, 0xD8):
            continue
        family = "Chicken (companion)" if key == 0xD6 else ranks[0]
        tactics.append([family, ", ".join(dict.fromkeys(ranks)), tips.pop(key)])
        weak = ", ".join(fusion.seal_text(image, seals, 3, s)[0] for s in matches.get(key, ()))
        for rank, name in enumerate(ranks):
            pos = 0x490000+28*key+7*rank
            monsters.append([name, family, rank+1, *image[pos:pos+3],
                             int.from_bytes(image[pos+4:pos+7], "little"), weak])
            if image[0x4DBF00+key] == 0:
                meat.append(meat_row(image, name, key, rank, "Monster"))
    # Naoki hands out these items even though the monsters cannot be turned
    # into meat. They have no family row in the English bestiary.
    for key, name in ((74, "Guard"), (75, "Guard Dog")):
        meat.append(meat_row(image, name, key, 0, "Shrine reward"))
    if tips:
        raise ValueError(f"Unknown families in the wiki: {tips.keys()}")
    houses = []
    for i, key in enumerate((315,316,317,318,319,2388,2389,2390)):
        start = 0x4BD000 + 16*i
        pool = dict.fromkeys(image[start:start+16])
        houses.append([label(dungeon,key).removeprefix("It's a ").rstrip("!"),
                       ", ".join(families[f][0] for f in pool)])
    recipes = []
    for table in fusion.TABLES:
        for base, left, donor, right, result in fusion.recipes(image, table):
            first = names[base] if table == fusion.TABLES[0] else fusion.TYPES[base]
            if table == fusion.TABLES[2]:
                seal, effect = fusion.seal_text(image, seals, base, result)
                recipes.append([first, fusion.STATES[left], names[donor], fusion.STATES[right],
                                seal+" seal", effect, first])
            else:
                recipes.append([first, fusion.STATES[left], names[donor], fusion.STATES[right],
                                names[result], "", "Items"])
    rates = list(zip(fusion.status_rates(image), fusion.vision_rates(image),
                     fusion.seal_slow_rates(image), fusion.shield_seal_slow_rates(image), strict=True))
    signs = {name: ICONS[name] for name in ("shop", "pottery", "smith", "ranking", "inn", "meal", "depot")}
    return dict(signs=signs, items=items, increments=increments, seals=abilities,
                monsters=monsters, meat=meat, tactics=tactics, houses=houses,
                combos=resonance(image, names), recipes=recipes, floors=encounters(image, families),
                chances=rates, hexRates=fusion.hex_rates(image),
                traps=[label(dungeon, i) for i in range(2784,2815) if i != 2787])


def meat_row(image, name, family, rank, source):
    """Rank is zero-based. Modifiers and prices have different strides."""
    index = family + 256*rank
    prices = struct.unpack_from("<HH", image, 0x4DA700+16*family+4*rank)
    return [name+" Meat", rank+1 if source == "Monster" else None, source,
            image[0x4DB700+index], image[0x4DBB00+index], *prices]


def export(data):
    return "// Generated by tools/build_wiki.py\nconst guide = " + json.dumps(
        data, ensure_ascii=False, separators=(",", ":")) + ";\n"


if __name__ == "__main__":
    data = build()
    DATA.parent.mkdir(exist_ok=True)
    DATA.write_text(export(data), encoding="utf-8")
    print({key:len(rows) for key,rows in data.items()})
