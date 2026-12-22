#!/usr/bin/env python3
"""Earn Fei's first and last puzzle marks, then reopen both grids after restart."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import tempfile

import build_english as en
from test import TESTS, check_visuals, verify_lookups
from test_guest import check_save
from test_names import BLANK, SHIREN, check_boards, play, require

REVIEWS = ("review_1", "review_100")
TOWN = "10 114 1 8 6 34"
HOME = TOWN + " 31 3"


def replay(out):
    seed = play(out, "clear_4", "clear_4", BLANK, FD2_RESULTS=str(TESTS / "results.lua"))
    require(check_boards(seed)[3][0] == (1049000, SHIREN, 1), "missing Final Problem clear")
    screens = out / "screens"
    screens.mkdir()

    def visit(label, data):
        return play(screens, label, label, data, FD2_RESULTS=str(TESTS / "puzzles.lua"))

    one = visit("one", seed)
    both = visit("hundred", one)
    saves = {"one": one, "hundred": both}
    with ThreadPoolExecutor(max_workers=2) as pool:
        saves.update(zip(REVIEWS, pool.map(lambda label: visit(label, both), REVIEWS)))
    return screens, seed, saves


def verify_visit(screens, image, label, seed, saved):
    rows = [line.split("\t") for line in (screens / label / "trace.tsv").read_text().splitlines()]
    verify_lookups(rows, label, image)

    def values(key):
        return [v for _, k, v in rows if k == key]

    def expect(key, *expected):
        actual = values(key)
        require(actual == list(map(str, expected)), f"{label} {key}: {actual}, expected {expected}")

    # A restart replays the final reward and writes the same mark. Only
    # the original turn should count toward Run history.
    check_save(label, seed, saved)
    solves = 1 if label == "one" else 2
    bits = 1 if solves == 1 else 1 | (1 << 99)
    require(saved[0x3E70:0x3E7D] == bits.to_bytes(13, "little"), f"{label} wrong puzzle bits")
    require(saved[0x3E8E:0x3E90] == solves.to_bytes(2, "little"), f"{label} solve count")
    for pos in (0x3E84, 0x3ED0):
        require(saved[pos:pos+2] == seed[pos:pos+2], f"{label} changed ranked clears at {pos:#x}")

    ids = [int(v.split()[0]) for v in values("lookup")]
    windows = [i for i in ids if i in (2509, 2510, 2550)]
    expected = [2510] if label == "one" else [2509, 2510 if label == "review_1" else 2550]
    require(windows == expected, f"{label} menus {windows}")
    markers = [2549]*50
    if label in REVIEWS:
        markers[0 if label == "review_1" else 49] = 2548
    require([i for i in ids if i in (2548, 2549)] == markers, f"{label} misplaced check")

    if label in REVIEWS:
        expect("state", HOME, HOME)
        expect("area", 8)
        expect("mark", "12 8")
        expect("increment")
        expect("reward", 43)
        return

    expect("area", 8, 72, 8)
    expect("command", 7, 8)
    if label == "one":
        expect("state", TOWN+" 8 0", "8 1 1 72 19 18 15 1", "8 1 1 72 5 5 15 1", TOWN+" 31 1")
        expect("digit", 1)
        expect("mark", "0 1")
        expect("increment", 0)
        expect("reward", 106)
        sequence = [2124, 2510, 2127, 2129, 2130, 870]
    else:
        expect("state", TOWN+" 31 1", "8 100 100 72 6 6 31 3", "8 100 100 72 6 4 31 3",
               "8 100 100 72 6 14 31 3", HOME)
        expect("digit", 100, 100, 100)
        expect("terrain", "192 203 224 131", "0 235 0 131")
        expect("mark", "0 1", "12 8")
        expect("increment", 99)
        expect("reward", 43)
        sequence = [2132, 2133, 2134, 2509, 2550, 2127, 330, 232, 2129, 2130, 3118, 807]
    lookups = iter(ids)
    for entry in sequence:
        require(entry in lookups, f"{label} missing or out-of-order text {entry}")


def verify(screens, seed, saves):
    image = en.DEVELOPMENT.read_bytes()
    for label in ("one", "hundred", *REVIEWS):
        verify_visit(screens, image, label, seed, saves[label])
    print("PASS  puzzles 1 and 100, Big Room trap, both rewards and returns to Fei")
    print("PASS  both marks after restart, two solves and unchanged ranked records")
    check_visuals(screens, TESTS / "puzzles.json")


if __name__ == "__main__":
    out = Path(tempfile.mkdtemp(dir=en.DEVELOPMENT.parent, prefix="puzzles-"))
    print(out, flush=True)
    verify(*replay(out))
