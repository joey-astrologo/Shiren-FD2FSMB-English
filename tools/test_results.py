#!/usr/bin/env python3
"""Follow clears and defeats from gameplay to the journal after reboot."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import tempfile

import build_english as en
from test import TESTS, check_visuals, verify_lookups
from test_clear_records import CLOCKS, DUNGEONS, clock
from test_names import BLANK, CUSTOM, SHIREN, check_boards, play, require
from test_story import CUES

# Rescue floor and observed score for each private journal.
SCROLL = {"clear_scroll_16": (16, 1010750), "clear_scroll_98": (98, 1051750),
          "clear_scroll_99": (99, 1050500)}
SHRINE = {"clear_shrine_16": (16, 1008500), "clear_shrine_98": (98, 1049500),
          "clear_shrine_99": (99, 1074000), "clear_shrine_99_dog": (99, 1074000)}
RESCUES = SCROLL | SHRINE
NO_CLEAR = ("before_scroll", "before_shrine", "decline_shrine")

# Board index, recorded area, location text, result text in display order.
CASES = {
    "clear_1": (0, 42, 1260, [1283]),
    **{phase: (1, 48, 1263, [1284]) for phase in SHRINE},
    **{phase: (2, 56, 1264, [1285]) for phase in SCROLL},
    "clear_4": (3, 64, 1262, [1286]),
    "clear_5": (4, 49, 3328, [3360]),
    "clear_6": (5, 57, 3329, [3361]),
    "clear_7": (6, 65, 3330, [3362]),
    "clear_19": (7, 71, 3332, [2410]),
    "clear_16": (8, 73, 3333, [2411]),
    "clear_15": (9, 70, 3331, [3363]),
    "tank": (9, 70, 3331, [1287, 2594, 1149]),
    "tengu": (0, 9, 1238, [1287, 508, 1149]),
    "hunger": (0, 9, 1238, [1287, 1150]),
    "log": (0, 9, 1238, [1287, 1161]),
    "arrow": (0, 9, 1238, [1287, 1154]),
}


def review(phase):
    return f"review_{CASES[phase][0]}_{phase}"


def inventory(phase):
    return phase.removeprefix("clear_").replace("_", "_bag_", 1)


def replay(out):
    screens = out / "screens"
    screens.mkdir()
    seed = play(out, "custom", "new", BLANK, custom=True)

    def finish(phase):
        def run(label, data):
            return play(screens, label, label, data, FD2_RESULTS=str(TESTS / "results.lua"))

        if phase in NO_CLEAR:
            return phase, run(phase, BLANK)
        saved = run(phase, seed if not CASES[phase][0] and not phase.startswith("clear_") else BLANK)
        restarts = [review(phase)]
        if phase == "clear_1":
            restarts.append("impasse_return")
        if phase == "clear_4":
            restarts.append("fei_return")
        if phase in RESCUES:
            restarts.append(inventory(phase))
        if phase == "clear_scroll_16":
            run("scroll_again", saved)
        for label in restarts:
            reopened = run(label, saved)
            require(check_boards(saved) == check_boards(reopened), f"{label} ranks changed")
            for region in (CLOCKS, slice(0x6006, 0x7F59), slice(0xC100, 0xC368),
                           slice(0x3ED0, 0x3ED2), slice(0x3E84, 0x3E86)):
                require(saved[region] == reopened[region], f"{label} restart changed {region.start:#x}")
        print(f"Completed {phase} and restart", flush=True)
        return phase, saved

    with ThreadPoolExecutor(max_workers=3) as pool:
        return screens, dict(pool.map(finish, [*CASES, *NO_CLEAR]))


def verify_rescue(rows, bag, phase):
    """Follow the actual gift through the return to town and a fresh boot."""
    floor, _ = RESCUES[phase]
    if phase in SHRINE:
        monster = 30 if floor < 99 else 75 if phase.endswith("_dog") else 74
        reward, bit = f"224 {monster}", "2"
        name = 451 + monster
        expected = [2180, 378, 2535, name]
        info = [365, name, 1186, 404, 988, 1583, 2475]
    else:
        item, capacity, alias = (182, 10, 1130) if floor == 99 else (199, 3, 1144)
        reward, bit = f"{item} {capacity}", "4"
        broken = [206, 958, 1181, 1182]
        expected = [2166, *broken, 2167, *broken, 2168, *broken, 2169, 2170, 764+item]
        info = [365, alias, 1181, 1182, 405]
    events = [(k, v) for _, k, v in rows+bag
              if k in ("spawn_floor", "gift", "rescue", "returned", "restored")]
    require(events == [("spawn_floor", str(floor)), ("gift", reward), ("rescue", bit),
                       ("returned", reward), ("restored", reward)],
            f"{phase} wrong reward or clear flag {events}")
    end = next(int(t) for t, k, _ in rows if k == "run")
    dialogue = [int(v.split()[0]) for t, k, v in rows if k == "lookup" and 4000 <= int(t) < end]
    require(dialogue == expected, f"{phase} wrong dialogue or gift name {dialogue}")
    stored = [int(v.split()[0]) for t, k, v in bag if k == "lookup" and int(t) >= 1800]
    require(stored == info, f"{phase} wrong bag name or Info {stored}")


def verify_case(screens, image, phase, saved):
    board, area, location, reason = CASES[phase]
    win = phase.startswith("clear_")
    dungeon = DUNGEONS[board] if win or board else 10
    condor = phase == "clear_1"
    fei = dungeon == 4
    rescue = phase in RESCUES
    route = 10 if fei or condor else dungeon
    name, rank = (SHIREN, 1) if win or board else (CUSTOM, 16)
    if condor:
        floor, score = 30, 1014910
    elif rescue:
        floor, score = RESCUES[phase]
    elif win:
        floor, score = (50, 1024500) if dungeon == 6 else (99, 1049000)
    else:
        floor, score = (99, 49000) if board else (1, 50)

    def trace(label):
        lines = (screens / label / "trace.tsv").read_text().splitlines()
        rows = [line.split("\t") for line in lines]
        verify_lookups(rows, label, image)
        return rows

    rows = trace(phase)

    def values(key):
        return [int(v) for _, k, v in rows if k == key]

    # Golden Room uses ID 18 at the Last Room exit and for ranking,
    # but stores route 16 in the record. Both IDs map to board 8.
    ranking_id = 18 if dungeon == 16 else dungeon
    stair_clear = win and not (fei or rescue or condor)
    require(values("clear") == ([ranking_id] if stair_clear else []),
            f"{phase} wrong clear handler")
    require(values("insert") == [801*board] and values("rank") == [rank],
            f"{phase} wrong board or rank")
    runs = [tuple(map(int, v.split())) for _, k, v in rows if k == "run"]
    # These quest events return to Valley Inn before scoring. Check
    # the recorded floor and area independently of the live location.
    live = (1, 8) if fei or rescue or condor else (floor, area)
    hp = 108 if condor else 15 if win else 0
    require(len(runs) == 1 and runs[0][:5] == (int(win), route, *live, hp),
            f"{phase} wrong outcome at time writer {runs}")
    elapsed = runs[0][5:]
    require(len(elapsed) == 3 and 0 < sum(elapsed) and max(elapsed) < 60,
            f"{phase} invalid test duration {elapsed}")
    if win:
        require(values("ranking_id") == [ranking_id], f"{phase} wrong ranking selector")
        if condor:
            require(values("command")[-2:] == [36, 8] and values("open_exit") == [0],
                    "missing Go On after Mashoku Bug's defeat")
            require(values("area") == [8, 42, 43] and values("before_clear") == [0]
                    and values("after_clear") == [1] and values("ending") == [8],
                    "wrong Condor rescue or ending transition")
            require(values("complete") == CUES["ending"] and values("credit") == list(range(170)),
                    "incomplete ending captions or staff roll")
        elif rescue:
            verify_rescue(rows, trace(inventory(phase)), phase)
        else:
            require(values("command")[-2:] == [7 if dungeon == 5 else 9, 8],
                    f"{phase} wrong stair prompt")
    else:
        messages = values("message")
        ending = {"tank": [8, 57], "tengu": [32, 8, 57], "arrow": [324, 148, 8, 57],
                  "hunger": [57], "log": [333, 8, 57]}[phase]
        require(messages[-len(ending):] == ending, f"{phase} wrong final messages {messages}")

    # Check both the four-byte native name prefix and the two extended letters.
    players = [(b, i, row) for b, entries in enumerate(check_boards(saved))
               for i, row in enumerate(entries, 1) if row[2] == 1]
    require(players == [(board, rank, (score, name, 1))], f"{phase} wrong player {players}")
    require(saved[0xC360:0xC368] == name+b"\x01N", f"{phase} wrong journal name")
    pos = 0x6007+board*801+40*(rank-1)
    record = saved[pos:pos+40]
    cause = {"clear_1": 191, "tank": 34, "tengu": 57, "hunger": 192, "arrow": 196, "log": 203}
    require((record[11], record[13], record[14], record[18], record[19])
            == (floor, int(win), cause.get(phase, 0), area, route),
            f"{phase} stored result differs from gameplay")
    require(tuple(record[36:39][::-1]) == elapsed, f"{phase} wrong record time")
    if condor:
        require(saved[0x899] & 9 == 1 and record[24] == 22 and record[25:27] == b"\x0f\x27",
                "missing Condor badge or wrong level and EXP")
    if dungeon == 7:
        require(record[25:27] == b"\x02\x00", "10K Road did not record two steps")
    require(saved[0x3E84:0x3E86] == bytes([int(win), 0]), f"{phase} wrong clear count")
    badge = 1 << (board-2) if stair_clear else 0
    if rescue and floor == 99:
        badge = 1 if phase in SHRINE else 2
    require(saved[0x3ED0] == badge, f"{phase} wrong badge")
    if win:
        require(saved[0xC02F] == 1 and clock(saved, board) == elapsed, f"{phase} wrong best time")
        require(all(clock(saved, i) == (255, 255, 255) for i in range(10) if i != board),
                f"{phase} changed another timer")
    else:
        require(saved[CLOCKS] == bytes(48), f"{phase} defeat recorded a best time")

    # Boards with presets draw more entries after the player's row.
    # The journal detail renders the result independently on a fresh boot.
    def ids(events, start):
        return [int(v.split()[0]) for t, k, v in events if k == "lookup" and int(t) >= start]

    drawn = ids(rows, 1500)
    tail = [1277, 1277, 1275, 1271, *reason]
    if condor:
        # The ending movie plays instead of the normal High Scores list.
        tail = [38, 491, 44, 451, 491, 9, 61, 491, 7, 56, 451, 28, 767, *CUES["ending"]]
        town = trace("impasse_return")
        journal = ids(town, 1000)
        badges = [3083, 2946, 386] + [2946]*10
        require(3083 in journal and journal[journal.index(3083):journal.index(3083)+len(badges)] == badges,
                "wrong journal badges after freeing the Condor")
        events = [(k, v) for _, k, v in town if k in ("board", "score", "time")]
        require(events == [("board", "0"), ("score", str(score)), ("time", " ".join(map(str, elapsed)))],
                f"wrong Impasse Valley sign after restart {events}")
        require(ids(town, 2550) == [3176, 3175, 3171, 3172, 3173], "wrong Impasse Valley record text")
    elif fei:
        require(values("command")[-4:] == [9, 8, 9, 8] and values("before_clear") == [0, 0]
                and values("after_clear") == [8, 8], "Final Problem event did not set the clear bit")
        # Shiren in first place, then Fei's preset and the homecoming.
        tail.extend([1277, 1277, 1275, 1271, 1287, 645, 1149, 2218])
        town = trace("fei_return")
        events = [(k, v) for _, k, v in town if k in ("gate", "blessing", "board", "time")]
        require(events == [("gate", "8"), ("blessing", "0"), ("board", "3"),
                           ("time", " ".join(map(str, elapsed)))], f"wrong signs after victory {events}")
        require(ids(town, 5100) == [3180, 3184, 3182, 3181, 3176, 3175, 3171, 3172, 3173],
                "wrong blessing or clear records after victory")
    elif phase in SHRINE:
        # Naoki's return draws the board directly, including the shopkeeper's preset.
        tail.extend([1277, 1277, 1275, 1271, 1287, 479, 1149])
    elif phase in SCROLL:
        tail = [1310, 1311, *tail]
        for monster in (683, 467, 455, 479):
            tail.extend([1277, 1277, 1275, 1271, 1287, monster, 1149])
    elif board:
        tail = [1310, 1311, *tail]
    require(drawn[-len(tail):] == tail, f"{phase} wrong end-of-run text {drawn}")
    reopened = trace(review(phase))
    require(2543 in ids(reopened, 1000) and 1270 in ids(reopened, 1720),
            f"{phase} missing journal rankings")
    detail = [1275, 1301, 1277, 1277, 1271, *reason, 3201, location, 2504, 2504,
              1277, 1299, 1277, 1309, 1279, 1300, 1278, 1277, 2425 if dungeon == 7 else 1302,
              1277, 1304, 1308, 1305, 1308]
    actual = ids(reopened, 2640)
    require(actual == detail, f"{phase} wrong result after restart {actual}")


def verify_no_clear(screens, image, phase, saved):
    rows = [line.split("\t") for line in (screens / phase / "trace.tsv").read_text().splitlines()]
    verify_lookups(rows, phase, image)
    decline = phase == "decline_shrine"
    require([v for _, k, v in rows if k == "spawn_floor"] == ["99" if decline else "15"],
            f"{phase} wrong encounter floor")
    require(not any(k in ("run", "insert", "rescue", "gift") for _, k, _ in rows)
            and saved[CLOCKS] == bytes(48) and saved[0x3E84:0x3E86] == bytes(2)
            and saved[0x3ED0] == 0, f"{phase} unexpected rescue or saved result")
    if decline:
        ids = [int(v.split()[0]) for t, k, v in rows if k == "lookup" and int(t) >= 4000]
        require(ids == [2180, 378, 2534], f"wrong farewell after declining Naoki {ids}")


def verify(screens, saves):
    image = en.DEVELOPMENT.read_bytes()
    for phase in NO_CLEAR:
        verify_no_clear(screens, image, phase, saves[phase])
    rows = [line.split("\t") for line in (screens / "scroll_again/trace.tsv").read_text().splitlines()]
    verify_lookups(rows, "scroll_again", image)
    repeat = [int(v.split()[0]) for t, k, v in rows if k == "lookup" and int(t) >= 4000]
    require(repeat == [2172, 378, 2532, 2170, 946], f"wrong repeat rescue dialogue {repeat}")
    for phase in CASES:
        verify_case(screens, image, phase, saves[phase])
    print("PASS  ten dungeon victories, five defeats, journal details and Fei's blessing unlock")
    print("PASS  Waterfall Cave fight, Condor rescue, ending, journal badge and Valley Inn sign")
    print("PASS  Food God Shrine 15F threshold, refusal and all three saved meat rewards")
    print("PASS  Scroll Cave 15F threshold, rescues and saved rewards on 16F, 98F and 99F")
    check_visuals(screens, TESTS / "results.json")


if __name__ == "__main__":
    out = Path(tempfile.mkdtemp(dir=en.DEVELOPMENT.parent, prefix="results-"))
    print(out, flush=True)
    verify(*replay(out))
