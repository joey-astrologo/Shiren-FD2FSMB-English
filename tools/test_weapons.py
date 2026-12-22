#!/usr/bin/env python3
"""Check Gitan Club payments and matching weapon seals on consecutive swings."""
from itertools import combinations

import build_english as en
from test import TESTS, check_visuals, verify_lookups
from test_abilities import replay
from test_names import require

# Bowya, Debuta, Monster Daikon, Old Man Tank, Kid Tank and Moraby.
THROWERS = (4, 6, 17, 34, 46, 209)
BANDIT = 56
# Families with two or more weaknesses in v2.48, in table order.
WEAKNESSES = {
    2: (2, 21), 10: (20, 25), 14: (2, 21), 17: (2, 24, 26),
    18: (4, 3), 19: (2, 22), 33: (2, 21, 22, 26), 34: (19, 22, 24),
    204: (3, 19, 20),
}
COINS = {"empty": 0, "penny": 1, "short": 99, "exact": 100, "partial": 199,
         "full": 1000, "high": 65536, "miss": 200}
SEALS = {"plain": (), "toss": (24,), "two": (24,)*2, "three": (24,)*3,
         "four": (24,)*4, "five": (24,)*5, "low": (35,), "paid": (35,),
         "repeatpay": (35, 35), "both": (35, 24), "reverse": (24, 35), "poor": (35, 24)}
CASES = {f"weapon_{family}_{rank}_{trial}": (family, rank, trial)
         for family in (*THROWERS, BANDIT) for rank in range(1, 5) for trial in ("plain", "toss")}
CASES.update({f"weapon_6_1_{trial}": (6, 1, trial) for trial in (*COINS, *SEALS)})


def mixed(family, rank, seals):
    trial = "mix_" + "_".join(map(str, seals))
    SEALS[trial] = seals
    CASES[f"weapon_{family}_{rank}_{trial}"] = (family, rank, trial)


for family, weaknesses in WEAKNESSES.items():
    for rank in range(1, 5):
        CASES[f"weapon_{family}_{rank}_plain"] = (family, rank, "plain")
        mixed(family, rank, weaknesses)
    if family in (17, 34):
        # Isolate every pair, order, duplicates, payment and irrelevant slots.
        for seal in weaknesses:
            if seal != 24:
                mixed(family, 1, (seal,))
        for pair in combinations(weaknesses, 2):
            mixed(family, 1, pair)
        mixed(family, 1, weaknesses[::-1])
        mixed(family, 1, weaknesses + (24,))
        mixed(family, 1, (35,) + weaknesses)
        mixed(family, 1, (1, 24, 23))
        mixed(family, 1, (1, 23))

# Both Urchin families have identical names. Equip the same three
# seals against both, then isolate each seal on their first ranks.
for family in (204, 216):
    for seal in WEAKNESSES[204]:
        mixed(family, 1, (seal,))
for rank in range(1, 5):
    CASES[f"weapon_216_{rank}_plain"] = (216, rank, "plain")
    mixed(216, rank, WEAKNESSES[204])
    CASES[f"weapon_204_{rank}_blast"] = (204, rank, "blast")
SEALS["blast"] = WEAKNESSES[204]


def verify_encounter(phase, rows, family, rank, trial):
    def check(key, expected):
        actual = [tuple(map(int, v.split())) for _, k, v in rows if k == key]
        require(actual == expected, f"{phase} {key} expected {expected}, got {actual}")

    # The extra family table starts at $CA and uses a different rank stride.
    name = (2826 + family - 202 + (rank-1)*32 if family >= 202
            else (451, 644, 704, 2560)[rank-1] + family)
    if family == 14:  # Invisible Ether Devils use the unidentified target.
        name = 643
    club = trial in COINS
    item = 214 if club else 3
    seals = SEALS.get(trial, ())
    cash = COINS.get(trial, {"low": 99, "paid": 100, "poor": 99}.get(trial, 200))
    blast = trial == "blast"
    hp = 80 if blast else 250 if len(seals) >= 4 else 200
    slot = 118 if family == 10 else 119
    check("gear", [(slot, item, 6, family, rank, 30)])
    check("seal", [(seal,) for seal in seals])
    check("roll", [(16, 120, 120 if trial == "miss" else 119), (16, 120, 119)])

    # Use the native pre-payment damage for each swing. Amounts are
    # compared with the unsealed control for the same monster below.
    bases = [int(v) for _, k, v in rows if k == "base"]
    require(len(bases) == (1 if trial == "miss" else 2) and min(bases) > 1,
            f"{phase} invalid starting damage {bases}")
    weaknesses = WEAKNESSES.get(family, (24,) if family in THROWERS else ())
    if family == 216:
        weaknesses = (3,)
    matching = sum(seal in weaknesses for seal in seals)
    factor = (0, 2, 8, 16, 32)[min(matching, 4)]
    states = [(255, hp, cash), (slot, hp, cash)]
    messages = [25]
    lookups = [25, 764 + item]
    purchases, paid, boosted = [], [], []
    if trial == "miss":
        messages.append(37)
        lookups += [37, 451]
    for swing, amount in enumerate(bases):
        if club or 35 in seals:
            # A shortfall empties the wallet even though no bonus is paid.
            if cash >= 100:
                cash -= 100
                purchases.append((cash,))
                amount += amount // 2
            else:
                cash = 0
        paid.append((amount,))
        amount += amount * factor // 4
        boosted.append((amount,))
        hp -= amount
        if blast and swing == 0:
            require(0 < hp <= 60, f"{phase} first hit did not stop the Urchin")
        if blast and swing == 1:
            # Stopped Urchins switch to the $D8 name but retain $CC damage.
            name += 216 - 204
            require(hp > 0, f"{phase} second hit would kill without the explosion")
            hp = 0
        states.append((slot, hp, cash))
        messages += [44, 9]
        lookups += [44, 451, name, 9]
    check("purchase", purchases)
    check("paid", paid)
    check("factor", [(factor,)] * len(bases))
    check("boosted", boosted)
    hits = [(16, n) for n, in boosted]
    if blast:
        check("urchin", [(204, 80, 120, 15), (204, 80-boosted[0][0], 120, 15),
                         (204, 0, 120, 3)])
        hits.append((19, 12))
        messages.append(8)
        lookups.append(8)
    check("damage", hits)
    check("state", states)
    check("message", [(n,) for n in messages])
    actual = [int(v.split()[0]) for t, k, v in rows if k == "lookup" and int(t) >= 1950]
    require(actual == lookups, f"{phase} expected lookups {lookups}, got {actual}")
    return bases


def verify(out):
    image = en.DEVELOPMENT.read_bytes()
    damage = {}
    for phase, case in CASES.items():
        rows = [s.split("\t") for s in (out / phase / "trace.tsv").read_text().splitlines()]
        verify_lookups(rows, phase, image)
        damage[case] = verify_encounter(phase, rows, *case)
    for (family, rank, trial), bases in damage.items():
        control = damage[family, rank, "empty" if trial in COINS else "plain"]
        require(bases == control[-len(bases):], f"{family} rank {rank} {trial} changed base damage")
    check_visuals(out, TESTS / "weapons.json")
    print(f"PASS  {len(CASES)} weapon encounters, payments and combined seal bonuses")


if __name__ == "__main__":
    verify(replay(CASES, "weapons-", "weapons.lua"))
