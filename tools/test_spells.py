#!/usr/bin/env python3
"""Exercise Blank Scroll spell lookup, ground effects and persistence in Mesen."""
import csv
from pathlib import Path
import subprocess
import tempfile

import build_english as en
from test import TESTS, check_visuals, launch
from test_names import BLANK, play, require


def matrix(out):
    cases = {}
    codes = {char: code for code, char in en.LATIN.items()}

    def add(name, effect=255):
        raw = bytes(codes[c] for c in name).ljust(6, b"\xff")
        require(len(raw) == 6 and cases.setdefault(raw, effect) == effect, name)

    with en.items.SPELLS.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            for name in row["spell"].split():
                for variant in (name, name.upper(), name.lower(), name.swapcase()):
                    add(variant, int(row["id"])-764)
                add(name[:-1])
                if len(name) < 6:
                    add(name + "x")
    for word in ("", "Blank", "Hav en", "B omb", "Light ", " Light", "A", "ABCDEF"):
        add(word)

    with tempfile.TemporaryDirectory(dir=out) as tmp:
        folder = Path(tmp)
        (folder / "link").write_text("[objects]\nspells.o\n")
        subprocess.run(["wla-65816", "-o", "spells.o", TESTS / "spells.asm"],
                       cwd=folder, check=True)
        subprocess.run(["wlalink", "link", "spells.bin"], cwd=folder, check=True)
        image = bytearray(en.DEVELOPMENT.read_bytes())
        code = (folder / "spells.bin").read_bytes()
        en.patch(image, 0x579000, bytes(len(code)), code)
        reset = 0x400000 + en.tx.word(image, 0x40FFFC)
        image[reset:reset+4] = bytes.fromhex("5c009057")
        en.checksum(image)
        rom = folder / "spells.sfc"
        rom.write_bytes(image)
        inputs = folder / "cases.bin"
        inputs.write_bytes(b"".join(cases))
        code, _ = launch(rom, BLANK, out / "matrix", TESTS / "spells.lua",
                         FD2_CASES=str(inputs.resolve()))
        require(code == 0, f"resolver fixture exited with {code}")
    results = (out / "matrix/results.tsv").read_text().splitlines()
    require(len(cases) == len(results), f"expected {len(cases)} results, got {len(results)}")
    for (raw, effect), result in zip(cases.items(), results):
        # Haven and Time Bomb use separate checks outside the read command.
        expected = [effect, int(effect != 0x70), int(effect != 0x70),
                    int(effect != 0x6F), 255 if effect == 0x6F else 0]
        require(list(map(int, result.split())) == expected,
                f"{raw.hex()} expected {expected}, got {result}")
    print(f"PASS  {len(cases)} spell inputs through the resolver and four ground checks", flush=True)


def main():
    out = Path(tempfile.mkdtemp(prefix="spells-", dir=en.DEVELOPMENT.parent))
    print(out, flush=True)
    matrix(out)
    suspended = play(out, "new", "new", BLANK)
    route = out / "route"
    route.mkdir()
    for phase, events in [
            ("unwritten", [("lookup", 868), ("message", 26), ("message", 306)]),
            ("bad_spell", [("command", 31), ("lookup", 1201), ("effect", 255), ("message", 305)]),
            ("scribe", [("command", 31), ("lookup", 1201), ("text", 182)]),
            ("read_scroll", [("lookup", 1201), ("message", 26), ("effect", 88), ("message", 114)])]:
        saved = play(route, phase, phase, suspended)
        if phase == "scribe":
            suspended = saved
        log = (route / phase / "trace.tsv").read_text()
        require(log.count("\tfixture\tblank\n") == 1, f"{phase} missing starting scroll")
        observed = iter((kind, value.split()[0]) for _, kind, value in
                        (line.split("\t") for line in log.splitlines()))
        for kind, value in events:
            require((kind, str(value)) in observed, f"missing {kind} {value} in {phase}")
    require((route / "scribe/written.mask").read_bytes() ==
            (route / "read_scroll/bag.mask").read_bytes(), "lost spelling after restart")
    check_visuals(route, TESTS / "spells.json")
    print("PASS  LIGHT survived suspend and restart and resolved to Light ($58)")


if __name__ == "__main__":
    main()
