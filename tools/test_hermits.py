#!/usr/bin/env python3
"""Compare Hermit spell messages, the Status tab, HP and timers in Mesen."""
import build_english as en
from test import TESTS, check_visuals, verify_lookups
from test_abilities import EMPTY, replay
from test_names import require

# Name text ID, starting HP, attack roll threshold, initial duration.
HERMITS = {
    1: (458, 30, 0x55, 15),
    2: (651, 45, 0x60, 20),
    3: (711, 55, 0x40, 25),
    4: (2567, 95, 0x50, 30),
}
# Item type, HP after use, effect message.
REMEDIES = {"medical": (40, 86, 64), "herb": (72, 100, 64), "peach": (75, 61, 75)}
CASES = {f"hermit_{level}_{trial}": (level, trial)
         for level in HERMITS for trial in ("timer", "echo")}
CASES["hermit_1_stack"] = (1, "stack")
CASES.update({f"hermit_4_{trial}": (4, trial) for trial in ("stack", "bracer", "cure", *REMEDIES)})


def verify_encounter(phase, rows, level, trial):
    def records(key):
        return [tuple(map(int, v.split())) for _, k, v in rows if k == key]

    def check(key, expected):
        actual = records(key)
        require(actual == expected, f"{phase} {key} expected {expected}, got {actual}")

    name, enemy_hp, threshold, duration = HERMITS[level]
    bracer = trial == "bracer"
    gear = {"bracer": 151, "echo": 31}.get(trial, 23)
    equipped = (255, 119) if bracer else (119, 255)
    inventory = [(119, gear) + EMPTY*2]
    equip = 27 if bracer else 25
    messages = [equip, 48]
    lookups = [equip, 764 + gear, 48, name]
    hp = 63 if bracer else 61
    ticks = [(0, 0, hp)]
    # HP, duration, loss per turn, caster HP, shield slot, bracer slot.
    states = [(60, 0, 0, enemy_hp) + EMPTY, (60, 0, 0, enemy_hp) + equipped,
              (hp, 0, 0, enemy_hp) + equipped]

    def state(remaining, loss=0):
        value = (hp, remaining, loss, enemy_hp) + equipped
        if value != states[-1]:
            states.append(value)

    if trial == "echo":
        messages += [9, 48, 9]
        lookups += [9, 48, name, 9]
        ticks.append((0, 0, hp))
        for _ in range(2):
            enemy_hp //= 2
            state(0)
    else:
        state(duration)

    if trial in ("timer", "cure"):
        lookups += [366, 367, 368, 3393, 3392, 3404, 3399, 3968, 3972, 3983,
                    3995, 4007, 4013] + [4015]*8
        # Cure acts at the next turn, after the first Status display.
        turns = 1 if trial == "cure" else duration
        for remaining in range(turns, 0, -1):
            ticks.append((remaining, 0, hp))
            state(remaining - 1)
        # Verify that natural healing resumes only after the full countdown.
        recovery = records("tick")[len(ticks):]
        require(len(recovery) == 48 - turns, f"{phase} missing recovery turns")
        for remaining, loss, healed in recovery:
            require(hp <= healed <= hp + 1, f"{phase} invalid healing step {hp} to {healed}")
            hp = healed
            ticks.append((0, 0, hp))
            state(0)
        require(hp > 61, f"{phase} HP did not recover")
    elif trial in ("stack", "bracer"):
        messages += [48]*7
        lookups += [48, name]*7
        remaining, loss = duration, 0
        for _ in range(7):
            if bracer:
                hp += 3
            ticks.append((remaining, loss, hp))
            hp -= loss
            remaining -= 1
            state(remaining, loss)
            remaining = max(15, remaining)
            loss = min(5, loss + 1)
            state(remaining, loss)
    elif trial in REMEDIES:
        kind, hp, effect = REMEDIES[trial]
        inventory.insert(0, (119, gear, 125, kind) + EMPTY)
        messages += [24, effect]
        lookups += [366, 367, 368, 365, 787, 365, 764 + kind, 24, 764 + kind, effect]
        if trial == "medical":
            state(duration)
            ticks.append((duration, 0, hp))
            state(duration - 1)
        else:
            messages.append(2744)
            lookups.append(2744)
            state(0)
            ticks.append((0, 0, hp))

    check("inventory", inventory)
    check("roll", [(threshold,)]*messages.count(48))
    check("tick", ticks)
    check("condition", states)
    check("message", [(i,) for i in messages])
    actual = [int(v.split()[0]) for t, k, v in rows if k == "lookup" and int(t) >= 1950]
    require(actual == lookups, f"{phase} expected lookups {lookups}, got {actual}")


def verify(out):
    image = en.DEVELOPMENT.read_bytes()
    for phase, case in CASES.items():
        rows = [s.split("\t") for s in (out / phase / "trace.tsv").read_text().splitlines()]
        verify_lookups(rows, phase, image)
        verify_encounter(phase, rows, *case)
    check_visuals(out, TESTS / "hermits.json")
    print(f"PASS  {len(CASES)} Hermit encounters, timers, damage and recovery")


if __name__ == "__main__":
    verify(replay(CASES, "hermits-"))
