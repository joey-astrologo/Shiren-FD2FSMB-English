#!/usr/bin/env python3
"""Check the guest's unranked victories and the individual marks after reboot."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import tempfile

import build_english as en
from test import TESTS, check_visuals, verify_lookups
from test_guest import GROUPS, PRACTICE, ROUTES, check_save, condor_journal
from test_names import play, require

# Same column-first cursor order as GROUPS. Bit numbers start at zero in
# the native eight-byte clear field at SRAM offset 0x3ED2. Practice also
# has an independent nine-bit field, indexed in ascending floor order.
BITS = ((1, 4, 6, 0, 5, 7), (2, 17), (22,)*9, (8, 10, 12, 9, 11, 21),
        (13, 15, 14, 16), (3, 30, 32, 29, 31, 33))
FINAL = ((30,)*6, (5, 99), tuple(n+8 for n in PRACTICE), (30,)*6,
         (30, 99, 99, 99), (10, 5, 5, 5, 10, 3))
CONTROLS = ("near_level_1_1", "near_floor_1_1")


def replay(screens, seed):
    screens.mkdir()

    def visit(phase, data):
        saved = play(screens, phase, phase, data, FD2_RESULTS=str(TESTS / "guest.lua"),
                     FD2_GUEST_CLEAR=str(TESTS / "guest_clear.lua"))
        check_save(phase, seed, saved)
        return saved

    def journey(label):
        if label in CONTROLS:
            return {label: visit(label, seed)}
        group, slot = ROUTES[label]
        suffix = f"{group}_{slot}"
        saved = visit(f"win_{suffix}", seed)
        journals = {f"win_{suffix}": saved, f"mark_{suffix}": visit(f"mark_{suffix}", saved)}
        # Earn 11F on a journal that already cleared 91F. This crosses
        # the byte boundary in both the save and the mark renderer.
        if (group, slot) == (2, 8):
            pair = visit("win_pair_2_0", saved)
            journals["win_pair_2_0"] = pair
            journals["mark_pair_2_0"] = visit("mark_pair_2_0", pair)
        print(f"Completed {GROUPS[group][0]} slot {slot} and restart", flush=True)
        return journals

    with ThreadPoolExecutor(max_workers=4) as pool:
        return {k: v for batch in pool.map(journey, [*ROUTES, *CONTROLS]) for k, v in batch.items()}


def verify_visit(screens, image, label, seed, saved):
    group, slot = map(int, label.split("_")[-2:])
    _, submenu, choices = GROUPS[group]
    route, area, _ = choices[slot]
    review = label.startswith("mark_")
    pair = "_pair_" in label
    near = label in CONTROLS
    rows = [s.split("\t") for s in (screens / label / "trace.tsv").read_text().splitlines()]
    verify_lookups(rows, label, image)

    def values(key):
        return [v for _, k, v in rows if k == key]

    def expect(key, *expected):
        got = values(key)
        require(got == list(map(str, expected)), f"{label} {key}: {got}, expected {expected}")

    check_save(label, seed, saved)
    # Unranked marks do not add to the history clear count or ranked badges.
    for pos in (0x3E84, 0x3ED0):
        require(saved[pos:pos+2] == seed[pos:pos+2], f"{label} changed {pos:#x}")
    bits = 0 if near else 1 << BITS[group][slot]
    practice = 1 << (PRACTICE[slot]//10-1) if group == 2 else 0
    if pair:
        practice |= 1 << 8
    require(saved[0x3ED2:0x3EDA] == bits.to_bytes(8, "little"), f"{label} wrong dungeon flags")
    require(saved[0xDF02:0xDF04] == practice.to_bytes(2, "little"), f"{label} wrong practice flags")

    # The renderer visits labels across rows, the menu cursor counts down.
    # Compare each mark with the specific label it should sit beside.
    ids = [int(v.split()[0]) for v in values("lookup")]
    expect("clear", 1)
    expect("category", group)
    require(submenu in ids, f"{label} wrong submenu")
    columns = 3 if group == 2 else 2
    column, row = divmod(slot, len(choices)//columns)
    marks = [2549]*len(choices)
    if pair:
        marks[8] = 2548
    if review:
        marks[row*columns+column] = 2548
    require([i for i in ids if i in (2548, 2549)] == marks, f"{label} wrong displayed marks")
    if review:
        expect("area", 8)
        expect("destination")
        return

    expect("choice", slot)
    expect("destination", f"{route} {10 if route == 22 else 1}")
    if near:
        # Endless Inn uses level minus one for the stair check unless
        # Shiren is already on 99F at level 99.
        level = 98 if label == "near_level_1_1" else 99
        expect("start", "36 1 1 148 1")
        expect("exit", f"36 {level-1} {level-1} 148 {level}")
        expect("home", f"36 {level} {level} 148 {level}")
        expect("area", 8, 148, 148)
        expect("victory")
        expect("mark")
        return

    first = PRACTICE[slot] if group == 2 else 10 if route == 22 else 1
    level = (10, 20, 25, 30, 35, 40, 45, 50, 55)[first//10-1] if group == 2 else 1
    expect("start", f"{route} {first} {first} {area} {level}")
    final = FINAL[group][slot]
    last = f"{route} {final} {final} {area} {99 if route == 36 else level}"
    if group == 2:
        expect("exit", f"41 {first-1} 1 153 {level}", last)
        expect("area", 8, area, area, 8)
        expect("practice", practice)
    else:
        expect("exit", last)
        expect("area", 8, area, 8)
        expect("practice")
    expect("victory", last)
    byte, bit = divmod(BITS[group][slot], 8)
    expect("mark", f"{byte} {1 << bit}")
    expect("home", "10 49 1 8 1")


def verify(screens, seed, saves):
    image = en.DEVELOPMENT.read_bytes()
    for prefix in ("win", "mark"):
        for group, slot in ROUTES.values():
            label = f"{prefix}_{group}_{slot}"
            verify_visit(screens, image, label, seed, saves[label])
        pair = f"{prefix}_pair_2_0"
        verify_visit(screens, image, pair, seed, saves[pair])
    for label in CONTROLS:
        verify_visit(screens, image, label, seed, saves[label])
    print("PASS  33 unranked clears, Valley Inn returns and individual marks after restart")
    print("PASS  11F and 91F on one journal, both Endless Inn limits and unchanged ranked records")
    check_visuals(screens, TESTS / "guest_clears.json")


if __name__ == "__main__":
    out = Path(tempfile.mkdtemp(dir=en.DEVELOPMENT.parent, prefix="guest-clears-"))
    print(out, flush=True)
    seed = condor_journal(out)
    screens = out / "screens"
    verify(screens, seed, replay(screens, seed))
