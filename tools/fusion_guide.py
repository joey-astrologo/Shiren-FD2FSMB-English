#!/usr/bin/env python3
"""Render the English player guide from the v2.48 Fusion Pot tables."""
import csv
import hashlib
import json
from pathlib import Path

from feasibility.apply_ips import DEFAULT_ROM, PATCHED_SHA1
import bestiary
import items

GUIDE = Path(__file__).resolve().parents[1] / "FUSION.md"
# ROM file offsets. Each table consists of five parallel 256-byte arrays.
TABLES = (0x4D9000, 0x4D9500, 0x4D9A00)
TYPES = {0: "Herb or seed", 1: "Scroll", 3: "Sword", 4: "Arrows",
         5: "Shield", 6: "Bracer", 7: "Staff"}
SEAL_TABLES = {3: 0x4B0000, 5: 0x4B0080, 6: 0x4B0100}
# Accepted states are bits 0 (ordinary), 1 (cursed) and 2 (blessed).
STATES = {2: "cursed", 4: "blessed", 6: "blessed or cursed", 7: ""}


def recipes(image, start):
    for i in range(256):
        row = tuple(image[start+i+256*j] for j in range(5))
        if row[2] != 255:
            yield row


def ingredient(label, flags):
    state = STATES[flags]
    return f"{label} **({state})**" if state else label


def weapon_weaknesses(image):
    """Read each family's column in the fifteen rows of weapon seal IDs."""
    result = {}
    for family in range(256):
        column = image[0x4BE000+family:0x4BEF00:256]
        matches = tuple(s for s in column if s not in (0, 255))
        if matches:
            result[family] = matches
    return result


def seal_text(image, seals, kind, seal):
    pos = SEAL_TABLES[kind] + 2*seal
    text_id = int.from_bytes(image[pos:pos+2], "little")
    return seals[str(text_id)].removeprefix("[").removesuffix("{end}").split("] ")


def matching_rates(image, tables, comparisons):
    """Check all thresholds and five-bit comparisons before sharing a table."""
    limits = image[tables[0]:tables[0]+9]
    if any(image[pos:pos+9] != limits for pos in tables[1:]) or any(
            image[pos:pos+4] != bytes.fromhex("29 1F C5 00") for pos in comparisons):
        raise ValueError(f"Review the status tables and roll comparisons for {tables[0]:#x}")
    return [f"{100*limit/32:g}%" for limit in limits[1:]]


def status_rates(image):
    return matching_rates(image, (0x4ED320, 0x4ED360, 0x4EE4A0, 0x4EE4E0),
                          (0x4A7190, 0x4A71D0, 0x4F4B10, 0x4F4B50))


def vision_rates(image):
    return matching_rates(image, (0x4ED3A0, 0x4ED3E0, 0x4EE520, 0x4EE560),
                          (0x4A7210, 0x4A7250, 0x4F4B90, 0x4F4BD0))


def seal_slow_rates(image):
    seal = matching_rates(image, (0x4ED460,), (0x4A72D0,))
    slow = matching_rates(image, (0x4ED4A0,), (0x4A7310,))
    return list(zip(seal, slow, strict=True))


def shield_seal_slow_rates(image):
    # Read the shield tables independently. The v2.48 notes repeat the sword rates.
    seal = matching_rates(image, (0x4EE5E0,), (0x4F4C50,))
    slow = matching_rates(image, (0x4EE620,), (0x4F4C90,))
    return list(zip(seal, slow, strict=True))


def hex_rates(image):
    """Nominal per-effect odds for Hex alone, in the game's check order."""
    for start in (0x47ED00, 0x47EE00):
        for pos in range(start, start+6*32, 32):
            if image[pos+4:pos+16] != bytes.fromhex("22 E0 FF 4F A5 B6 89 01 D0 04 A9 00"):
                raise ValueError(f"Review the Hex check at file offset {pos:#x}")
    # One low-bit test followed by the ordinary one-copy five-bit roll.
    sword = (0x4ED320, 0x4ED360, 0x4ED3A0, 0x4ED3E0, 0x4ED4A0, 0x4ED460)
    shield = (0x4EE4A0, 0x4EE4E0, 0x4EE520, 0x4EE560, 0x4EE620, 0x4EE5E0)
    return [(image[a+1], image[b+1]) for a, b in zip(sword, shield, strict=True)]


