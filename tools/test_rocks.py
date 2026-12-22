#!/usr/bin/env python3
"""Replay Debuta rock throws, melee counters and Gitan Shield payments."""
import build_english as en
from test import TESTS, check_visuals, verify_lookups
from test_abilities import EMPTY, replay
from test_names import require

# Name ID, HP, attack, throw threshold, maximum distance.
RANKS = {1: (457, 25, 8, 96, 2), 2: (650, 50, 22, 64, 4),
         3: (710, 77, 40, 64, 6), 4: (2566, 88, 46, 64, 8)}
STACKS = {"one": 1, "two": 2, "three": 3, "four": 4}
PAYMENTS = {"empty": 0, "penny": 1, "short": 99, "exact": 100, "full": 1000,
            "high": 65536, "paid": 100, "low": 99}
TRIALS = ("hit", "dodge", "miss", "far", "skip", "counter", "adjacent", "offset", "over")
EXTRA = ("fused", "reflex", "evade", "blast", "back", "bracer", "misfire", "berserk",
         *STACKS, *PAYMENTS)
CASES = {f"rock_{rank}_{trial}": (rank, trial) for rank in RANKS
         for trial in TRIALS + (EXTRA if rank == 4 else ())}


def verify_encounter(phase, rows, rank, trial):
    def check(key, expected):
        actual = [tuple(map(int, value.split())) for _, k, value in rows if k == key]
        require(actual == expected, f"{phase} {key} expected {expected}, got {actual}")

    name, enemy_hp, attack, threshold, reach = RANKS[rank]
    adjacent = trial == "adjacent" or trial in STACKS
    throws = not adjacent and trial not in ("far", "skip")
    forced = trial in ("miss", "misfire")
    missed = forced or trial == "dodge"
    distance = 1 if adjacent else reach + int(trial == "far")
    x, y = 20 - distance, 16 if trial == "offset" else 17
    gear = {"counter": 29, "adjacent": 29, "reflex": 32, "miss": 170, "berserk": 168,
            "bracer": 152, "misfire": 152, "paid": 23, "low": 23}.get(
                trial, 39 if trial in PAYMENTS else 23)
    slots = (255, 119) if gear >= 150 else (119, 255)
    equip = 27 if gear >= 150 else 25
    messages = [equip]
    lookups = [equip, 764 + gear]
    states = [(100, enemy_hp) + pair + (x, y) for pair in (EMPTY, slots)]
    check("inventory", [(119, gear) + EMPTY + EMPTY])
    check("aim", [(threshold if trial == "skip" else threshold-1,)] * (2 if adjacent else 1))
    check("range", [] if trial == "skip" else [(reach, distance)] * (2 if adjacent else 1))
    check("arc", [(13, x, y, 20, 17)] if throws else [])
    check("between", [(17, 5), (17, 5)] if trial == "over" else [])
    check("rock", [(19, 16, attack)] if throws else [])
    check("accuracy", [(96 if missed else 95,)] if throws and not forced else [])
    check("physical", [(19, 16, attack)] if adjacent or (throws and not missed) else [])
    check("floor", [(128,), (128,)])
    check("return", [])
    coins = PAYMENTS.get(trial, 0)
    check("balance", [(coins,), (max(0, coins-100),)])

    incoming = []
    if adjacent:
        # At distance one the throw becomes a normal attack. The first
        # misses and the second triggers Counter, even on a fused shield.
        damage = (4, 15, 30, 35)[rank-1] if trial == "adjacent" else 36
        divisor = (48, 20, 11, 8)[STACKS.get(trial, 1)-1]
        reflected = damage * 16 // divisor
        incoming = [(damage,), (reflected,)]
        messages += [38, 32, 8, 2511, 9]
        lookups += [38, name, 32, name, 8, 2511, name, 9]
        for hp in (enemy_hp, enemy_hp-reflected):
            states.append((100-damage, hp) + slots + (x, 17))
    elif missed:
        messages.append(2421)
        lookups += [2421, name]
    elif throws:
        # This is the damage for this floor, gear and random seed. Compare
        # the amount before the Gitan check with HP after the payment.
        bronze = (4, 16, 32, 37) if trial == "over" else (5, 19, 37, 43)
        damage = {23: bronze[rank-1], 29: (4, 18, 35, 41)[rank-1],
                  32: 41, 39: 40, 152: 49, 168: 98}[gear]
        incoming.append((damage,))
        if coins >= 100:
            damage -= damage // 4
        messages.append(8)
        lookups.append(8)
        states.append((100-damage, enemy_hp) + slots + (x, y))
    elif (trial == "far" and rank <= 2) or (trial == "skip" and rank <= 3):
        # Only these starting tiles allow a step east on this turn.
        states.append((100, enemy_hp) + slots + (x+1, 17))

    check("incoming", incoming)
    check("counter", incoming[:1] if adjacent else [])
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
    check_visuals(out, TESTS / "rocks.json")
    print(f"PASS  {len(CASES)} Debuta encounters, rock throws, counters and Gitan payments")


if __name__ == "__main__":
    verify(replay(CASES, "rocks-"))
