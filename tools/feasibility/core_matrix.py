#!/usr/bin/env python3
"""Headless FD2FSMB boot checks with installed bsnes and Snes9x libretro cores.

Each core runs in a fresh process with isolated SRAM. Review saved PNGs
for actual progress. No RetroArch configuration or user saves are loaded.
"""
import argparse
import ctypes as c
import hashlib
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import zlib

from apply_ips import DEFAULT_ROM, WRONG_BUILD_SHA1
from srm_matrix import cases

CORES = Path.home() / "Library/Application Support/RetroArch/cores"
U, I, B, P, S, STR = c.c_uint, c.c_int, c.c_bool, c.c_void_p, c.c_size_t, c.c_char_p


class Game(c.Structure):
    _fields_ = [("path", STR), ("data", P), ("size", S), ("meta", STR)]


class Info(c.Structure):
    _fields_ = [("name", STR), ("version", STR), ("extensions", STR),
                ("fullpath", B), ("block_extract", B)]


class AVInfo(c.Structure):
    _fields_ = [("geometry", U * 4), ("aspect", c.c_float),
                ("fps", c.c_double), ("sample_rate", c.c_double)]


def png(path, data, w, h, pitch, fmt):
    """Convert libretro software frames (0RGB1555, XRGB8888 or RGB565)."""
    def chunk(tag, body):
        return struct.pack(">I", len(body)) + tag + body + struct.pack(">I", zlib.crc32(tag + body))
    buf = bytearray()
    for y in range(h):
        row = memoryview(data)[y*pitch:(y+1)*pitch].cast("I" if fmt == 1 else "H")
        buf.append(0)
        for v in row[:w]:
            if fmt == 1:
                buf.extend(((v >> 16) & 255, (v >> 8) & 255, v & 255))
            else:
                green = 63 if fmt == 2 else 31
                buf.extend((((v >> (11 if fmt == 2 else 10)) & 31)*255//31,
                            ((v >> 5) & green)*255//green, (v & 31)*255//31))
    header = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) +
                     chunk(b"IDAT", zlib.compress(buf)) + chunk(b"IEND", b""))


