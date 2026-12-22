#!/usr/bin/env python3
"""Check Kron's Blessing at Valley Inn, in play and in saved rankings."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import tempfile

import build_english as en
from test import TESTS, check_visuals, verify_lookups
from test_names import BLANK, SHIREN, check_boards, play, require

ROLES = ("Wanderer", "Trapper", "Ally", "Monster", "Aura")


def verify_effects(role, run, suspended):
    def scenario(label, **expected):
        phase = f"{label}{role}"
        _, values, ids = run(phase, suspended, "blessings.lua")
        for key, want in expected.items():
            got = values(key)
            require(got == list(map(str, want)), f"{phase} {key}: {got}, expected {want}")
        return ids

    # Equipped slots, displayed Sword and Shield values, EXP.
    power = (12, 9, 6, 12, 9)[role]
    gear = [f"119 125 {power} {power} 0"]
    initial = "0 25 0 1000 15"
    mamul = "1 0 25 975 15"
    if role == 3:
        # Form, turns until the change, turns left as a monster, tenths of
        # Fullness, HP. Equipping the sword and shield takes two turns.
        ids = scenario("gear", gear=gear, message=[25, 25, 94],
                       form=[initial, "0 23 0 998 15", mamul, "0 25 0 950 15"])
        require(ids.count(4008) == 2, "missing human or monster countdown")
        for label, menu, result in (
            ("stay", [2753, 2754], mamul),
            ("back", [2753, 2754], "0 25 0 900 15"),
            ("low", [2755, 2754], "0 24 0 0 14"),
            ("zero", [2752], "1 0 25 0 15"),
        ):
            messages = {"stay": [], "zero": [2752]}.get(label, [94])
            ids = scenario(label, form=[initial, mamul, result], message=messages)
            require([i for i in ids if 2752 <= i <= 2755] == menu, f"{label} wrong Back prompt")
    elif role == 2:
        scenario("gear", gear=gear, message=[25, 25])
    else:
        kill = [44, 9, 61] if role == 1 else [44, 9, 61, 7]
        if role == 4:
            scenario("gear", gear=gear+["119 125 24 24 4", "119 125 9 9 4"],
                     combat=["2 1 0", "4 2 128", "4 0 0"], floor=[2],
                     message=[25, 25, *kill, 3127, *kill, 3128])
        else:
            exp = 0 if role == 1 else 2
            scenario("gear", gear=gear+[f"119 125 {power} {power} {2*exp}"],
                     combat=[f"{exp} 0 0", f"{2*exp} 0 0"], message=[25, 25]+kill*2)

    if role in (0, 1):
        # Same tile, Mamul EXP value and sleep timer, player EXP.
        scenario("trap", trap=["21 17 12 5 2" if role else "21 17 2 0 0"],
                 message=[237, 7] if role else [])
    if role in (0, 2):
        scenario("ally", area=[9, 48], party=["none", "103/32 97/42 80/47" if role else "none"],
                 message=[25, 1756] if role else [25])


def replay(out):
    image = en.DEVELOPMENT.read_bytes()

    def run(phase, data=BLANK, script="kron.lua"):
        saved = play(out, phase, phase, data, FD2_KRON=str(TESTS / script))
        rows = [line.split("\t") for line in (out / phase / "trace.tsv").read_text().splitlines()]
        verify_lookups(rows, phase, image)
        require(saved[0xC360:0xC368] == SHIREN+b"\x01N", f"{phase} lost journal name")

        def values(key):
            return [v for _, k, v in rows if k == key]

        ids = [int(v.split()[0]) for v in values("lookup")]
        return saved, values, ids

    def check(role):
        if role is None:
            _, values, ids = run("locked")
            require(values("gate") == ["0"] and not values("current") and 3104 in ids,
                    "expected an empty sign tile and town suspend warning")
            return

        name = ROLES[role]
        suspended, values, ids = run(f"choose_{role}")
        changes = [1, 0] if role == 0 else [role]
        current = [0, *changes]
        expected = [i for n in current for i in (3180, 3184+n, 3182, 3181)]
        require(values("gate") == ["8"] and [i for i in ids if 3180 <= i <= 3188] == expected,
                f"{name} wrong sign or blessing text")
        require(values("current") == list(map(str, current)) and
                values("choice") == list(map(str, changes))+["128"] and
                values("changed") == list(map(str, changes)), f"{name} selection or cancel failed")
        state = [f"9 1 8 {role} 15"]
        require(values("state") == state and ids[-1] == 182, f"{name} failed to suspend on 1F")

        saved, restored, ids = run(f"restore_{role}", suspended)
        require(restored("state") == state and ids[-2:] == [1287, 1150],
                f"{name} wrong restored state or defeat")
        board = check_boards(saved)[0]
        require(len(board) == 16 and board[-1] == (50, SHIREN, 1), f"{name} wrong ranking")
        record = 0x6007 + 40*15
        require(saved[record+11:record+15] == bytes((1, role+1, 0, 192)),
                f"{name} wrong floor, blessing code or result")

        # Reuse the Impasse Valley journal route to open the sixteenth entry.
        reopened, _, ids = run(f"review_0_kron{role}", saved, "results.lua")
        require([i for i in ids if 3201 <= i <= 3205] == [3201+role],
                f"{name} wrong ranking label")
        require(check_boards(saved) == check_boards(reopened) and
                saved[0x6006:0x7F59] == reopened[0x6006:0x7F59], f"{name} rankings changed")
        verify_effects(role, run, suspended)
        print(f"PASS  {name} sign, cancel, dungeon resume, saved result and gameplay", flush=True)

    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(check, [*range(len(ROLES)), None]))
    check_visuals(out, TESTS / "kron.json")


if __name__ == "__main__":
    out = Path(tempfile.mkdtemp(dir=en.DEVELOPMENT.parent, prefix="kron-"))
    print(out, flush=True)
    replay(out)
