#!/usr/bin/env python3
"""Exercise the v2.48 name extension in private Mesen processes."""
import json
from pathlib import Path
import struct
import subprocess
import tempfile

import build_english as en
from test import TESTS, SRAM_BYTES, check_visuals, inspect, launch

BLANK = bytes([255]) * SRAM_BYTES
SHIREN = bytes.fromhex("2635363f323b")
CUSTOM = bytes.fromhex("141516171819")
ACE = bytes.fromhex("141618ff")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def play(out, label, phase, data, *, rom=en.DEVELOPMENT, custom=False, **settings):
    folder = out / label
    code, saved = launch(rom, data, folder, TESTS / "gameplay.lua", FD2_PHASE=phase,
                         FD2_PILOT="1", FD2_NAMES=str(int(rom == en.DEVELOPMENT)),
                         FD2_CUSTOM=str(int(custom)), **settings)
    trace = (folder / "trace.tsv").read_text().splitlines()
    require(not code and trace and trace[-1].endswith("\tdone\t"+phase),
            f"{label} Mesen exit {code}, last event {trace[-1:]}")
    require(len(saved) == SRAM_BYTES, "incorrect save size")
    return saved


def scores(out, label, data, entries):
    return ranking_runs(out, label, data, [(board, score, name, 0, 0, 0, 0, 0, 0)
                                           for board, score, name in entries])


def ranking_runs(out, label, data, entries):
    """Feed synthetic results through the native best-time and ranking routines."""
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        folder = Path(tmp)
        (folder / "link").write_text("[objects]\nfixture.o\n")
        subprocess.run(["wla-65816", "-o", "fixture.o", TESTS / "ranking_fixture.asm"],
                       cwd=folder, check=True)
        subprocess.run(["wlalink", "link", "fixture.bin"], cwd=folder, check=True)
        image = bytearray(en.DEVELOPMENT.read_bytes())
        code = (folder / "fixture.bin").read_bytes()
        table = b"".join(struct.pack("<HI6sBBHBBBx", board*801, score, name, result,
                                     dungeon, steps, sec, minute, hour)
                         for board, score, name, result, dungeon, steps, hour, minute, sec
                         in entries) + b"\xff\xff"
        require(len(table) <= 2048, "fixture table full")
        en.patch(image, 0x579000, bytes(len(code)), code)
        image[0x579800:0x579800+len(table)] = table
        reset = 0x400000 + int.from_bytes(image[0x40FFFC:0x40FFFE], "little")
        image[reset:reset+4] = bytes.fromhex("5c009057")
        en.checksum(image)
        rom = folder / "fixture.sfc"
        rom.write_bytes(image)
        code, saved = launch(rom, data, out / label, TESTS / "ranking_fixture.lua")
        require(code == 0, f"{label} did not complete")
        return saved


def check_boards(data):
    require(data[0xC358:0xC35A] == b"\x01R", "ranking metadata is absent")
    require(data[0x7F50:0x7F57] == b"HISCORE", "missing native ranking header")
    require((sum(data[0x6006:0x7F4A]) + data[0x7F58]) & 255 == 0, "bad ranking checksum")
    boards = []
    for board in range(10):
        start = 0x6006+801*board
        count = data[start]
        require(count == 255 or count <= 20, f"board {board} invalid count {count}")
        records = []
        for slot in range(0 if count == 255 else count):
            pos = start+1+40*slot
            ext = 0xC100+60*board+3*slot
            suffix = data[ext:ext+2]
            flag = data[ext+2]
            score = int.from_bytes(data[pos+4:pos+8], "little")
            records.append((score, data[pos:pos+4]+suffix, flag))
        boards.append(records)
    return boards


