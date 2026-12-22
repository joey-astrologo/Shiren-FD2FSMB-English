#!/usr/bin/env python3
"""Check Hex on a Katana and a Bronze Shield with controlled status rolls."""
import build_english as en
from test import TESTS, check_visuals, verify_lookups
from test_abilities import replay
from test_names import require

ORDER = "SDBMLE"  # Sleep, Daze, Blind, Mirage, Slow, Seal
MESSAGES = (59, 4, 188, 53, 3111, 312)
CODES = {"sword": (28, 29, 30, 31, 34, 33, 40), "shield": (23, 24, 25, 26, 29, 28, 35)}
LIMITS = {"sword": (2, 2, 3, 3, 2, 3), "shield": (2, 2, 3, 3, 3, 2)}
CASES = {}


def trial(gear, slots, mask, rolls, pages, mode="hit"):
    tag = bytes(rolls).hex()
    name = f"hex_{gear}_{slots}_{mask}_{tag}_{pages}_{mode}"
    CASES[name] = (gear, slots, mask, rolls, mode)


for gear, limits in LIMITS.items():
    last = tuple(n-1 for n in limits)
    zeros = (0,)*6
    trial(gear, "N", 63, zeros, 0)
    trial(gear, "H", 63, zeros, 0, "miss")
    trial(gear, "H", 0, zeros, 0, "native")
    for slots in ("H", "HH", "HHHHHHHH"):
        trial(gear, slots, 0, zeros, 0)
        trial(gear, slots, 63, limits, 0)
        trial(gear, slots, 63, last, 4)
    for i, letter in enumerate(ORDER):
        # Supply just one effect via Hex, then two matching real seals
        # with every Hex bit clear. Two copies double the first threshold.
        trial(gear, "H", 1 << i, last, 1)
        trial(gear, letter+"H"+letter, 0, tuple(2*n-1 for n in limits), 1)
    trial(gear, "HSSD", 63, (3, *last[1:]), 4)
    trial(gear, "H"+ORDER, 63, limits, 0)
    trial(gear, "H", 34, last, 2)  # Daze followed by Seal


def verify_encounter(phase, rows, gear, slots, mask, rolls, mode):
    def values(key):
        return [tuple(map(int, v.split())) for _, k, v in rows if k == key]

    def check(key, expected):
        actual = values(key)
        require(actual == expected, f"{phase} {key} expected {expected}, got {actual}")

    sword = gear == "sword"
    item, plus, accuracy = (3, 6, 120) if sword else (23, 2, 112)
    codes = dict(zip(ORDER+"H", CODES[gear], strict=True))
    check("gear", [(119, item, plus, 0, 0)])
    seals = [codes[c] for c in slots if c != "N"]
    check("seal", [(n,) for n in seals + [0]*(8-len(seals))])
    check("accuracy", [(accuracy, accuracy if mode == "miss" else accuracy-1)])
    messages, lookups = [25], [25, 764+item]
    counts, gates, limits, draws, results, damage = [], [], [], [], [], []
    if mode == "native":
        # These two cases leave the game's status RNG alone. Check the
        # effect path against the bits that were sampled from the game.
        observed = values("gate")
        require(all(bit in (0, 1) for _, bit in observed), f"{phase} invalid coin flip")
        mask = sum(bit << (i-1) for i, bit in observed)
        rolls = [0]*6
        for i, _, roll in values("chance"):
            require(0 <= roll < 32, f"{phase} invalid five-bit roll")
            rolls[i-1] = roll
    if mode == "miss":
        messages.append(37 if sword else 38)
        lookups += [messages[-1], 451 if sword else 452]
    else:
        messages += [44 if sword else 32, 9 if sword else 8]
        lookups += [44, 451, 452, 9] if sword else [32, 452, 8]
        damage.append((16, 9) if sword else (19, 1))
        state = [0, 0, 0, 0, 1, 1]
        for i, letter in enumerate(ORDER):
            count = slots.count(letter)
            counts.append((i+1, count))
            if not count:
                bit = (mask >> i) & 1
                gates.append((i+1, bit))
                count = bit if "H" in slots else 0
            # The test uses at most two dedicated copies of each effect.
            limit = LIMITS[gear][i]*count
            limits.append((i+1, limit))
            if limit:
                draws.append((i+1, limit, rolls[i]))
            if rolls[i] < limit:
                messages.append(MESSAGES[i])
                lookups += [MESSAGES[i], 452]
                if i < 4:
                    state[i] = (3, 10, 15, 10)[i] + int(sword)
                else:
                    state[i] = 0
                    if letter == "E":
                        state[1] = 0  # Seal clears confusion after Daze.
            results.append((i+1, *state))

    check("count", counts)
    check("gate", gates)
    check("limit", limits)
    check("chance", draws)
    check("result", results)

    # A Mamul can respond on the same turn. Its accuracy is not forced.
    if sword:
        remaining = values("message")[len(messages):]
        if remaining == [(38,)]:
            messages.append(38)
            lookups += [38, 452]
        elif remaining == [(32,), (8,)]:
            messages += [32, 8]
            lookups += [32, 452, 8]
            counter = values("damage")[len(damage):]
            require(counter in ([(19, 1)], [(19, 2)]), f"{phase} unexpected counter {counter}")
            damage.extend(counter)
    check("message", [(n,) for n in messages])
    check("damage", damage)
    actual = [int(v.split()[0]) for t, k, v in rows if k == "lookup" and int(t) >= 1950]
    require(actual == lookups, f"{phase} expected lookups {lookups}, got {actual}")


def verify(out):
    image = en.DEVELOPMENT.read_bytes()
    for phase, case in CASES.items():
        rows = [s.split("\t") for s in (out / phase / "trace.tsv").read_text().splitlines()]
        verify_lookups(rows, phase, image)
        verify_encounter(phase, rows, *case)
    check_visuals(out, TESTS / "hex.json")
    print(f"PASS  {len(CASES)} Hex encounters, status rolls and interactions")


if __name__ == "__main__":
    verify(replay(CASES, "hex-", "hex.lua"))
