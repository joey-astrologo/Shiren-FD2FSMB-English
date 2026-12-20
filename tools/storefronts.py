"""Pictograms for town storefront curtains, SNES 4bpp."""
import hashlib

# The four 8x8 cells are two horizontal pairs in the shared atlas.
# Each pair is addressed by its first tile ID, not its position in VRAM.
BASE = 0x2014EC  # ROM file offset, tile 1 starts at 0x20150C
PAIRS = {
    "warehouse": (0x6E8, 0x6EB),  # chest
    "inn":       (0x6CD, 0x6D6),  # bed
    "tavern":    (0x98F, 0x993),  # tankard
    "ranking":   (0x6CF, 0x6D8),  # trophy
    "cart":      (0x7EB, 0x7F7),
    "smith":     (0x9A8, 0x9AA),
    "shop":      (0x9AC, 0x9AE),  # Gitan bag
    "meal":      (0x182, 0x18A),
    "depot":     (0x190, 0x196),  # deposit arrow
    "pottery":   (0x1A5, 0x1AA),
}

# Twelve pixels square, centered inside the original circle. The light and
# shaded ink use the same two palette entries as the original brushstrokes.
ICONS = {
    "warehouse": (
        "............",
        "..########..",
        ".##......##.",
        "##........##",
        "############",
        "#...####...#",
        "#...#..#...#",
        "#...####...#",
        "#..........#",
        "##........##",
        ".##########.",
        "............",
    ),
    "inn": (
        "............",
        "............",
        "#...........",
        "#.##........",
        "#.##.######.",
        "#....#######",
        "############",
        "############",
        "#..........#",
        "#..........#",
        "............",
        "............",
    ),
    "tavern": (
        "...##.##....",
        ".########...",
        "##.##..###..",
        ".#########..",
        ".#......###.",
        ".#.#..#.#.##",
        ".#.#..#.#..#",
        ".#.#..#.#.##",
        ".#......###.",
        ".#......#...",
        ".########...",
        "..######....",
    ),
    "ranking": (
        "..########..",
        "############",
        "#.########.#",
        "#.########.#",
        ".##.####.##.",
        "...######...",
        "....####....",
        ".....##.....",
        ".....##.....",
        "....####....",
        "...######...",
        "..########..",
    ),
    "cart": (
        "............",
        "..........##",
        ".........##.",
        "##########..",
        ".#.#..#.#...",
        ".#.#..#.#...",
        "..######....",
        "....##......",
        "...####.....",
        "..##..##....",
        "..##..##....",
        "...####.....",
    ),
    "smith": (
        "..........##",
        ".........###",
        "........###.",
        ".......###..",
        "......###...",
        ".....###....",
        "..#.###.....",
        "..####......",
        "...###......",
        "..##.##.....",
        "###.........",
        "##..........",
    ),
    "shop": (
        "...##..##...",
        "....####....",
        "...######...",
        "..########..",
        ".###....###.",
        ".##..######.",
        "###.##..####",
        "###.###.####",
        "###..##.####",
        ".###....###.",
        ".##########.",
        "...######...",
    ),
    "meal": (
        "...#...#....",
        "....#...#...",
        "....#...#...",
        "...#...#....",
        "............",
        "############",
        ".#........#.",
        ".##......##.",
        "..##....##..",
        "...######...",
        "....####....",
        "...######...",
    ),
    "depot": (
        ".....##.....",
        ".....##.....",
        ".....##.....",
        "..#..##..#..",
        "..########..",
        "...######...",
        "....####....",
        "#....##....#",
        "#..........#",
        "##........##",
        ".##########.",
        "............",
    ),
    "pottery": (
        "...######...",
        "....#..#....",
        "....#..#....",
        "..##....##..",
        ".##......##.",
        ".##########.",
        ".#........#.",
        ".##########.",
        ".##......##.",
        "..#......#..",
        "...#....#...",
        "...######...",
    ),
}

# Restore the folds behind the ink. Preserve the ring at all four corners.
CLOTH = (
    "EECCCCCBBBBBBC77", "ECBCCCCBBBBBBCD7", "CBBBCCCBBBAABCDC", "BBBBBBBBBAAABCDB",
    "BBBBBBBBAAABCDCB", "BBBBBBAAAAABCCBA", "BBBBBAAAAABCDCBA", "ABBBBAAAABBCCBAA",
    "ABBAAAAAABCCBBAA", "ABAAABBBBCDCBBAA", "AAAABBBCCDCBBAAA", "AABBBCCCCCCBAAAB",
    "ABBCCCCCCCBBAAAB", "FBCDDDDCCBBAAABB", "FFCDDDCCBBAABBEE", "BEECCCCBBBABFEFB",
)


def offsets(name):
    return [BASE + 32*tile for tile in PAIRS[name]]


def graphic(name):
    icon = ICONS[name]
    if len(icon) != 12 or any(len(row) != 12 or set(row) - set(".#") for row in icon):
        raise ValueError(f"Bad curtain icon {name}")
    tiles = bytearray(128)
    for y, row in enumerate(CLOTH):
        for x, pixel in enumerate(row):
            color = int(pixel, 16)
            if 2 <= y < 14 and 2 <= x < 14 and icon[y-2][x-2] == "#":
                color = 7
            elif 3 <= y < 15 and 2 <= x < 14 and icon[y-3][x-2] == "#":
                color = 14
            tile = (y//8)*2 + x//8
            for bit in range(4):
                if color & (1 << bit):
                    tiles[tile*32 + (y%8)*2 + (bit//2)*16 + bit%2] |= 0x80 >> (x%8)
    return tiles


def install(image):
    original = b"".join(image[p:p+64] for name in PAIRS for p in offsets(name))
    if hashlib.sha256(original).hexdigest() != "3f8270b3e5048431a1d4233676c749a03a810d01e967f88f580524349dc3415a":
        raise ValueError("Unexpected FD2FSMB curtain tiles")
    for name in PAIRS:
        data = graphic(name)
        upper, lower = offsets(name)
        image[upper:upper+64] = data[:64]
        image[lower:lower+64] = data[64:]
