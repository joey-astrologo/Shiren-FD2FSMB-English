#!/usr/bin/env python3
"""Check the puzzle prompt, trap editor, signed input and bitmap labels in Mesen."""
from pathlib import Path
import tempfile

import build_english as en
from test import TESTS, check_visuals, verify_lookups
from test_names import BLANK, play, require


def verify(route):
    image = en.DEVELOPMENT.read_bytes()
    for phase in ("puzzle", "editors", "bitmaps"):
        trace = (route / phase / "trace.tsv").read_text().splitlines()
        rows = [line.split("\t") for line in trace]
        verify_lookups(rows, phase, image)
        if phase == "bitmaps":
            commands = []
            pages = []
            for _, kind, value in rows:
                if kind == "command":
                    commands.append(int(value))
                elif kind == "screen":
                    pages.append((value, commands[-4:]))
                    commands.clear()
            # The inventory redraw also requests a blank (53) between pages.
            expected = [(f"cmd{i:02}", [min(n, 53) for n in range(i, i+4)])
                        for i in range(0, 54, 4)]
            require(pages == expected, "missing or misplaced command bitmaps")
            continue
        ids = [int(value.split()[0]) for _, kind, value in rows if kind == "lookup"]
        if phase == "puzzle":
            require(ids[-2:] == [2473, 585], "missing puzzle prompt or Fei's name")
            continue
        choices = [int(v) for _, k, v in rows if k == "choice"]
        require(choices == [3265, 2377], "wrong editor dispatch")
        # Each FB event resolves the trap name, then an FA event adds its range.
        traps = [(30, 3266), (10, 3268), (9, 3268), (4, 3268), (22, 3268),
                 (8, 3267), (16, 3266), (7, 3267), (14, 3267), (1, 3268), (20, 3267)]
        expected = [3264]
        for index, marker in traps:
            expected.extend((3280 + index, marker))
        require([i for i in ids if 3264 <= i <= 3310] == expected, "wrong trap list or range")
        require(ids[-4:] == [412, 412, 412, 413], "missing signed value redraw")
        require([int(v) for _, k, v in rows if k == "signed"] == [245],
                "signed number editor did not return -11")
    print("PASS  puzzle speaker, trap labels, range markers, signed input and 54 bitmaps")
    check_visuals(route, TESTS / "prompts.json")


if __name__ == "__main__":
    out = Path(tempfile.mkdtemp(dir=en.DEVELOPMENT.parent, prefix="prompts-"))
    print(out, flush=True)
    saved = play(out, "new", "new", BLANK)
    route = out / "screens"
    route.mkdir()
    play(route, "editors", "editors", saved)
    play(route, "puzzle", "puzzle", BLANK)
    play(route, "bitmaps", "bitmaps", saved)
    verify(route)
