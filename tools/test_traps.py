#!/usr/bin/env python3
"""Exercise the Trapper Bracer's Set menu and verify its effects in Mesen."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import tempfile

import build_english as en
from test import TESTS, check_visuals, verify_lookups
from test_names import BLANK, play, require

# Cursor order runs down the left column, then the right. Each entry is
# (trap type, initial countdown). The last cell is always Break trap.
EDITS = {
    "spring": (2, 1), "mine": (7, 5), "pitfall": (0, 40),
    "unequip": (22, 1), "spoil": (18, 5), "summon": (10, 1),
    "large_mine": (20, 5), "maker": (16, 15), "log": (23, 1),
    "mirage": (15, 1), "poison": (4, 1),
}
HITS = {"last_turn": "spring", "interrupted": "mine"}
PHASES = (*EDITS, "destroy", "cancel", "take", *HITS)
# The game draws rows across, alternating columns.
ROWS = [2, 20, 7, 16, 0, 23, 22, 15, 18, 4, 10]
MARKERS = {kind: 3268 if ticks == 1 else 3267 if ticks == 5 else 3266
           for kind, ticks in EDITS.values()}
MENU = [366, 367, 368]
POT = [962, 1181, 1182]
EMPTY, ARROW = 0x80, 0xE0 + 4


def replay():
    out = Path(tempfile.mkdtemp(dir=en.DEVELOPMENT.parent, prefix="traps-"))
    print(out, flush=True)
    seed = play(out, "new", "new", BLANK)
    screens = out / "screens"
    screens.mkdir()

    def encounter(phase):
        play(screens, phase, phase, seed, FD2_TRAPS=str(TESTS / "traps.lua"))
        print(f"Completed {phase}", flush=True)

    # Each process gets its own copy of the journal and a unique save name.
    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(encounter, PHASES))
    return screens


def state(tile, turn, *, hp=15, x=20, y=17, taken=False):
    # Position, HP, turn, original square, timer, pot charges and third item.
    extra = (118, 198, 1) if taken else (255, 255, 0)
    return (x, y, hp, turn, tile, 0, 4, *extra)


def check_route(rows, phase):
    def check(key, expected):
        values = [v for _, k, v in rows if k == key]
        if key in ("tick", "state", "traps"):
            actual = [tuple(map(int, v.split())) for v in values]
        else:
            actual = [int(v) for v in values]
        require(actual == expected, f"{phase} {key} expected {expected}, got {actual}")

    check("traps", [tuple(ROWS)])
    selection = []
    ticks = []
    tiles = [ARROW, ARROW]  # pot creation and reveal when Set opens
    states = [state(ARROW, 2)]
    messages = [27, 209, 2419]
    dialogues = [2529]
    ids = [2530, 2529, 2788, 2528]
    if phase != "take":
        dialogues.append(3265)
        ids += [3265, 3264]
        for trap in ROWS:
            ids += [3280 + trap, MARKERS[trap]]

    if phase == "take":
        tiles.append(EMPTY)
        messages.append(28)
        ids += [28] + POT + MENU + [365, 913] + ([365] + POT)*2
        states.append(state(EMPTY, 3, taken=True))
    elif phase == "cancel":
        selection.append(128)
        tiles.append(ARROW)
        dialogues.append(2529)
        ids += MENU + [2530, 2529, 2788, 2528]
        states += [state(ARROW, 2)]*2
    elif phase == "destroy":
        selection.append(11)
        tiles.append(EMPTY)
        messages += [3272, 202]
        ids += [3272] + MENU + [202]
        states.append(state(EMPTY, 2))
    else:
        target = HITS.get(phase, phase)
        selection.append(list(EDITS).index(target))
        trap, duration = EDITS[target]
        tile = 0xE0 + trap
        tiles.append(EMPTY)
        if phase in HITS:
            # The game tests for completion before checking the damage flag.
            ticks.append((duration, trap, 20, 17, 1, EMPTY, 3))
            failed = phase == "interrupted"
            messages += [32, 8, 3275 if failed else 2418, 32, 8]
            hit = [32, 507, 8]
            ids += hit + ([3275] if failed else [2418, 2784 + trap]) + hit + MENU
            if failed:
                messages.append(202)
                ids.append(202)
                states.append(state(EMPTY, 4, hp=10))
            else:
                dialogues.append(2529)
                ids += [2530, 2529, 2784 + trap, 2528]
                tiles += [tile, tile]
                states.append(state(tile, 4, hp=10))
        else:
            # Selection advances the turn counter once before the first tick.
            ticks = [(duration-i, trap, 20, 17, 0, EMPTY, 3+i) for i in range(duration)]
            messages += [3274]*(duration-1) + [2418]
            ids += [3274, 451]*(duration-1) + [2418, 2784 + trap]
            tiles.append(tile)
            states.append(state(tile, 3+duration))
            if phase in ("mine", "log"):
                tiles.append(tile)
                dialogues.append(2529)
                ids += MENU + [2530, 2529, 2784 + trap, 2528]
            if phase == "log":
                messages += [333, 8]
                ids += [333, 8]
                states.append(state(tile, 5, x=21, y=7, hp=10))

    check("selection", selection)
    check("tick", ticks)
    check("tile", tiles)
    check("state", states)
    check("message", messages)
    check("dialogue", dialogues)
    lookups = [int(v.split()[0]) for _, k, v in rows if k == "lookup"]
    require(lookups[-len(ids):] == ids, f"{phase} unexpected trap names, markers or messages")


def verify(screens):
    image = en.DEVELOPMENT.read_bytes()
    for phase in PHASES:
        lines = (screens / phase / "trace.tsv").read_text().splitlines()
        rows = [line.split("\t") for line in lines]
        verify_lookups(rows, phase, image)
        check_route(rows, phase)
        print(f"PASS  {phase} trap, turns and text", flush=True)
    check_visuals(screens, TESTS / "traps.json")


if __name__ == "__main__":
    verify(replay())
