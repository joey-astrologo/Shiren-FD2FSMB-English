#!/usr/bin/env python3
"""Check banners, movie cues, Golden City inscriptions and staff credits in Mesen."""
from pathlib import Path
import tempfile

import build_english as en
from test_names import BLANK, SHIREN, play, require
from test_town import verify_routes

CUES = {
    "opening": list(range(1592, 1597)),
    "prologue": list(range(1597, 1623)),
    "ending": [1625, 1626, 1625, 1627, *range(1628, 1634), 1627,
               *range(1634, 1644), 1627, 1644, 1627, *range(1645, 1656)],
    "unused": [1623, 1624],
}
# Area ID, displayed floor or puzzle number, expected title record.
CARDS = [
    (72, 99, 25), (72, 100, 25), (64, 10, 26), (48, 16, 27), (56, 9, 28), (56, 99, 28),
    # All additional FD2FSMB titles, including each Golden Room variant.
    (49, 1, 30), (57, 2, 31), (65, 3, 32), (71, 1, 33), (70, 3, 34),
    (73, 98, 36), (74, 95, 37), (75, 99, 38), (77, 2, 40), (78, 2, 41),
    (79, 10, 42), (76, 3, 43), (80, 3, 44), (81, 2, 45), (82, 1, 46),
    (83, 3, 47), (84, 2, 48), (85, 3, 49), (86, 3, 50), (87, 2, 51), (88, 1, 52),
]
ENTRANCES = {
    "sun": [("area", "39"), ("text", "2191"), ("text", "2192"),
            ("text", "1589"), ("text", "1590"), ("text", "1591"),
            ("area", "40"), *(("text", str(i)) for i in range(2193, 2200))],
    **{f"banner{i}": [("screen", "title")] for i in (36, 37, 38, 41, 42)},
    **{f"banner{area}_{floor}": ([("floor", str(floor)), ("area", "72")] if area == 72 else [])
       + [("banner", str(record)), ("screen", "title")]
       for area, floor, record in CARDS},
    **{phase: [("text", str(i)) for i in ids] for phase, ids in CUES.items()},
}
# Also exercise dialogue across the first development text bank boundary.
FIXTURES = {"condor": [2200, 1905, 1906, 1907, 1908]}


def movie(out, phase):
    data = bytearray(BLANK)
    image = bytearray(en.DEVELOPMENT.read_bytes())
    if phase == "unused":
        # These two lines have no entries in the movie table. Substitute
        # them in the first two opening slots for a renderer check only.
        en.patch(image, 0x46819, bytes.fromhex("38 06 54 00 39 06"),
                 bytes.fromhex("57 06 54 00 58 06"))
    else:
        # Start the native scene instead of the title menu. Supply the
        # journal name and six-letter extension on a private save.
        data[0x1B59:0x1B62] = b"VALID" + SHIREN[:4]
        data[0xC360:0xC368] = SHIREN + b"\x01N"
        entry = {"prologue": "22 4d 01 c4", "ending": "22 34 02 c4"}[phase]
        en.patch(image, 0x1CD83, bytes.fromhex("22 00 00 c4"), bytes.fromhex(entry))
    en.checksum(image)
    with tempfile.TemporaryDirectory(dir=out) as temp:
        rom = Path(temp) / "movie.sfc"
        rom.write_bytes(image)
        play(out, phase, phase, data, rom=rom)


def verify(out):
    # Let an idle boot run through the complete title sequence and
    # into the native FD2FSMB journal without pressing a button.
    opening = (out / "opening" / "trace.tsv").read_text().splitlines()
    screens = [line.split("\t")[2] for line in opening if "\tscreen\t" in line]
    expected_screens = ["copyright", "card1", "card2", "card3", "card4",
                        *(f"caption{i}" for i in CUES["opening"]), "logo", "journal"]
    require(screens == expected_screens, f"unexpected opening sequence: {screens}")
    for area, floor, _ in CARDS:
        phase = f"banner{area}_{floor}"
        trace = (out / phase / "trace.tsv").read_text().splitlines()
        digits = [int(line.split("\t")[2]) for line in trace if "\tdigit\t" in line]
        require(digits == list(map(int, reversed(str(floor)))), f"{phase} wrong digits: {digits}")
    for phase, expected in CUES.items():
        trace = (out / phase / "trace.tsv").read_text().splitlines()
        completed = [int(line.split("\t")[2]) for line in trace if "\tcomplete\t" in line]
        require(completed == expected, f"{phase} incomplete or missing subtitles: {completed}")
        if phase == "ending":
            credits = [int(line.split("\t")[2]) for line in trace if "\tcredit\t" in line]
            # Rows 0-168 followed by the FFFF terminator at index 169.
            require(credits == list(range(170)), f"unexpected staff scroll: {credits}")
    verify_routes(out, ENTRANCES, FIXTURES, "story.json")


if __name__ == "__main__":
    out = Path(tempfile.mkdtemp(dir=en.DEVELOPMENT.parent, prefix="story-"))
    print(out, flush=True)
    for phase in (*ENTRANCES, *FIXTURES):
        if phase in ("prologue", "ending", "unused"):
            movie(out, phase)
        else:
            play(out, phase, phase, BLANK)
    verify(out)
