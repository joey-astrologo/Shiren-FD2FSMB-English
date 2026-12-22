#!/usr/bin/env python3
"""FD2FSMB v2.48 regression tests. Requires Python 3.11+ and Mesen."""
import argparse
import hashlib
import json
from pathlib import Path
import random
import subprocess
import sys
import tempfile

TOOLS = Path(__file__).resolve().parent
TESTS = TOOLS / "tests"
sys.path.insert(0, str(TOOLS / "feasibility"))
from apply_ips import DEFAULT_ROM, WRONG_BUILD_SHA1
from srm_matrix import SRAM_BYTES, cases, launch as launch_mesen, run


# Non-Latin font slots reviewed separately from the indexed literal scan.
# Journal badges, alphabet marker, curse/blessing, circle/cross, scrambled
# dungeon, check mark, raised plus signs and the relocated wide space/digits.
SYMBOLS = {0x2E4, 0x34C, *range(0x431, 0x43A), 0x442, 0x460, 0x461, 0x468, 0x469,
           0x46A, 0x473, 0x474, 0x479, *range(0x480, 0x48B)}


def verify_glyphs(path):
    from build_english import LATIN

    allowed = {"glyph": LATIN.keys() | SYMBOLS, "command": range(54), "symbol": {39, 42}}
    seen = set()
    for line in path.read_text().splitlines():
        frame, kind, raw = line.split("\t")
        index = int(raw)
        if kind not in allowed or index not in allowed[kind]:
            raise ValueError(f"{path} frame {frame} unreviewed {kind} 0x{index:04X}")
        seen.add(kind)
    if "glyph" not in seen:
        raise ValueError(f"No font activity recorded in {path}")


def launch(rom, data, work, script, **settings):
    # Movie fixtures use a modified development ROM with FD2_NAMES disabled.
    # The six-letter limit still identifies it and excludes the bilingual pilot.
    if script in (TESTS / "gameplay.lua", TESTS / "descriptions.lua"):
        with rom.open("rb") as source:
            source.seek(0x495B6)
            if source.read(1) == b"\x06":
                settings["FD2_GLYPHS"] = str(TESTS / "glyphs.lua")
    code, save = launch_mesen(rom, data, work, script, **settings)
    if not code and "FD2_GLYPHS" in settings:
        verify_glyphs(work / "glyphs.tsv")
    return code, save


# Ordered milestones. Other calls (e.g. character and item substitutions)
# can occur between them. Each pair specifies an observed hook and decimal ID.
EVENTS = {
    "new": [
        ("text", 371), ("text", 2508), ("text", 400), ("text", 398),
        ("area", 8), ("text", 366), ("text", 367), ("text", 368),
        ("text", 383), ("message", 2354), ("text", 2354),
        ("dialogue", 2219), ("text", 2219), ("text", 378),
        ("message", 2220), ("text", 2220), ("area", 9),
        ("text", 366), ("dialogue", 3393), ("text", 3392), ("text", 182),
    ],
    "resume": [
        ("text", 371), ("text", 379), ("text", 391), ("text", 3456),
        ("text", 3457), ("text", 390), ("text", 426), ("area", 9),
        ("text", 366), ("text", 367), ("text", 368),
    ],
}
PICKUPS = [
    ("message", 28), ("text", 28), ("lookup", 861),
    ("message", 28), ("text", 28), ("lookup", 1185), ("lookup", 780),
    ("text", 365), ("lookup", 939), ("text", 365), ("lookup", 861),
    ("text", 365), ("lookup", 780),
]
PILOT_RESUME = PICKUPS + [
    ("text", 443), ("lookup", 452),
    ("lookup", 461), ("text", 3134), ("text", 441),
]
MENU_EVENTS = {
    "items": [
        ("command", 12), ("command", 18), ("text", 404), ("lookup", 1534),
        ("command", 14), ("command", 18), ("text", 404), ("lookup", 1456),
        ("command", 13), ("command", 18), ("text", 404), ("lookup", 1375),
        ("message", 25), ("command", 17), ("message", 172),
    ],
    "info": [
        ("text", 3399), ("lookup", 3968), ("text", 3400), ("lookup", 3415),
        ("text", 3401), ("text", 3402), ("lookup", 3946),
        ("lookup", 3943), ("lookup", 3944), ("lookup", 3945), ("text", 3136),
        ("lookup", 764), ("text", 3137), ("lookup", 3141), ("lookup", 3155),
    ],
    "give_up": [("text", 3395), ("text", 3394)],
}


def check_boot(folder):
    frames = (400, 1000, 2200, 3000)
    shots = [(folder / f"boot_{n:04d}.png").read_bytes() for n in frames]
    if not all(p.startswith(b"\x89PNG\r\n\x1a\n") for p in shots) or len(set(shots)) != len(frames):
        raise ValueError("invalid or repeated opening screenshots")


