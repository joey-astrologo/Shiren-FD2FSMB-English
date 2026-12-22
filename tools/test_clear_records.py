#!/usr/bin/env python3
"""Read the Valley Inn clear records after a restart with isolated Mesen saves."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import tempfile

import build_english as en
from test import TESTS, check_visuals, verify_lookups
from test_names import BLANK, CUSTOM, SHIREN, check_boards, play, ranking_runs, require

# Menu order, checked against the selector and the time writer separately.
DUNGEONS = (1, 2, 3, 4, 5, 6, 7, 19, 16, 15)
CLOCKS = slice(0xC000, 0xC030)


def clock(data, board):
    pos = CLOCKS.start+4*board
    return tuple(data[pos:pos+3][::-1])


def comparisons(out, seed):
    """Exercise low scores, clock rollover and Fei's separate timer."""
    rows = [(0, 61000, SHIREN, 1, 1, 800, 1, 2, 3)]
    # Food God Shrine, Scroll Cave and Final Problem have 1, 5 and 1 presets.
    # Keep a 2:20:10 clear on each board and fill other slots with defeats.
    for i, count in ((1, 1), (2, 5), (3, 1)):
        rows.append((i, 150000, SHIREN, 1, i+1, 900, 2, 20, 10))
        rows.extend((i, 140000-j, CUSTOM, 0, i+1, 0, 0, 0, 0) for j in range(19-count))
    full = ranking_runs(out, "boundaries", seed, rows)
    boards = check_boards(full)
    require(boards[0][0] == (61000, SHIREN, 1), "missing low-score clear")
    for i in (1, 2, 3):
        require(len(boards[i]) == 20 and clock(full, i) == (2, 20, 10), "wrong time setup")
    # A score of 1 finishes behind every preset. No on-board time can
    # mask the value of the independent clock on the next boot.
    data = ranking_runs(out, "rollover", full, [(1, 1, CUSTOM, 1, 2, 800, 1, 30, 15),
                                                (2, 1, CUSTOM, 1, 3, 800, 2, 19, 59),
                                                (3, 1, CUSTOM, 1, 4, 800, 0, 1, 8)])
    require(check_boards(data) == boards, "rollover runs entered top 20")
    require(clock(data, 1) == (1, 30, 15) and clock(data, 2) == (2, 19, 59),
            "failed to save a faster clear across an hour or minute boundary")
    require(clock(data, 3) == (0, 1, 8) and clock(data, 0) == (1, 2, 3),
            "Final Problem time missing or written to Impasse Valley")
    slower = ranking_runs(out, "slower", data, [(1, 1, SHIREN, 1, 2, 800, 2, 0, 0),
                                               (2, 1, SHIREN, 1, 3, 800, 2, 20, 0),
                                               (1, 1, SHIREN, 1, 2, 800, 1, 30, 16),
                                               (2, 1, SHIREN, 1, 3, 800, 2, 19, 59)])
    require(slower[CLOCKS] == data[CLOCKS], "slower clear or tie changed saved times")
    faster = ranking_runs(out, "second", slower, [(1, 1, CUSTOM, 1, 2, 800, 1, 30, 14)])
    require(clock(faster, 1) == (1, 30, 14), "one-second improvement was lost")
    return data


