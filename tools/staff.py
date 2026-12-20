"""Install the English staff roll for the native FD2FSMB ending."""
import struct

import opening

# File offsets in CPU bank D9. The 169 row pointers end with a FFFF word.
FONT = 0x196DCA
POINTERS = 0x198DCA
TABLE_END = POINTERS + 2*(169+1)
ROWS = 0x19C000
REFERENCE_END = 0x19CF7F


def quadrant(tile, x, y):
    """Expand one 4x4 quadrant of an SNES 2bpp tile to 8x8."""
    result = bytearray()
    for line in range(8*y, 8*y+8, 2):
        planes = bytearray()
        for value in tile[line:line+2]:
            nibble = value & 15 if x else value >> 4
            planes.append(sum(3 << (2*i) for i in range(4) if nibble & (1 << i)))
        result.extend(planes * 2)
    return result


def install(image, reference, patch):
    image[FONT:TABLE_END] = reference[FONT:TABLE_END]
    rows = bytearray(reference[ROWS:REFERENCE_END])

    # Even the English reference ends with 完. Keep its four-row height
    # and silver palette by doubling the credits font into unused slots.
    # The lower half of each nonblank letter is 16 tiles after its top.
    letters = (0x24, 0x42, 0x2F, 0, 0x06, 0x48, 0x2E)  # The End
    width = len(letters) * 2
    for y in range(4):
        struct.pack_into("<H", image, POINTERS+2*(155+y), (ROWS & 0xFFFF) + len(rows))
        rows.extend(struct.pack("<BH", (32-width)//2, width))
        for x in range(width):
            letter = letters[x//2]
            src = FONT + 16*(letter + (16 if letter and y >= 2 else 0))
            index = 0x180 + y*16 + x
            dst = FONT + 16*index
            image[dst:dst+16] = quadrant(reference[src:src+16], x%2, y%2)
            rows.extend(struct.pack("<H", 0x2C00 | index))
    if ROWS + len(rows) > opening.TILES:
        raise ValueError("Staff roll overlaps copyright graphics")
    patch(image, ROWS, b"\xff"*len(rows), rows)
