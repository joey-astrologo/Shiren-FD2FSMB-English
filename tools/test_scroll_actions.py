#!/usr/bin/env python3
"""Check Detonate through Slippery in the English Mesen build."""
import build_english as en
from test import TESTS, check_visuals, verify_lookups
from test_abilities import replay
from test_names import require

# Name ID and the complete sequence of gameplay messages.
CASES = {
    **{f"blast{hp}": (863, [26, 7, 7, 8, 57 if hp == 3 else 2399]) for hp in (3, 4, 40)},
    **{f"room{route}": (864, [26, 231 if route == 21 else 92]) for route in (10, 12, 21)},
    "house": (865, [26, 314, 38]),
    "confuse": (866, [26]),
    "throw": (867, [20, 353]),
    "read": (867, [26, 354]),
    "lost": (869, [26, 114, 26, 352]),
    **{f"{scroll}{level}": (name, [26, *events])
       for scroll, name in (("heaven", 870), ("earth", 871))
       for level, events in ((0, [92]), (2, [170, 171, 82]), (5, [170, 171]))},
    "pull180": (873, [26, 244]),
    "pull199": (873, [26, 92]),
    "slip": (874, [26, 261, 299]),
}


def verify_visit(phase, rows):
    def check(key, *expected):
        actual = [tuple(map(int, v.split())) for _, k, v in rows if k == key]
        require(actual == list(expected), f"{phase} {key}: {actual}, expected {expected}")

    name, events = CASES[phase]
    for menu in ([1860, 2620] if phase == "lost" else [1860]):
        commands = [int(v) for t, k, v in rows if k == "command" and menu <= int(t) < menu+60]
        require(commands == [14, 2, 1, 18], f"{phase} commands {commands}")
    queued = [int(v) for _, k, v in rows if k == "message"]
    rendered = [int(v) for t, k, v in rows if k == "text" and int(t) > 1860
                and int(v) not in (365, 366, 367, 368)]  # bag and main menu
    require(queued == rendered == events,
            f"{phase} queued {queued}, rendered {rendered}, expected {events}")
    lookups = [int(v.split()[0]) for t, k, v in rows if k == "lookup" and int(t) >= 1770]
    actions = [(lookups[i], lookups[i+1]) for i in range(len(lookups)-1) if lookups[i] in (20, 26)]
    expected = [(26, 852), (26, name)] if phase == "lost" else [(events[0], name)]
    require(name in lookups[:lookups.index(events[0])] and actions == expected,
            f"{phase} name lookups {lookups}")

    # Bag slots, then item types in records 119 and 125. Death interrupts cleanup.
    other = {870: 3, 871: 23}.get(name, 175)
    if name == 873:
        other = int(phase[4:])
    initial = (119, 125, name-764, other)
    floor = (3, 6, 9, 0, 240)  # traps, items, monsters, terrain type 0, sample wall
    if phase == "lost":
        check("bag", (119, 125, 88, 105), (125, 255, 255, 105), (255, 255, 255, 255))
        check("floor", floor, floor)
        blue = [int(v) for _, k, v in rows if k == "blue"]
        require(len(blue) == 3 and blue[0] == blue[2] == 0 and blue[1] > 500,
                f"Lost map pixels before Light, after Light, after Lost: {blue}")
        return
    if phase == "slip":
        check("bag", (119, 255, 110, 175), (255, 255, 255, 175))
        # Floor, pickup lock, Shiren x/y, item at (21,17), first bag slot.
        check("pickup", (1, 0, 20, 17, 125, 119), (1, 1, 21, 17, 125, 255),
              (2, 0, 43, 27, 128, 255))
        return
    after = (125, 255, 255, 179 if name == 863 else other)
    check("bag", initial, initial if phase == "blast3" else after)

    # Combat samples record Shiren HP, two Mamuls' HP, EXP and banned species.
    if name == 863:
        hp = int(phase[5:])
        check("damage", (19, hp-hp//4))
        check("combat", (hp, 100, 5, 0, 255), (hp//4, 0, 0, 4, 255))
    elif name == 864:
        route = int(phase[4:])
        check("route", (route,))
        check("floor", floor, (3, 6, 9, 1904, 0) if route == 21 else floor)
    elif phase == "house":
        check("floor", floor, (13, 15, 13, 0, 240))
    elif phase == "confuse":
        # Two targets in the room, one outside, then the first target's x/y.
        check("confused", (0, 0, 0, 21, 17), (21, 21, 0, 21, 17), (20, 20, 0, 22, 16))
    elif phase == "throw":
        check("combat", (15, 100, 5, 0, 255), (15, 0, 0, 0, 1))
        check("ban", (2, 1, 0))
    elif phase == "read":
        check("combat", (15, 5, 5, 0, 255), (15, 5, 5, 0, 255))
    elif name in (870, 871):
        level = int(phase[-1])
        if level:
            check("gear", (125, level, 64 if level == 2 else 0), (125, level+1, 0))
        else:
            check("gear", (255, 0, 0), (255, 0, 0))
    elif name == 873:
        # Free slots, first contained record, item at Shiren's feet, item type.
        full = (3, 124, 128, 176)
        check("pot", full, (4, 255, 124, 176) if other == 180 else full)


def verify(screens):
    image = en.DEVELOPMENT.read_bytes()
    for phase in CASES:
        rows = [line.split("\t") for line in (screens / phase / "trace.tsv").read_text().splitlines()]
        verify_lookups(rows, phase, image)
        verify_visit(phase, rows)
    print(f"PASS  {len(CASES)} scroll scenarios from Detonate through Slippery")
    check_visuals(screens, TESTS / "scroll_actions.json")


if __name__ == "__main__":
    verify(replay(CASES, "scroll-actions-", "scroll_actions.lua"))
