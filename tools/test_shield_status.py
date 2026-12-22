#!/usr/bin/env python3
"""Check shield status effects against melee hits and ranged attacks."""
import build_english as en
from test import TESTS, check_visuals, verify_lookups
from test_abilities import replay
from test_names import require

LIMITS = (0, 2, 4, 8, 12, 16, 24, 32, 32)
VISION_LIMITS = (0, 3, 6, 10, 16, 24, 32, 32, 32)
# Shield Seal uses the Sleep curve. Shield Slow uses the Blind curve.
CUTOFFS = {"S": LIMITS, "D": LIMITS, "B": VISION_LIMITS, "M": VISION_LIMITS,
           "E": LIMITS, "L": VISION_LIMITS}


def encounters(pair):
    cases = {}
    limits, second_limits = (CUTOFFS[c] for c in pair)
    success = "both" if pair == "EL" else "more"

    def trial(attack, rank, slots, first=0, second=0, page="more"):
        phase = f"ward_{attack}_{rank}_{slots}_{first}_{second}_{page}"
        cases[phase] = (attack, rank, slots, first, second, page)

    for letter, table in zip(pair, (limits, second_limits), strict=True):
        for count, limit in enumerate(table[1:], 1):
            trial("melee", 4, letter*count, limit-1, limit-1)
            if limit < 32:
                trial("melee", 4, letter*count, limit, limit, "end")
    trial("melee", 4, pair, page=success)
    trial("melee", 4, pair[::-1], page=success)
    trial("melee", 4, pair[0]*2+pair[1], limits[2]-1, second_limits[1])
    trial("melee", 4, pair[1]*2+pair[0], limits[1], second_limits[2]-1)
    trial("diagonal", 4, pair, page=success)
    trial("priest", 1, pair, page=success)
    for foe, rank in (("rock", 4), ("bowya", 1), ("kid", 1), ("tank", 2), ("dragon", 1)):
        trial(foe, rank, pair, page="end")
    for archer in ("bowya", "kid"):
        trial(archer, 1, pair, page="both" if pair == "EL" else "near")
        if pair in ("BM", "EL"):
            trial(archer, 1, pair, page="gap")
        if pair == "EL":
            trial(archer, 1, "E", 1, 2, "watch")
            trial(archer, 1, "L", 1, 2, "watch")
            trial(archer, 1, "EL", 1, 2, "watchboth")
    if pair == "BM":
        trial("melee", 4, "M", 2, 2, "retreat")
        trial("melee", 4, "BM", 2, 2, "retreat")
        trial("diagonal", 4, "BM", 2, 2, "retreat")
    if pair == "EL":
        trial("melee", 4, "EL", 2, 3, "end")
        # At four copies each, roll 12 fails Seal but succeeds for Slow.
        trial("melee", 4, "EEEELLLL", 12, 12)
        trial("melee", 4, "LLLLEEEE", 11, 15, "both")
    return cases


CASES = encounters("SD")
VISION = encounters("BM")
SEAL_SLOW = encounters("EL")


def follow_up(attack, slots):
    """Attack frames and (Shiren HP, enemy X) after each single-turn wait."""
    # With only Slow, Kid Tank fires once and backs away on the second turn.
    return {
        ("bowya", "E"): ([2572, 2742], [(98, 19), (98, 19)]),
        ("bowya", "L"): ([2742], [(99, 19), (99, 19)]),
        ("bowya", "EL"): ([2742], [(99, 19), (99, 19)]),
        ("kid", "E"): ([2572, 2742], [(98, 19), (97, 19)]),
        ("kid", "L"): ([2572], [(97, 19), (98, 18)]),
        ("kid", "EL"): ([2572, 2742], [(98, 19), (98, 19)]),
    }[attack, slots]