def run(core, rom, data, frames):
    lib = c.CDLL(str(core))
    directory = os.fsencode(Path.cwd())
    fmt = frame = 0
    capture = None
    callbacks = []

    def register(name, ret, *args):
        def wrap(fn):
            callback = c.CFUNCTYPE(ret, *args)(fn)
            callbacks.append(callback)  # keep pointers alive for the core
            getattr(lib, "retro_set_" + name)(callback)
        return wrap

    @register("environment", B, U, P)
    def environment(cmd, ptr):
        nonlocal fmt
        if cmd in (9, 30, 31):  # system, content and save directories
            c.cast(ptr, c.POINTER(STR))[0] = directory
            return True
        if cmd == 10:  # SET_PIXEL_FORMAT
            fmt = c.cast(ptr, c.POINTER(I))[0]
            return fmt in (0, 1, 2)
        return False  # core defaults for unsupported options

    @register("video_refresh", None, P, U, U, S)
    def video(ptr, w, h, pitch):
        nonlocal capture
        if ptr and frame in checkpoints:
            capture = (c.string_at(ptr, pitch*h), w, h, pitch, fmt)

    @register("input_state", c.c_int16, U, U, U, U)
    def input_state(port, device, idx, key):
        return 0  # Let the opening sequence play, without navigating menus.

    register("input_poll", None)(lambda: None)
    register("audio_sample", None, c.c_int16, c.c_int16)(lambda l, r: None)
    register("audio_sample_batch", S, P, S)(lambda ptr, n: n)
    lib.retro_get_memory_size.restype = S
    lib.retro_get_memory_data.restype = P
    lib.retro_load_game.restype = B
    checkpoints = {400, 1000, 2200, frames}
    info = Info()
    lib.retro_get_system_info(c.byref(info))
    lib.retro_init()
    image = rom.read_bytes()
    buffer = c.create_string_buffer(image)
    # Standard bsnes manages its own .srm and exposes no libretro SRAM
    # buffer. Give it a private ROM path too, in case it saves beside it.
    disk = core.name == "bsnes_libretro.dylib"
    if disk:
        rom = Path.cwd() / "test.sfc"
        rom.write_bytes(image)
        rom.with_suffix(".srm").write_bytes(data)
    game = Game(os.fsencode(rom), None if info.fullpath else c.addressof(buffer),
                0 if info.fullpath else len(image), None)
    if not lib.retro_load_game(c.byref(game)):
        sys.exit("core rejected ROM")
    lib.retro_get_system_av_info(c.byref(AVInfo()))
    lib.retro_set_controller_port_device(0, 1)
    size = lib.retro_get_memory_size(0)  # RETRO_MEMORY_SAVE_RAM
    ptr = lib.retro_get_memory_data(0)
    if disk:
        print(f"{info.name.decode()} {info.version.decode()} file SRAM", flush=True)
    else:
        if size != len(data) or not ptr:
            sys.exit(f"unexpected SRAM size {size} or missing buffer")
        initial = c.string_at(ptr, size)
        fill = f"{initial[0]:02X}" if initial.count(initial[:1]) == size else "mixed"
        print(f"{info.name.decode()} {info.version.decode()} SRAM {size} initial {fill}", flush=True)
        c.memmove(ptr, data, size)
        if c.string_at(ptr, size) != data:
            sys.exit("SRAM injection failed")
    hashes = set()
    for frame in range(1, frames+1):
        capture = None
        lib.retro_run()
        if frame in checkpoints:
            if not capture:
                sys.exit(f"missing video at {frame}")
            path = Path(f"boot_{frame:04d}.png")
            png(path, *capture)
            hashes.add(hashlib.sha256(path.read_bytes()).digest())
    if not disk:
        after = c.string_at(ptr, size)
    lib.retro_unload_game()
    lib.retro_deinit()
    if disk:
        after = rom.with_suffix(".srm").read_bytes()
    if len(after) != len(data) or after[0x6002:0x6006] == data[0x6002:0x6006]:
        sys.exit("no seed update in expected SRAM")
    before_seed = int.from_bytes(data[0x6002:0x6006], "little")
    after_seed = int.from_bytes(after[0x6002:0x6006], "little")
    print(f"Seed {before_seed:08X} -> {after_seed:08X}, pixel format {fmt}", flush=True)
    if after_seed != (((before_seed + 5) & 0xffffffff) | 0x40000000):
        sys.exit("unexpected seed update")
    if len(hashes) < len([n for n in checkpoints if n <= frames]):
        sys.exit("unchanging video")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("rom", nargs="?", type=Path, default=DEFAULT_ROM)
    ap.add_argument("--cores", type=Path, default=CORES)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--frames", type=int, default=3000)
    ap.add_argument("--worker", nargs=2, metavar=("CORE", "STATE"), help=argparse.SUPPRESS)
    args = ap.parse_args()
    if args.frames < 1000:
        ap.error("use at least 1000 frames")
    rom = args.rom.resolve()
    sha = hashlib.sha1(rom.read_bytes()).hexdigest()
    if sha == WRONG_BUILD_SHA1:
        sys.exit("Invalid retail-based build. Rebuild with Japan Rev 1 (NP).")
    states = dict(cases(args.seed, 32768 if rom.stat().st_size == 4194304 else 65536))
    if args.worker:
        core, label = args.worker
        with tempfile.TemporaryDirectory(dir=Path.cwd()) as tmp:
            os.chdir(tmp)
            run(args.cores / (core + "_libretro.dylib"), rom, states[label], args.frames)
            for shot in Path(tmp).glob("boot_*.png"):
                shot.rename(Path(tmp).parent / shot.name)
            os.chdir(Path(tmp).parent)
        return
    out = Path(tempfile.mkdtemp(prefix="cores-", dir=DEFAULT_ROM.parent))
    print(f"{out} ROM {sha} random seed {args.seed}", flush=True)
    failures = []
    for core in ("bsnes2014_accuracy", "bsnes", "snes9x"):
        for label in states:
            folder = out / f"{core}-{label}"
            folder.mkdir()
            print(folder.name, flush=True)
            cmd = [sys.executable, "-B", str(Path(__file__).resolve()), str(rom),
                   "--cores", str(args.cores.resolve()), "--frames", str(args.frames),
                   "--seed", str(args.seed), "--worker", core, label]
            result = subprocess.run(cmd, cwd=folder, timeout=300)
            if result.returncode:
                failures.append(folder.name)
    if failures:
        sys.exit("Failed " + ", ".join(failures))
    print("Video changed in every run. Review the screenshots for correct progress.")


if __name__ == "__main__":
    main()
