#!/usr/bin/env python3
"""Re-encode Japanese FD2FSMB v2.48 and require a byte-identical ROM."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import struct
import tempfile

import extract_text as tx

COUNT = 4096
TEXT = tx.TABLE + 2 * COUNT
BOUNDARY = 0x3F0000
TEXT_END = 0x3F6C0A  # exclusive end of the indexed Japanese payload
THRESHOLDS = 0x3F7000
OUTPUT = tx.ROOT / "build/fd2fsmb-v2.48-roundtrip.sfc"
COMMAND = re.compile(r"\{([a-z]+)(?::([0-9A-F]{2}(?:[0-9A-F]{2})?))?\}")
OPCODES = {name: code for code, name in tx.COMMANDS.items()}


class Encoder:
    def __init__(self, alphabet):
        self.alphabet = alphabet
        self.forms = tx.source_forms(alphabet)
        self.codes = {token: code for code, token in self.forms.items()}
        if len(self.forms) != len(self.codes):
            raise ValueError("Ambiguous source glyphs")

    def encode(self, text):
        if not isinstance(text, str) or not text.endswith("{end}"):
            raise ValueError("Expected text ending with {end}")
        data = bytearray()
        pos = 0
        while pos < len(text):
            end = text.find("}", pos) + 1 if text[pos] == "{" else pos + 1
            if not end:
                raise ValueError(f"Unclosed command at character {pos}")
            token = text[pos:end]
            if token in self.codes:
                data.extend(self.codes[token])
            else:
                match = COMMAND.fullmatch(token)
                if not match or match[1] not in OPCODES:
                    raise ValueError(f"Unknown token {token!r} at character {pos}")
                data.append(OPCODES[match[1]])
                data.extend(bytes.fromhex(match[2] or ""))
            pos = end
        # Verify boundaries after encoding. In particular, FA can consume the
        # next FF, and FC's argument count depends on its subcommand.
        data = bytes(data)
        parsed = tx.decode(data, 0, len(data), self.alphabet, extended=True, forms=self.forms)
        if parsed.end != len(data) or parsed.text != text:
            raise ValueError("Invalid command operands or premature {end}")
        return data


def read_source(path):
    with path.open(encoding="utf-8") as source:
        for number, line in enumerate(source, 1):
            try:
                yield json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path.name} line {number} invalid JSON") from exc


def pack(rows, encoder):
    """Compute pointers from encoded lengths, sharing only verified suffixes."""
    offsets = []
    payload = bytearray()
    shared = b""
    for i, row in enumerate(rows):
        if (not isinstance(row, dict) or type(row.get("id")) is not int
                or row["id"] != i or i >= COUNT):
            raise ValueError(f"Expected ordered IDs 0–4095, invalid row {i+1}")
        if row.keys() - {"id", "text", "gap", "overlap"}:
            raise ValueError(f"ID {i} unexpected fields, use japanese.jsonl")
        try:
            raw = encoder.encode(row.get("text"))
            overlap = row.get("overlap", 0)
            gap = row.get("gap", [])
            if type(overlap) is not int or not 0 <= overlap < len(raw):
                raise ValueError("Invalid overlap length")
            if not isinstance(gap, list) or (gap and overlap):
                raise ValueError("Invalid gap or simultaneous gap and overlap")
            if not raw.startswith(shared):
                raise ValueError(f"Shared bytes disagree with ID {i-1}")
            offsets.append(TEXT + len(payload))
            payload.extend(raw[:len(raw)-overlap])
            shared = raw[len(raw)-overlap:]
            for extra in gap:
                payload.extend(encoder.encode(extra))
            if TEXT + len(payload) > THRESHOLDS:
                raise ValueError("Text reaches the bank threshold table")
        except ValueError as exc:
            raise ValueError(f"ID {i} {exc}") from exc
    if len(offsets) != COUNT:
        raise ValueError(f"Expected {COUNT} entries, got {len(offsets)}")
    if shared:
        raise ValueError("Last ID has a dangling overlap")
    split = sum(offset < BOUNDARY for offset in offsets)
    pointers = b"".join(struct.pack("<H", offset & 0xFFFF) for offset in offsets)
    return pointers, bytes(payload), struct.pack("<HH", split, 0xFFFF)


def rebuild(baseline, rows, encoder):
    if hashlib.sha1(baseline).hexdigest() != tx.ips.PATCHED_SHA1:
        raise ValueError("Expected the verified Japanese v2.48 NP image")
    pointers, payload, thresholds = pack(rows, encoder)
    # Only the text regions are rebuilt. Preserve the bytes between the
    # final terminator and the threshold table, including unindexed data.
    if TEXT + len(payload) != TEXT_END:
        raise ValueError(f"Unexpected Japanese text end at file 0x{TEXT+len(payload):06X}")
    image = b"".join((baseline[:tx.TABLE], pointers, payload,
                      baseline[TEXT+len(payload):THRESHOLDS], thresholds,
                      baseline[THRESHOLDS+len(thresholds):]))
    if image != baseline:
        pos = next(i for i, (a, b) in enumerate(zip(image, baseline)) if a != b)
        raise ValueError(f"Mismatch at file 0x{pos:06X}, expected {baseline[pos]:02X}, got {image[pos]:02X}")
    return image


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, nargs="?", default=tx.OUT / "japanese.jsonl")
    args = parser.parse_args()
    try:
        image = rebuild(tx.ips.DEFAULT_ROM.read_bytes(), read_source(args.source), Encoder(tx.glyphs()))
        # Publish only a verified result. Never overwrite the input ROM.
        with tempfile.TemporaryDirectory(dir=OUTPUT.parent) as folder:
            temp = Path(folder) / OUTPUT.name
            temp.write_bytes(image)
            temp.replace(OUTPUT)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"Reinsertion failed: {exc}\n")
    print(f"PASS  {COUNT} pointers  {TEXT_END - TEXT:,} text bytes  bank FF starts at ID {tx.word(image, THRESHOLDS)}")
    print(f"PASS  {len(image):,} bytes identical  SHA-1 {hashlib.sha1(image).hexdigest()}")
    print(OUTPUT)


if __name__ == "__main__":
    main()
