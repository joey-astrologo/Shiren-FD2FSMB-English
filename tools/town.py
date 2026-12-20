"""Lay out town conversations and signs in the development font."""
import json
from pathlib import Path
import re

SOURCE = Path(__file__).resolve().parents[1] / "text/town.json"


def dialogue(text, widths, *, final_line=True):
    # Reserve the widest six keyboard letters, an item, an actor or a price.
    variables = {"{strvar:81}": 6 * widths["W"], "{strvar:80}": 128,
                 "{strvar:01}": 128, "{strvar:00}": 99, "{strvar:86}": 99, "{strvar:87}": 99, "{numvar:20}": 35,
                 "{numvar:30}": 56, "{numvar:10}": 21, "{event:FEFF}": 144,
                 "{fn:0004}": 4}
    parts = re.split(r"(\{(?:next|clear|line|break)\})", text)
    for i in range(0, len(parts), 2):
        if not parts[i]:
            continue
        lines = []
        used = 0
        for word in parts[i].split(" "):
            visible = re.sub(r"\{(?:sound:[\dA-F]{4}|fn:(?:02|80|81|7F[\dA-F]{2}))\}", "", word)
            size = sum(variables[t] if t in variables else widths[t]
                       for t in re.findall(r"\{[^}]+\}|.", visible))
            if not word or size > 210:
                raise ValueError(f"Invalid dialogue word {word!r}")
            if not lines or used + widths[" "] + size > 210:
                lines.append(word)
                used = size
            else:
                lines[-1] += " " + word
                used += widths[" "] + size
        parts[i] = "{line}".join(lines)
    result = "".join(parts)
    for page in result.removesuffix("{next}").split("{clear}"):
        if page.count("{next}") + page.count("{line}") >= 4:
            raise ValueError(f"More than four lines: {page}")
    return result + ("{line}{end}" if final_line else "{end}")


def sign(text, widths):
    lines = text.split("{line}")
    if len(lines) > 2:
        raise ValueError(f"Too many sign lines: {text}")
    result = ""
    for line in lines:
        size = sum(widths[c] for c in line)
        if not 0 < size <= 210:
            raise ValueError(f"Invalid sign line: {line}")
        result += f"{{fn:{(224-size)//2:04X}}}" + line + "{line}"
    return result + "{end}"


def centered(text, widths, span, limit):
    """Center each line, leaving room for a full six-letter player name."""
    lines = text.split("{line}")
    if len(lines) > limit:
        raise ValueError(f"Too many lines in {text}")
    for n, line in enumerate(lines):
        if not line:
            continue  # e.g. the empty top row of caption 1591
        def measure(name):
            return sum(widths[c] for c in line.replace("{strvar:81}", name))

        widest = measure("WWWWWW")
        left = min((span - measure("Shiren"))//2, span - widest - 8)
        if not 0 < left < 128:
            raise ValueError(f"Line too wide for {span} pixels: {line}")
        lines[n] = f"{{fn:{left:04X}}}" + line
    return "{line}".join(lines)


def story(i, text, widths):
    if 1590 <= i <= 1655:
        # Movie subtitles have two rows and their own automatic timing.
        caption = text.removesuffix("{line}")
        ending = "{line}{end}" if caption != text else "{end}"
        return centered(caption, widths, 256, 2) + ending
    if 2194 <= i <= 2199:
        # The inscriptions share the message window with Koppa's reply.
        tablet, switch, reply = text.partition("{clear}{fn:81}")
        pages = [centered(page, widths, 224, 4) for page in tablet.split("{clear}")]
        tail = switch + dialogue(reply, widths) if switch else "{line}{end}"
        return "{fn:80}" + "{clear}".join(pages) + tail
    return dialogue(text, widths)


def translations(rows, widths):
    changes = {}
    for source in (SOURCE, SOURCE.with_name("bamboo.json"), SOURCE.with_name("summit.json"),
                   SOURCE.with_name("valley.json"), SOURCE.with_name("story.json")):
        for key, text in json.loads(source.read_text(encoding="utf-8")).items():
            i = int(key)
            if i in changes:
                raise ValueError(f"Duplicate town text ID {i}")
            if 2340 <= i <= 2365:
                changes[i] = sign(text, widths)
                continue
            if source.name == "story.json":
                changes[i] = story(i, text, widths)
                continue
            original = rows[i]["text"]
            # Some conversations end on a pause or hand control back to
            # the event script. An extra line would change the next box.
            final_line = original.endswith("{line}{end}")
            # Short pixel advances can be replaced by a manual line break.
            controls = r"\{fn:(?!00)[^}]+\}"
            if re.findall(controls, original) != re.findall(controls, text):
                raise ValueError(f"ID {i} town text functions changed")
            changes[i] = dialogue(text, widths, final_line=final_line)
    return changes
