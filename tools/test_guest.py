#!/usr/bin/env python3
"""Replay the Valley Inn guest's unranked routes from a saved Condor victory."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import tempfile

import build_english as en
from test import TESTS, check_visuals, verify_lookups
from test_clear_records import CLOCKS
from test_names import BLANK, SHIREN, check_boards, play, require

# Down each column, as returned by the native menus. Each entry gives
# route, area and illustrated title record. Practice selects a floor too.
GROUPS = (
    ("Short dungeons 1", 3235, [(20, 77, 40), (23, 80, 44), (25, 82, 46),
                               (21, 78, 41), (24, 81, 45), (26, 83, 47)]),
    ("Bring gear", 3239, [(22, 79, 42), (36, 148, 68)]),
    ("Practice", 3245, [(41, 153, 73)] * 9),
    ("Short dungeons 2", 3237, [(27, 84, 48), (29, 86, 50), (31, 88, 52),
                               (28, 85, 49), (30, 87, 51), (40, 152, 72)]),
    ("Classic dungeons", 3241, [(32, 144, 64), (34, 146, 66), (33, 145, 65), (35, 147, 67)]),
    ("Special rules", 3243, [(9, 76, 43), (49, 161, 97), (51, 163, 99),
                             (48, 160, 96), (50, 162, 98), (52, 164, 100)]),
)
PRACTICE = (11, 41, 71, 21, 51, 81, 31, 61, 91)
ROUTES = {f"guest_{group}_{slot}": (group, slot)
          for group, (_, _, choices) in enumerate(GROUPS) for slot in range(len(choices))}
EXITS = ("locked", "no", "cancel", "back")
LOSSES = {f"loss_{group}_0": (group, 0) for group in range(len(GROUPS))}
PHASES = [*EXITS, *ROUTES, *LOSSES]


def check_save(label, seed, saved):
    require(check_boards(saved) == check_boards(seed), f"{label} rankings changed")
    for region in (CLOCKS, slice(0x6006, 0x7F59), slice(0xC100, 0xC368)):
        require(seed[region] == saved[region], f"{label} changed save at {region.start:#x}")


def condor_journal(out):
    # Reuse the actual Condor ending, including the Katana pickup. Only the
    # guest screens need new references, so keep the seed replay separate.
    seed = play(out, "clear_1", "clear_1", BLANK, FD2_RESULTS=str(TESTS / "results.lua"))
    require(check_boards(seed)[0][0] == (1014910, SHIREN, 1), "missing Impasse Valley clear")
    return seed


def replay(out):
    seed = condor_journal(out)
    screens = out / "screens"
    screens.mkdir()

    def visit(label):
        saved = play(screens, label, label, seed, FD2_RESULTS=str(TESTS / "guest.lua"))
        check_save(label, seed, saved)
        print(f"Completed {label}", flush=True)

    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(visit, PHASES))
    return screens


def verify_visit(screens, label, image):
    path = screens / label / "trace.tsv"
    rows = [line.split("\t") for line in path.read_text().splitlines()]
    verify_lookups(rows, label, image)

    def values(key):
        return [v for _, k, v in rows if k == key]

    def expect(key, *expected):
        actual = values(key)
        require(actual == list(map(str, expected)), f"{label} {key}: {actual}, expected {expected}")

    ids = [int(v.split()[0]) for v in values("lookup")]
    menu = [n for n in ids if 3232 <= n <= 3254]
    require(3252 not in ids, f"{label} unexpectedly used the older eight-choice menu")
    expect("clear", int(label != "locked"))
    inn = "10 49 1 8 0 15"
    # Both the starting item and the Katana from the victory must be present.
    require(values("bag")[0] == "119/175 121/3", f"{label} wrong post-Condor inventory")
    if label in EXITS:
        if label == "locked":
            expect("answer")
            expected = [3248]
        elif label == "no":
            expect("answer", 1)
            expected = [3249, 3250]
        else:
            expect("answer", 0)
            expected = [3249, 3251, 3232, 3233]
            if label == "back":
                expect("category", 0, 128)
                expect("choice", 128)
                expected.extend([3234, 3235, 3232, 3233])
            else:
                expect("category", 128)
            expected.append(3250)
        require(menu == expected, f"{label} wrong dialogue {menu}")
        expect("area", 8)
        expect("destination")
        expect("state", inn)
        return

    loss = label in LOSSES
    group, slot = LOSSES[label] if loss else ROUTES[label]
    name, submenu, choices = GROUPS[group]
    route, area, record = choices[slot]
    expect("answer", 0)
    expect("category", group)
    expect("choice", slot)
    require(menu == [3249, 3251, 3232, 3233, submenu-1, submenu, 3254],
            f"{label} wrong {name} menu {menu}")
    require(ids.count(2549) == len(choices) and 2548 not in ids,
            f"{label} unexpected completion markers")
    floor = 10 if route == 22 else 1
    expect("destination", f"{route} {floor}")
    areas, titles, digits = [8, area], [record], list(reversed(str(floor)))
    states = [inn]
    if group == 2:
        # Route, internal floor index, displayed floor, area, ranking ID and HP.
        target = PRACTICE[slot]
        hp = (60, 100, 120, 150, 170, 190, 210, 230, 250)[target//10-1]
        areas.append(area)
        titles.append(record)
        digits.extend(reversed(str(target)))
        states.extend([f"{route} {target-1} 1 {area} 0 {hp}", f"{route} {target} {target} {area} 0 {hp}"])
        if loss:
            before, after = values("bag")[2:4]
            require("110/47" in before and before.replace("110/47", "110/64") == after,
                    "Revival Herb was not consumed")
            require(58 in ids and 811 in ids, "missing Revival Herb message")
            states.append(states[-1])
    else:
        states.append(f"{route} {floor} {floor} {area} 0 15")
    if group == 1:
        require(values("bag")[0] == values("bag")[1], f"{label} lost gear on entry")
    if loss:
        require(57 in ids and values("bag")[-1] == "empty", f"{label} wrong loss outcome")
        areas.append(8)
        titles.append(1)
        states.append(inn)
    expect("area", *areas)
    expect("title", *titles)
    expect("digit", *digits)
    expect("state", *states)


def verify(screens):
    image = en.DEVELOPMENT.read_bytes()
    for phase in PHASES:
        verify_visit(screens, phase, image)
    print("PASS  guest unlock, refusal, cancellation and return from submenu")
    print(f"PASS  {len(ROUTES)} unranked choices including {len(PRACTICE)} practice floors")
    print("PASS  unranked defeats in all six categories and Revival Herb on Trial Dojo 11F")
    check_visuals(screens, TESTS / "guest.json")


if __name__ == "__main__":
    out = Path(tempfile.mkdtemp(dir=en.DEVELOPMENT.parent, prefix="guest-"))
    print(out, flush=True)
    verify(replay(out))
