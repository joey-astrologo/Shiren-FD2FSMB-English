#!/usr/bin/env python3
"""Drink ordinary and blessed Speech Seeds in Mesen and verify the joke sequence."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import tempfile

import build_english as en
from test import TESTS, check_visuals, verify_lookups
from test_names import BLANK, play, require

PHASES = [f"{n:02d}" for n in range(1, 25)] + ["fallback"]
# Reaction byte, HP/status after the joke, messages and text IDs including names.
REACTIONS = {
    2: (0x54, "0 0", [344, 9, 61, 7], [344, 507, 9, 61, 507, 7]),
    3: (0x55, "5 2", [345], [345, 507]),
    4: (0xAA, "5 0", [346, 38], [346, 507, 38, 507]),
}


def check_route(rows, phase):
    def check(key, expected):
        actual = [v for _, k, v in rows if k == key]
        require(actual == list(map(str, expected)), f"{phase} {key} expected {expected}, got {actual}")

    # The second draw on the odd blessed branch naturally selects joke 8.
    number = 8 if phase == "fallback" else int(phase)
    blessed = phase in ("24", "fallback")
    check("bag", ["119 58 0", "255 255 1"])
    check("flags", [128 if blessed else 0])
    check("blessing", [161 if phase == "fallback" else 160] if blessed else [])
    draws = [int(v) for _, k, v in rows if k == "draw"]
    if number == 24:
        require(not draws, "special joke rolled a second time")
        check("index", [])
    else:
        require(len(draws) == 1 and 0 <= draws[0] <= 255 and draws[0]*23//256 == number-1,
                f"{phase} unexpected random byte {draws}")
        check("index", [number-1])

    joke = 343 if number == 1 else 2686 + number
    messages = [24, joke]
    ids = [24] + ([3118] if blessed else []) + [822, joke]
    if number in REACTIONS:
        roll, state, extra, names = REACTIONS[number]
        check("reaction", [roll])
        check("enemy", [state])
        messages += extra
        ids += names
    else:
        check("reaction", [])
    check("message", messages)
    lookups = [int(v.split()[0]) for t, k, v in rows if k == "lookup" and int(t) >= 1960]
    require(lookups == ids, f"{phase} expected {ids}, got {lookups}")

    # The sound command is read as A advances the setup. The two-line
    # setup and the extra line for joke 17 take slightly longer to process.
    cues = [(int(t), int(v)) for t, k, v in rows if k == "sound"]
    expected = [(2400 + {1: 2, 17: 1}.get(number, 0), 0xA7)]
    if number == 3:
        expected.append((2622, 0x75))  # frozen monster
    require(cues == expected, f"{phase} unexpected sound timing {cues}")


def replay():
    out = Path(tempfile.mkdtemp(dir=en.DEVELOPMENT.parent, prefix="jokes-"))
    print(out, flush=True)
    seed = play(out, "new", "new", BLANK)
    screens = out / "screens"
    screens.mkdir()

    def encounter(phase):
        play(screens, phase, phase, seed, FD2_JOKES=str(TESTS / "jokes.lua"))

    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(encounter, PHASES))
    return screens


def verify(screens):
    image = en.DEVELOPMENT.read_bytes()
    for phase in PHASES:
        lines = (screens / phase / "trace.tsv").read_text().splitlines()
        rows = [line.split("\t") for line in lines]
        verify_lookups(rows, phase, image)
        check_route(rows, phase)
    print("PASS  24 jokes, blessed fallback, sound commands and three monster reactions")
    check_visuals(screens, TESTS / "jokes.json")


if __name__ == "__main__":
    verify(replay())