def verify_encounter(phase, rows, attack, rank, slots, first, second, page):
    def check(key, expected):
        actual = [tuple(map(int, v.split())) for _, k, v in rows if k == key]
        require(actual == expected, f"{phase} {key} expected {expected}, got {actual}")

    check("inventory", [(118, 23, 255, 255, 126, 90)] if attack == "dragon"
          else [(119, 23, 255, 255, 255, 255)])
    bind = slots[0] in "EL"
    watch = page in ("watch", "watchboth")
    frames, waits = follow_up(attack, slots) if watch else ([], [])
    pair = "EL" if bind else "BM" if slots[0] in "BM" else "SD"
    codes = {"S": 23, "D": 24, "B": 25, "M": 26, "E": 28, "L": 29}
    effects = {"S": (59, 3), "D": (4, 10), "B": (188, 15), "M": (53, 10)}
    check("seal", [(codes[letter],) for letter in slots])
    messages, lookups = [25], [25, 787]
    melee = attack in ("melee", "diagonal")
    distance = None
    y = 16 if attack == "diagonal" else 17
    if melee:
        x, hp, damage, enemy, distance = 19, 88, 36, 2566, 1
        check("range", [(8, 1)]*2)
        messages += [38, 32, 8]
        lookups += [38, enemy, 32, enemy, 8]
    elif attack == "priest":
        x, hp, damage, enemy, distance = 21, 35, 14, 459, 1
        check("strike", [(141,)])
        messages += [32, 8]
        lookups += [32, enemy, 8]
    elif attack in ("bowya", "kid"):
        distance = {"gap": 2, "end": 5}.get(page, 1)
        x, damage = 20-distance, 1
        hp, enemy, arrow = (7, 455, 16) if attack == "bowya" else (25, 497, 17)
        shots = 1 + (len(frames) if "E" not in slots else 0)
        check("projectile", [(arrow,)]*shots)
        if watch:
            check("aim", [(64 if attack == "bowya" else 127,)]*shots)
            check("accuracy", [(19, 112, 111)]*(1+len(frames)))
            attacks = [int(t) for t, k, v in rows
                       if k == "message" and int(v) in (32, 38, 190)]
            require(attacks == [1973, *frames], f"{phase} unexpected attack frames {attacks}")
        messages += [190, 8]
        lookups += [190, 764+arrow, 451, 8]
    elif attack == "rock":
        x, hp, damage, distance = 12, 88, 43, 8
        check("range", [(8, 8)])
        check("rock", [(19, 16, 46)])
        messages.append(8)
        lookups.append(8)
    elif attack == "dragon":
        x, hp, damage = 18, 60, 30
        check("breath", [(30, 0)])
        messages += [36, 8]
        lookups += [36, 451, 8]
    elif attack == "tank":
        x, hp, damage = 18, 40, 20
        check("shell", [(19, 16, 20)])
        check("impact", [(19, 20)])
        messages.append(8)
        lookups.append(8)
    else:
        raise ValueError(phase)
    if melee or attack == "rock":
        check("physical", [(19, 16, 46)])
        check("incoming", [(damage,)])
    check("distance", [] if distance is None else [(distance,)]*(1+len(frames)))

    limits, chances, changes = [], [], []
    initial = (1, 2 if attack == "kid" else 1) if bind else (0, 0)
    current = list(initial)
    if distance == 1:
        # Slow is checked before Seal regardless of the slot order.
        for i in ((2, 1) if bind else (1, 2)):
            letter, roll = pair[i-1], (first, second)[i-1]
            limit = CUTOFFS[letter][slots.count(letter)]
            limits.append((i, limit))
            if limit:
                chances.append((i, limit, roll))
            if roll < limit:
                if letter == "L":
                    message = 3111
                    current[1] = max(0, current[1]-1)
                elif letter == "E":
                    message = 312
                    current = [0, min(1, current[1])]
                else:
                    message, current[i-1] = effects[letter]
                messages.append(message)
                lookups += [message, enemy]
            changes.append(tuple(current))
    check("limit", limits*(1+len(frames)))
    check("chance", chances + [(i, n, 31) for i, n, _ in chances]*len(frames))
    if bind:
        check("target", [(255,)] if current[0] == 0 else [])
        check("flags", changes + [tuple(current)]*(2*len(frames)))
    else:
        check("timers", changes)
    # Debugon misses the first swing. The counters tick after the last message.
    states = [(100, hp, *initial, x, y)] * (2 if melee else 1)
    states.append((100-damage, hp, *current, x, y))
    if bind and (page == "more" or page == "both" or watch):
        states += [states[-1]]*(2 if watch else 1)
    elif page in ("more", "near", "retreat"):
        # Sleep alone stays at its initial value through this frame.
        later = [n if letter == "S" else max(0, n-1) for letter, n in zip(pair, current)]
        states.append((100-damage, hp, *later, x, y))
    if page == "retreat":
        # Shiren waits, recovering one HP. Debugon retreats another tile
        # along its line of attack, even with Blind active.
        states.append((101-damage, hp, max(0, current[0]-2), current[1]-2,
                       x-1, 15 if attack == "diagonal" else 17))
    check("status", states)
    if watch:
        # A sleeping bystander's clock counts down once per wait.
        check("turn", [(*current, life, 99-i, pos, 17)
                       for i, (life, pos) in enumerate([(99, 19), *waits])])
        for _ in frames:
            if current[0]:
                messages += [190, 8]
                lookups += [190, 764+arrow, 451, 8]
            else:
                messages += [32, 8]
                lookups += [32, enemy, 8]
    check("message", [(m,) for m in messages])
    actual = [int(v.split()[0]) for t, k, v in rows if k == "lookup" and int(t) >= 1950]
    require(actual == lookups, f"{phase} expected lookups {lookups}, got {actual}")


def verify(out, cases=CASES, reference="shield_status.json"):
    image = en.DEVELOPMENT.read_bytes()
    for phase, case in cases.items():
        rows = [s.split("\t") for s in (out / phase / "trace.tsv").read_text().splitlines()]
        verify_lookups(rows, phase, image)
        verify_encounter(phase, rows, *case)
    check_visuals(out, TESTS / reference)
    print(f"PASS  {len(cases)} shield encounters, distances and timers for {reference}")


if __name__ == "__main__":
    verify(replay(CASES, "shield-status-"))
    verify(replay(VISION, "shield-vision-"), VISION, "shield_vision.json")
    verify(replay(SEAL_SLOW, "shield-bind-"), SEAL_SLOW, "shield_seal_slow.json")
