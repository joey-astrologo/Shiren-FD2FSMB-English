#!/usr/bin/env python3
"""Check the Valley Inn tutorial, Bamboo Village shop scene and dialogue fixtures."""
from pathlib import Path
import tempfile

import build_english as en
from test import TESTS, check_visuals, verify_lookups
from test_names import BLANK, play, require

ENTRANCES = {
    "mugura": [("dialogue", "2219"), ("text", "378"), ("message", "2221"),
               ("screen", "2221_5"), ("screen", "exit"), ("area", "9")],
    "bamboo": [("dialogue", "2219"), ("text", "378"),
               ("area", "10"), ("screen", "river"), ("area", "11"),
               ("screen", "bamboo"), ("message", "1658"), ("message", "1829"),
               ("message", "1830"), ("dialogue", "1831"), ("text", "378"),
               ("message", "1833"), ("message", "1834")],
}
FIXTURES = {
    "signs": list(range(2340, 2366)),
    "villagers": [1679, 2123, 2227, 2124],
    "tips": [2236, 3166, 2284],
    "companions": [1795, 2317, 1870, 2015, 1745, 2288, 1836],
    "pekeji": [1852, 1869, 1874, 1875],
}


def verify_routes(out, entrances, fixtures, reference):
    """Check scripted events, dialogue fixture IDs and every resolved pointer."""
    image = en.DEVELOPMENT.read_bytes()
    for phase in (*entrances, *fixtures):
        rows = [line.split("\t") for line in (out / phase / "trace.tsv").read_text().splitlines()]
        verify_lookups(rows, phase, image)
        if phase in entrances:
            events = iter((k, v) for _, k, v in rows)
            for event in entrances[phase]:
                require(event in events, f"{phase} missing or out of order: {event}")
            expected = [int(v) for k, v in entrances[phase] if k in ("message", "dialogue", "text")]
        else:
            expected = fixtures[phase]
            current = None
            for _, k, v in rows:
                if k == "text":
                    current = int(v)
                if k == "screen" and v.split("_")[0].isdigit():
                    require(int(v.split("_")[0]) == current, f"{v} showing ID {current}")
        observed = [int(v.split()[0]) for _, k, v in rows if k == "lookup"]
        require([i for i in observed if i in expected] == expected,
                f"{phase} unexpected text lookups: {observed}")
        print(f"PASS  {phase} text and pointers", flush=True)
    check_visuals(out, TESTS / reference)


def verify(out):
    verify_routes(out, ENTRANCES, FIXTURES, "town.json")


if __name__ == "__main__":
    out = Path(tempfile.mkdtemp(dir=en.DEVELOPMENT.parent, prefix="valley-"))
    print(out, flush=True)
    for phase in (*ENTRANCES, *FIXTURES):
        play(out, phase, phase, BLANK)
    verify(out)
