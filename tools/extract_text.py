#!/usr/bin/env python3
"""Extract the Japanese FD2FSMB text table and compare it with both Japanese releases."""
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass, replace
import hashlib
import json
from pathlib import Path
import re
import subprocess
import unicodedata

from feasibility import apply_ips as ips

ROOT = Path(ips.ROOT)
OUT = ROOT / "build/text"
TABLE = 0x3E0000
EN_SHA1 = "44bcf5f7a3373a472b33979fef975e84700b9e10"
EN_REV = "332fcab25d0196866d8fc4b52cabadabdcc769b1"
COMMANDS = {
    0xF5: "call", 0xF6: "break", 0xF7: "clear", 0xF8: "next",
    0xF9: "numvar", 0xFA: "event", 0xFB: "strvar", 0xFC: "fn",
    0xFD: "sound", 0xFE: "line", 0xFF: "end",
}


def glyphs():
    paths = [p for p in (ROOT / "build/notes-utf8").glob("*/*.txt")
             if unicodedata.normalize("NFC", p.parent.name) == "パッチ"
             and unicodedata.normalize("NFC", p.name) == "文字コード.txt"]
    if len(paths) != 1:
        raise ValueError("Run tools/feasibility/decode_notes.py to prepare the character table")
    table = {}
    for line in paths[0].read_text(encoding="utf-8").splitlines():
        match = re.fullmatch(r"(00|F[0-4]) ([0-9A-F]{2})( 04)? (.+)", line)
        if not match:
            continue
        prefix, low, high, label = match.groups()
        index = (int(prefix, 16) & 15) * 256 + int(low, 16)
        if index in table or bool(high) != (prefix == "F4"):
            raise ValueError(f"Unexpected character row {line!r}")
        # Keep the ideographic space at index 0. Descriptions name icons.
        value = label.split("(")[0].rstrip(" ")
        table[index] = value if len(value) == 1 else f"{{icon:{index:04X}:{value}}}"
    if set(table) != set(range(0x47A)):
        raise ValueError("Expected character indices 0000 through 0479")
    # Verified against the v2.48 font bitmaps at file 0x1C79D8, indexed
    # by the offset and size tables at file 0x4D0000 and 0x4D0A00.
    table.update({0x285: "睡", 0x35C: "冶", 0x407: "窯", 0x40A: "貨", 0xB6: "ー"})
    return table


def word(data, pos):
    return int.from_bytes(data[pos:pos + 2], "little")


def source_forms(alphabet):
    """Give every valid glyph encoding a unique UTF-8 spelling."""
    forms = {}
    seen = set()
    for index, glyph in sorted(alphabet.items()):
        # Prefer the shortest encoding, then the lowest glyph index.
        codes = []
        if index < 0xF0:
            codes.append(bytes([index]))
        if index < 0x400:
            codes.append(bytes([0xF0 + (index >> 8), index & 255]))
        codes.append(b"\xf4" + index.to_bytes(2, "little"))
        for code in codes:
            if glyph in seen:
                label = "" if glyph.startswith("{icon:") else ":" + glyph
                forms[code] = "{glyph:" + code.hex().upper() + label + "}"
            else:
                forms[code] = glyph
                seen.add(glyph)
    return forms


def addresses(rom, count, split):
    # The operand of CMP.L at CPU $C4:B9AD points to the threshold table.
    limit = 0x3F0000 + word(rom, 0x4B9AE)
    if (rom[0x4B9AD] != 0xDF or rom[0x4B9B0] != 0xFF
            or word(rom, limit) != split or word(rom, limit + 2) != 0xFFFF
            or word(rom, TABLE) != 2 * count):
        raise ValueError("Unexpected text table or bank threshold")
    offsets = [TABLE + (0x10000 if i >= split else 0) + word(rom, TABLE + 2*i)
               for i in range(count)]
    if offsets != sorted(set(offsets)) or offsets[-1] >= limit:
        raise ValueError("Unexpected pointer order or range")
    return offsets, limit