def rankings(out):
    fresh = play(out, "presets", "rankings", BLANK)
    initial = check_boards(fresh)
    require([len(b) for b in initial] == [15, 1, 5, 1]+[0]*6, "incorrect preset counts")
    require([row[2] for b in initial for row in b] == list(range(128, 150)), "preset mismatch")
    print("PASS  all 22 presets", flush=True)
    entries = [(b, 20000+b, SHIREN) for b in range(10)]
    # The fixture's zero tiebreaker wins the 10,000-point tie with Mugura.
    entries += [(b, 10000+b, CUSTOM) for b in range(10)]
    inserted = scores(out, "insert", fresh, entries)
    expected = [list(records) for records in initial]
    for board, score, name in entries:
        expected[board].insert(0, (score, name, 1))
        expected[board].sort(key=lambda r: -r[0])
    actual = check_boards(inserted)
    for i, board in enumerate(actual):
        require(board == expected[i], f"insert mismatch on board {i} {board}")
    reopened = play(out, "players", "rankings", inserted)
    require(check_boards(reopened) == expected, "ranking changed on reboot")
    print("PASS  insertions and reboot on 10 boards", flush=True)
    # Fill the last board down to slot 20, reject a low score and push
    # a new first place. Give each entry distinct fifth and sixth letters.
    entries = [(9, 9900-i, CUSTOM[:4]+bytes((20+i, 45-i))) for i in range(18)]
    entries += [(9, 1, SHIREN), (9, 22000, CUSTOM)]
    full = scores(out, "full", reopened, entries)
    for _, score, name in entries:
        expected[9].append((score, name, 1))
        expected[9].sort(key=lambda r: -r[0])
        del expected[9][20:]
    require(check_boards(full) == expected, "full-board insertion mismatch")
    print("PASS  last slot, rejection, eviction and board boundaries", flush=True)
    cleared = play(out, "erase", "erase", full)
    require(cleared[0xC358] == 0, "reset marker was not cleared")
    restored = play(out, "cleared", "rankings", cleared)
    require(check_boards(restored) == initial, "stale ranking names after reset")
    print("PASS  cleared rankings and restored presets", flush=True)


def journals(out):
    for label, rom, name in [("custom", en.DEVELOPMENT, CUSTOM), ("pilot", en.OUTPUT, ACE)]:
        saved = play(out, label, "new", BLANK, rom=rom, custom=label == "custom")
        before = inspect(out / label, "new", 0, rom.read_bytes())
        resumed = play(out, label+"_resume", "resume", saved)
        after = inspect(out / (label+"_resume"), "resume", 0, en.DEVELOPMENT.read_bytes())
        require(before == after, f"{label} changed dungeon state")
        for data in saved, resumed:
            require(data[0x1B59:0x1B62] == b"VALID"+name[:4], f"{label} journal mismatch")
            if label == "custom":
                require(data[0xC360:0xC368] == name+b"\x01N", "missing custom name")
        print(f"PASS  {label} saved name and dungeon resume", flush=True)
        if label == "custom":
            defeated = play(out, "defeat", "defeat", saved)
            board = check_boards(defeated)[0]
            require(len(board) == 16 and board[-1][1:] == (CUSTOM, 1),
                    "controller-only defeat did not record the six-letter name in slot 16")
            print("PASS  ordinary dungeon defeat recorded the custom name", flush=True)
        else:
            renamed = play(out, "rename", "rename", saved)
            restored = play(out, "renamed_resume", "resume", renamed)
            require(before == inspect(out / "renamed_resume", "resume", 0,
                                      en.DEVELOPMENT.read_bytes()), "rename changed dungeon state")
            for data in renamed, restored:
                require(data[0x1B59:0x1B62] == b"VALID"+CUSTOM[:4] and
                        data[0xC360:0xC368] == CUSTOM+b"\x01N", "renamed journal mismatch")
            print("PASS  renamed pilot journal and resumed the same dungeon", flush=True)


def visual_reference():
    # Reuse existing regions unless a name or screen differs from the pilot.
    baseline = json.loads((TESTS / "english-pilot.json").read_text())
    # Both old and new journals resume in the development build. Its
    # arrow quantity marker is visible on pickup and in the bag.
    development = json.loads((TESTS / "english-dev.json").read_text())
    for key in ("resume/pickup.png", "resume/bag.png"):
        baseline[key] = development[key]
    expected = {}
    for label in ("custom", "pilot"):
        for key, value in baseline.items():
            phase, screen = key.split("/")
            prefix = label if phase == "new" else label+"_resume"
            expected[f"{prefix}/{screen}"] = value
    expected.update(json.loads((TESTS / "names.json").read_text()))
    expected["rename/typed_name.png"] = expected["custom/typed_name.png"]
    for key, value in list(expected.items()):
        if key.startswith("custom_resume/"):
            expected[key.replace("custom_resume/", "renamed_resume/")] = value
    for screen in ("saved_diary", "save_details", "continue", "restored", "restored_menu"):
        expected[f"defeat/{screen}.png"] = expected[f"custom_resume/{screen}.png"]
    return expected


if __name__ == "__main__":
    out = Path(tempfile.mkdtemp(dir=en.DEVELOPMENT.parent, prefix="names-"))
    print(out, flush=True)
    rankings(out)
    journals(out)
    check_visuals(out, visual_reference())