def prepare(out):
    seed = play(out, "presets", "rankings", BLANK)
    presets = check_boards(seed)
    # A losing run has the highest score, fewest steps and shortest time.
    # The two clears split the best score and fastest time between them.
    rows = []
    for i, dungeon in enumerate(DUNGEONS):
        rows.extend([(i, 150000+i, SHIREN, 1, dungeon, 8145, 2, 20, 40),
                     (i, 100000+i, CUSTOM, 1, dungeon, 7460, 1, 10, 20+i),
                     (i, 200000+i, CUSTOM, 0, dungeon, 1, 0, 0, 1)])
    data = ranking_runs(out, "insert", seed, rows)
    require(data[0xC02F] == 1, "time format marker missing")
    for i, board in enumerate(check_boards(data)):
        expected = [(200000+i, CUSTOM, 1), (150000+i, SHIREN, 1), (100000+i, CUSTOM, 1)]
        require(board == expected+presets[i], f"board {i} names or order changed")
        require(clock(data, i) == (1, 10, 20+i), f"board {i} did not retain fastest clear")

    # Fill Demon Cave. A faster, lower-scoring clear must update only its
    # independent time, even when no name or score can enter the top 20.
    full = ranking_runs(out, "fill", data, [(9, 99000-j, CUSTOM, 0, 15, 0, 0, 0, 0)
                                            for j in range(17)])
    require(len(check_boards(full)[9]) == 20, "failed to fill Demon Cave")
    final = ranking_runs(out, "outside", full, [(9, 98000, SHIREN, 1, 15, 7900, 0, 9, 9)])
    require(check_boards(final) == check_boards(full), "rejected score changed rankings")
    expected = bytearray(full)
    expected[0xC024:0xC027] = bytes((9, 9, 0))
    require(final[CLOCKS] == expected[CLOCKS], "off-board time or neighboring clocks changed")
    print("PASS  ten boards, six-letter names and faster clear outside top 20", flush=True)
    return final, comparisons(out, seed)


def replay(out):
    populated, limits = prepare(out)
    screens = out / "screens"
    screens.mkdir()

    def sign(phase):
        empty = phase == "empty"
        data = limits if phase == "boards_0_3" else populated
        after = play(screens, phase, phase, BLANK if empty else data,
                     FD2_RECORDS=str(TESTS / "clear_records.lua"))
        if not empty:
            require(check_boards(after) == check_boards(data), f"{phase} changed ranks on reboot")
            for region in (CLOCKS, slice(0x6006, 0x7F59), slice(0xC100, 0xC35A)):
                require(after[region] == data[region], f"{phase} changed SRAM at {region.start:#x}")
            require(after[0xC360:0xC368] == SHIREN+b"\x01N", f"{phase} lost journal name")

    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(sign, ("empty", "boards_0_4", "boards_5_9", "boards_0_3")))
    return screens


def verify(screens):
    image = en.DEVELOPMENT.read_bytes()
    for phase, boards in (("empty", [0]), ("boards_0_4", range(5)),
                          ("boards_5_9", range(5, 10)), ("boards_0_3", range(4))):
        rows = [line.split("\t") for line in (screens / phase / "trace.tsv").read_text().splitlines()]
        verify_lookups(rows, phase, image)
        actual = [(k, v.split()[0] if k == "lookup" else v) for t, k, v in rows
                  if int(t) >= 2240 and k in ("lookup", "board", "number", "time")]
        expected = []
        for i in boards:
            expected.extend([("lookup", "3176"), ("lookup", "3175"), ("lookup", "3171"),
                             ("board", str(i))])
            if phase == "empty":
                expected.append(("lookup", "3177"))
                continue
            if phase == "boards_0_3":
                expected.extend([("number", "61000" if i == 0 else "150000"), ("lookup", "3172"),
                                 ("time", ("1 2 3", "1 30 15", "2 19 59", "0 1 8")[i]), ("lookup", "3173")])
                continue
            expected.extend([("number", str(7460 if i == 6 else 150000+i)),
                             ("lookup", "3174" if i == 6 else "3172"),
                             ("time", "0 9 9" if i == 9 else f"1 10 {20+i}"), ("lookup", "3173")])
        require(actual == expected, f"{phase} unexpected sign results {actual}")
    print("PASS  Valley Inn sign, no clears, best scores, fewest steps and fastest times")
    print("PASS  61,000 clear, faster times and separate Final Problem clock after reboot")
    check_visuals(screens, TESTS / "clear_records.json")


if __name__ == "__main__":
    out = Path(tempfile.mkdtemp(dir=en.DEVELOPMENT.parent, prefix="clear-records-"))
    print(out, flush=True)
    verify(replay(out))
