#!/usr/bin/env python3
"""Render the plain name and description pairs in the development Info window."""
import csv
from pathlib import Path
import tempfile

import build_english as en
from test import TESTS, SRAM_BYTES, inspect, launch, lookup_table


def sizes(image):
    """Read line counts from the installed English table, including its breaks."""
    table, bank, splits = lookup_table(image)
    if bank != 0x5B or image[0x495B6] != 6:
        raise ValueError("build the development image first")
    with en.items.SOURCE.open(encoding="utf-8", newline="") as f:
        ids = [int(row["id"]) for row in csv.DictReader(f, delimiter="\t")]
    result = {}
    for item in ids:
        index = item+595
        start = (bank + sum(index >= split for split in splits))*65536
        pos = start + en.tx.word(image, table+2*index)
        # The builder checks that these bodies contain only single-byte
        # English glyphs, line breaks and the final terminator.
        line = bytes([en.rt.OPCODES["line"]])
        body = image[pos:image.index(255, pos)].removesuffix(line)
        result[item] = 2 + body.count(line)  # title and one or more lines
    return result


def main():
    out = Path(tempfile.mkdtemp(prefix="descriptions-", dir=en.DEVELOPMENT.parent))
    print(out, flush=True)
    image = en.DEVELOPMENT.read_bytes()
    expected = sizes(image)
    code, data = launch(en.DEVELOPMENT, b"\xff"*SRAM_BYTES, out / "new",
                        TESTS / "gameplay.lua", FD2_PHASE="new", FD2_PILOT="1", FD2_NAMES="1")
    inspect(out / "new", "new", code, image)
    # Keep each process below the testrunner timeout even on slower machines.
    ids = list(expected)
    for start in range(0, len(ids), 75):
        batch = ids[start:start+75]
        folder = out / str(batch[0])
        code, _ = launch(en.DEVELOPMENT, data, folder, TESTS / "descriptions.lua",
                         FD2_ITEMS=",".join(map(str, batch)))
        trace = folder / "descriptions.tsv"
        lines = trace.read_text().splitlines() if trace.exists() else []
        if code or len(lines) != len(batch):
            raise ValueError(f"{folder} Mesen exit {code}, last event {lines[-1:]}")
        for item, row in zip(batch, lines):
            _, target, count = map(int, row.split("\t"))
            if target != item or count != expected[item]:
                raise ValueError(f"{folder}/{item}.png expected {expected[item]} lines, got {row}")
        print(f"PASS  {len(batch)} Info windows from item text ID {batch[0]}", flush=True)


if __name__ == "__main__":
    main()
