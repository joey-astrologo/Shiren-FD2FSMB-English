#!/usr/bin/env python3
"""Check journal history, alternate stats and native dialogue choice windows."""
from pathlib import Path
import tempfile

import build_english as en
from test import TESTS, check_visuals, verify_lookups
from test_names import BLANK, play, require

# Expected text IDs in screen order. Dialogue keys are different IDs.
CHOICES = {
    "destinations": [3233, 3235, 3237, 3239, 3241, 3243, 3245, 2509, 2510,
                     2550, 3217, 2544, 3252, 3171, 3181, 3080],
    "town": [425, 2029, 2311, 2314, 2323, 2324, 2325, 2330, 2334, 1900,
             1918, 1950, 1963, 2001, 1996, 2121, 2115, 2061, 1736, 2149],
    "debug_items": list(range(428, 439)),
}
MARKS = {3235: 6, 3237: 6, 3239: 2, 3241: 4, 3243: 6, 3245: 9, 2510: 50, 2550: 50}


def verify(route):
    image = en.DEVELOPMENT.read_bytes()
    for phase in ("history", "transformed", *CHOICES):
        rows = [line.split("\t") for line in (route / phase / "trace.tsv").read_text().splitlines()]
        verify_lookups(rows, phase, image)
        ids = []
        windows = []
        for _, kind, value in rows:
            if kind == "choice":
                ids = []
            elif kind == "lookup":
                ids.append(int(value.split()[0]))
            elif kind == "screen":
                if phase in CHOICES:
                    windows.append(ids[0])
                    if ids[0] in MARKS:
                        marks = [i for i in ids if i in (2548, 2549)]
                        require(len(marks) == MARKS[ids[0]] and len(set(marks)) == 2,
                                f"bad completion markers in {value}")
                    if ids[0] == 3217:
                        require(ids.count(3218) == 12, "missing expert settings values")
                elif value in ("history", "full"):
                    require([i for i in ids if 3504 <= i <= 3514] == list(range(3504, 3515))
                            and 451 in ids, f"missing {value} row or player name")
                elif value == "title":
                    require(3586 in ids and 3793 in ids, "missing long rank title")
                    start = ids.index(3083) + 1
                    require(ids[start:start+12] == [2946, 386, *range(3084, 3094)],
                            "wrong journal clear badges")
                elif value == "stats":
                    require(ids[-5:] == [2424, 2416, 2417, 3074, 3075], "wrong alternate stats")
                ids = []
        if phase in CHOICES:
            require(windows == CHOICES[phase], f"wrong windows in {phase}: {windows}")
        print(f"PASS  {phase} text and pointers", flush=True)
    check_visuals(route, TESTS / "journal.json")


if __name__ == "__main__":
    out = Path(tempfile.mkdtemp(dir=en.DEVELOPMENT.parent, prefix="journal-"))
    print(out, flush=True)
    saved = play(out, "new", "new", BLANK)
    route = out / "screens"
    route.mkdir()
    for phase in ("history", "transformed", *CHOICES):
        play(route, phase, phase, saved)
    verify(route)
