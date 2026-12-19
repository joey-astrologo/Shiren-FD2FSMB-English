#!/usr/bin/env python3
"""Rough comparison of the hack's text against the base game's.

Usage:
    python3 tools/feasibility/text_stats.py [--hack PATH] [--base PATH]

This is an ESTIMATE. It does not parse strings. It reads the 16-bit pointer
table at file 0x3E0000 and treats the bytes between one pointer and the next
higher one as a string. Replace it with real numbers once a text parser exists.

Bank handling: text IDs below a threshold are in file bank 3E, the rest in 3F.
The base game's threshold is stored at 0x3F1075. The hack's is guessed from
the first place its pointers wrap downward.
"""
import argparse
import hashlib
import os

from apply_ips import DEFAULT_ROM, ORIGINAL_SHA1, WRONG_BUILD_SHA1

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TABLE = 0x3E0000


def pointers(rom):
    count = int.from_bytes(rom[TABLE:TABLE + 2], "little") // 2
    return [int.from_bytes(rom[TABLE + 2 * i:TABLE + 2 * i + 2], "little") for i in range(count)]


def addresses(ptrs, thresholds):
    return [TABLE + sum(1 for t in thresholds if i >= t) * 0x10000 + p for i, p in enumerate(ptrs)]


def strings(rom, addrs):
    order = sorted(set(addrs))
    nxt = dict(zip(order, order[1:] + [order[-1] + 64]))
    return [bytes(rom[a:min(nxt[a], a + 4096)]) for a in addrs]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--hack", default=DEFAULT_ROM)
    ap.add_argument("--base", default=os.path.join(ROOT, "roms", "Fushigi no Dungeon 2 - Fuurai no Shiren (Japan).sfc"))
    args = ap.parse_args()
    if not os.path.isfile(args.hack):
        ap.error("run apply_ips.py with Japan Rev 1 (NP) first")
    hack = open(args.hack, "rb").read()
    if hashlib.sha1(hack).hexdigest() == WRONG_BUILD_SHA1:
        ap.error("invalid retail-based build, rebuild with Japan Rev 1 (NP)")
    base = open(args.base, "rb").read()
    if hashlib.sha1(base).hexdigest() != ORIGINAL_SHA1:
        ap.error("comparison requires the original Japanese release used by the disassembly")

    base_ptrs = pointers(base)
    base_threshold = int.from_bytes(base[0x3F1075:0x3F1077], "little")
    base_strings = strings(base, addresses(base_ptrs, [base_threshold]))

    hack_ptrs = pointers(hack)
    wraps = [i for i in range(1, len(hack_ptrs)) if hack_ptrs[i] + 0x4000 < hack_ptrs[i - 1]]
    hack_addrs = addresses(hack_ptrs, wraps[:1])
    hack_strings = strings(hack, hack_addrs)

    known = set(base_strings)
    shared = min(len(base_strings), len(hack_strings))
    same_id = sum(1 for i in range(shared) if base_strings[i] == hack_strings[i])
    anywhere = sum(1 for s in hack_strings if s in known)
    print("base text IDs: %d (bank threshold at ID %d)" % (len(base_ptrs), base_threshold))
    print("hack text IDs: %d (pointers wrap at IDs %s)" % (len(hack_ptrs), wraps[:4]))
    print("hack text range: %06X-%06X" % (min(hack_addrs), max(hack_addrs)))
    print("identical to the base string at the same ID: %d of %d" % (same_id, shared))
    print("identical to some base string: %d of %d" % (anywhere, len(hack_strings)))
    print("no identical base string (new or edited): %d" % (len(hack_strings) - anywhere))
    print("distinct hack strings: %d, %d bytes (base: %d bytes)" % (
        len(set(hack_strings)), sum(len(s) for s in set(hack_strings)), sum(len(s) for s in known)))


if __name__ == "__main__":
    main()
