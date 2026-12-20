#!/usr/bin/env python3
"""Verify the 8F encounters, Surala's reunion and the two later towns in Mesen."""
from pathlib import Path
import tempfile

import build_english as en
from test_names import BLANK, play
from test_town import verify_routes

MINE = [("area", "15"), ("screen", "mine")]
ENTRANCES = {
    "rescue": MINE + [
        ("dialogue", "2027"), ("screen", "greeting"), ("text", "2029"),
        ("screen", "take"), ("message", "2032"), ("screen", "descend"),
        ("area", "23"), ("screen", "boulder"), ("message", "2033"),
        ("screen", "home"), ("message", "2034"), ("message", "2035"),
        ("screen", "parents3"), ("rescue", "3 2"), ("message", "2037"),
        ("screen", "thanks"), ("message", "2036"), ("screen", "depot2")],
    "courier": MINE + [
        ("dialogue", "1725"), ("text", "1736"), ("screen", "send"),
        ("dialogue", "1727"), ("screen", "choose"), ("message", "1728"),
        ("screen", "answer")],
    "boulder": [("area", "22"), ("screen", "spirit"), ("screen", "stairs"),
                ("area", "23"), ("screen", "boulder"), ("message", "2030"),
                ("screen", "missing")],
    "cave": [("area", "30"), ("screen", "mountain"), ("screen", "stairs"),
             ("area", "47"), ("screen", "river_town"), ("message", "2358"),
             ("screen", "inn")],
}
FIXTURES = {"residents": [1884, 1885, 2189, 2208, 2252, 2275]}


def verify(out):
    verify_routes(out, ENTRANCES, FIXTURES, "river.json")


if __name__ == "__main__":
    out = Path(tempfile.mkdtemp(dir=en.DEVELOPMENT.parent, prefix="river-"))
    print(out, flush=True)
    for phase in (*ENTRANCES, *FIXTURES):
        play(out, phase, phase, BLANK)
    verify(out)
