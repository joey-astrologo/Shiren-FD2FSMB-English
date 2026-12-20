"""Set journal, history and dungeon columns with the installed Latin font."""
import csv
import json
from pathlib import Path
import re

TEXT = Path(__file__).resolve().parents[1] / "text"
TRAP_NAME_WIDTH = 87

# Text ID, counter label and pixel advance to the start of the number.
# Shorter advances reserve room for eight- and ten-digit counters.
HISTORY = (
    (3506, "Dungeon clears", 147),
    (3507, "Wanderer score", 165),
    (3508, "Floors reached", 120),
    (3509, "Enemies defeated", 102),
    (3510, "Fei's puzzles solved", 147),
    (3511, "Gitan spent", 102),
    (3512, "Gitan earned", 102),
    (3513, "Thefts", 147),
    (3514, "Grab Games played", 147),
)

# Column strides follow the selection windows at CPU $4B:F800.
PAIRS = {
    2544: (80, [("Bamboo Vil.", "Summit Town"), ("Fei's Extra", "Pot Cave"),
                ("10K Road", "No-Pickup"), ("Golden Room", "Demon Cave")]),
    3233: (122, [("Short dungeons 1", "Short dungeons 2"), ("Bring gear", "Classic dungeons"),
                 ("Practice", "Special rules")]),
    3235: (112, [("Surala Rescue", "Match Cave"), ("Dark Pit", "Hidden Mine"),
                 ("Undying Valley", "Spirit Stream")]),
    3237: (112, [("Still Forest", "Gold Cliff"), ("Cursed Land", "Food City"),
                 ("Mt. Amnesia", "Proving Ground")]),
    3239: (112, [("Sealed Room", "Endless Inn")]),
    3241: (112, [("Old Table Mt.", "Old Shrine"), ("Old Scroll Cave", "Old Final Test")]),
    3243: (112, [("Test Floor", "Log Marsh"), ("Mamul Cave", "{icon:046A:文字化け}" * 4),
                 ("Spirit Pool", "New Test")]),
    3252: (88, [("Sealed Room", "Test Floor"), ("Surala Rescue", "Match Cave"),
                ("Dark Pit", "Hidden Mine"), ("Undying Valley", "Spirit Stream")]),
}


def translations(rows, widths):
    source = json.loads((TEXT / "journal.json").read_text(encoding="utf-8"))
    changes = {}

    def width(label):
        return sum(widths[c] for c in label)

    def pad(n):
        if not 0 < n < 128:
            raise ValueError(f"Invalid menu spacing {n}")
        return f"{{fn:{n:04X}}}"

    # The debug item tables have uneven final columns. Leave missing
    # cells absent and keep the selectable placeholder dashes in place.
    grids = json.loads((TEXT / "choices.json").read_text(encoding="utf-8"))
    for i in range(428, 439):
        stride = {433: 48, 434: 58, 435: 58, 437: 32, 438: 48}.get(i, 33)
        lines = []
        original = rows[i]["text"].removesuffix("{end}").split("{line}")
        for labels, row in zip(grids[str(i)], original, strict=True):
            if len(labels) != row.count("{fn:"):
                raise ValueError(f"Wrong number of item choices at ID {i}")
            line = pad(3)
            for n, label in enumerate(labels):
                if width(label) > stride-4:
                    raise ValueError(f"Debug label too wide at ID {i}: {label}")
                line += label
                if n < len(labels)-1:
                    line += pad(stride-width(label))
            lines.append(line)
        changes[i] = "{line}".join(lines) + "{end}"

    # CPU $49:B800 adds two independent indices to 3584 and 3776.
    groups = [(3584, 32), (3648, 32), (3712, 32), (3776, 20), (3808, 4), (3824, 1), (3839, 1)]
    prefix, suffix = [], []
    with (TEXT / "ranks.tsv").open(encoding="utf-8", newline="") as f:
        for (base, count), row in zip(groups, csv.reader(f, delimiter="\t"), strict=True):
            if row[0] != str(base) or len(row) != count + 1:
                raise ValueError(f"Invalid rank group {base}")
            for i, label in enumerate(row[1:], base):
                if not label or label != label.strip() or rows[i]["text"] == "{line}{end}":
                    raise ValueError(f"Invalid rank part {i}")
                if base < 3776 or base == 3839:
                    label += " "
                    prefix.append(width(label))
                else:
                    suffix.append(width(label))
                changes[i] = label + "{end}"
    if width("Rank")+16+max(prefix)+max(suffix) > 192:
        raise ValueError("Rank won't fit on the journal screen")

    for i, label, advance in HISTORY:
        event = re.search(r"\{event:[0-9A-F]{4}\}\{numvar:[0-9A-F]{2}\}\{end\}$", rows[i]["text"])
        if not event:
            raise ValueError(f"Missing history counter at ID {i}")
        changes[i] = pad(1) + label + pad(advance-width(label)) + event[0]

    for i, (stride, pairs) in PAIRS.items():
        # D6 consumes a ten-pixel slot even when the checkmark is absent.
        checked = 3235 <= i <= 3243
        mark = "{event:D6FF}" if checked else ""
        lines = []
        for left, right in pairs:
            space = stride - (10 if checked else 0) - width(left)
            lines.append(pad(2 if checked else 4) + mark + left + pad(space) + mark + right)
        changes[i] = "{line}".join(lines) + ("{line}" if i == 2544 else "") + "{end}"

    # Key 3265 uses a 120-pixel cursor stride. Each FB lookup draws
    # a fixed-width trap name followed by an FA range marker. The
    # Japanese last row relied on wrapping at the edge of the window.
    stride, gap = 120, 8
    for i in (3266, 3267, 3268):
        marker = source.pop(str(i)).removesuffix("{end}")
        changes[i] = marker + pad(stride - gap - TRAP_NAME_WIDTH - width(marker)) + "{end}"
    command = source.pop("3264").removesuffix("{end}")
    if not command or width(command) > stride - gap:
        raise ValueError("Invalid trap editor command")
    left = pad(4) + "{event:FBFF}" + pad(gap)
    changes[3264] = (left + "{event:FBFF}{line}")*5 + left + command + "{end}"

    # The native selector advances vertically first, then horizontally.
    for i, start, mark in ((2510, 1, "D5"), (2550, 51, "D1")):
        lines = []
        for first in range(start, start+10):
            cells = []
            for number in range(first, first+50, 10):
                label = f"{number}F"
                cells.append(f"{{event:{mark}FF}}" + pad(30-width(label)) + label)
            lines.append(pad(8).join(cells))
        changes[i] = "{line}".join(lines) + "{line}{end}"

    lines = []
    for first in (11, 41, 71):
        cells = []
        for floor in range(first, first+30, 10):
            label = f"From {floor}F"
            mark = "{event:D0FF}" if floor == 91 else "{event:D6FF}"
            cells.append(mark + label + (pad(70-width(label)) if floor < first+20 else ""))
        lines.append(pad(2) + "".join(cells))
    changes[3245] = "{line}".join(lines) + "{end}"
    for key, text in source.items():
        if not key.isdecimal() or str(int(key)) != key or int(key) in changes:
            raise ValueError(f"Invalid or duplicate journal ID {key}")
        changes[int(key)] = text
    return changes
