#!/usr/bin/env python3
"""Verify identification, Fusion Pot transfers and persistence in Mesen."""
from pathlib import Path
import tempfile
from typing import NamedTuple

import build_english as en
from test import TESTS, check_visuals
from test_names import BLANK, play, require
from test_pots import trace


def replay():
    out = Path(tempfile.mkdtemp(dir=en.DEVELOPMENT.parent, prefix="fusion-"))
    print(out, flush=True)
    seed = play(out, "new", "new", BLANK)
    screens = out / "screens"
    screens.mkdir()
    for route in ("id_pot", "identify", *PAIRS, "full"):
        data = seed
        for phase in ([route] if route == "id_pot" else [route, route + "_resume"]):
            data = play(screens, phase, phase, data, FD2_FUSION=str(TESTS / "fusion.lua"))
            print(f"Completed {phase}", flush=True)
    return screens


class Item(NamedTuple):
    slot: int
    kind: int
    flags: int = 0  # capacity, fusion, curse and blessing
    amount: int = 0  # equipment upgrade, staff charges or pot space
    seals: tuple = ()
    known: int = 0  # raw $8D8C byte, bit 0 indicates identification
    inside: int = 255  # first item in the pot, or next item in the list

    def record(self):
        return (self.slot, self.kind, self.flags, self.amount, self.known, self.inside,
                *self.seals, *([0] * (8-len(self.seals))))


def check_state(rows, phase, frame, bag, *items, known=None):
    expected = [("bag", bag)]
    if known is not None:
        expected.append(("known", (known,)))
    expected.extend(("item", data.record()) for data in items)
    actual = [(k, tuple(map(int, v.split()))) for t, k, v in rows
              if int(t) == frame and k in ("bag", "known", "item")]
    require(actual == expected, f"{phase} frame {frame} expected {expected}, got {actual}")


def resume(out, route, image, before, events):
    after = trace(out, route + "_resume", image, events)
    position = [v for _, k, v in before if k == "position"][-1]
    require(position.startswith("9 2 ") and
            [v for t, k, v in after if k == "position" and t == "1570"] == [position],
            f"{route} wrong floor or position on restart")
    return after


def same_text(out, *paths):
    masks = [(out / (path + ".mask")).read_bytes() for path in paths]
    require(all(mask == masks[0] for mask in masks), f"lettering or color changed across {paths}")


def identification(out, image):
    unknown = Item(119, 158, 8, 0, (12,))
    known = Item(119, 158, 8, 0, (12,), known=1)
    pot = trace(out, "id_pot", image, [
        ("message", 28), ("lookup", 2677), ("lookup", 1128), ("command", 27),
        ("message", 203), ("lookup", 2677), ("lookup", 1128), ("lookup", 2677),
        ("command", 34), ("lookup", 922)])
    check_state(pot, "id_pot", 2380, (119, 125, 255), unknown, Item(125, 184, amount=4), known=0)
    check_state(pot, "id_pot", 3110, (125, 255, 255), known,
                Item(125, 184, amount=3, inside=119), known=1)

    info = [("lookup", 922), ("text", 2427), ("lookup", 1517)]
    scroll = trace(out, "identify", image, [
        ("message", 28), ("lookup", 851), ("lookup", 1128), ("command", 14),
        ("command", 10), ("message", 26), ("lookup", 851), ("message", 98),
        ("lookup", 1128), ("message", 16), *info, ("text", 182)])
    check_state(scroll, "identify", 2140, (119, 125, 255), unknown, Item(125, 87), known=0)
    for frame in (3410, 5780):
        check_state(scroll, "identify", frame, (119, 255, 255), known, known=1)
    after = resume(out, "identify", image, scroll, info)
    check_state(after, "identify_resume", 1570, (119, 255, 255), known, known=1)
    same_text(out, "id_pot/identified", "identify/identified", "identify_resume/identified")
    same_text(out, "identify/info", "identify_resume/info")
    print("PASS  ID Pot, Identify Scroll and identification after restart")


