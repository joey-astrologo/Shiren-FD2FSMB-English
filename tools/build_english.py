#!/usr/bin/env python3
"""Build the local English pilot or the latest development ROM and both IPS patches."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import struct
import subprocess
import tempfile
import zlib

import area_titles
import bestiary
import journal
import town
import extract_text as tx
import items
from make_ips import make_ips
import name_patch
import opening
import staff
import storefronts
import scoreboard
import reinsert_text as rt

OUTPUT = tx.ROOT / "build/fd2fsmb-v2.48-english-pilot.sfc"
DEVELOPMENT = tx.ROOT / "build/fd2fsmb-v2.48-english-dev.sfc"
PILOT = tx.ROOT / "text/pilot.json"
MENUS = tx.ROOT / "text/menus.json"
RECORDS = tx.ROOT / "text/records.json"
DUNGEON = tx.ROOT / "text/dungeon.json"
# ExHiROM expansion banks map directly to these file offsets.
TABLE = 0x5B0000
TITLE_BANK = 0x5E0000
EXTRA_TITLE_POINTERS = TITLE_BANK + 0xE000
LIMIT = TITLE_BANK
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


def install_clear_badge(image):
    """Replace the No-Pickup Cave kanji with NP inside its 15-pixel badge."""
    # Text 3090 is an icon. Keep the original 17-pixel advance and border.
    at = BITMAP + tx.word(image, OFFSETS + 2*0x436)
    letters = (
        "#...# ####.",
        "##..# #...#",
        "##..# #...#",
        "#.#.# #...#",
        "#.#.# ####.",
        "#.#.# #....",
        "#..## #....",
        "#..## #....",
        "#...# #....",
    )
    pixels = [0x7FFC, 0xFFFE]
    for row in letters:
        pixels.append(0xFFFE ^ sum(0x2000 >> x for x, c in enumerate(row) if c == "#"))
    pixels.extend([0xFFFE, 0x7FFC])
    patch(image, at, bytes.fromhex("fc7f1ef35ef7eec2f6f51ef7fef30ee6eed6eef6eef60ee6fc7f"),
          struct.pack("<13H", *pixels))


def install_cracked_bracer(image):
    """Replace the four literal glyphs appended by the bracer name formatter."""
    codes = {char: i for i, char in LATIN.items()}
    # $C4:FF45 emits (ヒビ) with four LDA #glyph / ASL $01 / JSR $BE02
    # sequences outside the text table. Keep the instructions in place.
    for i, (old, char) in enumerate(zip((0x10, 0x91, 0x92, 0x11), "(Cr)", strict=True)):
        emit = bytes.fromhex("00 06 01 20 02 be")
        patch(image, 0x4FF45+8*i, bytes((0xA9, old)) + emit, bytes((0xA9, codes[char])) + emit)


def label_bitmap(reference, label, strips=4):
    """Typeset a fixed command in 8x13 strips using the reference glyphs."""
    pixels = [0] * 13
    cursor = 0
    codes = {char: i for i, char in LATIN.items()}
    for char in label:
        i = codes[char]
        start = BITMAP + tx.word(reference, 0x1C699A+2*i)
        width, height = reference[0x1C71B8+2*i:0x1C71BA+2*i]
        # Tighten St and omit the final blank column for the 24-pixel slot.
        if label == "Store" and char in "Se":
            width -= 1
        if cursor+width > strips*8 or height > 13:
            raise ValueError(f"Command label too large: {label}")
        for y in range(height):
            ink = tx.word(reference, start+2*y)
            if ink & ((1 << (16-width))-1):
                raise ValueError(f"Clipped command letter: {char}")
            pixels[13-height+y] |= (ink << 16) >> cursor
        cursor += width
    return bytes([strips] + [(row >> (24-8*i)) & 255 for i in range(strips) for row in pixels])


def install_commands(image, reference, development=False):
    # Disable kana voicing and switching as in the English editor. Keep
    # the NP save writer and four-byte player name allocation intact.
    for at, expected in [(0x4918C, "f0"), (0x4924A, "c005"), (0x49329, "490100")]:
        before = bytes.fromhex(expected)
        patch(image, at, before, reference[at:at+len(before)])
    # Bitmap commands, each stored as a count of 8x13 strips and the strips.
    if development:
        # Five tiles for Remove. Keep FD2FSMB's command indices and pointers.
        patch(image, 0x49D3D, bytes.fromhex("a9048d7fac"), bytes.fromhex("a9058d7fac"))
    for i in (range(38) if development else (6, 8, 11, 19, 20, 21, 22, 23, 24, 29, 36)):
        base = 0x3A8000
        pos = base + tx.word(image, base + i*2)
        src = base + tx.word(reference, base + i*2)
        size = 1 + 13*reference[src]
        # ID 6 was Quit in the reference. In v2.48 it opens Other.
        if i == 6:
            graphic = label_bitmap(reference, "Other")
        elif development and i == 22:
            # Both kana-switch states are blank on the English keyboard.
            graphic = bytes([5]) + bytes(5*13)
        elif i == 25:
            # The English reference retains the Japanese warehouse label.
            graphic = label_bitmap(reference, "Store", 3)
        elif i == 33:  # Only three strips fit. The old command read "Trigg".
            graphic = label_bitmap(reference, "Step", 3)
        else:
            graphic = reference[src:src+size]
        if len(graphic) > 1 + 13*image[pos]:
            raise ValueError(f"Command graphic {i} too large")
        image[pos:pos+len(graphic)] = graphic


def trap_labels(rows, changes, widths):
    """Align the modification menu's event column with the Japanese rows."""
    for offset in range(31):
        plain, menu = 2784 + offset, 3280 + offset
        if offset == 3:  # unused in both tables
            continue
        label = changes[str(plain)].removesuffix("{end}")
        if not label.strip() or not rows[menu]["text"].endswith("{event:FAFF}{end}"):
            raise ValueError(f"Invalid trap name or event at ID {menu}")
        pad = journal.TRAP_NAME_WIDTH - sum(widths[c] for c in label)
        if pad < 1 or str(menu) in changes:
            raise ValueError(f"Oversized or duplicate trap label at ID {menu}")
        changes[str(menu)] = label + f"{{fn:{pad:04X}}}{{event:FAFF}}{{end}}"


