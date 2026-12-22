"""Localize the parchment and correct the Valley Inn records in FD2FSMB v2.48."""
import hashlib

import area_titles

# File offsets. The first three graphics pointers at $F4:003C are
# palette, compressed characters and tilemap. Only change the second.
SOURCE = 0x34AC27
END = 0x34BC44
DEST = 0x19AA00  # unused space before the staff roll at $D9:C000
ORDINAL = 0x19A050

# Compressed tile boundaries from $C4:6DF4, first tile ID, count and
# position in the heading. Preserve the reused blank cell at x=112.
RUNS = (
    (0x34AC9C, 0x34ACAC, 9, 1, 96, -8),
    (0x34ACB3, 0x34ACC3, 11, 1, 120, -8),
    (0x34ACD4, 0x34ACF8, 14, 3, 144, -8),
    (0x34AD55, 0x34ADCC, 24, 6, 64, 0),
    (0x34ADD5, 0x34AE80, 31, 9, 120, 0),
    (0x34AED1, 0x34B01D, 46, 15, 64, 8),
    (0x34B072, 0x34B1AC, 67, 15, 64, 16),
    (0x34B1F1, 0x34B1FC, 89, 1, 0, 0),
    (0x34B238, 0x34B23D, 96, 1, 0, 0),
    (0x34B252, 0x34B276, 99, 4, 0, 0),
    (0x34B280, 0x34B293, 104, 2, 0, 0),
    (0x34B703, 0x34B714, 191, 1, 0, 0),
)
FLIPPED = {15, 33, 36, 39, 76, 79}


def heading(font):
    ink = set()
    for label, left, right in (("High", 77, 112), ("Scores", 120, 184)):
        columns = area_titles.columns(font, label)
        if left + len(columns) > right:
            raise ValueError("Scoreboard heading exceeds the available tiles")
        for x, column in enumerate(columns, left):
            ink.update((x, y) for y, pixel in enumerate(column) if pixel)
    return ink


# The five cells above the title contain the ends of brush strokes.
# Restore their paper grain. Nine later cells reuse parts of the old
# heading as compression references. Expand their original paper colors
# explicitly so the scrolling frames and lower edge stay identical.
# Each string holds one or more planes, eight bytes per plane.
PAPER = {
    9:   "fefe7e5bf777eedf",
    11:  "e288c0000181ae08 fdffbfffffffffff",
    14:  "8187779d7d77f7b7",
    15:  "fefe7e5bf777eedf",
    16:  "121b577672fbfb7b",
    89:  "a970000010c0cd64 fffffffffffffbbb",
    96:  "bfabf3fbcbaaa203",
    99:  "0040000460101010 ffffffffcfefe7e7",
    100: "6d2d6d7dff7f9d1d",
    101: "efdb9be5f7baab0c fffffffffffffeff",
    102: "e9e163e2eae8f0e0",
    104: "b0414430108080c0 effefbffffffffff",
    105: "0408020640040248 fffffffffffbfdff",
    191: "7abdbfbe5e1b3ebc 7efdfffe7e3f3ebc 8102000181c0c143",
}


def cell(ink, tile, left, top):
    """Encode an 8x8 4bpp cell using the original ink and paper palette."""
    if tile in PAPER:
        data = bytearray([255]*32)
        for bit, plane in enumerate(PAPER[tile].split()):
            at = (bit//2)*16 + bit%2
            data[at:at+16:2] = bytes.fromhex(plane)
        return data
    data = bytearray(32)
    for row in range(8):
        for col in range(8):
            x = left + (7-col if tile in FLIPPED else col)
            y = top + row
            # Alternate the two parchment shades behind the lettering.
            color = 14 + ((x * 13 + y * 19 + x*y * 7) % 17 < 8)
            if (x, y) in ink:
                color = 1
            elif (x-1, y-1) in ink:
                color = 3
            for bit in range(4):
                if color & (1 << bit):
                    data[row*2 + (bit//2)*16 + bit%2] |= 128 >> col
    return data


def install_clear_records(image, patch):
    # The sign tests the high word of the best score twice. Read the
    # low word at $B5:7E54 on the second test before declaring it empty.
    patch(image, 0x46226A, bytes.fromhex("af 56 7e b5"), bytes.fromhex("af 54 7e b5"))

    # Use the same dungeon ID as the ranking sorter at $C6:3014.
    # Fei's ending and Impasse Valley share route $0A at $7E:D62B,
    # but their ranking IDs at $7E:D62C are 4 and 1 respectively.
    patch(image, 0x49BE1B, bytes.fromhex("af 2b d6 7e"), bytes.fromhex("af 2c d6 7e"))

    # CMP compares the saved time against the incoming clear. At hours
    # and minutes, BCC returns for a better saved time, BNE saves a new
    # best, and equality continues to the next unit. Keep the original
    # seconds comparison, three-byte writer and PLP/PLX/RTL exit.
    for at in (0x49BE2F, 0x49BE3C):
        done, save = 0x49BE66, 0x49BE4E
        patch(image, at, bytes.fromhex("b0 03 28 fa 6b"),
              bytes((0x90, done-(at+2), 0xD0, save-(at+4), 0xEA)))


def install(image, reference, title_strips, patch):
    install_clear_records(image, patch)
    digest = hashlib.sha256(image[SOURCE:END]).hexdigest()
    if digest != "953054839ede111ebddfd71554973c99e5c72f66e924019509035a6872dd0a7d":
        raise ValueError("Unexpected scoreboard graphics")
    ink = heading(area_titles.lettering(reference, title_strips))
    stream = bytearray()
    cursor = SOURCE
    for start, end, first, count, left, top in RUNS:
        stream.extend(image[cursor:start])
        for i in range(count):
            # All eight rows overridden. Unlike literal command 20,
            # command 09 advances the loader's 128-tile transfer counter.
            stream.extend((9, 0, 255))
            pixels = cell(ink, first+i, left+8*i, top)
            for j in range(0, 16, 2):
                stream.extend(pixels[j:j+2])
                stream.extend(pixels[16+j:18+j])
        cursor = end
    stream.extend(image[cursor:END])
    if DEST + len(stream) > 0x19C000:
        raise ValueError("Scoreboard overlaps the staff roll")
    patch(image, DEST, b"\xff"*len(stream), stream)
    patch(image, 0x34003F, bytes.fromhex("27 ac f4"), (0xC00000 + DEST).to_bytes(3, "little"))

    # The rank suffix is a separate 16x14 numeral glyph. A period keeps
    # the fixed score column and the same red highlight for the player.
    patch(image, ORDINAL+2, bytes.fromhex("e03060386c38fe30f0778063bc61ced19c9338337030e431fe37ff11"),
          bytes(24) + bytes.fromhex("00300030"))
