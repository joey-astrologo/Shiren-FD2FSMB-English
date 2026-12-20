"""Lay out FD2FSMB's plain inventory names and description bodies."""
import csv
import json
from pathlib import Path
import re

SOURCE = Path(__file__).resolve().parents[1] / "text/items.tsv"
SEALS = SOURCE.with_name("seals.json")
SPELLS = SOURCE.with_name("spells.tsv")


def install_spells(image, patch):
    """Retain the six-byte v2.48 item format and its original dispatch paths."""
    # Both Haven checks still reference the old table. Use the same ID as
    # the main resolver. Both Time Bomb checks already use the new table.
    for at in (0x3080B, 0x30866):
        patch(image, at, bytes.fromhex("a2 cc 04"), bytes.fromhex("a2 5a 0a"))
    # CPU $C4:C0E0 is only called for Blank Scroll comparisons. Replace
    # the kana conversion on both operands. CMP #$2E / BCC / CMP #$48 /
    # BCS / SEC / SBC #$1A folds a-z to A-Z in the single-byte font.
    # Keep the original exact comparison through the $FF sentinels.
    for at in (0x4C114, 0x4C12E):
        patch(image, at, bytes.fromhex("c914900cc965b008c91790011a186951"),
              bytes.fromhex("c92e900cc948b00838e91a") + b"\xea"*5)
    # An embedded zero must fail. The kana space branch advanced the
    # target without advancing the input.
    patch(image, 0x4C112, bytes.fromhex("f02f"), bytes.fromhex("f040"))


def spells(rows, changes, widths):
    # CPU $C3:091F returns $56 + (text ID - 2624). After that loop,
    # IDs 2662-2666 are alternate spellings for Monster House ($65).
    seen = set()
    with SPELLS.open(encoding="utf-8", newline="") as f:
        for record in csv.DictReader(f, delimiter="\t"):
            item = int(record["id"])
            index = 2624 + item - 850
            if (item == 868 or not 850 <= item <= 885 or index in changes
                    or changes[item] != record["name"] + "{end}"):
                raise ValueError(f"Unexpected Blank Scroll effect {item}")
            names = record["spell"].split()
            if len(names) != (6 if item == 865 else 1):
                raise ValueError(f"Unexpected alias count for {item}")
            for j, name in enumerate(names):
                key = index if not j else 2661+j
                if (not re.fullmatch("[A-Za-z]{1,6}", name) or name.lower() in seen
                        or "{" in rows[key]["text"].removesuffix("{end}")):
                    raise ValueError(f"Invalid spell {name!r} at ID {key}")
                seen.add(name.lower())
                changes[key] = name + "{end}"
            body = changes[item+595].removesuffix("{end}")
            hint = "Scribe: " + names[0]
            if body.count("{line}") >= 2 or sum(widths[c] for c in hint) > 210:
                raise ValueError(f"No space for the spell on item {item}")
            changes[item+595] = body + "{line}" + hint + "{end}"
    if len(seen) != 40:
        raise ValueError("Incomplete Blank Scroll spell list")


def wrap(text, widths, limit=210):
    """Fit words to the 224-pixel Info body, leaving room for glyph overhang."""
    lines = []
    for word in text.split(" "):
        if not word or sum(widths[c] for c in word) > limit:
            raise ValueError(f"Invalid or oversized word {word!r}")
        if not lines or sum(widths[c] for c in lines[-1]+" "+word) > limit:
            lines.append(word)
        else:
            lines[-1] += " " + word
    if len(lines) > 3:
        raise ValueError(f"Too many lines in {text}")
    return "{line}".join(lines) + "{end}"


def translations(rows, english, widths):
    # Only the active description slots contain prose. The other eleven
    # strings are line breaks even in v2.48. Preserve those byte-for-byte.
    changes = {}
    with SOURCE.open(encoding="utf-8", newline="") as f:
        for record in csv.DictReader(f, delimiter="\t"):
            index = int(record["id"])
            name = record["name"]
            if not 764 <= index <= 993 or index in changes or None in record:
                raise ValueError(f"Bad item row {index}")
            changes[index] = name + "{end}"
            changes[index+595] = wrap(record["description"], widths)
    for index in range(764, 994):
        desc = rows[index+595]["text"]
        if desc == "{line}{end}":
            if index in changes:
                raise ValueError(f"Reserved description slot {index+595}")
            changes[index] = f"New Item {index-764:02X}" + "{end}"
        elif index not in changes:
            raise ValueError(f"No translation for item {index}")
    # Unidentified appearances retain their v1.0 indices.
    for index in range(995, 1148):
        name = english[index].text.removesuffix("{end}")
        name = name.replace(" herb", " Herb").replace("Thormaline", "Tourmaline")
        name = name.replace("Starshaped", "Star-shaped").replace("Eggshaped", "Egg-shaped")
        if sum(widths[c] for c in name) > 128:
            name = name.replace(" Picture ", " Pic. ")
        changes[index] = name+"{end}"
    for index, text in changes.items():
        if index < 1359 and (not text.endswith("{end}") or
                             sum(widths[c] for c in text[:-5]) > 128):
            raise ValueError(f"Item name too wide at ID {index}")
        source = rows[index]["text"].replace("{glyph:B6:ー}", "ー")
        if not re.fullmatch(r"[^{}]+(?:\{line\}[^{}]+)*(?:\{line\})?\{end\}", source):
            raise ValueError(f"Unexpected controls in source ID {index}")
        if source.endswith("{line}{end}"):
            changes[index] = text.removesuffix("{end}") + "{line}{end}"
    spells(rows, changes, widths)
    # Info and Unseal both render the entire string in one row. The same
    # text can be inserted in a message about acquiring or losing a seal.
    for key, text in json.loads(SEALS.read_text(encoding="utf-8")).items():
        index = int(key)
        if (index in changes or not rows[index]["text"].startswith("【")
                or not re.fullmatch(r"\[[A-Za-z]+\] [^{}]+\{end\}", text)):
            raise ValueError(f"Bad seal entry at ID {index}")
        if sum(widths[c] for c in text[:-5]) > 210:
            raise ValueError(f"Seal description too wide at ID {index}")
        changes[index] = text
    return changes