def render(image):
    with items.SOURCE.open(encoding="utf-8", newline="") as f:
        names = {int(row["id"])-764: row["name"] for row in csv.DictReader(f, delimiter="\t")}
    seals = json.loads(items.SEALS.read_text(encoding="utf-8"))
    with bestiary.SOURCE.open(encoding="utf-8", newline="") as f:
        families = {int(row["family"], 16): row["level1"] for row in csv.DictReader(f, delimiter="\t")}
    lines = ["""# Fusion Pot guide for FD2FSMB v2.48

Start with at least two free spaces. Choose **Put In** and add the first item, then the second. Each insertion uses one space, even if the combination fails. Use **See** to check the result. If both items are still listed, they didn't fuse. To recover the contents, face a nearby wall and choose **Toss**.

## Ordinary fusion

Combine two swords, two shields or two bracers. Put the one you want to keep in first. For example, Dragon Killer+2 followed by Exorcist Sickle+3 gives Dragon Killer+5 with Dragon and Ghost.

Check **Info** after fusion to see which seals fit. A Healing Bracer with Heal and just one empty slot can take Coat from a Rustproof Bracer. If that donor also has Wish, there's no room left for it.

Two staffs of the **same kind** combine their charges up to 99. The count can appear even while the staff still has a temporary name. For example, two Birch Staffs with 4 and 6 charges can become Birch Staff[10].

## Gitan and Toss

The **Gitan Club** spends 100 Gitan on each successful hit for 50% more damage, rounded down. A miss costs nothing. **If you have 1–99 Gitan, the next hit takes it all and gives you no bonus.** Fusing the club into a sword transfers the Gitan seal. A second Gitan seal leaves both the cost and the bonus unchanged.

**Toss** boosts sword damage against Bowya, Debuta, Monster Daikon, Old Man Tank, Kid Tank and Moraby, including their higher ranks. Bandits take no extra damage, even when they throw arrows. To add Toss, put a sword into the pot first, then a Piercing Bracer or Misfire Bracer.

When both seals apply, the game calculates Gitan first. For example, a 14-damage hit becomes 21 after payment and 31 with one Toss seal.

## Combining weapon seals

Count every seal that matches your target. Different seals and extra copies count equally, in any order. For example, **Ghost + Plant** and **Toss + Toss** both triple damage against a Monster Daikon. Against an Old Man Tank, only the second combination helps.

| Matching seals | Damage multiplier |
|---|---|
| 1 | 1.5×, rounded down |
| 2 | 3× |
| 3 | 5× |
| 4 or more | 9× |

For a sword with **Ghost + Plant**, put an Exorcist Sickle in the Fusion Pot first and add a Weed. Use a Misfire Bracer instead of the Weed for **Ghost + Toss**. That pair triples damage against Daikons and gives 1.5× against Old Man Tanks.

These families have more than one weakness. The same seals work on all four ranks.

| Family | Matching weapon seals |
|---|---|"""]
    for family, matches in weapon_weaknesses(image).items():
        if len(matches) < 2:
            continue
        labels = ", ".join(seal_text(image, seals, 3, s)[0] for s in matches)
        lines.append(f"| {families[family]} | {labels} |")

    lines += ["""
**Watch for the orange Urchin.** If your hit leaves a Bomb Urchin at half HP or less, it turns orange and stops moving. Eye, Bomb and Aqua still work together, but another hit can make it explode. In our test the blast took Shiren from 15 HP to 3.

## Sleep and Daze on swords

Put a sword in the Fusion Pot first. Add a **Sleep Herb** for Sleep or a **Confusion Herb** for Daze. Keep one slot free for each seal you want to add.

On a hit, **Sleep** can put a foe to sleep for **3 turns** and **Daze** can confuse it for **10 turns**. Each effect gets its own roll, so both can land together. Confusion counts down even while the foe sleeps. A miss gives neither effect a chance.

Extra copies raise the chance per hit. Count each kind separately.

| Copies of one seal | Chance of that effect |
|---|---:|"""]
    for count, rate in enumerate(status_rates(image), 1):
        lines.append(f"| {count} | {rate} |")

    lines += ["""
If the effect lands again, its timer starts over. This can even shorten a longer effect. If the roll fails, the existing timer keeps counting down.

**Dotanuki** paired with an **Alert Bracer** counts as two extra Sleep seals. Pair it with a **Clear Mind Bracer** for two extra Daze seals. The pair alone gives a 12.5% chance per hit. Add one matching seal for 25%, or five for 100%.

## Sleep and Daze on shields

Put the shield in first, then add a **Sleep Herb** or **Confusion Herb**. Each seal uses the [same chance per copy as on swords](#sleep-and-daze-on-swords). With both seals, a single hit can put the attacker to sleep and confuse it. You still take the damage.

**Check where the attacker is standing.** A foe on the next tile can trigger the seals, even diagonally. This includes Bowya firing a Wood Arrow or Kid Tank firing an Iron Arrow at point-blank range. Those arrows from farther away won't trigger either seal. A dodged attack gives neither seal a chance.

## Blind and Mirage on swords

Put a sword in the Fusion Pot first. Add a **Blindness Herb** for Blind or a **Delusion Herb** for Mirage. Each needs one free seal slot.

**Blind** takes away a foe's sight for 15 turns. **Mirage** scares it for 10 turns. If you see “Mamul got scared!” after a hit, that's Mirage at work. The Mamul can run away, so you may need to move to land your next blow.

Both effects can land together. Their timers count down at the same time, leaving five turns of blindness when Mirage wears off. Each successful roll resets its own timer, even if the foe already had more turns left. A miss skips both rolls.

| Copies of one seal | Chance of that effect per hit |
|---|---:|"""]
    for count, rate in enumerate(vision_rates(image), 1):
        lines.append(f"| {count} | {rate} |")

    lines += ["""
## Blind and Mirage on shields

Put your shield in first. Add a **Blindness Herb** for Blind or a **Delusion Herb** for Mirage. Both can trigger on the same hit, with the [same chances per copy as on swords](#blind-and-mirage-on-swords). Six copies of one seal guarantee that effect on a qualifying hit.

The attacker must be on a neighboring tile, including diagonals. Bowya's Wood Arrow and Kid Tank's Iron Arrow can trigger the seals at point-blank range. Leave one empty tile between you and the shooter and neither seal will trigger. You still take the damage either way.

Watch for “Debugon got scared!” after a hit. If you wait a turn, Debugon can back away even while blind.

## Seal and Slow on swords

Put the sword in the Fusion Pot first. Add a **Sealing Staff** for Seal. For Slow, add a **Poison Herb** or a **Slow Staff**. If you have both ingredients for Slow, using the herb lets you keep the staff and its charges.

**Seal** stops special moves. A sealed Bowya can still hit you in melee, but it can't shoot a Wood Arrow. Seal also brings a double-speed foe down to normal speed and leaves an already slowed foe slow.

**Slow** drops speed by one step. A double-speed foe becomes normal. A normal Mamul skips its immediate counterattack and then acts every other turn. Slowing it again won't make it stop completely.

Both can land on the same hit. Each gets a separate roll, with Slow checked first. Count copies of each seal separately.

| Copies | Seal per hit | Slow per hit |
|---|---:|---:|"""]
    for count, (seal, slow) in enumerate(seal_slow_rates(image), 1):
        lines.append(f"| {count} | {seal} | {slow} |")

    lines += ["""
Equip **Dotanuki** with a **Blessing Bracer** to count as two extra copies of Seal. The pair alone gives 18.75% per hit. Add one Seal for 31.25% or four for 100%.

## Seal and Slow on shields

Put the shield in first. Add a **Sealing Staff** for Seal, or a **Poison Herb** or **Slow Staff** for Slow. You still take the hit that triggers the effect.

**Watch the attacker's position.** A diagonal strike or a point-blank arrow can trigger both seals. One empty tile between you and the shooter puts it out of reach.

If Bowya hits you at point-blank range, **Seal** stops it from shooting again, but it can still hit you in melee. **Slow** makes it skip its next turn. With both effects, Bowya skips a turn and then attacks in melee. Kid Tank starts at double speed, so even with both effects it can still attack on the next turn.

**On shields, Slow is more likely than Seal** at the same number of copies until both reach 100%. The v2.48 notes give the sword rates for both equipment types. These are the shield chances per qualifying hit.

| Copies | Seal | Slow |
|---|---:|---:|"""]
    for count, (seal, slow) in enumerate(shield_seal_slow_rates(image), 1):
        lines.append(f"| {count} | {seal} | {slow} |")

    lines += ["""
## Hex on swords and shields

**One Hex is enough.** Hex can trigger several effects on a single hit. Extra copies of Hex give no bonus. On a sword, Hex checks when you hit a foe. On a shield, it checks when an adjacent foe hits you.

For each effect you don't already have, Hex has a 50% chance to make the usual one-copy roll. That gives these chances per qualifying hit with Hex alone.

| Effect | Sword | Shield |
|---|---:|---:|"""]
    for seal, (sword, shield) in zip((28, 29, 30, 31, 34, 33), hex_rates(image), strict=True):
        label, _ = seal_text(image, seals, 3, seal)
        lines.append(f"| {label} | {sword}/64 | {shield}/64 |")

    lines += ["""
**Keep a dedicated seal for any effect you rely on.** For example, two Sleep seals and Hex give you the normal two-copy Sleep chance of 12.5%. Hex can still supply the other five effects.

**Seal clears confusion.** If you see both “Mamul got confused!” and “Mamul can't use special moves!” on the same hit, the Mamul ends up sealed. The confusion is gone. Blind, Sleep, Mirage and Slow can stay active alongside Seal.

## Mixed recipes

The pot tries ordinary fusion first, then the three recipe groups below in order. Read each row from left to right. Reverse the order only if another row allows it.

In the bag, a **bell** marks a blessing and a **skull** marks a curse. Check each ingredient separately. An ingredient without a condition can be ordinary, blessed or cursed. **Blessed or cursed** means either state works for that ingredient.

1. [Specific pairs](#specific-pairs) produce a new item.
2. [Item categories](#item-categories) accept any first item in the listed category.
3. [Sword seals](#sword-seals), [shield seals](#shield-seals) and [bracer seals](#bracer-seals) require room on the first item for the new seal.

**When two recipes match**, the specific pair wins. Put a Haven Scroll in first and add a blessed Forgetful Herb. An ordinary Haven Scroll gives a Rewind Scroll. A cursed Haven Scroll gives a Blank Scroll.

**When the seals are full**, the extra ingredient stays in the pot. For example, a Healing Bracer with room for one seal gains Trapper from a blessed Trap Scroll. If you fill that slot with Alert by adding a Sleep Herb first, the Trap Scroll stays separate and keeps its blessing. You can recover both items.

The tables below include **spoilers**. They list all 178 entries in the v2.48 recipe data, including rare combinations. Only selected recipes have been tested in play."""]

    for title, table in zip(("Specific pairs", "Item categories"), TABLES[:2]):
        lines += ["", "## " + title, "", "| First | Second | Result |", "|---|---|---|"]
        for base, left, donor, right, result in recipes(image, table):
            label = names[base] if table == TABLES[0] else TYPES[base]
            lines.append(f"| {ingredient(label, left)} | {ingredient(names[donor], right)} | {names[result]} |")

    groups = {kind: [] for kind in SEAL_TABLES}
    for base, left, donor, right, result in recipes(image, TABLES[2]):
        label, effect = seal_text(image, seals, base, result)
        groups[base].append(f"| {ingredient(TYPES[base], left)} | {ingredient(names[donor], right)} | "
                            f"{label} | {effect} |")
    for kind, rows in groups.items():
        lines += ["", f"## {TYPES[kind]} seals", "",
                  "| First | Second | Seal | Effect |", "|---|---|---|---|", *rows]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    rom = DEFAULT_ROM.read_bytes()
    if hashlib.sha1(rom).hexdigest() != PATCHED_SHA1:
        raise SystemExit("Expected the Japanese v2.48 NP baseline")
    GUIDE.write_text(render(rom), encoding="utf-8")
    print(GUIDE)
