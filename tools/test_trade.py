#!/usr/bin/env python3
"""Check item naming, shop payments, warehouse trades and town signs in Mesen."""
from pathlib import Path
import tempfile

import build_english as en
import storefronts
from test import TESTS, check_visuals, verify_lookups
from test_names import BLANK, play, require

EVENTS = {
    "alias": [("lookup", 1128), ("command", 0), ("text", 400), ("lookup", 1193), ("text", 182)],
    "alias_resume": [("lookup", 1193), ("command", 13), ("message", 27),
                     ("lookup", 1193), ("lookup", 1193)],
    "shop": [("area", 11), ("message", 1658), ("message", 1834), ("lookup", 939),
             ("command", 5), ("message", 28), ("lookup", 939), ("dialogue", 1659),
             ("text", 378), ("message", 1664), ("dialogue", 1659), ("text", 378),
             ("message", 1663), ("command", 1), ("message", 31), ("lookup", 939),
             ("dialogue", 1661), ("text", 378), ("message", 1663)],
    "shop_return": [("area", 11), ("message", 28), ("lookup", 939),
                    ("dialogue", 1659), ("message", 1664), ("command", 1),
                    ("message", 31), ("lookup", 939), ("message", 1663)],
    "warehouse": [
        *[(kind, value) for response in (3162, 3163, 3164)
          for kind, value in [("dialogue", 2120), ("text", 2121), ("dialogue", 3158),
                              ("lookup", 764), ("lookup", response)]],
        ("lookup", 764), ("text", 378), ("message", 28), ("lookup", 764),
        ("command", 1), ("message", 31), ("lookup", 764), ("message", 28), ("lookup", 764)],
}


def curtains(route):
    """Preview the remaining signs in the same two Valley Inn doorways."""
    source = en.DEVELOPMENT.read_bytes()
    destinations = ("warehouse", "inn")
    others = [name for name in storefronts.PAIRS if name not in destinations]
    for left, right in zip(others[::2], others[1::2], strict=True):
        image = bytearray(source)
        for dest, icon in zip(destinations, (left, right)):
            for p, q in zip(storefronts.offsets(dest), storefronts.offsets(icon)):
                image[p:p+64] = source[q:q+64]
        en.checksum(image)
        with tempfile.TemporaryDirectory(dir=route) as temp:
            rom = Path(temp) / "preview.sfc"
            rom.write_bytes(image)
            play(route, f"{left}_{right}", "curtains", BLANK, rom=rom)


def verify(route):
    image = en.DEVELOPMENT.read_bytes()
    for phase, expected in EVENTS.items():
        folder = route / phase
        rows = [line.split("\t") for line in (folder / "trace.tsv").read_text().splitlines()]
        verify_lookups(rows, phase, image)
        events = iter((k, v.split()[0]) for _, k, v in rows)
        for kind, value in expected:
            require((kind, str(value)) in events, f"{phase} missing or misplaced {kind} {value}")

        def values(key):
            return [v for _, k, v in rows if k == key]

        if phase.startswith("alias"):
            require(values("fixture") == ["bracer"], "expected one generated bracer")
        elif phase == "shop":
            require(values("balance") == ["0", "800", "850"], "incorrect shop balance")
            require(values("stock") == ["2", "0", "1"], "wrong ownership during transaction")
        elif phase == "shop_return":
            # First two bag slots, ownership of item 120, Shiren x/y and Gitan.
            require(values("goods") == ["120 118 2 49 7 0", "118 255 2 50 7 0", "118 255 1 49 7 0"],
                    "unpaid item was not returned to shop stock")
        else:
            # Points, first bag item (255 empty, 0 Club), player X and Y.
            require(values("warehouse") == [
                "0 255 21 18", "0 255 21 18", "3 255 21 18", "2 0 21 18",
                "2 255 6 6", "2 255 19 18", "2 255 6 10", "2 0 6 4"],
                "unexpected trade, warehouse exit or item retrieval")
        print(f"PASS  {phase} events and pointers", flush=True)
    for before, after in [("alias/named", "alias_resume/restored"),
                          ("warehouse/club", "warehouse/returned")]:
        require((route / (before + ".mask")).read_bytes() == (route / (after + ".mask")).read_bytes(),
                f"item name changed between {before} and {after}")
    check_visuals(route, TESTS / "trade.json")


if __name__ == "__main__":
    out = Path(tempfile.mkdtemp(dir=en.DEVELOPMENT.parent, prefix="trade-"))
    print(out, flush=True)
    saved = play(out, "new", "new", BLANK)
    route = out / "screens"
    route.mkdir()
    named = play(route, "alias", "alias", saved)
    play(route, "alias_resume", "alias_resume", named)
    play(route, "shop", "shop", BLANK)
    play(route, "shop_return", "shop_return", BLANK)
    play(route, "warehouse", "warehouse", BLANK)
    curtains(route)
    verify(route)
