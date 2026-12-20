#!/usr/bin/env python3
"""Mesen replays for the bestiary, sound selector and preset records."""
from pathlib import Path
import tempfile

import build_english as en
from test import TESTS, check_visuals, verify_lookups
from test_names import BLANK, play, require


def screens(route, phase):
    rows = [line.split("\t") for line in (route / phase / "trace.tsv").read_text().splitlines()]
    verify_lookups(rows, phase, en.DEVELOPMENT.read_bytes())
    result = {}
    ids = []
    for _, kind, value in rows:
        if kind == "lookup":
            ids.append(int(value.split()[0]))
        elif kind == "screen":
            result[value] = ids
            ids = []
    return result


def verify(route):
    book = screens(route, "book")
    require(3134 in book["page0_lv1"] and book["stats"] == [3132, 3133]
            and 3135 in book["special"], "missing attack, stats or special")
    names = set()
    for page in range(22):
        for level in range(4 if page < 6 or page >= 19 else 1):
            key = f"page{page}_lv{level+1}"
            ids = book[key]
            # ID 443 draws one row. Closing the stats window redraws the
            # previous page before the next R press, so take the final rows.
            drawn = [entry for prev, entry in zip(ids, ids[1:]) if prev == 443]
            expected = []
            for row in range(10*page+1, min(10*page+11, 218)):
                if row <= 59:
                    index = (452, 645, 705, 2561)[level] + row-1
                elif row <= 192:
                    index = 451 + row
                else:
                    index = 2817 + 32*level + row-193
                expected.append(index)
                if not 193 <= row <= 201:
                    names.add(index)
            require(drawn[-len(expected):] == expected, f"{key} drew {drawn}, expected {expected}")
    require(len(names) == 433, "incomplete bestiary")
    sound = screens(route, "sound")
    for key in ("digits", "wrap"):
        require(411 in sound[key], f"missing sound selector {key}")
    records = screens(route, "records")
    require(1270 in records["list"], "missing ranking title")
    for i, monster in enumerate((484, 459, 487, 457, 497, 488)):
        lookups = iter(records[f"detail{i}"])
        for index in (monster, 1149, 3200, 1299, 1309, 1279, 1300, 1302, 1304, 1305):
            require(index in lookups, f"preset {i} missing or misplaced ID {index}")
    screens(route, "markers")
    marker_log = (route / "markers/trace.tsv").read_text().splitlines()
    tiles = [line.split("\t")[2] for line in marker_log if "\tmarker\t" in line]
    require(tiles == ["27CE", "27CC", "27CC", "27CE"], f"wrong equipment icons {tiles}")
    print("PASS  433 bestiary names, stats, sound selector, six ranking details and equipment icons")
    check_visuals(route, TESTS / "bestiary.json")


if __name__ == "__main__":
    out = Path(tempfile.mkdtemp(dir=en.DEVELOPMENT.parent, prefix="bestiary-"))
    print(out, flush=True)
    saved = play(out, "new", "new", BLANK)
    route = out / "screens"
    route.mkdir()
    for phase in ("book", "sound", "records", "markers"):
        play(route, phase, phase, saved if phase in ("book", "sound") else BLANK)
    verify(route)
