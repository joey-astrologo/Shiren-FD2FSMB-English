"""Compose FD2FSMB's additional area cards using the English title lettering."""

# Title record -> record label text ID, left padding, word gap in pixels.
# Align common words with existing 24-pixel cells to share tile indices.
CARDS = {
    30: (3328, 4, 8), 31: (3329, 0, 8), 32: (3330, 0, 7),
    33: (3332, 0, 8), 34: (3331, 0, 6), 36: (3333, 2, 8),
    37: (3334, 0, 8), 38: (3335, 0, 8), 40: (3337, 2, 7),
    41: (3338, 0, 7), 42: (3339, 2, 8), 43: (3336, 0, 8),
    44: (3341, 0, 8), 45: (3342, 5, 8), 46: (3343, 0, 8),
    47: (3344, 5, 8), 48: (3345, 0, 8), 49: (3346, 2, 8),
    50: (3347, 0, 8), 51: (3348, 3, 7), 52: (3349, 0, 7),
    64: (3351, 0, 7), 65: (3352, 0, 7), 66: (3353, 0, 7),
    67: (3354, 0, 7), 68: (3355, 0, 8), 72: (3350, 0, 7),
    73: (3376, 0, 8), 96: (3356, 0, 8), 97: (3357, 0, 8),
    # Record 98 repeats the original scrambled symbol four times.
    99: (3377, 0, 7), 100: (3378, 0, 8),
}

# English reference title, first pixel column, exclusive end. Keep whole
# words where available to preserve their original letter spacing.
PARTS = {
    "Fei's": (25, 1, 43), "Cave": (28, 2, 41), "Road": (2, 151, 190),
    "Golden": (22, 2, 57), "Trial": (18, 2, 42),
    "Mine": (8, 67, 104), "Valley": (1, 2, 51), "Spirit": (11, 93, 146),
    "Stream": (3, 94, 155), "Forest": (13, 63, 122), "Gold": (22, 2, 36),
    "Cliff": (10, 2, 44), "Land": (21, 2, 40), "Food": (27, 127, 162),
    "City": (22, 69, 106),
    "Old": (2, 2, 27), "Inn": (1, 63, 91), "Scroll": (28, 143, 191),
    "Shrine": (27, 2, 50), "Final": (26, 56, 98), "G": (22, 2, 12),
    "C": (10, 2, 12), "D": (19, 101, 110), "F": (6, 74, 83),
    "L": (21, 2, 10), "M": (3, 3, 13), "N": (8, 2, 11),
    "P": (25, 55, 65), "R": (2, 151, 161), "S": (3, 94, 105),
    "T": (15, 2, 11), "a": (1, 12, 21), "c": (28, 155, 163),
    "d": (21, 32, 40), "e": (25, 11, 20), "f": (10, 25, 34),
    "g": (17, 24, 33), "h": (21, 94, 103), "i": (25, 22, 27),
    "k": (12, 41, 49), "l": (1, 23, 27), "m": (4, 23, 33),
    "n": (3, 34, 44), "o": (3, 14, 23), "p": (11, 105, 115),
    "r": (8, 45, 52), "s": (5, 89, 99), "t": (3, 45, 55),
    "u": (3, 24, 33), "v": (17, 87, 96), "y": (1, 42, 51),
}

# Additional glyphs. Each number is one scanline, most significant pixel first.
DRAWN = {
    "b": (9, 3, [384]*5 + [444, 510, 487, 451, 387, 387, 387, 390, 462, 508, 440]),
    "j": (6, 3, [3, 3, 0, 0, 0, 7, 7] + [3]*10 + [35, 54, 28]),
    "w": (12, 8, [3075, 3075, 3171, 1638, 1638, 1782, 948, 924, 924, 792, 792]),
    "A": (10, 3, [48, 120, 120, 108, 108, 204, 198, 198, 390, 510, 511, 387, 771, 771, 771, 771]),
    "E": (9, 3, [255, 511, 384, 384, 384, 384, 384, 508, 508, 384, 384, 384, 384, 384, 511, 510]),
    "H": (9, 3, [387, 387, 387, 387, 387, 387, 387, 511, 511, 387, 387, 387, 387, 387, 387, 387]),
    "K": (9, 3, [387, 390, 396, 408, 432, 480, 448, 480, 496, 440, 408, 396, 396, 390, 390, 387]),
    "U": (9, 3, [387]*12 + [198, 238, 124, 56]),
    "x": (8, 8, [195, 198, 108, 56, 24, 56, 60, 102, 102, 195, 195]),
    "1": (6, 3, [4, 12, 28, 60] + [12]*10 + [63, 63]),
    "0": (9, 3, [56, 124, 198, 198] + [387]*8 + [198, 198, 124, 56]),
    "-": (7, 11, [127, 127]),
    ".": (3, 16, [2, 7, 2]),
}


def lettering(reference, title_strips):
    font = {}
    for name, (title, start, end) in PARTS.items():
        strips = title_strips(reference, title)
        font[name] = [bytes((row >> (7-x%8)) & 1 for row in strips[x//8])
                      for x in range(start, end)]
    for char, (width, top, rows) in DRAWN.items():
        font[char] = [bytes(top) + bytes(row >> bit & 1 for row in rows) + bytes(24-top-len(rows))
                      for bit in reversed(range(width))]
    return font


def columns(font, text):
    if text in font:
        return font[text]
    result = []
    for char in text:
        if result:
            result.append(bytes(24))
        result.extend(font[char])
    return result


def pack(columns):
    """Pack each eight adjacent columns into one 24-byte vertical strip."""
    return [bytes(sum(bit << (7-j) for j, bit in enumerate(row))
                  for row in zip(*columns[i:i+8])) for i in range(0, len(columns), 8)]


def cards(reference, title_strips, records):
    font = lettering(reference, title_strips)
    # The builder switches pointer tables at record 64.
    for title, (index, pad, gap) in sorted(CARDS.items()):
        name = records[str(index)].removesuffix("{end}")
        ink = []
        for word in name.split():
            if ink:
                ink.extend([bytes(24)] * gap)
            ink.extend(columns(font, word))
        # Center the name together with the five columns for two digits
        # and a gap. The native renderer advances in 8-pixel steps.
        start = (256 + 40 - len(ink) - 2*pad + 8)//16
        pixels = [bytes(24)] * pad + ink
        pixels.extend([bytes(24)] * (-len(pixels) % 24))
        # Each generated record reserves the final two bytes for layout.
        if len(pixels) > 7*24 or start < 5 or start + len(pixels)//8 > 32:
            raise ValueError(f"Area card exceeds the tilemap: {name}")
        yield title, start, pack(pixels)