@dataclass(frozen=True)
class Entry:
    start: int
    raw: bytes
    text: str
    has_words: bool
    gap: bytes = b""
    overlap: int = 0

    @property
    def end(self):
        return self.start + len(self.raw)

    def record(self, i):
        return dict(id=i, file_offset=f"0x{self.start:06X}", length=len(self.raw),
                    text=self.text, hex=self.raw.hex().upper(), overlap=self.overlap,
                    gap_hex=self.gap.hex().upper())


def decode(data, start, limit, alphabet, *, extended=False, forms=None):
    """Walk commands up to a standalone FF, even across another pointer or bank."""
    pos = start
    text = []
    has_words = False
    while pos < limit:
        code = data[pos]
        size = 1
        if 0xF0 <= code <= 0xF3 or code in (0xF9, 0xFA, 0xFB, 0xFC):
            size = 2
        if code in (0xF4, 0xF5, 0xFD) or (code == 0xFC and data[pos+1:pos+2] in (b"\0", b"\x7f")):
            size = 3
        # FD2FSMB's handler at CPU $4E:2000 tests the full little-endian word.
        if code == 0xFA and extended and word(data, pos+1) >= 0xFFC0:
            size = 3
        if pos + size > limit:
            raise ValueError(f"Truncated token at file 0x{pos:06X}")
        if code < 0xF5:
            if code < 0xF0:
                index = code
            elif code == 0xF4:
                index = word(data, pos+1)
            else:
                index = (code & 3) * 256 + data[pos+1]
            if index not in alphabet:
                raise ValueError(f"Unknown glyph {index:04X} at file 0x{pos:06X}")
            glyph = alphabet[index]
            text.append(glyph if forms is None else forms[bytes(data[pos:pos+size])])
            if index and not glyph.startswith("{icon:"):
                has_words = True
        else:
            args = data[pos+1:pos+size].hex().upper()
            text.append("{" + COMMANDS[code] + (":" + args if args else "") + "}")
        pos += size
        if code == 0xFF:
            return Entry(start, data[start:pos], "".join(text), has_words)
    raise ValueError(f"Unterminated text starting at file 0x{start:06X}")


def extract(rom, alphabet, count, split, *, extended=False):
    offsets, limit = addresses(rom, count, split)
    entries = []
    for i, start in enumerate(offsets):
        item = decode(rom, start, limit, alphabet, extended=extended)
        # Only after decoding, compare with the following pointer. The final
        # entry ends at its own terminator, before other data in the bank.
        following = offsets[i+1] if i+1 < count else item.end
        entries.append(replace(item, gap=rom[item.end:following],
                               overlap=max(0, item.end - following)))
    return entries


def find_rom(sha):
    for path in sorted((ROOT / "roms").iterdir()):
        if not path.is_file() or path.stat().st_size != 4194304:
            continue
        data = path.read_bytes()
        if hashlib.sha1(data).hexdigest() == sha:
            return data
    return None


def japanese_bases(upgrade):
    """Return both clean IPS inputs, deriving NP in memory when necessary."""
    original = find_rom(ips.ORIGINAL_SHA1)
    if original is None:
        raise ValueError("Need a headerless Japanese v1.0 ROM in roms/ (CRC32 AF5703EE)")
    np = find_rom(ips.BASE_SHA1)
    if np is None:
        if not upgrade.is_file():
            raise ValueError(f"Need clean Japan Rev 1 (NP) or {upgrade}")
        patch = upgrade.read_bytes()
        if hashlib.sha1(patch).hexdigest() != ips.UPGRADE_SHA1:
            raise ValueError("Unexpected v1.0 to NP upgrade")
        np = bytes(ips.apply_ips(patch, original)[0])
    if hashlib.sha1(np).hexdigest() != ips.BASE_SHA1:
        raise ValueError("Wrong NP revision")
    return original, np


def japanese(upgrade):
    original, np = japanese_bases(upgrade)
    hack = ips.DEFAULT_ROM.read_bytes()
    if hashlib.sha1(hack).hexdigest() != ips.PATCHED_SHA1:
        raise ValueError("Rebuild the Japanese baseline with tools/feasibility/apply_ips.py")
    return original, np, hack


