"""Map the four bestiary levels and the shared townspeople to v2.48 text IDs."""
import csv
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / "text/bestiary.tsv"
FAMILIES = (*range(1, 0x3C), *range(0xCA, 0xDA))
# The shared NPC list comes from the English reference with name, terminology
# and width adjustments. In v2.48 ID 527 is another shopkeeper.
NPC_NAMES = {
    513: "Strong Man", 527: "Shopkeeper", 541: "Foreign Roamer", 547: "Surala",
    563: "Little Girl", 569: "Goro the Driver", 570: "Fortuneteller",
    575: "Tobi the Courier", 586: "Gara the Driver", 598: "Little Boy",
    610: "Classic Mugura", 612: "Diagonal Jirokichi", 615: "Tobi the Courier",
    618: "Unlucky Hanzaki", 619: "Tossing Tsubute", 622: "Roving Shijima",
    623: "Wary Yamake", 640: "Kanji the Tinker",
}


def translations(rows, english, widths):
    result = {}

    def add(index, name):
        if index in result or not name.strip() or name != name.strip():
            raise ValueError(f"Invalid bestiary name at ID {index}")
        # Combat ID 44 must leave space for a second name, " hit " and
        # the exclamation point so damage fits on the second line.
        if any(c not in widths for c in name) or sum(widths[c] for c in name) > 99:
            raise ValueError(f"Invalid or oversized bestiary name at ID {index}: {name!r}")
        if "{" in rows[index]["text"].removesuffix("{end}"):
            raise ValueError(f"Unexpected bestiary source at ID {index}")
        result[index] = name + "{end}"

    with SOURCE.open(encoding="utf-8", newline="") as f:
        reader = csv.reader(f, delimiter="\t")
        if next(reader) != ["family", "level1", "level2", "level3", "level4"]:
            raise ValueError("Invalid bestiary columns")
        for family, (key, *names) in zip(FAMILIES, reader, strict=True):
            if key != f"{family:02X}" or len(names) != 4:
                raise ValueError(f"Expected four names for family {family:02X}")
            for level, name in enumerate(names):
                if family < 0x3C:
                    index = (451, 644, 704, 2560)[level] + family
                else:
                    index = 2826 + 32*level + family - 0xCA
                add(index, name)
    for i in range(511, 644):
        add(i, NPC_NAMES.get(i, english[i].text.removesuffix("{end}")))
    # The pointer following level-three Keyaki shares the final kana and
    # terminator. Keep that suffix relationship in the Latin spelling.
    add(2906, "ki")
    add(2560, "Shiren")
    return result
