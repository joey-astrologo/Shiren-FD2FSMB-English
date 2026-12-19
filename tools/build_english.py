#!/usr/bin/env python3
"""Build a local English engine pilot from verified FD2FSMB and English images."""
import hashlib
import json
from pathlib import Path
import re
import struct
import tempfile

import extract_text as tx
import reinsert_text as rt

OUTPUT = tx.ROOT / "build/fd2fsmb-v2.48-english-pilot.sfc"
PILOT = tx.ROOT / "text/pilot.json"
# ExHiROM expansion banks map directly to these file offsets.
TABLE = 0x5B0000
LIMIT = 0x5F0000
THRESHOLDS = TABLE + 0x2000
START = THRESHOLDS + 16
READERS = (0x4B99F, 0x4C0ED, 0x4C15E)
BITMAP = 0x1C79D8
OFFSETS = 0x4D0000
SIZES = 0x4D0A00
SPARE = 0x480
# Single-byte overrides in the English reference's mainFontMap.tbl.
LATIN = dict(enumerate(" 0123456789+-"))
LATIN.update({15: "/", 18: "[", 19: "]"})
LATIN.update(enumerate("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'():.!?;\",☻#%*", 20))


def patch(image, at, before, after):
    if len(before) != len(after) or image[at:at+len(before)] != before:
        raise ValueError(f"Unexpected bytes at file 0x{at:06X}")
    image[at:at+len(after)] = after


def install_font(image, reference, alphabet):
    """Retain the hack's extended tables and install only the Latin glyphs."""
    mixed = alphabet.copy()
    cursor = 0x1CED00
    for index, char in LATIN.items():
        # Preserve Japanese forms (including the wide space) via F4 tokens.
        spare = SPARE + index
        mixed[spare] = mixed[index]
        mixed[index] = char
        for base in (OFFSETS, SIZES):
            src = base + 2*index
            dst = base + 2*spare
            image[dst:dst+2] = image[src:src+2]
        if index == 0:
            bitmap, size = bytes(2), bytes([9, 1])
            slot = spare
        else:
            size = reference[0x1C71B8+2*index:0x1C71BA+2*index]
            start = BITMAP + tx.word(reference, 0x1C699A+2*index)
            bitmap = reference[start:start+2*size[1]]
            slot = index
        if cursor + len(bitmap) > 0x1CF790:
            raise ValueError("Font would overwrite live data")
        patch(image, cursor, b"\xff"*len(bitmap), bitmap)
        struct.pack_into("<H", image, OFFSETS + 2*slot, cursor - BITMAP)
        image[SIZES + 2*slot:SIZES + 2*slot+2] = size
        cursor += len(bitmap)
    # The active renderer handles spaces separately from the glyph tables.
    patch(image, 0x4B89F, bytes.fromhex("a90901"), reference[0x4B89F:0x4B8A2])
    return mixed


def label_bitmap(reference, label):
    """Typeset a fixed command in 8x13 strips using the reference glyphs."""
    pixels = [0] * 13
    cursor = 0
    codes = {char: i for i, char in LATIN.items()}
    for char in label:
        i = codes[char]
        start = BITMAP + tx.word(reference, 0x1C699A+2*i)
        width, height = reference[0x1C71B8+2*i:0x1C71BA+2*i]
        if cursor+width > 32 or height > 13:
            raise ValueError(f"Command label too large: {label}")
        for y in range(height):
            pixels[13-height+y] |= (tx.word(reference, start+2*y) << 16) >> cursor
        cursor += width
    return bytes([4] + [(row >> shift) & 255 for shift in (24, 16, 8, 0) for row in pixels])


def install_commands(image, reference):
    # Disable kana voicing and switching as in the English editor. Keep
    # the NP save writer and four-byte player name allocation intact.
    for at, expected in [(0x4918C, "f0"), (0x4924A, "c005"), (0x49329, "490100")]:
        before = bytes.fromhex(expected)
        patch(image, at, before, reference[at:at+len(before)])
    # Bitmap commands, each stored as a count of 8x13 strips and the strips.
    for i in (6, 8, 11, 19, 20, 21, 22, 23, 24, 29, 36):
        base = 0x3A8000
        pos = base + tx.word(image, base + i*2)
        src = base + tx.word(reference, base + i*2)
        size = 1 + 13*reference[src]
        # ID 6 was Quit in the reference. In v2.48 it opens Other.
        graphic = label_bitmap(reference, "Other") if i == 6 else reference[src:src+size]
        if len(graphic) > 1 + 13*image[pos]:
            raise ValueError(f"Command graphic {i} too large")
        image[pos:pos+len(graphic)] = graphic


def install_titles(image, reference):
    """Convert two English 24x24 banners to the hack's Kointai tile format."""
    cursor = 0x1C699E  # old Japanese offset table, vacated in v2.48
    for title in (1, 2):
        src = 0x5CDCE + 10*title
        record = bytearray(reference[src:src+10])
        for j, cell in enumerate(record[1:], 1):
            if cell >= 0xF0:
                continue
            if cell >= 12:
                raise ValueError("Unexpected reference title cell")
            start = 0x1B0000 + tx.word(reference, 0x1B6000 + 2*cell)
            tiles = reference[start:start+144]
            if any(tiles[1::2]):
                raise ValueError("Expected single-plane area tiles")
            # Three groups of four tiles. Mode 0 is literal, 1 is blank.
            plane = tiles[::2]
            block = b"\x02\x00" + plane[:32] + b"\x00" + plane[32:64] + b"\x54" + plane[64:]
            record[j] = 0x80 + cell
            patch(image, 0x4D1700 + 2*record[j], bytes(2), struct.pack("<H", cursor & 65535))
            patch(image, cursor, bytes(len(block)), block)
            cursor += len(block)
        dest = 0x4D5800 + 10*title
        image[dest:dest+10] = record


