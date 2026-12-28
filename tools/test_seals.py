#!/usr/bin/env python3
"""Check every v2.48 seal description and the Unseal Scroll in Mesen."""
import json
from pathlib import Path
import tempfile

import build_english as en
from test import TESTS, check_visuals, launch
from test_names import BLANK, play, require

# In-game item ID, description table (file offset), last named seal ID.
# Clumsiness Bracer has one built-in seal. Keep it in the first slot.
GEAR = {"sword": (210, 0x4B0000, 48), "shield": (216, 0x4B0080, 42),
        "bracer": (158, 0x4B0100, 35)}


def batches(item, count):
    fixed = [12] if item == 158 else []
    ids = [i for i in range(1, count+1) if i not in fixed]
    step = 8-len(fixed)
    # Fill the final window too, repeating the first entries if necessary.
    return [bytes(fixed + (ids+ids)[i:i+step]) for i in range(0, len(ids), step)]


def replay(out, save, image, label, groups, unseal=False, equipped=False):
    item, table, _ = GEAR[label]
    if equipped:
        item = 15  # Hiken Kaburasutegi
    folder = out / ("equipped" if equipped else label)
    if unseal:
        folder = out / ("unseal" if label == "shield" else "unseal_" + label)
    code, _ = launch(en.DEVELOPMENT, save, folder, TESTS / "gameplay.lua",
                     FD2_PHASE="seals", FD2_PILOT="1", FD2_NAMES="1", FD2_GEAR=str(item),
                     FD2_GROUPS=b"".join(groups).hex(), FD2_UNSEAL=str(int(unseal)))
    trace = (folder / "trace.tsv").read_text().splitlines()
    require(not code and trace and trace[-1].endswith("\tdone\tseals"),
            f"{folder} Mesen exit {code}, last event {trace[-1:]}")
    events = [(kind, value.split()[0]) for _, kind, value in (r.split("\t") for r in trace)]
    require([v for k, v in events if k == "slots"] == [g.hex() for g in groups],
            f"{folder} incorrect starting seals")
    if equipped:
        require(("message", "25") in events and ("command", "17") in events,
                "missing Equip message or Remove command")
    header = 2427 if label == "bracer" else 2426
    rows = [[en.tx.word(image, table+2*i) for i in group] for group in groups]
    if unseal:
        remaining = groups[0][:-1] + bytes(1)
        require(("remaining", remaining.hex()) in events, "wrong seal removed")
        expected = [2430, *rows[0], 2431, rows[0][-1], 407, item+764, header,
                    *rows[0][:-1], 2946]
    else:
        expected = [id_ for row in rows for id_ in (407, item+764, header, *row)]
    # Compare the actual lookups in order, including the item name and every
    # seal. Ignore inventory redraws before an Info or Unseal window opens.
    lookups = [int(v) for k, v in events if k == "lookup"]
    observed = []
    for i, value in enumerate(lookups):
        if value == 407:
            pos = lookups.index(header, i)
            require(item+764 in lookups[i:pos], f"{folder} wrong equipment title")
            observed.extend([407, item+764, *lookups[pos:pos+9]])
        elif value in (2430, 2431):
            observed.extend(lookups[i:i+(9 if value == 2430 else 2)])
    require(observed == expected, f"{folder} expected {expected}, got {observed}")
    print(f"PASS  {folder.name}  {len(groups)} eight-seal sets", flush=True)
    return {i for row in rows for i in row}


def main():
    out = Path(tempfile.mkdtemp(prefix="seals-", dir=en.DEVELOPMENT.parent))
    print(out, flush=True)
    image = en.DEVELOPMENT.read_bytes()
    save = play(out, "new", "new", BLANK)
    route = out / "route"
    route.mkdir()
    play(route, "cracked", "cracked", save)
    seen = set()
    for label, (item, _, count) in GEAR.items():
        seen.update(replay(route, save, image, label, batches(item, count)))
    require(seen == set(map(int, json.loads(en.items.SEALS.read_text(encoding="utf-8")))),
            "incomplete seal coverage")
    replay(route, save, image, "shield", [bytes([1, 6, 19, 29, 36, 40, 41, 42])], unseal=True)
    replay(route, save, image, "sword", [bytes([28, 29, 30, 31, 32, 33, 34, 40])], unseal=True)
    replay(route, save, image, "sword", [bytes(range(1, 9))], equipped=True)
    check_visuals(route, TESTS / "seals.json")
    print(f"PASS  {len(seen)} distinct effects and removal of the eighth sword and shield seals")


if __name__ == "__main__":
    main()
