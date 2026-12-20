"""Install the local English opening artwork using the v2.48 graphics loaders."""

# File offsets. Leave D9:C000-CFFF available for the credits.
TILES = 0x19D000
MAP = 0x19E000
DESCRIPTOR = 0x3401D7


def attribute_runs(values, *, flips=False):
    """Encode one sparse 32x32 attribute plane for C4:7C8C or C4:7D9A."""
    stream = bytearray()
    i = 0
    while i < len(values):
        value = values[i]
        end = i + 1
        while end < len(values) and values[end] == value:
            end += 1
        size = end - i
        if value == 0:
            size = min(size, 256)
            if size >= 64:
                stream.append(0x3F)
            stream.append(size-1)
        else:
            bits = value >> 3 if flips else value
            if size == 1:
                # A single literal must also skip a following zero.
                if end == len(values) or values[end]:
                    raise ValueError("Unsupported isolated tile attribute")
                stream.append(0x60 | bits)
                size = 2
            else:
                limit = 9 if flips else 5
                # Avoid leaving one cell at the end of a long run.
                size = limit-1 if size == limit+1 else min(size, limit)
                stream.append(0x80 | bits | (size-2))
        i += size
    return stream


def copyright_screen(reference):
    # The English DMA writes to WRAM $7F:7D00. The game's tilemap
    # planes start at $7F:7DC1 (attributes) and $7F:85C1 (indices).
    start = 0x3A9B40 + 0xC1
    attr = reference[start:start+1024]
    indices = reference[start+0x800:start+0xC00]
    if len(indices) != 1024 or max(indices) >= 106 or any(v & 0x23 for v in attr):
        raise ValueError("Unexpected copyright tilemap")

    # C4:6D6D skips a 27-byte dictionary and supplies blank tile zero.
    # Use literal 4bpp tiles (20) and an end command (00).
    tiles = bytearray(27)
    for i in range(1, max(indices)+1):
        at = 0x3A8E00 + i*32
        tiles.append(0x20)
        tiles.extend(reference[at:at+32])
    tiles.append(0)

    # C4:7A84 flag 0E selects literal low bytes and compressed attribute
    # planes. Four runs of 256 zeroes supply the high tile bits. Compress
    # the attributes to keep the transfer on the original boot frame.
    tilemap = bytearray([0x0E]) + indices + bytes.fromhex("3F FF")*4
    palette = [v & 0x1C for v in attr]
    delta = [v ^ (palette[i-32] if i >= 32 else 0) for i, v in enumerate(palette)]
    tilemap.extend(attribute_runs(delta))
    tilemap.extend(attribute_runs([v & 0xC0 for v in attr], flips=True))
    return tiles, tilemap


def install(image, reference, patch):
    # Copy only the opening art, logo sprites, eight line pointers and
    # their placement lists. The hack keeps its movie code and timing.
    for lo, hi in ((0x190546, 0x194506), (0x194546, 0x196546),
                   (0x46989, 0x46A11), (0x46AF3, 0x46B03)):
        image[lo:hi] = reference[lo:hi]
    patch(image, 0x4C600, b"\xff"*0x160, reference[0x4C600:0x4C760])
    # The fourth Japanese card overlays furigana at C4:4C3D. Skip that
    # call like the English reference or part of a glyph appears above "are".
    patch(image, 0x44B61, b"\xd0\x06", b"\x80\x06")
    tiles, tilemap = copyright_screen(reference)
    for offset, data in ((TILES, tiles), (MAP, tilemap)):
        if len(data) > 0x1000:
            raise ValueError("Copyright graphics exceed reserved space")
        patch(image, offset, b"\xff"*len(data), data)
    pointers = b"".join((0xC00000 + offset).to_bytes(3, "little") for offset in (TILES, MAP))
    patch(image, DESCRIPTOR, bytes.fromhex("7c 55 fa f1 5a fa"), pointers)