def english_reference():
    """Read the pinned local English source without checking out its branch."""
    repo = ROOT.parent / "Shiren/shiren-revamp-fixes"
    rom = find_rom(EN_SHA1)
    if rom is None or not repo.is_dir():
        return {}

    def source(path):
        return subprocess.check_output(["git", "-C", repo, "show", f"{EN_REV}:{path}"],
                                       encoding="utf-8")

    # The file defines Latin overrides first, then the original Japanese map.
    alphabet = {}
    for line in source("data/mainFontMap.tbl").splitlines():
        if match := re.fullmatch(r"([0-9a-fA-F]{2}|f[0-3][0-9a-f]{2})=(.+)", line):
            alphabet.setdefault(int(match[1], 16) & 0x3FF, match[2])
    script = source("text.asm")
    labels = re.findall(r"(?m)^[ \t]*\.dw[ \t]+(\w+)", script)[:2381]
    locations = {}
    for path in re.findall(r'\.include "(text/[^"]+\.asm)"', script):
        for n, line in enumerate(source(path).splitlines(), 1):
            # Text2275 has its colon inside the comment.
            if match := re.match(r"^(\w+)(?:\s*:|\s+;)", line):
                locations[match[1]] = f"{path}:{n}"
    if len(labels) != 2381 or any(label not in locations for label in labels):
        raise ValueError("Could not match English text labels to source")
    entries = extract(rom, alphabet, 2381, 1880)
    # The English branch appended its own ID 2380. It has no corresponding
    # v1.0 ID. Its 1879 has FF padding before a continuation at $FF:0000.
    result = {}
    for i, entry in enumerate(entries[:2380]):
        if entry.overlap or entry.gap:
            if i != 1879 or entry.end != 0x3EFFFE or entry.gap[:2] != b"\xff\xff":
                raise ValueError(f"Unexpected English text layout at ID {i}")
            continuation = decode(rom, 0x3F0000, entries[1880].start, alphabet)
            if continuation.end != entries[1880].start:
                raise ValueError("Unexpected English bank continuation")
            text = entry.text + "{bank-gap}" + continuation.text
        else:
            text = entry.text
        result[i] = (labels[i], locations[labels[i]], text)
    return result


def compare(hack, base):
    by_raw = defaultdict(list)
    for i, item in enumerate(base):
        by_raw[item.raw].append(i)
    for i, item in enumerate(hack):
        matches = by_raw.get(item.raw, [])
        status = "added" if i >= len(base) else "same" if i in matches else "edited"
        yield status, matches


def layout_notes(entries):
    notes = defaultdict(list)
    for i, entry in enumerate(entries):
        if entry.overlap:
            unit = "byte" if entry.overlap == 1 else "bytes"
            notes[i].append(f"shares {entry.overlap} {unit} with next ID")
            notes[i+1].append("starts inside previous ID")
        if entry.gap:
            unit = "byte" if len(entry.gap) == 1 else "bytes"
            notes[i].append(f"{len(entry.gap)} {unit} after end")
        if entry.start < 0x3F0000 < entry.end:
            notes[i].append("crosses FE to FF")
    return notes


def reference_warnings(japanese, english):
    if not re.sub(r"\{[^}]+\}", "", english).strip():
        yield "no literal English text"
    commands = r"\{(?:strvar|numvar|event|call|sound):[^}]+\}"
    if re.findall(commands, japanese) != re.findall(commands, english):
        yield "variable, call or sound sequence differs"
    if japanese.endswith("{line}{end}") and not english.endswith("{line}{end}"):
        yield "different final line break"


