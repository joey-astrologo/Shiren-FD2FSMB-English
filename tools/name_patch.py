"""Assemble the FD2FSMB name hooks against the verified v2.48 image."""
from pathlib import Path
import struct
import subprocess
import tempfile

BASE = 0x578000
SOURCE = Path(__file__).with_name("names.asm").resolve()
NAMES = ("Shijima", "Heiji", "Obito", "Tsubute", "Kazura", "Mugura", "Tsumuri",
         "Kanji", "Jirokichi", "Senzo", "Hanzaki", "Sabu", "Kanpachi", "Tage",
         "Yamake", "Shopkeep", "Saruyama", "Trainee 2", "Trainee 3", "Trainee 4",
         "Trainee 5", "Fei")


def assemble(image, encoder):
    # The native reset at $C6:7821 copies these four sets in descending
    # address order (MVP), including the count before each group's records.
    names, seeds = bytearray(), bytearray()
    cursor = 0x67AE6
    for board, count in enumerate((15, 1, 5, 1)):
        if image[cursor] != count:
            raise ValueError("Unexpected ranking seed count")
        cursor += 1
        for slot in range(count):
            index = len(names) // 16
            name = encoder.encode(NAMES[index] + "{end}")
            if len(name) > 16 or len(name) != len(NAMES[index])+1:
                raise ValueError(f"Ranking name {index} needs a single-byte spelling of at most 15 letters")
            names.extend(name.ljust(16, b"\xff"))
            prefix = name[:-1][:4].ljust(4, b"\x00")
            score = image[cursor+4:cursor+8]
            seeds.extend(struct.pack("<HH4s4sB", 801*board+40*slot,
                                     60*board+3*slot, prefix, score, 128+index))
            cursor += 40
    with tempfile.TemporaryDirectory(dir=SOURCE.parent.parent / "build") as tmp:
        folder = Path(tmp)
        (folder / "seeds.bin").write_bytes(seeds)
        (folder / "names.bin").write_bytes(names)
        (folder / "link").write_text("[objects]\nnames.o\n")
        subprocess.run(["wla-65816", "-o", "names.o", SOURCE], cwd=folder, check=True)
        subprocess.run(["wlalink", "link", "names.bin.out"], cwd=folder, check=True)
        code = (folder / "names.bin.out").read_bytes()
    vectors = struct.unpack_from("<8H", code)
    if vectors[0] != 0x8010 or any(a >= b for a, b in zip(vectors, vectors[1:])):
        raise ValueError("Invalid name hook vectors")
    return code[:vectors[-1]-0x8000], [struct.pack("<HB", addr, BASE >> 16)
                                      for addr in vectors[:-1]]


def install(image, rows, encoder, patch):
    code, (save, clear, read, reset, insert, render, shift) = assemble(image, encoder)
    patch(image, BASE, bytes(len(code)), code)
    for at in (0x49595, 0x495B6):  # rename, new game
        patch(image, at, b"\x04", b"\x06")
    for at, old, new in [
        (0x495A8, "2294e7c3", b"\x22"+save),
        (0x495C7, "2294e7c3", b"\x22"+save),
        (0x3E6FA, "2294e7c3", b"\x22"+clear),
        (0x4BD36, "2282e7c3", b"\x22"+read),
        (0x4BD4C, "04", b"\x06"),
        (0x67AE0, "8f587fb3", b"\x22"+reset),
        (0x6309E, "c01400f01e", b"\x5c"+insert+b"\xea"),
        (0x4BA7F, "2066bfa6d4", b"\x22"+render+b"\xea"),
        (0x6700E, "af52d67e", b"\x22"+shift),
        # Keep the record pointer for the ranking detail screen, just as
        # the list does. Both feed the same text command in ID 1271.
        (0x63683, "bf0760b38f14d67ebf0960b38f16d67e",
         bytes.fromhex("8a186907608f14d67e4c9336eaeaeaea")),
        (0x6652C, "e220a97e8504c220a914d68502", bytes.fromhex("af14d67e8502a9b3008504eaea")),
    ]:
        patch(image, at, bytes.fromhex(old), new)
    rows[449]["text"] = "Shiren{end}"
    for i, name in enumerate(NAMES, 1312):
        rows[i]["text"] = name + "{end}"