CURSED, BLESSED = 0x40, 0x80
HEALING = Item(119, 151, 2, seals=(5,))
TRAP_SCROLL = Item(125, 93, BLESSED)

# First and second items, expected result (None if they stay separate),
# and ordered seal descriptions. Only the two-slot Healing Bracer's first
# donor seal fits. Replacement recipes reuse slot 125 instead of slot 119.
PAIRS = {
    "sword": (Item(119, 4, 5, 2, (1,)), Item(125, 7, 6, 3, (2,)),
              Item(119, 4, 0x25, 5, (1, 2), known=1), [1339, 1340]),
    "reverse": (Item(119, 7, 5, 3, (2,)), Item(125, 4, 6, 2, (1,)),
                Item(119, 7, 0x25, 5, (2, 1), known=1), [1340, 1339]),
    "club": (Item(119, 3, 5, 3), Item(125, 214, 6, 3, (35,)),
             Item(119, 3, 0x25, 6, (35,), known=1), [2957]),
    "pierce": (Item(119, 3, 5, 6), Item(125, 156, 0x23, 0, (10, 28)),
               Item(119, 3, 0x25, 6, (24,), known=1), [2952]),
    "misfire": (Item(119, 3, 5, 6), Item(125, 170, 0x23, 0, (24, 28)),
                Item(119, 3, 0x25, 6, (24,), known=1), [2952]),
    "ghostplant": (Item(119, 7, 5, 6, (2,)), Item(125, 64),
                   Item(119, 7, 0x25, 6, (2, 26), known=1), [1340, 2954]),
    "ghosttoss": (Item(119, 7, 5, 6, (2,)), Item(125, 170, 0x23, 0, (24, 28)),
                  Item(119, 7, 0x25, 6, (2, 24), known=1), [1340, 2952]),
    "sleep": (Item(119, 3, 5, 6), Item(125, 63),
              Item(119, 3, 0x25, 6, (28,), known=1), [2981]),
    "daze": (Item(119, 3, 5, 6), Item(125, 62),
             Item(119, 3, 0x25, 6, (29,), known=1), [2982]),
    "blind": (Item(119, 3, 5, 6), Item(125, 67),
              Item(119, 3, 0x25, 6, (30,), known=1), [2983]),
    "mirage": (Item(119, 3, 5, 6), Item(125, 68),
               Item(119, 3, 0x25, 6, (31,), known=1), [2984]),
    "seal": (Item(119, 3, 5, 6), Item(125, 124, amount=4),
             Item(119, 3, 0x25, 6, (33,), known=1), [2986]),
    "slow": (Item(119, 3, 5, 6), Item(125, 61),
             Item(119, 3, 0x25, 6, (34,), known=1), [2987]),
    "slow_staff": (Item(119, 3, 5, 6), Item(125, 142, amount=4),
                   Item(119, 3, 0x25, 6, (34,), known=1), [2987]),
    "shield_blind": (Item(119, 23, 5, 2), Item(125, 67),
                     Item(119, 23, 0x25, 2, (25,), known=1), [2983]),
    "shield_mirage": (Item(119, 23, 5, 2), Item(125, 68),
                      Item(119, 23, 0x25, 2, (26,), known=1), [2984]),
    "shield_seal": (Item(119, 23, 5, 2), Item(125, 124, amount=4),
                    Item(119, 23, 0x25, 2, (28,), known=1), [2986]),
    "shield_slow": (Item(119, 23, 5, 2), Item(125, 61),
                    Item(119, 23, 0x25, 2, (29,), known=1), [2987]),
    "shield_slow_staff": (Item(119, 23, 5, 2), Item(125, 142, amount=4),
                          Item(119, 23, 0x25, 2, (29,), known=1), [2987]),
    "shield": (Item(119, 22, 5, 2, (1, 3)), Item(125, 27, 6, 3, (5,)),
               Item(119, 22, 0x25, 5, (1, 3, 5), known=1), [1348, 1350, 1352]),
    "bracer": (Item(119, 151, 2, 0, (5,)), Item(125, 152, 0x23, 0, (6, 28)),
               Item(119, 151, 0x22, 0, (5, 6), known=1), [2436, 2437]),
    "staff": (Item(119, 141, amount=4), Item(125, 141, amount=6),
              Item(119, 141, amount=10, known=1), []),
    "cap": (Item(119, 141, amount=95), Item(125, 141, amount=8),
            Item(119, 141, amount=99, known=1), []),
    "mismatched": (Item(119, 141, amount=4), Item(125, 143, amount=6), None, []),
    "maps": (Item(119, 119), Item(125, 118), Item(125, 88), []),
    "poison": (Item(119, 141, amount=4), Item(125, 61), Item(125, 142, amount=7), []),
    "dig": (Item(119, 4, 5, 2, (1,)), Item(125, 143, amount=5),
            Item(119, 4, 0x25, 2, (1, 6), known=1), [1339, 1344]),
    "backwards": (Item(119, 143, amount=5), Item(125, 4, 6, 2, (1,)), None, []),
    "revive": (Item(119, 40), Item(125, 55, BLESSED), Item(125, 47), []),
    "plain": (Item(119, 40), Item(125, 55), None, []),
    "curse_pair": (Item(119, 113, CURSED), Item(125, 92, CURSED), Item(125, 103), []),
    "one_curse": (Item(119, 113, CURSED), Item(125, 92), None, []),
    # A specific pair takes priority over the general scroll recipe.
    "blank": (Item(119, 112, CURSED), Item(125, 53, BLESSED), Item(125, 104, amount=255), []),
    "rewind": (Item(119, 112), Item(125, 53, BLESSED), Item(125, 92), []),
    "trap_seal": (HEALING, TRAP_SCROLL, Item(119, 151, 0x22, seals=(5, 3), known=1),
                  [2436, 2434]),
    "plain_trap": (HEALING, Item(125, 93), None, []),
}

