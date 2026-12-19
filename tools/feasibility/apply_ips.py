#!/usr/bin/env python3
"""Apply the FD2FSMB IPS to the Japanese base ROM and report what it changes.

Usage:
    python3 tools/feasibility/apply_ips.py [--ips PATH] [--base PATH] [--out PATH] [--compare PATH]

Find Japan Rev 1 (NP) by SHA-1 in roms/, or derive it in memory from the
original Japanese release with build/shirento1.1.ips. Check all hashes
before writing build/fd2fsmb-v2.48-np.sfc.
--compare adds a per-bank column for another ROM (for example the English one).

Throwaway feasibility tooling: it is correct for this patch but is not the
project's build system.
"""
import argparse
import collections
import hashlib
import os
import sys
from pathlib import Path

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ORIGINAL_SHA1 = "e043f3096f0bd883644287344f18050ee43d69e9"
UPGRADE_SHA1 = "bfdf28a8b006b3a1445fcf331c9b332fe47ee79d"
BASE_SHA1 = "19e206b3aded81f47afc1608aa4e452f425244f1"
IPS_SHA1 = "8891eec0e2902f3110efb7c1b773416f7eb615d8"
PATCHED_SHA1 = "4dcf8311319a380f0e90b86baa80d88be7b4ac7b"
WRONG_BUILD_SHA1 = "79bb0c3dfcbf86795fc4df85ace0ca10ba348cd7"
DEFAULT_ROM = Path(ROOT) / "build" / "fd2fsmb-v2.48-np.sfc"


def find_base():
    original = None
    for path in sorted((Path(ROOT) / "roms").iterdir()):
        if path.is_file() and path.stat().st_size == 4194304:
            sha = hashlib.sha1(path.read_bytes()).hexdigest()
            if sha == BASE_SHA1:
                return path
            if sha == ORIGINAL_SHA1:
                original = path
    if original:
        return original
    sys.exit("Missing headerless Japanese original or Japan Rev 1 (NP) in roms/")


def find_ips():
    hits = []
    for root, _dirs, files in os.walk(os.path.join(ROOT, "fd2fsmb patch")):
        hits += [os.path.join(root, f) for f in files if f.lower().endswith(".ips")]
    if len(hits) != 1:
        sys.exit("expected exactly one .ips under 'fd2fsmb patch/', found %d" % len(hits))
    return hits[0]


def apply_ips(ips, base):
    if ips[:5] != b"PATCH":
        sys.exit("not an IPS file")
    rom = bytearray(base)
    i, records, rle = 5, 0, 0
    while ips[i:i + 3] != b"EOF":
        off = int.from_bytes(ips[i:i + 3], "big")
        size = int.from_bytes(ips[i + 3:i + 5], "big")
        i += 5
        if size == 0:
            count = int.from_bytes(ips[i:i + 2], "big")
            data = bytes([ips[i + 2]]) * count
            i += 3
            rle += 1
        else:
            data = ips[i:i + size]
            i += size
        if off + len(data) > len(rom):
            rom.extend(b"\0" * (off + len(data) - len(rom)))
        rom[off:off + len(data)] = data
        records += 1
    return rom, records, rle


def changed_per_bank(a, b):
    out = collections.OrderedDict()
    for bank in range(min(len(a), len(b)) // 0x10000):
        x = a[bank * 0x10000:(bank + 1) * 0x10000]
        y = b[bank * 0x10000:(bank + 1) * 0x10000]
        out[bank] = sum(1 for p, q in zip(x, y) if p != q)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--ips")
    ap.add_argument("--base", type=Path)
    ap.add_argument("--upgrade", type=Path, default=DEFAULT_ROM.parent / "shirento1.1.ips")
    ap.add_argument("--out", type=Path, default=DEFAULT_ROM)
    ap.add_argument("--compare")
    args = ap.parse_args()

    base = (args.base or find_base()).read_bytes()
    if hashlib.sha1(base).hexdigest() == ORIGINAL_SHA1:
        if not args.upgrade.is_file():
            sys.exit(f"Original Japanese ROM needs {args.upgrade}. See README for the upgrade IPS.")
        upgrade = args.upgrade.read_bytes()
        if hashlib.sha1(upgrade).hexdigest() != UPGRADE_SHA1:
            sys.exit("Unexpected v1.0 to v1.1 upgrade IPS")
        base, _, _ = apply_ips(upgrade, base)
    if hashlib.sha1(base).hexdigest() != BASE_SHA1:
        sys.exit(f"Wrong base ROM. FD2FSMB requires Japan Rev 1 (NP), SHA-1 {BASE_SHA1}")
    print(f"Verified Japan Rev 1 (NP) {BASE_SHA1}")
    ips = Path(args.ips or find_ips()).read_bytes()
    if hashlib.sha1(ips).hexdigest() != IPS_SHA1:
        sys.exit("IPS hash does not match FD2FSMB v2.48")
    rom, records, rle = apply_ips(ips, base)

    sha = hashlib.sha1(rom).hexdigest()
    if sha != PATCHED_SHA1:
        sys.exit("Unexpected patched ROM, refusing to write")
    if any(args.out.resolve().is_relative_to(Path(ROOT) / d) for d in ("roms", "fd2fsmb patch")):
        sys.exit("Output must be outside the input directories")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_bytes(rom)
    print("records: %d (%d RLE)" % (records, rle))
    print("size: %d -> %d bytes" % (len(base), len(rom)))
    print("sha1: %s  %s" % (sha, args.out))
    for name, off in (("header at 0x00FFC0", 0xFFC0), ("header at 0x40FFC0", 0x40FFC0)):
        h = rom[off:off + 0x20]
        print("%s: map %02X  rom size %02X  save RAM size %02X" % (name, h[0x15], h[0x17], h[0x18]))

    hack = changed_per_bank(base, rom)
    other = changed_per_bank(base, open(args.compare, "rb").read()) if args.compare else None
    print("\nbytes changed per bank (CPU bank = C0 + file bank), unchanged banks omitted")
    for bank, n in hack.items():
        m = other[bank] if other else 0
        if n or m:
            print("  %02X  hack %6d%s" % (0xC0 + bank, n, "  compare %6d" % m if other else ""))
    print("  total hack: %d" % sum(hack.values()))

    used = 0
    for bank in range(0x40, len(rom) // 0x10000):
        x = rom[bank * 0x10000:(bank + 1) * 0x10000]
        used += 0x10000 - max(x.count(0xFF), x.count(0))
    print("non-blank bytes in the expansion (0x400000+): %d" % used)
    lo, hi, ob = rom[0x8000:0x10000], rom[0x408000:0x410000], base[0x8000:0x10000]
    print("bank-0 code: $80 copy differs from original in %d bytes, $00 copy (0x408000) in %d bytes"
          % (sum(a != b for a, b in zip(lo, ob)), sum(a != b for a, b in zip(hi, ob))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
