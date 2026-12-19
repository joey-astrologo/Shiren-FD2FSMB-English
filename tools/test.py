#!/usr/bin/env python3
"""FD2FSMB v2.48 regression tests. Requires Python 3.11+ and Mesen."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

TOOLS = Path(__file__).resolve().parent
TESTS = TOOLS / "tests"
sys.path.insert(0, str(TOOLS / "feasibility"))
from apply_ips import DEFAULT_ROM, WRONG_BUILD_SHA1
from srm_matrix import SRAM_BYTES, cases, launch, run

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
PILOT_RESUME = [
    ("message", 28), ("text", 28), ("lookup", 861),
    ("message", 28), ("text", 28), ("lookup", 1185), ("lookup", 780),
    ("text", 365), ("lookup", 939), ("text", 365), ("lookup", 861),
    ("text", 365), ("lookup", 780), ("text", 443), ("lookup", 452),
    ("lookup", 461), ("text", 3134), ("text", 441),
]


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
        if b"1" not in pixels or b"0" not in pixels:
            raise ValueError(f"blank text region in {name}")
        if not (out / name).read_bytes().startswith(b"\x89PNG\r\n\x1a\n"):
            raise ValueError(f"invalid screenshot {name}")
        observed[name] = hashlib.sha256(pixels).hexdigest()
    (out / "visuals.json").write_text(json.dumps(observed, indent=2) + "\n")
    expected = json.loads(reference.read_text())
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


def inspect(folder, phase, code, image):
    trace = folder / "trace.tsv"
    rows = [line.split("\t") for line in trace.read_text().splitlines()] if trace.exists() else []
    if code or not rows or rows[-1][1:] != ["done", phase]:
        raise ValueError(f"{phase} Mesen exit {code}, last event {rows[-1:]}")
    events = iter(("lookup", value.split()[0]) if kind == "lookup" else (kind, value)
                  for _, kind, value in rows)
    table, first_bank, splits = lookup_table(image)
    milestones = EVENTS[phase]
    if first_bank == 0x5B and phase == "resume":
        milestones = milestones + PILOT_RESUME
    for kind, value in milestones:
        if (kind, str(value)) not in events:
            raise ValueError(f"{phase} missing or out-of-order {kind} {value}")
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
    missing = {i for kind, i in milestones if kind == "text"} - resolved
    if missing:
        raise ValueError(f"{phase} missing text pointer lookups {sorted(missing)}")
    player = [v for _, k, v in rows if k == "player"]
    floor = (folder / "floor.bin").read_bytes()
    if len(player) != 1 or len(floor) != 2708:
        raise ValueError(f"{phase} incomplete player or floor snapshot")
    print(f"{phase}  {len(resolved)} distinct text IDs  player {player[0]}", flush=True)
    return player[0], floor


def gameplay(rom, out, image):
    data = b"\xff" * SRAM_BYTES
    states = []
    for phase in ("new", "resume"):
        folder = out / phase
        pilot = lookup_table(image)[1] == 0x5B
        code, saved = launch(rom, data, folder, TESTS / "gameplay.lua", FD2_PHASE=phase,
                             FD2_PILOT="1" if pilot else "0")
        states.append(inspect(folder, phase, code, image))
        if len(saved) != SRAM_BYTES or (phase == "new" and saved == data):
            raise ValueError(f"{phase} missing or unchanged 64 KiB save")
        data = saved
    if states[0] != states[1]:
        raise ValueError("player, item amounts or dungeon layout changed after restart")
    print("PASS  suspended dungeon restored from SRAM", flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("rom", nargs="?", type=Path, default=DEFAULT_ROM)
    ap.add_argument("--gameplay-only", action="store_true", help="skip the idle Mesen boot matrix")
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
        gameplay(rom, out, image)
        reference = "english-pilot.json" if lookup_table(image)[1] == 0x5B else "japanese-v248.json"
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