# Yellow names assigned in this journal. The fused Lightning Staff shows
# its count but still uses the Birch alias.
ALIASES = {124: 1096, 141: 1102, 142: 1082, 143: 1086,
           151: 1110, 152: 1117, 156: 1112, 170: 1115}


def insertions(*ingredients):
    """Check both the inventory marker bitmap and the symbol in message 203."""
    events = []
    for item in ingredients:
        marker = {0: 53, CURSED: 40, BLESSED: 42}[item.flags & 0xC0]
        events += [("command", marker), ("lookup", ALIASES.get(item.kind, 764+item.kind))]
    events.append(("lookup", 1134))
    for item in ingredients:
        events += [("command", 27), ("message", 203), ("lookup", 1134)]
        if item.flags & 0xC0:
            events.append(("lookup", 3118 if item.flags & BLESSED else 3117))
        events.append(("lookup", ALIASES.get(item.kind, 764+item.kind)))
    return events


def fusion(out, image, route):
    base, donor, result, effects = PAIRS[route]
    # Putting a Haven Scroll into the pot sets the high bit of its status
    # byte. Both the cursed and ordinary variants retain it in the freed slot.
    inserted = base._replace(known=0x80) if base.kind == 112 else base
    first, second = [ALIASES.get(i.kind, 764+i.kind) for i in (base, donor)]
    if result is None:
        # The first item links to the second in the pot's contents list.
        contents = [base._replace(inside=donor.slot), donor]
        labels = [first, second]
    else:
        contents = [result]
        labels = [first if result.kind == 141 else 764+result.kind]
    records = [*contents, Item(126, 192, amount=2, inside=contents[0].slot)]
    if contents[0].slot == donor.slot:
        # The engine marks a free slot with FF and may leave its old status bits.
        records.insert(0, Item(base.slot, 255, base.flags, known=inserted.known))
    see = [("command", 34), *(("lookup", n) for n in labels)]
    rows = trace(out, route, image, [*insertions(base, donor), *see, ("text", 182)])
    check_state(rows, route, 2380, (119, 125, 126), base, donor, Item(126, 192, amount=4))
    check_state(rows, route, 2800, (125, 126, 255), inserted, donor, Item(126, 192, amount=3, inside=119))
    for frame in (3420, 5780):
        check_state(rows, route, frame, (126, 255, 255), *records)

    events = [("lookup", 1134), *see]
    recover = bool(effects) or route == "staff"
    if recover:
        events += [("message", 206), ("lookup", 1134), ("message", 28), ("lookup", labels[0])]
    if effects:
        events += [("text", 407), ("lookup", labels[0])]
    if route == "staff":
        events += [("command", 15), ("message", 1), ("lookup", first), ("message", 61),
                   ("message", 7), ("lookup", first)]
    after = resume(out, route, image, rows, events)
    resumed = route + "_resume"
    check_state(after, resumed, 1570, (126, 255, 255), *records)
    same_text(out, route + "/contents", resumed + "/contents")
    if recover:
        same_text(out, resumed + "/contents", resumed + "/recovered")
    if route == "staff":
        for frame in (3590, 4460):
            check_state(after, resumed, frame, (119, 255, 255), Item(119, 141, amount=9, known=1))
    if effects:
        check_state(after, resumed, 3590, (119, 255, 255), result)
        header = 2427 if result.kind == 151 else 2426
        texts = [int(v) for _, k, v in after if k == "text"]
        require(texts[-9:] == [header, *effects] + [2946] * (8-len(effects)),
                f"{route} wrong seal order or empty rows in Info: {texts[-9:]}")
    print(f"PASS  {route} Fusion Pot contents and restart")


