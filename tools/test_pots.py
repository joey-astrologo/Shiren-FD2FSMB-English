#!/usr/bin/env python3
"""Follow the starting Big Rice Ball through a pot, defeat and the next run."""
from pathlib import Path
import hashlib
import tempfile

import build_english as en
from test import TESTS, check_visuals, verify_lookups
from test_names import BLANK, SHIREN, check_boards, play, require

ROUTES = {"storage": "retrieve_rice", "send_pot": "retrieve_pot",
          "keep_pot": "no_delivery", "take_out": None}
RESULTS = {"storage": (11, 5060), "send_pot": (13, 3500), "keep_pot": (12, 4150)}


def replay():
    out = Path(tempfile.mkdtemp(dir=en.DEVELOPMENT.parent, prefix="pots-"))
    print(out, flush=True)
    for phase, after in ROUTES.items():
        saved = play(out, phase, phase, BLANK)
        if after:
            rank, score = RESULTS[phase]
            boards = check_boards(saved)
            require(boards[0][rank-1] == (score, SHIREN, 1), f"{phase} wrong score or name")
            resumed = play(out, after, after, saved)
            require(check_boards(resumed) == boards, f"{phase} rankings changed after restart")
        print(f"Completed {phase}", flush=True)
    return out


def trace(out, phase, image, expected):
    rows = [line.split("\t") for line in (out / phase / "trace.tsv").read_text().splitlines()]
    verify_lookups(rows, phase, image)
    events = iter((kind, value.split()[0]) for _, kind, value in rows)
    for kind, n in expected:
        require((kind, str(n)) in events, f"{phase} missing or misplaced {kind} {n}")
    return rows


def verify(out):
    image = en.DEVELOPMENT.read_bytes()
    for phase, after in ROUTES.items():
        storage = phase == "storage"
        label = 950 if storage else 944
        events = [("area", 15), ("lookup", 939), ("lookup", label), ("command", 27),
                  ("message", 203), ("lookup", label), ("lookup", 939), ("lookup", label)]
        # Bag slots 94 and 110 initially hold the rice ball and pot. The
        # remaining fields are free spaces and the first nested slot.
        states = ["94 110 4 255", "110 255 3 255" if storage else "110 255 3 94"]
        if phase == "take_out":
            events += [("lookup", 939), ("command", 35), ("message", 204),
                       ("lookup", 944), ("lookup", 939)]
            states.append("110 94 4 255")
        elif not storage:
            send = phase == "send_pot"
            events += [("dialogue", 1725), ("dialogue", 1727), ("lookup", 944),
                       ("dialogue", 1729), ("lookup", 944), ("lookup", 378),
                       ("message", 1737 if send else 1726)]
            states.append("255 255 3 255" if send else "110 255 3 94")
        if after:
            events += [("message", 57), ("lookup", 1271), ("lookup", 1287)]
        rows = trace(out, phase, image, events)
        require([v for _, k, v in rows if k == "fixture"] == ["186" if storage else "180"],
                f"{phase} unexpected pot fixture")
        require([v for _, k, v in rows if k == "pot"] == states, f"{phase} pot or bag changed")
        if after:
            check_collection(out, after, image)
        print(f"PASS  {phase} events, pointers and item state", flush=True)

    # Include the animated parchment cells outside the final visible heading.
    data = (out / "storage" / "parchment.bin").read_bytes()
    require(hashlib.sha256(data).hexdigest() ==
            "04c5eaa935bfde9196962faa2521d2c645965c4a90760ab8463c64ebb2bfcc0e",
            "unexpected High Scores tiles in video RAM")
    check_visuals(out, TESTS / "pots.json")


def check_collection(out, phase, image):
    events = [("area", 8)]
    # Area, X, Y, warehouse floor slot, bag slot, item type, second bag slot.
    states = ["8 6 10 126 255 255 255"]
    if phase == "no_delivery":
        states = ["8 6 10 128 255 255 255", "8 4 4 128 255 255 255"]
    elif phase == "retrieve_pot":
        events += [("message", 28), ("lookup", 1141), ("command", 34), ("lookup", 384)]
        states.append("8 4 4 128 126 180 255")
    else:
        events += [("message", 28), ("lookup", 939), ("lookup", 939)]
        states.append("8 4 4 128 126 175 255")
    rows = trace(out, phase, image, events)
    require([v for _, k, v in rows if k == "collection"] == states, f"{phase} wrong delivery")
    if phase == "no_delivery":
        require(not any(k == "message" and v == "28" for _, k, v in rows), "unexpected pickup")
    if phase == "retrieve_pot":
        require([v for _, k, v in rows if k == "contents"] == ["3 255"],
                "courier should deliver the pot empty with three spaces")


if __name__ == "__main__":
    verify(replay())
