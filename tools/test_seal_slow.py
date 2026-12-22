#!/usr/bin/env python3
"""Check sword Seal and Slow, turn order and the Blessing Bracer in Mesen."""
import build_english as en
from test import TESTS, check_visuals, verify_lookups
from test_abilities import replay
from test_names import require

# Unlike the other sword pairs, these two effects use different tables.
# Two extra entries cover Dotanuki resonance with seven or eight added seals.
SEAL = (0, 3, 6, 10, 16, 24, 32, 32, 32, 32, 32)
SLOW = (0, 2, 4, 8, 12, 16, 24, 32, 32)
CASES = {}


def trial(slots, mode, seal=2, slow=1, family=1):
    # E = Seal, L = Slow, N = no added seals.
    phase = f"weapon_{family}_1_bind_{slots}_{seal}_{slow}_{mode}"
    CASES[phase] = (family, slots, mode, seal, slow)


for letter, table in (("E", SEAL), ("L", SLOW)):
    for count, limit in enumerate(table[1:9], 1):
        trial(letter*count, "hit", limit-1, limit-1)
        if limit < 32:
            trial(letter*count, "fail", limit, limit)

trial("EL", "miss", 0, 0)
trial("EL", "both")
trial("LE", "both")
trial("EL", "fail", 3, 2)
trial("EEL", "hit", 5, 2)
trial("LLE", "hit", 3, 3)
trial("N", "bless", 5)
trial("N", "blessfail", 6)
trial("E", "bless", 9)
trial("E", "blessfail", 10)
trial("EEE", "blessfail", 24)
trial("EEEE", "bless", 31)
trial("EEEEEEEE", "bless", 31)
trial("E", "hit", family=4)
trial("E", "fail", 3, family=4)
for letter in ("E", "L"):
    trial(letter, "fast")
    trial(letter, "slow")
for slots in ("E", "L", "EL"):
    trial(slots, "watch")


def verify_encounter(phase, rows, family, slots, mode, seal, slow):
    def values(key):
        return [tuple(map(int, v.split())) for _, k, v in rows if k == key]

    def check(key, expected):
        actual = values(key)
        require(actual == expected, f"{phase} {key} expected {expected}, got {actual}")

    paired = mode.startswith("bless")
    swing = 2760 if paired else 2170
    enemy = 451 + family
    check("gear", [(119, 5 if paired else 3, 6, family, 1, 30)])
    check("seal", [(33 if c == "E" else 34,) for c in slots if c != "N"])
    check("pair", [(125, 155, 0x20)] if paired else [])
    check("roll", [(16, 120, 120 if mode == "miss" else 119)])
    messages = [25, 27, 2386] if paired else [25]
    lookups, damage, limits, draws, flags = [], [], [], [], []
    states = [(255, 200, 200), (119, 200, 200)]
    abilities = 1
    speed = {"fast": 2, "slow": 0}.get(mode, 1)
    history = [(abilities, speed)]
    if mode == "miss":
        messages.append(37)
        lookups += [37, 451]
    else:
        hit = 12 if family == 4 else 20 if paired else 19
        damage.append((16, hit))
        states.append((119, 200-hit, 200))
        messages += [44, 9]
        lookups += [44, 451, enemy, 9]
        # The engine checks Slow first, even with Seal in the first slot.
        for index, limit, roll in ((2, SLOW[slots.count("L")], slow),
                                   (1, SEAL[slots.count("E") + 2*paired], seal)):
            limits.append((index, limit))
            if limit:
                draws.append((index, limit, roll))
            if roll < limit:
                if index == 2:
                    speed = max(0, speed-1)
                    messages.append(3111)
                else:
                    abilities = 0
                    speed = min(speed, 1)
                    messages.append(312)
                lookups += [messages[-1], enemy]
            flags.append((abilities, speed))
        if flags[-1] != history[0]:
            history.append(flags[-1])
    check("state", states)
    check("limit", limits)
    check("chance", draws)
    check("flags", flags)
    check("condition", history)

    # Count attempts, including dodges. In the watch cases Shiren waits
    # one turn at a time. Two other monsters' sleep timers tick once per wait.
    attacks = [int(t) for t, k, v in rows if k == "message" and int(v) in (32, 38, 190)]
    expected = [0] if speed else []
    if mode == "watch":
        expected += list(range(1, 13, 1 if speed else 2))
        turns = values("turn")
        require(len(turns) == 13, f"{phase} missing turn snapshots")
        for i, (ability, pace, hp, a, b) in enumerate(turns):
            require((ability, pace, a, b) == (abilities, speed, 98-i, 98-i)
                    and 0 < hp <= 100, f"{phase} turn {i} got {turns[i]}")
    else:
        check("turn", [])
    actual = [0 if t < 2570 or paired else 1+(t-2570)//150 for t in attacks]
    require(actual == expected, f"{phase} expected attacks on {expected}, got {actual}")

    for i in expected:
        if family == 4 and abilities:
            messages += [190, 8]
            lookups += [190, 780, 451, 8]
        elif values("message")[len(messages)] == (38,):
            messages.append(38)
            lookups += [38, enemy]
            continue
        else:
            messages += [32, 8]
            lookups += [32, enemy, 8]
        counter = values("damage")[len(damage)]
        require(counter in ((19, 1), (19, 2)), f"{phase} unexpected damage on turn {i}: {counter}")
        damage.append(counter)
    check("message", [(n,) for n in messages])
    check("damage", damage)
    actual = [int(v.split()[0]) for t, k, v in rows if k == "lookup" and int(t) >= swing]
    require(actual == lookups, f"{phase} expected lookups {lookups}, got {actual}")


def verify(out):
    image = en.DEVELOPMENT.read_bytes()
    for phase, case in CASES.items():
        rows = [s.split("\t") for s in (out / phase / "trace.tsv").read_text().splitlines()]
        verify_lookups(rows, phase, image)
        verify_encounter(phase, rows, *case)
    check_visuals(out, TESTS / "seal_slow.json")
    print(f"PASS  {len(CASES)} Seal and Slow sword encounters, turns and resonance")


if __name__ == "__main__":
    verify(replay(CASES, "seal-slow-", "weapons.lua"))
