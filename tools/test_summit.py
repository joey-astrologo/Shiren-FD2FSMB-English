#!/usr/bin/env python3
"""Check Summit Town entrances, Gaibara, Toshio and selected later dialogue."""
from pathlib import Path
import tempfile

import build_english as en
from test_town import verify_routes
from test_names import BLANK, play

STEPS = [("area", "13"), ("screen", "forest"), ("screen", "stairs"),
         ("area", "14"), ("screen", "summit")]
ENTRANCES = {
    "pass": [("area", "12"), ("screen", "pass")],
    "togeya": STEPS + [("message", "1905"), ("screen", "toshio")],
    "pottery": STEPS + [
        ("message", "1761"), ("screen", "failure"), ("message", "206"),
        ("message", "1762"), ("screen", "smash"), ("message", "1763"),
        ("screen", "count"), ("screen", "apprentice"), ("message", "1764"),
        ("message", "1765"), ("screen", "visitor"), ("screen", "shoes"),
        ("screen", "treasure"), ("screen", "out"), ("message", "8")],
}
FIXTURES = {"meals": [1917, 1928, 1949, 1952, 1985], "fusion": [1721, 1788, 2163]}


def verify(out):
    verify_routes(out, ENTRANCES, FIXTURES, "summit.json")


if __name__ == "__main__":
    out = Path(tempfile.mkdtemp(dir=en.DEVELOPMENT.parent, prefix="summit-"))
    print(out, flush=True)
    for phase in (*ENTRANCES, *FIXTURES):
        play(out, phase, phase, BLANK)
    verify(out)