def check_visuals(out, reference):
    observed = {}
    for path in sorted(out.glob("*/*.mask")):
        pixels = path.read_bytes()
        name = path.relative_to(out).with_suffix(".png").as_posix()
        # Some entire bestiary pages are yellow, with no white letters.
        if b"0" not in pixels or not any(c in pixels for c in b"123"):
            raise ValueError(f"blank text region in {name}")
        if not (out / name).read_bytes().startswith(b"\x89PNG\r\n\x1a\n"):
            raise ValueError(f"invalid screenshot {name}")
        observed[name] = hashlib.sha256(pixels).hexdigest()
    (out / "visuals.json").write_text(json.dumps(observed, indent=2) + "\n")
    expected = reference if isinstance(reference, dict) else json.loads(reference.read_text())
    if not isinstance(expected, dict) or not expected:
        raise ValueError(f"invalid visual reference {reference}")
    changed = [name for name in sorted(expected.keys() | observed.keys())
               if expected.get(name) != observed.get(name)]
    if changed:
        raise ValueError("check rendered text in " + ", ".join(changed))
    print(f"PASS  {len(observed)} rendered text regions", flush=True)


def lookup_table(image):
    """Read the active ExHiROM table and verify that the three readers agree."""
    table = int.from_bytes(image[0x4B9A0:0x4B9A3], "little")
    if table == 0xFE0000:
        return 0x3E0000, 0xFE, [2223]
    if table != 0x5B0000:
        raise ValueError(f"Unknown text table {table:06X}")
    for pos in (0x4B99F, 0x4C0ED, 0x4C15E):
        if (image[pos:pos+4] != bytes.fromhex("bf00005b") or
                image[pos+11:pos+18] != bytes.fromhex("a05b00df00205b")):
            raise ValueError(f"Inconsistent English reader at file 0x{pos:06X}")
    splits = []
    for pos in range(table+0x2000, table+0x2008, 2):
        value = int.from_bytes(image[pos:pos+2], "little")
        if value == 65535:
            return table, 0x5B, splits
        if value >= 4096 or value <= (splits[-1] if splits else 0):
            break
        splits.append(value)
    raise ValueError("Invalid English text bank thresholds")


def verify_lookups(rows, phase, image):
    table, first_bank, splits = lookup_table(image)
    resolved = set()
    for frame, kind, value in rows:
        if kind == "lookup":
            number, address = value.split()
            index = int(number)
            if not 0 <= index < 4096:
                raise ValueError(f"{phase} frame {frame} invalid text ID {index}")
            pos = table + 2*index
            offset = int.from_bytes(image[pos:pos+2], "little")
            bank = first_bank + sum(index >= split for split in splits)
            if address != f"{bank:02X}:{offset:04X}":
                raise ValueError(f"{phase} frame {frame} ID {index} unexpected pointer {address}")
            resolved.add(index)
    return resolved


def inspect(folder, phase, code, image, menu=None):
    trace = folder / "trace.tsv"
    rows = [line.split("\t") for line in trace.read_text().splitlines()] if trace.exists() else []
    if code or not rows or rows[-1][1:] != ["done", phase]:
        raise ValueError(f"{phase} Mesen exit {code}, last event {rows[-1:]}")
    events = iter(("lookup", value.split()[0]) if kind == "lookup" else (kind, value)
                  for _, kind, value in rows)
    _, first_bank, _ = lookup_table(image)
    milestones = EVENTS[phase]
    if first_bank == 0x5B and phase == "resume":
        milestones = milestones + (PICKUPS + MENU_EVENTS[menu] if menu else PILOT_RESUME)
    for kind, value in milestones:
        if (kind, str(value)) not in events:
            raise ValueError(f"{phase} missing or out-of-order {kind} {value}")
    resolved = verify_lookups(rows, phase, image)
    missing = {i for kind, i in milestones if kind == "text"} - resolved
    if missing:
        raise ValueError(f"{phase} missing text pointer lookups {sorted(missing)}")
    player = [v for _, k, v in rows if k == "player"]
    floor = (folder / "floor.bin").read_bytes()
    if len(player) != 1 or len(floor) != 2708:
        raise ValueError(f"{phase} incomplete player or floor snapshot")
    print(f"{phase}  {len(resolved)} distinct text IDs  player {player[0]}", flush=True)
    return player[0], floor


def probe_ranking_sram(saved, phase):
    """Probe candidate storage in a private save between Mesen processes."""
    # SRAM file offsets. Each board holds a count and 20 records of 40 bytes.
    counts = saved[0x6006:0x7F50:801]
    if counts != bytes([15, 1, 5, 1] + [255] * 6) or saved[0x7F50:0x7F57] != b"HISCORE":
        raise ValueError(f"{phase} unexpected seeded rankings {list(counts)}")
    if saved[0xDFFE:0xE000] != b"\x01\x01":
        raise ValueError(f"{phase} unexpected B6 save version")
    marker = random.Random(42).randbytes(768)
    candidate = slice(0xC100, 0xC400)  # CPU $B6:6100-63FF
    control = slice(0xE100, 0xE400)    # CPU $B7:6100-63FF, cleared on boot
    if phase == "new":
        if saved[candidate] != bytes(768) or saved[control] != b"\xff" * 768:
            raise ValueError("unexpected initial contents in SRAM probe ranges")
        data = bytearray(saved)
        data[candidate] = data[control] = marker
        return bytes(data)
    if saved[candidate] != marker or saved[control] != b"\xff" * 768:
        raise ValueError("expected B6 marker to persist and B7 marker to clear")
    print("PASS  seeded board counts match, 768 bytes persisted in B6 and cleared in B7")
    return saved


