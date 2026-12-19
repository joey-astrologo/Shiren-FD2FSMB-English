#!/usr/bin/env python3
"""Boot a ROM in Mesen once per initial save RAM state and report which crash.

Usage:
    python3 tools/feasibility/srm_matrix.py [ROM] [--frames N]

ROM defaults to build/fd2fsmb-v2.48-np.sfc (make it with apply_ips.py).

Use explicit 64 KiB saves, including a reproducible random case. Keep logs
and screenshots under build/ for visual checks. Delete the test ROM and save.
"""
import argparse
import hashlib
import os
import random
import shutil
import subprocess
import sys
import tempfile
import uuid
from pathlib import Path

from apply_ips import DEFAULT_ROM, WRONG_BUILD_SHA1

MESEN = os.environ.get("MESEN_BIN", "/Applications/Mesen.app/Contents/MacOS/Mesen")
SAVES = os.environ.get("MESEN_SAVES", os.path.expanduser("~/Library/Application Support/MesenCE/Saves"))
LUA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "boot_test.lua")
SRAM_BYTES = 65536


def cases(seed, size=SRAM_BYTES):
    for fill in (0xFF, 0x00, 0x60):
        yield f"{fill:02X}", bytes([fill]) * size
    yield "random", random.Random(seed).randbytes(size)


def launch(rom, data, work, script, **settings):
    """Run a fresh Mesen process and return its exit code and resulting SRAM."""
    work.mkdir()
    name = "fd2-srmtest-" + uuid.uuid4().hex
    rom_copy = work / (name + ".sfc")
    srm = Path(SAVES) / (name + ".srm")
    save = srm.open("xb")
    try:
        with save:
            save.write(data)
        shutil.copyfile(rom, rom_copy)
        env = dict(os.environ, FD2_OUT=str(work.resolve()),
                   FD2_SAMPLE=data[0x6000:0x6006].hex(), **settings)
        result = subprocess.run([MESEN, "--testrunner", "--timeout=180", rom_copy, script],
                                env=env, timeout=300)
        return result.returncode, srm.read_bytes()
    finally:
        srm.unlink(missing_ok=True)
        rom_copy.unlink(missing_ok=True)


def run(rom, data, frames, work):
    code, _ = launch(rom, data, work, LUA, FD2_FRAMES=str(frames),
                     FD2_VERIFY_RETURN="1" if len(data) == SRAM_BYTES else "0")
    log = work / "boot_log.txt"
    lines = log.read_text().splitlines() if log.exists() else []
    if code or not lines:
        return False, f"Mesen exit {code}, {lines[-1] if lines else 'no log'}"
    for line in lines:
        if " pc 00:0" in line or " pc 00:1" in line or "ERROR" in line:
            return False, line
    return lines[-1].startswith(f"frame {frames} pc "), lines[-1]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("rom", type=Path, nargs="?", default=DEFAULT_ROM)
    ap.add_argument("--frames", type=int, default=3000)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()
    if not os.path.exists(args.rom):
        sys.exit("ROM not found: %s (run apply_ips.py first)" % args.rom)

    sha = hashlib.sha1(args.rom.read_bytes()).hexdigest()
    if sha == WRONG_BUILD_SHA1:
        sys.exit("Invalid retail-based build. Rebuild with Japan Rev 1 (NP).")
    if args.frames < 400:
        ap.error("Use at least 400 frames to cover the crash")
    DEFAULT_ROM.parent.mkdir(exist_ok=True)
    out = Path(tempfile.mkdtemp(prefix="mesen-", dir=DEFAULT_ROM.parent))
    print(f"{out}  ROM {sha}  random seed {args.seed}", flush=True)
    ok_all = True
    # The unmodified 4 MiB Japanese game is a useful 32 KiB SRAM control.
    size = 32768 if args.rom.stat().st_size == 4194304 else SRAM_BYTES
    for label, data in cases(args.seed, size):
        ok, detail = run(args.rom, data, args.frames, out / label)
        ok_all = ok_all and ok
        print("%-13s %s   (%s)" % (label, "PASS" if ok else "FAIL", detail), flush=True)
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main())