def full_bracer(out, image):
    # The same blessed scroll as trap_seal, after a Sleep Herb has added Alert.
    herb = Item(124, 63)
    bracer = Item(119, 151, 0x22, seals=(5, 27), known=1)
    see = [("command", 34), ("lookup", 915), ("command", 42), ("lookup", 857)]
    rows = trace(out, "full", image, [
        *insertions(HEALING, herb, TRAP_SCROLL), *see, ("text", 182)])
    check_state(rows, "full", 2380, (119, 124, 125, 126), HEALING, herb, TRAP_SCROLL,
                Item(126, 192, amount=4))
    check_state(rows, "full", 2800, (124, 125, 126, 255), HEALING, herb, TRAP_SCROLL,
                Item(126, 192, amount=3, inside=119))
    check_state(rows, "full", 3420, (125, 126, 255, 255), bracer, TRAP_SCROLL,
                Item(126, 192, amount=2, inside=119))
    stored = [bracer._replace(inside=125), TRAP_SCROLL, Item(126, 192, amount=1, inside=119)]
    for frame in (4040, 6400):
        check_state(rows, "full", frame, (126, 255, 255, 255), *stored)
    after = resume(out, "full", image, rows, [
        ("lookup", 1134), *see, ("message", 206), ("lookup", 1134),
        ("message", 28), ("lookup", 915), ("message", 28), ("lookup", 3118),
        ("lookup", 857), ("text", 407), ("lookup", 915)])
    check_state(after, "full_resume", 1570, (126, 255, 255, 255), *stored)
    check_state(after, "full_resume", 3890, (119, 125, 255, 255), bracer, TRAP_SCROLL)
    same_text(out, "full/contents", "full_resume/contents", "full_resume/recovered")
    texts = [int(v) for _, k, v in after if k == "text"]
    require(texts[-9:] == [2427, 2436, 2458] + [2946]*6, "expected only Heal and Alert")
    print("PASS  full bracer kept Heal and Alert, recovered blessed Trap Scroll separately")


def verify(out):
    image = en.DEVELOPMENT.read_bytes()
    identification(out, image)
    for route in PAIRS:
        fusion(out, image, route)
    full_bracer(out, image)
    check_visuals(out, TESTS / "fusion.json")


if __name__ == "__main__":
    verify(replay())