def worklist(hack, original, np, english):
    notes = layout_notes(hack)
    first = {}
    for i, (entry, (vs_orig, matches), (vs_np, _)) in enumerate(
            zip(hack, compare(hack, original), compare(hack, np), strict=True)):
        # Keep every ID. A duplicate may be used in a different game context.
        first_id = first.setdefault(entry.raw, i)
        ref = i if i < len(original) else None
        if vs_orig == "same":
            action = "reuse candidate"
        elif matches:
            action = "check match"
            ref = matches[0] if len(matches) == 1 else None
        else:
            action = "translate" if vs_orig == "added" else "revise"
        if not entry.has_words:
            action = "placeholder" if entry.raw in (b"\xff", b"\xfe\xff") else "controls/icons"
        if notes[i]:
            action = "layout review"
        if ref == 1879:
            notes[i].append("English 1879 has a bank gap")
            action = "layout review"
        if "{icon:046A:" in entry.text:
            notes[i].append("author marks glyph 046A as garbled")
            action = "glyph review"
        label, location, reference = english.get(ref, ("", "", ""))
        if action == "reuse candidate" and reference:
            warnings = list(reference_warnings(entry.text, reference))
            if warnings:
                notes[i].extend(warnings)
                action = "reference review"
        yield dict(id=i, action=action, vs_np=vs_np, vs_v10=vs_orig,
                   japanese=entry.text, english_reference=reference,
                   english_id=ref if label else "", english_label=label, source=location,
                   original=original[i].text if i < len(original) else "",
                   np=np[i].text if i < len(np) else "",
                   matching_v10_ids=",".join(map(str, matches)),
                   duplicate_of=first_id if first_id != i else "",
                   file_offset=f"0x{entry.start:06X}", length=len(entry.raw),
                   notes=" | ".join(notes[i]))


def write_tsv(path, rows, fields=None):
    with path.open("w", encoding="utf-8", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=fields or rows[0].keys(),
                                delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def japanese_source(entries, alphabet):
    """Produce source with no stored pointers, string lengths or byte dumps."""
    forms = source_forms(alphabet)
    rows, gaps = [], []
    for i, entry in enumerate(entries):
        item = decode(entry.raw, 0, len(entry.raw), alphabet, extended=True, forms=forms)
        row = dict(id=i, text=item.text)
        if entry.overlap:
            row["overlap"] = entry.overlap
        if entry.gap:
            row["gap"] = []
            pos = 0
            while pos < len(entry.gap):
                extra = decode(entry.gap, pos, len(entry.gap), alphabet, extended=True, forms=forms)
                row["gap"].append(extra.text)
                gaps.append(dict(after_id=i, file_offset=f"0x{entry.end+pos:06X}", text=extra.text))
                pos = extra.end
        rows.append(row)
    return rows, gaps


def generate(upgrade, use_english=True):
    alphabet = glyphs()
    original, np, hack = japanese(upgrade)
    v10 = extract(original, alphabet, 2380, 2275)
    rev1 = extract(np, alphabet, 2380, 2275)
    fd = extract(hack, alphabet, 4096, 2223, extended=True)
    english = english_reference() if use_english else {}
    rows = list(worklist(fd, v10, rev1, english))
    queue = [r for r in rows if r["action"] not in ("reuse candidate", "placeholder", "controls/icons")]
    OUT.mkdir(parents=True, exist_ok=True)
    source, gaps = japanese_source(fd, alphabet)
    with (OUT / "japanese.jsonl").open("w", encoding="utf-8") as output:
        for item in source:
            print(json.dumps(item, ensure_ascii=False), file=output)
    print(OUT)
    for key, entries in (("original", v10), ("np", rev1), ("fd2fsmb", fd)):
        with (OUT / f"{key}.jsonl").open("w", encoding="utf-8") as output:
            for i, item in enumerate(entries):
                print(json.dumps(item.record(i), ensure_ascii=False), file=output)
        distinct = {item.raw for item in entries}
        print(f"{key}  {len(entries)} IDs  {len(distinct)} distinct strings  {sum(map(len, distinct))} bytes")
    write_tsv(OUT / "worklist.tsv", rows)
    write_tsv(OUT / "review.tsv", queue)
    write_tsv(OUT / "gaps.tsv", gaps)
    refs = [dict(id=i, label=label, source=location, text=text)
            for i, (label, location, text) in english.items()]
    write_tsv(OUT / "english.tsv", refs, fields=("id", "label", "source", "text"))
    print("English reference IDs", len(english))
    for key in ("vs_np", "vs_v10", "action"):
        print(key, dict(Counter(row[key] for row in rows)))
    print("Review queue", len(queue))
    print("No exact v1.0 match", sum(not r["matching_v10_ids"] for r in rows))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--upgrade", type=Path, default=ROOT / "build/shirento1.1.ips")
    parser.add_argument("--no-english", action="store_true", help="omit local English comparisons")
    args = parser.parse_args()
    try:
        generate(args.upgrade, not args.no_english)
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"Extraction failed: {exc}\n")
