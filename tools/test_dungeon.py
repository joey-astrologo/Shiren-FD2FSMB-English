#!/usr/bin/env python3
"""Render dungeon messages via the native 1F combat, trap and status routines."""
from pathlib import Path
import tempfile

import build_english as en
from test import TESTS, check_visuals, verify_lookups
from test_names import BLANK, play, require

# Include nested arguments. The wide fixture substitutes two maximum-width
# names at lookup time, after the first enemy attack.
HITS = [32, 8, 44, 9] * 3 + [61, 7]
MESSAGES = {
    "fight": HITS,
    "wide": HITS,
    "fallen": [32, 8] * 4 + [38] + [32, 8] * 6 + [57],
    "trap": [209, 2419, 332, 239],
    "set_trap": [209, 2419],
    "sleep": [24, 106] + [62] * 4 + [109],
}
LOOKUPS = {
    "fight": [32, 508, 8, 44, 451, 508, 9, 61, 508, 7],
    "wide": [32, 508, 8, 44, 612, 2891, 9, 61, 2891, 7],
    "fallen": [38, 508, 57, 451],
    "trap": [209, 962, 2419, 2806, 332, 239],
    "set_trap": [209, 962, 2419, 2806, 2530],
    "sleep": [24, 827, 106, 62, 109],
}


def verify(route):
    image = en.DEVELOPMENT.read_bytes()
    for phase, expected in MESSAGES.items():
        trace = (route / phase / "trace.tsv").read_text()
        rows = [line.split("\t") for line in trace.splitlines()]
        verify_lookups(rows, phase, image)
        actual = [int(v) for _, k, v in rows if k == "message"]
        require(actual == expected, f"{phase} unexpected messages {actual}")
        ids = (int(v.split()[0]) for _, k, v in rows if k == "lookup")
        for index in LOOKUPS[phase]:
            require(index in ids, f"{phase} missing or misplaced lookup {index}")
        print(f"PASS  {phase} messages and arguments", flush=True)
    check_visuals(route, TESTS / "dungeon.json")


if __name__ == "__main__":
    out = Path(tempfile.mkdtemp(dir=en.DEVELOPMENT.parent, prefix="dungeon-"))
    print(out, flush=True)
    saved = play(out, "new", "new", BLANK)
    route = out / "screens"
    route.mkdir()
    for phase in MESSAGES:
        play(route, phase, phase, saved)
    verify(route)