def install_table(image, rows, encoder):
    """Repack all IDs. The engine increments the starting bank at each split."""
    offsets, splits = [], []
    payload = bytearray()
    last = TABLE >> 16
    shared = False
    for i, row in enumerate(rows):
        if row["id"] != i:
            raise ValueError(f"Expected text ID {i}")
        try:
            raw = encoder.encode(row["text"])
        except ValueError as exc:
            raise ValueError(f"ID {i} {exc}") from exc
        if shared and not payload.endswith(raw):
            raise ValueError(f"ID {i} no longer shares the previous string's suffix")
        pos = START + len(payload) - (len(raw) if shared else 0)
        if offsets and pos <= offsets[-1]:
            raise ValueError(f"Non-increasing pointer at ID {i}")
        if pos >> 16 != last:
            if pos >> 16 != last + 1:
                raise ValueError("Skipped a text bank")
            last += 1
            splits.append(i)
        offsets.append(pos)
        if not shared:
            payload.extend(raw)
        shared = bool(row.get("overlap"))
        for extra in row.get("gap", []):
            payload.extend(encoder.encode(extra))
    if len(rows) != rt.COUNT or shared or START + len(payload) > LIMIT:
        raise ValueError("Invalid entry count, pending overlap or text region overflow")
    pointers = b"".join(struct.pack("<H", p & 65535) for p in offsets)
    thresholds = b"".join(struct.pack("<H", i) for i in splits + [65535])
    data = pointers + thresholds.ljust(START-THRESHOLDS, b"\xff") + payload
    patch(image, TABLE, bytes(len(data)), data)
    # Relocate the table, initial bank and CMP.L operands together for
    # printing, item name comparisons and character searches.
    for reader in READERS:
        patch(image, reader, bytes.fromhex("bf0000fe"), b"\xbf" + TABLE.to_bytes(3, "little"))
        patch(image, reader+11, bytes.fromhex("a0fe00df0070ff"),
              bytes([0xA0, TABLE >> 16, 0, 0xDF]) + THRESHOLDS.to_bytes(3, "little"))
    # Read back all 4096 entries through the stored low words and split IDs.
    # This also checks strings spanning a bank or sharing a terminator.
    bank, threshold = TABLE >> 16, THRESHOLDS
    for i, row in enumerate(rows):
        if i >= tx.word(image, threshold):
            bank += 1
            threshold += 2
        address = bank * 65536 + tx.word(image, TABLE + 2*i)
        if address != offsets[i]:
            raise ValueError(f"Pointer mismatch at ID {i}")
        item = tx.decode(image, address, START+len(payload), encoder.alphabet,
                         extended=True, forms=encoder.forms)
        if item.text != row["text"]:
            raise ValueError(f"Read-back mismatch at ID {i}")
    return offsets, splits, len(payload)


def checksum(image):
    # 6 MiB ExHiROM mirrors its last 2 MiB twice in the 8 MiB checksum.
    value = (sum(image) + sum(image[0x400000:])) & 65535
    struct.pack_into("<HH", image, 0x40FFDC, value ^ 65535, value)


def build():
    baseline = tx.ips.DEFAULT_ROM.read_bytes()
    reference = tx.find_rom(tx.EN_SHA1)
    if hashlib.sha1(baseline).hexdigest() != tx.ips.PATCHED_SHA1 or reference is None:
        raise ValueError("Need verified FD2FSMB v2.48 and the English reference ROM")
    image = bytearray(baseline)
    alphabet = tx.glyphs()
    rows = list(rt.read_source(tx.OUT / "japanese.jsonl"))
    rt.rebuild(baseline, rows, rt.Encoder(alphabet))
    mixed = install_font(image, reference, alphabet)
    install_commands(image, reference)
    install_titles(image, reference)
    encoder = rt.Encoder(mixed)
    changes = json.loads(PILOT.read_text(encoding="utf-8"))
    for key, text in changes.items():
        if not key.isdecimal() or not 0 <= int(key) < rt.COUNT or key != str(int(key)):
            raise ValueError(f"Invalid pilot ID {key}")
        row = rows[int(key)]
        commands = r"\{(?:call|strvar|numvar|event|sound|icon):[^}]+\}|\{(?:break|clear|next)\}"
        if re.findall(commands, row["text"]) != re.findall(commands, text):
            raise ValueError(f"ID {key} variable or event mismatch")
        if row["text"].endswith("{line}{end}") and not text.endswith("{line}{end}"):
            raise ValueError(f"ID {key} missing final line break")
        row["text"] = text
    # ID 3465 starts at the 04 operand of ID 3464's first spacing command.
    # This byte is also the digit 3, so it must retain its single-byte form.
    rows[3465]["text"] = "3" + rows[3465]["text"].removeprefix("３")
    english = tx.extract(reference, mixed, 2381, 1880)
    # Keyboard and the unchanged monster names on the first bestiary page.
    for i in (*range(398, 403), *range(453, 462)):
        rows[i]["text"] = english[i].text
    offsets, splits, size = install_table(image, rows, encoder)
    checksum(image)
    return image, offsets, splits, size


if __name__ == "__main__":
    image, offsets, splits, size = build()
    with tempfile.TemporaryDirectory(dir=OUTPUT.parent) as folder:
        temp = Path(folder) / OUTPUT.name
        temp.write_bytes(image)
        temp.replace(OUTPUT)
    print(f"{OUTPUT}  {hashlib.sha1(image).hexdigest()}")
    print(f"{len(offsets)} IDs  {size} bytes  split IDs {splits}")