def gameplay(rom, out, image, probe=False, menus=False):
    extended = image[0x495B6] == 6
    if extended and probe:
        raise ValueError("the storage probe would overwrite the name data in the test save")
    data = b"\xff" * SRAM_BYTES
    states = []
    for phase in ("new", "resume"):
        folder = out / phase
        pilot = lookup_table(image)[1] == 0x5B
        code, saved = launch(rom, data, folder, TESTS / "gameplay.lua", FD2_PHASE=phase,
                             FD2_PILOT="1" if pilot else "0", FD2_NAMES="1" if extended else "0")
        states.append(inspect(folder, phase, code, image))
        if len(saved) != SRAM_BYTES or (phase == "new" and saved == data):
            raise ValueError(f"{phase} missing or unchanged 64 KiB save")
        if extended:
            name = bytes.fromhex("26 35 36 3f 32 3b")  # Shiren
            if (saved[0x1B59:0x1B62] != b"VALID" + name[:4] or
                    saved[0xC360:0xC368] != name + b"\x01N"):
                raise ValueError(f"{phase} missing six-letter Shiren journal name")
        if phase == "new":
            suspended = saved
        data = probe_ranking_sram(saved, phase) if probe else saved
    if states[0] != states[1]:
        raise ValueError("player, item amounts or dungeon layout changed after restart")
    print("PASS  suspended dungeon restored from SRAM", flush=True)
    if menus:
        folder = out / "menus"
        folder.mkdir()
        for menu in MENU_EVENTS:
            code, _ = launch(rom, suspended, folder / menu, TESTS / "gameplay.lua",
                             FD2_PHASE="resume", FD2_PILOT="1", FD2_NAMES="1", FD2_MENU=menu)
            if inspect(folder / menu, "resume", code, image, menu) != states[0]:
                raise ValueError(f"{menu} resumed a different dungeon")
            print(f"PASS  {menu} commands and lookups", flush=True)
        check_visuals(folder, TESTS / "menus.json")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("rom", nargs="?", type=Path, default=DEFAULT_ROM)
    ap.add_argument("--gameplay-only", action="store_true", help="skip the idle Mesen boot matrix")
    ap.add_argument("--menus", action="store_true", help="also replay development item and Other menus")
    ap.add_argument("--probe-ranking-sram", action="store_true",
                    help="mark two ranges in the temporary v2.48 save before resuming")
    ap.add_argument("--cores", action="store_true", help="also run the RetroArch core boot matrix")
    ap.add_argument("--visuals", type=Path, help="override the automatic Japanese or English reference")
    args = ap.parse_args()
    rom = args.rom.resolve()
    if not rom.is_file():
        ap.error("build the verified NP image with tools/feasibility/apply_ips.py first")
    image = rom.read_bytes()
    sha = hashlib.sha1(image).hexdigest()
    if len(image) != 6291456 or sha == WRONG_BUILD_SHA1:
        ap.error("expected a 6 MiB NP-based FD2FSMB build")
    if args.menus and image[0x495B6] != 6:
        ap.error("--menus requires the development build")
    DEFAULT_ROM.parent.mkdir(exist_ok=True)
    out = Path(tempfile.mkdtemp(prefix="regression-", dir=DEFAULT_ROM.parent))
    print(f"{out}  ROM {sha}", flush=True)
    failures = []
    if not args.gameplay_only:
        for label, data in cases(42):
            try:
                ok, detail = run(rom, data, 3000, out / label)
                if ok:
                    check_boot(out / label)
            except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
                ok, detail = False, str(exc)
            print(f"{'PASS' if ok else 'FAIL'}  boot {label}  {detail}", flush=True)
            if not ok:
                failures.append("boot " + label)
    try:
        gameplay(rom, out, image, args.probe_ranking_sram, args.menus)
        reference = "english-pilot.json" if lookup_table(image)[1] == 0x5B else "japanese-v248.json"
        if image[0x495B6] == 6:
            reference = "english-dev.json"
        check_visuals(out, args.visuals or TESTS / reference)
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        failures.append(str(exc))
    if args.cores:
        proc = subprocess.run([sys.executable, TOOLS / "feasibility/core_matrix.py", rom])
        if proc.returncode:
            failures.append("core matrix")
    if failures:
        sys.exit("FAIL  " + "\nFAIL  ".join(failures))
    print("PASS  all selected checks")


if __name__ == "__main__":
    main()