def title_strips(reference, title):
    """Read a banner as columns of three 8x8 tiles, top to bottom."""
    start = 0x5CDCE + 10*title
    strips = []
    for cell in reference[start+1:start+10]:
        if cell >= 0xF0:
            continue
        pos = 0x1B0000 + tx.word(reference, 0x1B6000 + 2*cell)
        tiles = reference[pos:pos+144]
        if any(tiles[1::2]):
            raise ValueError("Expected single-plane area tiles")
        plane = tiles[::2]
        for x in range(0, 24, 8):
            strips.append(b"".join(plane[y+x:y+x+8] for y in (0, 24, 48)))
    return strips


def dungeon_strips(reference, title):
    """Compose the journal names from pixel columns of the English banners."""
    def part(source, start, end):
        strips = title_strips(reference, source)
        return [bytes((row >> (7-x%8)) & 1 for row in strips[x//8])
                for x in range(start, end)]

    def gap(width):
        return [bytes(24)] * width

    if title == 25:
        # Fei's Puzzle. Borrow the P and le from Problem, u from Mountain.
        # The original banners lack a lowercase z.
        z = [bytes((row >> shift) & 1 for row in
                   bytes(8) + bytes.fromhex("7e ff c6 0c 18 30 60 c3 ff fe") + bytes(6))
             for shift in range(7, -1, -1)]
        columns = (gap(4) + part(25, 1, 43) + gap(10) + part(25, 55, 65) +
                   gap(1) + part(3, 24, 33) + gap(1) + z + gap(2) + z +
                   gap(2) + part(25, 97, 110))
    elif title == 26:
        columns = part(26, 56, 175)  # Final Problem
    elif title == 27:
        columns = gap(3) + part(27, 127, 199) + gap(10) + part(27, 2, 50)  # Food God Shrine
    elif title == 28:
        columns = part(28, 143, 191) + gap(9) + part(28, 2, 41)  # Scroll Cave
    else:
        raise ValueError(f"Unknown dungeon title {title}")
    columns += gap(-len(columns) % 24)
    return area_titles.pack(columns)


def install_puzzle_number(image, patch):
    source = Path(__file__).with_name("floors.asm").resolve()
    with tempfile.TemporaryDirectory(dir=DEVELOPMENT.parent) as temp:
        folder = Path(temp)
        (folder / "link").write_text("[objects]\nfloors.o\n")
        subprocess.run(["wla-65816", "-o", "floors.o", source], cwd=folder, check=True)
        subprocess.run(["wlalink", "link", "floors.bin"], cwd=folder, check=True)
        data = (folder / "floors.bin").read_bytes()
    banner, end, hud, limit, cell = struct.unpack_from("<5H", data)
    # CPU banks $C5 and $80 map to file banks 05 and 00 respectively.
    for bank, lo, hi in ((0x50000, banner, end), (0, hud, limit)):
        if not 0x8000 <= lo < hi <= 0xFFB0:
            raise ValueError("Invalid floor helper range")
        patch(image, bank+lo, b"\xff"*(hi-lo), data[lo-0x8000:hi-0x8000])
    patch(image, 0x5CCE8, bytes.fromhex("20 b0 cd"), struct.pack("<BH", 0x20, banner))
    patch(image, 0x5CD0D, bytes.fromhex("0a aa bf 00 17 4d"),
          struct.pack("<BH", 0x20, cell) + b"\xea"*3)
    patch(image, 0xE9AC, bytes.fromhex("20 48 ea"), struct.pack("<BH", 0x20, hud))
    # Numbered floors already initialize the leading column at $80:E247.
    # Clear it on unnumbered floors too, when returning to town.
    patch(image, 0xDFBC, bytes.fromhex("a0 06 00 c2 20 a9 a0 02 99 28 92 99 68 92"),
          bytes.fromhex("a0 08 00 c2 20 a9 a0 02 99 26 92 99 66 92"))


def install_titles(image, reference, development=False):
    """Convert English 24x24 banners to the hack's Kointai tile format."""
    cursor, limit = 0x1C699E, BITMAP
    reusable = iter(())
    if development:
        install_puzzle_number(image, patch)
        # C5:CD20 supplies one bank for all title cells. Preserve the
        # original tile data on either side of the English graphics.
        patch(image, 0x5CD20, bytes.fromhex("a9 dc 00"), bytes([0xA9, TITLE_BANK >> 16, 0]))
        for lo, hi in ((0, 0x2000), (0xF790, 0x10000)):
            patch(image, TITLE_BANK+lo, bytes(hi-lo), image[0x1C0000+lo:0x1C0000+hi])
        # There are 128 ten-byte records, including gaps between groups.
        for n in range(128):
            record = 0x4D5800 + n*10
            illustrated = False
            for cell in image[record+1:record+10]:
                if cell < 0xF0:
                    illustrated = True
                    pos = tx.word(image, 0x4D1700 + 2*cell)
                    if not (0 < pos < 0x1F00 or pos >= 0xF790):
                        raise ValueError(f"Unmapped native title cell {cell}")
            if illustrated and n > 28 and n != 98 and n not in area_titles.CARDS:
                raise ValueError(f"Missing translation for area title {n}")
        cursor, limit = TITLE_BANK+0x2000, EXTRA_TITLE_POINTERS
        # The Special rules card deliberately uses the original symbol.
        # Copy its pointer before the first table is reused for English.
        scrambled = image[0x4D17F4:0x4D17F6]  # cell $7A
        patch(image, EXTRA_TITLE_POINTERS+2*0x7A, bytes(2), scrambled)
        # The renderer reads one byte per cell. F0-FF are layout codes.
        # Keep the first 28 records in their existing slots. Reclaim the
        # remaining Japanese slots when installing the hack-specific cards.
        extra = {cell for n in area_titles.CARDS if n < 64
                 for cell in image[0x4D5801+10*n:0x4D580A+10*n] if cell < 0xF0}
        reusable = iter(sorted(set(range(128)) - extra))
    blocks = {}
    used = set()
    table = 0x4D1700

    def store_cell(cols, slot=None, *, share=False):
        nonlocal cursor
        plane = b"".join(col[y:y+8] for y in (0, 8, 16) for col in cols)
        # Three groups of four tiles. Mode 0 is literal, 1 is blank.
        block = b"\x02\x00" + plane[:32] + b"\x00" + plane[32:64] + b"\x54" + plane[64:]
        if share and block in blocks:
            return blocks[block]
        if slot is None:
            slot = next(reusable, None)
        if slot is None or slot >= 0xF0 or slot in used:
            raise ValueError("Area title cell table full")
        if cursor + len(block) > limit:
            raise ValueError("Area title tiles would overwrite live data")
        pointer = table + 2*slot
        if (slot >= 128 or table == EXTRA_TITLE_POINTERS) and tx.word(image, pointer):
            raise ValueError("Occupied title pointer")
        struct.pack_into("<H", image, pointer, cursor & 65535)
        patch(image, cursor, bytes(len(block)), block)
        cursor += len(block)
        blocks[block] = slot
        used.add(slot)
        return slot

    for title in range(1, 29 if development else 3):
        src = 0x5CDCE + 10*title
        record = bytearray(reference[src:src+10])
        strips = title_strips(reference, title)
        # Match the shorter English travel labels. Reuse "Cave" from
        # Mountain Spirit Cave and "River Town" from Underground River Town.
        if title == 4:
            record = bytearray([7, *record[1:4], *record[7:], 0xFD, 0xF8, 0xF8])
            strips = strips[:9] + strips[18:]
        elif title in (11, 12, 16):
            if title == 11:
                strips = strips[11:26]
            elif title == 12:
                strips = strips[10:] + [bytes(24)]
            else:
                strips = title_strips(reference, 11)[19:25] + strips[14:26]
            count = len(strips)//3
            record = bytearray([10 if title == 11 else 8, *record[1:1+count],
                                *([0xFD]*(7-count)), 0xF8, 0xF8])
        elif title in (18, 19, 20):
            # Put the trial name first, matching the journal and Yabume.
            trial = title_strips(reference, 18)[:6]
            if title == 18:
                strips = strips[15:23] + trial + [bytes(24)]
            elif title == 19:
                # The last two letters share a strip boundary with the
                # apostrophe in the longer English "Dragon's Wail".
                end = bytes(v & 0xC0 for v in strips[19])
                strips = strips[12:19] + [end] + trial + [bytes(24)]
            else:
                strips = strips[5:18] + [bytes(24)]*2
            record = bytearray([10, *record[1:6], 0xFD, 0xFD, 0xF8, 0xF8])
        elif title >= 25:
            strips = dungeon_strips(reference, title)
            count = len(strips)//3
            start = {25: 11, 26: 11, 27: 10, 28: 12}[title]
            record = bytearray([start, *record[1:1+count], *([0xFD]*(7-count)), 0xF8, 0xF8])
        cells = [c for c in record[1:] if c < 0xF0]
        if len(cells)*3 != len(strips) or cells != list(record[1:1+len(cells)]):
            raise ValueError("Unexpected reference title cells")
        for j, cell in enumerate(cells):
            slot = 0x80 + cell if title <= 17 else None
            record[j+1] = store_cell(strips[3*j:3*j+3], slot)
        dest = 0x4D5800 + 10*title
        image[dest:dest+10] = record

    if development:
        # Shortened reference names also left holes in the high slots.
        reusable = iter(sorted(set(range(0xF0)) - used))
        records = json.loads(RECORDS.read_text(encoding="utf-8"))
        for title, start, strips in area_titles.cards(reference, title_strips, records):
            if title >= 64 and table != EXTRA_TITLE_POINTERS:
                table = EXTRA_TITLE_POINTERS
                used = {0x7A}
                blocks.clear()
                reusable = iter(sorted(set(range(0xF0)) - used))
            cells = [store_cell(strips[j:j+3], share=True) for j in range(0, len(strips), 3)]
            record = bytes([start, *cells, *([0xFD]*(7-len(cells))), 0xF8, 0xF8])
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


def build(*, development=False):
    baseline = tx.ips.DEFAULT_ROM.read_bytes()
    reference = tx.find_rom(tx.EN_SHA1)
    if hashlib.sha1(baseline).hexdigest() != tx.ips.PATCHED_SHA1 or reference is None:
        raise ValueError("Need verified FD2FSMB v2.48 and the English reference ROM")
    image = bytearray(baseline)
    alphabet = tx.glyphs()
    rows = list(rt.read_source(tx.OUT / "japanese.jsonl"))
    rt.rebuild(baseline, rows, rt.Encoder(alphabet))
    mixed = install_font(image, reference, alphabet)
    install_commands(image, reference, development)
    install_titles(image, reference, development)
    encoder = rt.Encoder(mixed)
    changes = json.loads(PILOT.read_text(encoding="utf-8"))
    english = tx.extract(reference, mixed, 2381, 1880)
    if development:
        opening.install(image, reference, patch)
        staff.install(image, reference, patch)
        install_clear_badge(image)
        storefronts.install(image)
        scoreboard.install(image, reference, title_strips, patch)
        items.install_spells(image, patch)
        install_cracked_bracer(image)
        # The development stat columns allow for Vanish's wide zero fields.
        # Keep the pilot's original stats and arrow counter reproducible.
        for key in ("366", "367", "368", "1185"):
            del changes[key]
        widths = {char: image[SIZES+2*i] if i else 3 for i, char in LATIN.items()}
        for source in (MENUS, RECORDS, DUNGEON):
            for key, text in json.loads(source.read_text(encoding="utf-8")).items():
                if key in changes and changes[key] != text:
                    raise ValueError(f"Conflicting translation at ID {key}")
                changes[key] = text
        trap_labels(rows, changes, widths)
        for group in (items.translations(rows, english, widths),
                      bestiary.translations(rows, english, widths),
                      journal.translations(rows, widths),
                      town.translations(rows, widths)):
            for i, text in group.items():
                if str(i) in changes and changes[str(i)] != text:
                    raise ValueError(f"Conflicting translation at ID {i}")
                changes[str(i)] = text
    for key, text in changes.items():
        if not key.isdecimal() or not 0 <= int(key) < rt.COUNT or key != str(int(key)):
            raise ValueError(f"Invalid translation ID {key}")
        row = rows[int(key)]
        commands = r"\{(?:call|strvar|numvar|event|sound|icon):[^}]+\}|\{(?:break|clear|next)\}"
        if re.findall(commands, row["text"]) != re.findall(commands, text):
            raise ValueError(f"ID {key} variable or event mismatch")
        if row["text"].endswith("{line}{end}") and not text.endswith("{line}{end}"):
            raise ValueError(f"ID {key} missing final line break")
        row["text"] = text
    # ID 3465 starts at the 04 operand of ID 3464's first spacing command.
    # This byte is also the digit 3, so it must retain its single-byte form.
    rows[3465]["text"] = "3" + rows[3464]["text"].removeprefix("{fn:0004}")
    # Only the pilot takes the first page directly from the old reference.
    for i in range(398, 403):
        rows[i]["text"] = english[i].text
    if development:
        name_patch.install(image, rows, encoder, patch)
    else:
        for i in range(453, 462):
            rows[i]["text"] = english[i].text
    offsets, splits, size = install_table(image, rows, encoder)
    checksum(image)
    return image, offsets, splits, size


def write_build(output, image, *, bases=None):
    """Stage and verify development artifacts before replacing the last build."""
    with tempfile.TemporaryDirectory(dir=output.parent) as folder:
        stage = Path(folder)
        rom = stage / output.name
        rom.write_bytes(image)
        if bases is not None:
            original, np = bases
            patches = []
            instructions = []
            for base, revision, suffix, expected in (
                (original, "Japan v1.0", "v1.0", tx.ips.ORIGINAL_SHA1),
                (np, "Japan Rev 1 (NP)", "rev1-np", tx.ips.BASE_SHA1),
            ):
                if hashlib.sha1(base).hexdigest() != expected:
                    raise ValueError(f"Wrong IPS input for {revision}")
                patch = stage / f"{output.stem}-from-japan-{suffix}.ips"
                data = make_ips(base, image)
                patch.write_bytes(data)
                patches.append(patch)
                instructions.append(
                    f"{revision}   CRC32 {zlib.crc32(base):08X}   SHA-1 {expected}\n"
                    f"  {patch.name}\n  IPS SHA-1 {hashlib.sha1(data).hexdigest()}\n")
            patch_list = "\n".join(instructions)
            notes = stage / "README.txt"
            notes.write_text(f"""FD2FSMB v2.48 English development build

{output.name} is ready to play locally. Keep the ROM private.

Apply exactly ONE patch to a clean, headerless 4,194,304-byte Japanese ROM.
Match its CRC32 below. IPS cannot detect the wrong revision.
Both patches include FD2FSMB v2.48 and the English translation.
The v1.0 patch also includes the revision changes. No separate upgrade is needed.

{patch_list}
Output  {len(image):,} bytes   CRC32 {zlib.crc32(image):08X}   SHA-1 {hashlib.sha1(image).hexdigest()}
""", encoding="utf-8")
            latest = output.parent / "latest-build"
            latest.mkdir(exist_ok=True)
            if latest.is_symlink():
                raise ValueError("Expected a regular latest-build directory")
            # Preserve the existing ROM path used by regression scripts.
            copy = stage / "latest.sfc"
            copy.write_bytes(image)
            copy.replace(latest / output.name)
            for artifact in [*patches, notes]:
                artifact.replace(latest / artifact.name)
        rom.replace(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dev", action="store_true", help="build the ROM and both verified IPS patches in build/latest-build/")
    parser.add_argument("--upgrade", type=Path, default=DEVELOPMENT.parent / "shirento1.1.ips",
                        help="v1.0 to NP upgrade IPS if a clean NP dump is unavailable")
    args = parser.parse_args()
    output = DEVELOPMENT if args.dev else OUTPUT
    image, offsets, splits, size = build(development=args.dev)
    write_build(output, image, bases=tx.japanese_bases(args.upgrade) if args.dev else None)
    if args.dev:
        print(f"Verified both IPS patches and local ROM in {output.parent / 'latest-build'}")
    print(f"{output}  {hashlib.sha1(image).hexdigest()}")
    print(f"{len(offsets)} IDs  {size} bytes  split IDs {splits}")
