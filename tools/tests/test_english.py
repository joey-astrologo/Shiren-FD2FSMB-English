"""Checks for the English pilot against the local, verified Japanese and English inputs."""
import re
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_english as en
import extract_text as tx
import fusion_guide
import reinsert_text as rt
from test_clear_records import DUNGEONS
from test_guest import GROUPS
from test import SYMBOLS, verify_glyphs


class EnglishPilot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.original = tx.ips.DEFAULT_ROM.read_bytes()
        cls.reference = tx.find_rom(tx.EN_SHA1)
        if cls.reference is None:
            raise unittest.SkipTest("English reference ROM unavailable")
        cls.image, cls.offsets, cls.splits, cls.size = en.build()
        cls.alphabet = en.install_font(bytearray(cls.original), cls.reference, tx.glyphs())

    def test_header_and_isolation(self):
        self.assertEqual(len(self.image), 6291456)
        checksum = (sum(self.image) + sum(self.image[0x400000:])) & 65535
        self.assertEqual(tx.word(self.image, 0x40FFDE), checksum)
        self.assertEqual(tx.word(self.image, 0x40FFDC), checksum ^ 65535)
        # Original strings, NP name writer, bank mirrors and FA handler.
        for start, end in [(0x3E0000, 0x400000), (0x3E782, 0x3E7C0),
                           (0x408000, 0x40FFDC), (0x4E2000, 0x4E2400)]:
            self.assertEqual(self.image[start:end], self.original[start:end])

    def test_table_and_shared_text(self):
        self.assertEqual(len(self.offsets), 4096)
        self.assertEqual(sorted(set(self.offsets)), self.offsets)
        for addr in en.READERS:
            self.assertEqual(self.image[addr:addr+4], bytes.fromhex("bf00005b"))
            self.assertEqual(self.image[addr+11:addr+18], bytes.fromhex("a05b00df00205b"))
        for j, i in enumerate(self.splits):
            self.assertEqual(tx.word(self.image, en.THRESHOLDS+2*j), i)
            self.assertEqual(self.offsets[i] >> 16, 0x5C+j)
            self.assertEqual(self.offsets[i-1] >> 16, 0x5B+j)
        self.assertEqual(tx.word(self.image, en.THRESHOLDS + 2*len(self.splits)), 65535)
        for i in (0, 182, 2905, 3464):
            self.assertEqual(self.entry(i).end, self.entry(i+1).end)
        self.assertEqual(self.entry(4095).end, en.START + self.size)

    def entry(self, index):
        return tx.decode(self.image, self.offsets[index], en.LIMIT, self.alphabet, extended=True)

    def test_mixed_script(self):
        self.assertIn("Mugura", self.entry(2219).text)
        self.assertIn("Suspend", self.entry(3392).text)
        self.assertIn("{event:FCFF}{event:FEFF}", self.entry(3456).text)
        self.assertIn("ABCDEFGHIJ", self.entry(398).text.replace(" ", ""))
        self.assertEqual(self.entry(2905).text, "ケヤキ{end}")
        # All non-pilot table strings must still decode as their Japanese text.
        changed = set(map(int, en.json.loads(en.PILOT.read_text(encoding="utf-8"))))
        changed.update((*range(398, 403), *range(453, 462), 3465))
        japanese = tx.extract(self.original, tx.glyphs(), 4096, 2223, extended=True)
        for i, source in enumerate(japanese):
            if i not in changed:
                self.assertEqual(self.entry(i).text, source.text, f"ID {i}")

    def test_latin_pixels_and_kana(self):
        for index in en.LATIN:
            if not index:
                continue
            source = en.BITMAP + tx.word(self.reference, 0x1C699A + 2*index)
            dest = en.BITMAP + tx.word(self.image, en.OFFSETS + 2*index)
            size = 2*self.image[en.SIZES + 2*index + 1]
            self.assertEqual(self.image[dest:dest+size], self.reference[source:source+size])
            for table in [en.OFFSETS, en.SIZES]:
                self.assertEqual(tx.word(self.original, table + 2*index),
                                 tx.word(self.image, table + 2*(en.SPARE+index)))

    def test_guards(self):
        with self.assertRaises(ValueError):
            en.patch(bytearray(b"occupied"), 0, bytes(8), bytes(8))
        with self.assertRaises(ValueError):
            en.install_table(bytearray(self.original), [], rt.Encoder(self.alphabet))
        with self.assertRaises(ValueError):
            en.label_bitmap(self.reference, "This will not fit")

    def test_name_build(self):
        image, offsets, _, _ = en.build(development=True)
        self.assertEqual(en.hashlib.sha1(self.image).hexdigest(),
                         "6bde9c1a439dff48b5ad7dfff90e8633dc914ee5")
        self.assertEqual(len(image), len(self.image))
        self.assertEqual(tx.word(image, 0x40FFDE),
                         (sum(image) + sum(image[0x400000:])) & 65535)
        for pos in (0x49595, 0x495B6, 0x4BD4C):
            self.assertEqual((self.image[pos], image[pos]), (4, 6))
        # Signature, journal pointers, native checksum writer and seed records.
        for start, end in [(0x3E606, 0x3E60C), (0x3E6A9, 0x3E6B2),
                           (0x3E782, 0x3E7BE), (0x67AE6, 0x67E5A)]:
            self.assertEqual(image[start:end], self.original[start:end])
        for index, expected in [(449, "Shiren"), *enumerate(en.name_patch.NAMES, 1312)]:
            entry = tx.decode(image, offsets[index], en.LIMIT, self.alphabet, extended=True)
            self.assertEqual(entry.text, expected + "{end}")

    def test_clear_record_tables(self):
        image, offsets, _, _ = en.build(development=True)
        # Only change the second score read, dungeon selector and two
        # timer branches. Preserve the pilot and the SRAM writer.
        edits = {0x46226B, 0x49BE1C, *range(0x49BE2F, 0x49BE34), *range(0x49BE3C, 0x49BE41)}
        for start, end in ((0x462100, 0x462537), (0x49BE00, 0x49BEE0)):
            self.assertEqual(self.image[start:end], self.original[start:end])
            self.assertEqual({p for p in range(start, end) if image[p] != self.original[p]},
                             {p for p in edits if start <= p < end})
        self.assertEqual(image[0x46226B], 0x54)
        self.assertEqual(image[0x49BE1B:0x49BE1F], bytes.fromhex("af 2c d6 7e"))
        for at in (0x49BE2F, 0x49BE3C):
            self.assertEqual((image[at], at+2+image[at+1]), (0x90, 0x49BE66))
            self.assertEqual((image[at+2], at+4+image[at+3]), (0xD0, 0x49BE4E))
        # Valley Inn's index must agree with both the score table and
        # the separate timer slot used when an adventure ends.
        for i, dungeon in enumerate(DUNGEONS):
            self.assertEqual(tx.word(image, 0x4621C0+2*i), dungeon)
            self.assertEqual(tx.word(image, 0x4D6700+2*dungeon), 801*i)
            self.assertEqual(image[0x49BEC0+dungeon], i)
        # Dungeon IDs 17 and 18 share the Golden Room board and clock.
        for dungeon in (17, 18):
            self.assertEqual(tx.word(image, 0x4D6700+2*dungeon), 801*8)
            self.assertEqual(image[0x49BEC0+dungeon], 8)
        labels = tx.decode(image, offsets[3171], en.LIMIT, self.alphabet, extended=True).text
        self.assertEqual(len(labels.split("{line}")), len(DUNGEONS))
        self.assertIn("10K Road", labels.split("{line}")[6])

    def test_inventory_build(self):
        image, offsets, _, _ = en.build(development=True)

        def text(i):
            return tx.decode(image, offsets[i], en.LIMIT, self.alphabet, extended=True).text

        # The item guide is the narrower of the two lists. Item descriptions
        # have three lines below the title. Blank slots must remain blank.
        widths = {c: image[en.SIZES+2*i] if i else 3 for i, c in en.LATIN.items()}
        # The suffix bypasses the text table. Check the actual LDA operands
        # and budget for both identified names and randomized appearances.
        suffix = "".join(en.LATIN[tx.word(image, 0x4FF46+8*i)] for i in range(4))
        self.assertEqual(suffix, "(Cr)")
        for i in (*range(911, 938), *range(1103, 1130)):
            label = text(i).removesuffix("{end}") + suffix
            self.assertLessEqual(sum(widths[c] for c in label), 151, label)
        for i in (*range(764, 994), *range(995, 1148), *range(2673, 2683)):
            name = text(i).removesuffix("{end}")
            self.assertTrue(name.strip(), i)
            self.assertLessEqual(sum(widths[c] for c in name), 128, i)
        empty = []
        for i in range(1359, 1589):
            if self.entry(i).text == "{line}{end}":
                empty.append(i)
                self.assertEqual(text(i), "{line}{end}")
                continue
            lines = text(i).removesuffix("{end}").removesuffix("{line}").split("{line}")
            self.assertLessEqual(len(lines), 3, i)
            for line in lines:
                self.assertTrue(line.strip(), i)
                self.assertLessEqual(sum(widths[c] for c in line), 210, i)
        self.assertEqual(empty, [*range(1437, 1445), 1481, 1504, 1505])
        self.assertIn("100 Gitan", text(1398))
        self.assertIn("5%", text(1536))
        # The retail spelling table is unused after moving the Haven checks.
        for i in range(1202, 1236):
            self.assertEqual(text(i), self.entry(i).text, i)
        for i in range(38):
            pos = 0x3A8000 + tx.word(image, 0x3A8000+2*i)
            if i in (22, 23):
                self.assertEqual(image[pos:pos+66], bytes([5])+bytes(65))
                continue
            if i in (25, 33):
                label = "Store" if i == 25 else "Step"
                self.assertEqual(image[pos:pos+40], en.label_bitmap(self.reference, label, 3))
                continue
            src_image = self.image if i == 6 else self.reference
            src = 0x3A8000 + tx.word(src_image, 0x3A8000+2*i)
            size = 1+13*src_image[src]
            self.assertEqual(image[pos:pos+size], src_image[src:src+size], i)
        self.assertEqual(image[0x49D3E], 5)
        self.assertEqual(image[0x3A8000:0x3A8082], self.original[0x3A8000:0x3A8082])
        # The E markers, status icons, Sell, counts and blank are already
        # usable in v2.48. In particular, the final count is two digits.
        for i in range(38, 54):
            pos = 0x3A8000 + tx.word(image, 0x3A8000 + 2*i)
            size = 1 + 13*self.original[pos]
            self.assertEqual(image[pos:pos+size], self.original[pos:pos+size], i)

    def test_spell_table(self):
        image, offsets, _, _ = en.build(development=True)

        def text(i):
            return tx.decode(image, offsets[i], en.LIMIT, self.alphabet, extended=True).text

        # FD2FSMB moved the main table and extended it to Introduction
        # Letter. The original aliases at the end are all Monster House.
        words = set()
        for i in range(2624, 2669):
            if i in (2642, 2660, 2661, 2667, 2668):
                self.assertEqual(text(i), "{line}{end}", i)
                continue
            word = text(i).removesuffix("{end}")
            self.assertRegex(word, "^[a-zA-Z]{1,6}$")
            self.assertEqual(image[offsets[i]+len(word)], 255)
            self.assertNotIn(word.lower(), words)
            words.add(word.lower())
            if i < 2660:
                self.assertTrue(text(1445+i-2624).endswith("{line}Scribe: "+word+"{end}"), i)
        self.assertEqual(len(words), 40)
        for i, word in [(2626, "Light"), (2628, "Slash"), (2639, "House"),
                        (2649, "Bomb"), (2650, "Haven"), (2659, "Letter")]:
            self.assertEqual(text(i), word+"{end}")
        for at in (0x3080C, 0x30867):
            self.assertEqual(tx.word(image, at), 2650)
        for at in (0x4671A1, 0x467583):
            self.assertEqual(tx.word(image, at), 2649)
        # Native writing, resolution and display must keep six bytes.
        for start, end in ((0x30259, 0x30295), (0x3091F, 0x309D1),
                           (0x33C56, 0x33C82), (0x495CD, 0x49602)):
            self.assertEqual(image[start:end], self.original[start:end])

    def test_fusion_guide(self):
        image, _, _, _ = en.build(development=True)
        for start, count in zip(fusion_guide.TABLES, (31, 18, 129), strict=True):
            self.assertEqual(image[start:start+0x500], self.original[start:start+0x500])
            rows = list(fusion_guide.recipes(image, start))
            self.assertEqual(len(rows), count)
            self.assertEqual(len(set(rows)), count)
        guide = fusion_guide.render(image)
        self.assertEqual(guide, fusion_guide.GUIDE.read_text(encoding="utf-8"))
        for row in ("| Medical Herb | Life Herb **(blessed)** | Revival Herb |",
                    "| Gather Scroll **(cursed)** | Rewind Scroll **(cursed)** | Genocide Scroll |",
                    "| Haven Scroll **(cursed)** | Forgetful Herb **(blessed)** | Blank Scroll |",
                    "| Scroll | Forgetful Herb **(blessed)** | Rewind Scroll |",
                    "| Bracer | Sleep Herb | Alert | Prevents sleep. |",
                    "| Bracer | Trap Scroll **(blessed)** | Trapper | Improves trap handling. |",
                    "| Item Map Scroll | Monster Map Scroll | Light Scroll |",
                    "| Staff | Poison Herb | Slow Staff |",
                    "| Sword | Tunnel Staff | Dig | Digs walls but may break. |"):
            self.assertIn(row, guide.splitlines())

    def test_seal_rows(self):
        seals = en.json.loads(en.items.SEALS.read_text(encoding="utf-8"))
        image, offsets, _, _ = en.build(development=True)
        encoder = rt.Encoder(self.alphabet)
        widths = {c: image[en.SIZES+2*i] if i else 3 for i, c in en.LATIN.items()}
        # Keep the native slot tables, effect IDs, colours and removal code.
        for start, end in ((0x4B0000, 0x4B0480), (0x4D7000, 0x4D7A00),
                           (0x49F6C, 0x4A087), (0x4F4000, 0x4F4100)):
            self.assertEqual(image[start:end], self.original[start:end])
        ids = set()
        for base, count in ((0x4B0000, 48), (0x4B0080, 42), (0x4B0100, 35)):
            table = [tx.word(image, base+2*i) for i in range(64)]
            self.assertEqual(table[0], 2946)  # empty slot
            self.assertLessEqual(set(table[count+1:]), {0, 2971})
            ids.update(table[1:count+1])
            labels = {seals[str(i)].split("]")[0] for i in table[1:count+1]}
            self.assertEqual(len(labels), count)
        self.assertEqual(set(map(int, seals)), ids)
        self.assertEqual(len(ids), 110)
        for key, value in seals.items():
            self.assertRegex(value, r"^\[[A-Za-z]+\] [^{}]+\{end\}$")
            self.assertLessEqual(sum(widths[c] for c in value[:-5]), 210, key)
            self.assertTrue(image.startswith(encoder.encode(value), offsets[int(key)]), key)
        for index in (2946, 2971):
            entry = tx.decode(image, offsets[index], en.LIMIT, self.alphabet, extended=True)
            self.assertEqual(entry.text, self.entry(index).text)

    def test_dragon_shield(self):
        image, offsets, _, _ = en.build(development=True)

        def text(i):
            return tx.decode(image, offsets[i], en.LIMIT, self.alphabet, extended=True).text

        # Resolve both effects from the shield table, including Return in
        # its separate block. The counter message must leave line two free.
        self.assertEqual(text(tx.word(image, 0x4B0080 + 2*5)),
                         "[Scales] Weakens dragon fire. Stacks.{end}")
        self.assertEqual(text(tx.word(image, 0x4B0080 + 2*42)),
                         "[Return] Fire and blasts hurt foes too.{end}")
        self.assertEqual(text(1386).replace("{line}", " "),
                         "Halves dragon fire and weakens Flame Priest hits.{end}")
        self.assertEqual(text(3130), "Your shield hit {strvar:86} back!{line}{end}")
        for start, end in ((0x4EABC0, 0x4EABF0), (0x4EE160, 0x4EE16A),
                           (0x4F4900, 0x4F494D), (0x47DA00, 0x47DB00)):
            self.assertEqual(image[start:end], self.original[start:end])

    def test_mine_nabari_shield(self):
        image, offsets, _, _ = en.build(development=True)

        def text(i):
            return tx.decode(image, offsets[i], en.LIMIT, self.alphabet, extended=True).text

        self.assertEqual(text(tx.word(image, 0x4B0080 + 2*10)),
                         "[Blast] Reduces blast damage. Stacks.{end}")
        self.assertEqual(text(1394).replace("{line}", " "),
                         "Halves blast damage. Equip a Katana to cut it further.{end}")
        # Katana and Mine Nabari Shield, resonance bit, damage divisors.
        self.assertEqual(image[0x4DA00C:0x4DA00F], bytes([3, 35, 255]))
        self.assertEqual(image[0x4DA20C] & 1, 1)
        self.assertEqual(list(image[0x4EE2A1:0x4EE2A4]), [32, 128, 255])
        for start, end in ((0x21F85, 0x21F9D), (0x47DAD0, 0x47DAF0),
                           (0x4F4840, 0x4F4900), (0x4F50B0, 0x4F50E0)):
            self.assertEqual(image[start:end], self.original[start:end])

    def test_bandit_arrows(self):
        image, offsets, _, _ = en.build(development=True)

        def text(i):
            return tx.decode(image, offsets[i], en.LIMIT, self.alphabet, extended=True).text

        self.assertEqual(self.entry(1185).text, " {end}")
        self.assertEqual(text(1185), "x {end}")
        self.assertIn("miss or hit a wall", text(1378).replace("{line}", " "))
        self.assertIn("Missed Bomb Arrows bypass Blast", text(1529).replace("{line}", " "))
        self.assertEqual(text(187), "{strvar:80} guarded Power!{line}{end}")
        # Keep the shield name and protection on the same line after a
        # damage message, including on a shield with a fused seal.
        widths = {c: image[en.SIZES+2*i] if i else 3 for i, c in en.LATIN.items()}
        for i in (*range(786, 804), *range(980, 986)):
            line = text(i).removesuffix("{end}") + "+99 guarded Power!"
            self.assertLessEqual(sum(widths[c] for c in line), 224, i)
        # Keep the original projectile tables and both explosion paths.
        self.assertEqual(list(image[0x4EC6F4:0x4EC700]),
                         [16, 16, 17, 18, 17, 17, 19, 20, 19, 19, 20, 20])
        for start, end in ((0x4BB6E, 0x4BB95), (0x478300, 0x478430),
                           (0x4EC600, 0x4EC700), (0x4F5080, 0x4F5110)):
            self.assertEqual(image[start:end], self.original[start:end])

    def test_debuta_defenses(self):
        image, offsets, _, _ = en.build(development=True)

        def text(i):
            return tx.decode(image, offsets[i], en.LIMIT, self.alphabet, extended=True).text

        self.assertEqual(text(tx.word(image, 0x4B0080 + 2*6)),
                         "[Counter] Hits back in melee. Stacks.{end}")
        self.assertEqual(text(tx.word(image, 0x4B0080 + 2*19)),
                         "[Gitan] 100G cuts damage. Less is lost.{end}")
        self.assertIn("adjacent foes", text(1388))
        self.assertIn("25%. If you have less, it's wasted.", text(1398).replace("{line}", " "))
        self.assertEqual(text(2421), "Dodged {strvar:86}'s attack!{sound:4400}{line}{end}")
        self.assertEqual(text(2511), "Countered {strvar:86}!{line}{end}")
        # Preserve throw rates, ranges, rock accuracy, Counter divisors
        # and the two paths through the 24-bit Gitan payment routine.
        self.assertEqual(image[0x4EA881:0x4EA885], bytes([96, 64, 64, 64]))
        self.assertEqual(image[0x4EA889:0x4EA88D], bytes([2, 4, 6, 8]))
        self.assertEqual(image[0x4EE1C1:0x4EE1C5], bytes([48, 20, 11, 8]))
        for start, end in ((0x26AD9, 0x26B27), (0x21DBD, 0x21E60), (0x229C8, 0x22A20),
                           (0x4E4680, 0x4E46C0), (0x4F4780, 0x4F47F4), (0x4A4680, 0x4A4700)):
            self.assertEqual(image[start:end], self.original[start:end])

    def test_gitan_club_and_toss(self):
        image, offsets, _, _ = en.build(development=True)

        def text(i):
            return tx.decode(image, offsets[i], en.LIMIT, self.alphabet, extended=True).text

        self.assertEqual(text(1573).replace("{line}", " "),
                         "100 Gitan per hit adds 50% damage. Smaller amounts are wasted.{end}")
        self.assertEqual(text(tx.word(image, 0x4B0000 + 2*35)),
                         "[Gitan] 100G adds 50%. Less is wasted.{end}")
        self.assertEqual(text(tx.word(image, 0x4B0000 + 2*24)),
                         "[Toss] +50% vs some throwers. Stacks.{end}")
        # Each column holds the matching seal IDs for one monster family.
        # The author's list also mentions Bandits ($38), absent in v2.48.
        matches = image[0x4BE000:0x4BEF00]
        self.assertEqual([f for f in range(256) if 24 in matches[f::256]],
                         [4, 6, 17, 34, 46, 209])
        self.assertEqual(image[0x4E6230:0x4E6239], bytes([0, 2, 8, 16, 32, 32, 32, 32, 32]))
        for start, end in ((0x47F170, 0x47F188), (0x4BE000, 0x4BEF00),
                           (0x4E6000, 0x4E6240), (0x4E6880, 0x4E68F3)):
            self.assertEqual(image[start:end], self.original[start:end])
        guide = fusion_guide.render(image)
        for bracer in ("Misfire", "Piercing"):
            self.assertIn(f"| Sword | {bracer} Bracer | Toss | +50% vs some throwers. Stacks. |", guide)

    def test_combined_weapon_seals(self):
        from test_weapons import WEAKNESSES

        image, _, _, _ = en.build(development=True)
        matches = fusion_guide.weapon_weaknesses(image)
        self.assertEqual({f: s for f, s in matches.items() if len(s) > 1}, WEAKNESSES)
        self.assertEqual(matches[0xCC], (3, 19, 20))
        self.assertEqual(matches[0xD8], (3,))
        guide = fusion_guide.render(image)
        for row in ("| Monster Daikon | Ghost, Toss, Plant |",
                    "| Old Man Tank | Bomb, Iron, Toss |",
                    "| Pumkorepkin | Ghost, Air, Iron, Plant |",
                    "| Bomb Urchin | Eye, Bomb, Aqua |",
                    "| Sword | Weed | Plant | Strong against plants. |"):
            self.assertIn(row, guide)

    def test_sleep_and_daze_on_swords(self):
        from test_weapon_status import LIMITS

        image, offsets, _, _ = en.build(development=True)
        # Keep the chance tests, Dotanuki bonuses and effect handlers intact.
        for start, end in ((0x23FFF, 0x2401C), (0x24080, 0x24099),
                           (0x47DB00, 0x47DB37), (0x47ED00, 0x47ED3C),
                           (0x4A7180, 0x4A71EF), (0x4ED300, 0x4ED36C)):
            self.assertEqual(image[start:end], self.original[start:end])
        for seal, pos, herb, label in ((28, 0x4ED320, "Sleep Herb", "[Sleep] May put foes to sleep."),
                                       (29, 0x4ED360, "Confusion Herb", "[Daze] May confuse foes.")):
            self.assertEqual(image[pos:pos+len(LIMITS)], bytes(LIMITS))
            text_id = tx.word(image, 0x4B0000 + 2*seal)
            text = tx.decode(image, offsets[text_id], en.LIMIT, self.alphabet, extended=True).text
            self.assertEqual(text, label + "{end}")
            name, effect = label[1:].split("] ")
            self.assertIn(f"| Sword | {herb} | {name} | {effect} |", fusion_guide.render(image))
        self.assertEqual(fusion_guide.status_rates(image),
                         ["6.25%", "12.5%", "25%", "37.5%", "50%", "75%", "100%", "100%"])

    def test_sleep_and_daze_on_shields(self):
        from test_shield_status import LIMITS

        image, offsets, _, _ = en.build(development=True)
        for start, end in ((0x4F4A00, 0x4F4B70), (0x4EE480, 0x4EE4E9),
                           (0x47EE00, 0x47EE40)):
            self.assertEqual(image[start:end], self.original[start:end])
        guide = fusion_guide.render(image)
        for seal, pos, herb, label in ((23, 0x4EE4A0, "Sleep Herb", "[Sleep] May put foes to sleep."),
                                       (24, 0x4EE4E0, "Confusion Herb", "[Daze] May confuse foes.")):
            self.assertEqual(image[pos:pos+len(LIMITS)], bytes(LIMITS))
            text_id = tx.word(image, 0x4B0080 + 2*seal)
            text = tx.decode(image, offsets[text_id], en.LIMIT, self.alphabet, extended=True).text
            self.assertEqual(text, label + "{end}")
            name, effect = label[1:].split("] ")
            self.assertIn(f"| Shield | {herb} | {name} | {effect} |", guide)

    def test_blind_and_mirage_on_swords(self):
        from test_weapon_status import VISION_LIMITS

        image, offsets, _, _ = en.build(development=True)
        for start, end in ((0x24073, 0x24080), (0x240A7, 0x240BC),
                           (0x47ED40, 0x47ED7C), (0x4A7200, 0x4A726F),
                           (0x4E9C00, 0x4E9C0F), (0x4ED380, 0x4ED3E9)):
            self.assertEqual(image[start:end], self.original[start:end])
        guide = fusion_guide.render(image)
        for seal, pos, herb, label in ((30, 0x4ED3A0, "Blindness Herb", "[Blind] May blind foes."),
                                       (31, 0x4ED3E0, "Delusion Herb", "[Mirage] May cause illusions.")):
            self.assertEqual(image[pos:pos+len(VISION_LIMITS)], bytes(VISION_LIMITS))
            text_id = tx.word(image, 0x4B0000 + 2*seal)
            text = tx.decode(image, offsets[text_id], en.LIMIT, self.alphabet, extended=True).text
            self.assertEqual(text, label + "{end}")
            name, effect = label[1:].split("] ")
            self.assertIn(f"| Sword | {herb} | {name} | {effect} |", guide)
        self.assertEqual(fusion_guide.vision_rates(image),
                         ["9.375%", "18.75%", "31.25%", "50%", "75%", "100%", "100%", "100%"])

    def test_blind_and_mirage_on_shields(self):
        from test_shield_status import VISION_LIMITS

        image, offsets, _, _ = en.build(development=True)
        for start, end in ((0x4F4A00, 0x4F4A40), (0x4F4B80, 0x4F4BEF),
                           (0x4EE500, 0x4EE569), (0x47EE40, 0x47EE80)):
            self.assertEqual(image[start:end], self.original[start:end])
        guide = fusion_guide.render(image)
        for seal, pos, herb, label in ((25, 0x4EE520, "Blindness Herb", "[Blind] May blind foes."),
                                       (26, 0x4EE560, "Delusion Herb", "[Mirage] May cause illusions.")):
            self.assertEqual(image[pos:pos+len(VISION_LIMITS)], bytes(VISION_LIMITS))
            text_id = tx.word(image, 0x4B0080 + 2*seal)
            self.assertEqual(text_id, tx.word(image, 0x4B0000 + 2*(seal+5)))
            text = tx.decode(image, offsets[text_id], en.LIMIT, self.alphabet, extended=True).text
            self.assertEqual(text, label + "{end}")
            name, effect = label[1:].split("] ")
            self.assertIn(f"| Shield | {herb} | {name} | {effect} |", guide)

    def test_seal_and_slow_on_swords(self):
        from test_seal_slow import SEAL, SLOW

        image, offsets, _, _ = en.build(development=True)
        for start, end in ((0x240D6, 0x240EE), (0x2835D, 0x283AC),
                           (0x47DB40, 0x47DB57), (0x47ED80, 0x47EDBC),
                           (0x4A7280, 0x4A732D), (0x4A8800, 0x4A8817),
                           (0x4E9C60, 0x4E9C6D), (0x4ED440, 0x4ED4A9)):
            self.assertEqual(image[start:end], self.original[start:end])
        self.assertEqual(image[0x4ED460:0x4ED460+len(SEAL)], bytes(SEAL))
        self.assertEqual(image[0x4ED4A0:0x4ED4A0+len(SLOW)], bytes(SLOW))
        guide = fusion_guide.render(image)
        for seal, donors, label in ((33, ("Sealing Staff",), "[Seal] May seal foes."),
                                    (34, ("Poison Herb", "Slow Staff"), "[Slow] May slow foes.")):
            text_id = tx.word(image, 0x4B0000 + 2*seal)
            text = tx.decode(image, offsets[text_id], en.LIMIT, self.alphabet, extended=True).text
            self.assertEqual(text, label + "{end}")
            name, effect = label[1:].split("] ")
            for donor in donors:
                self.assertIn(f"| Sword | {donor} | {name} | {effect} |", guide)
        rates = fusion_guide.seal_slow_rates(image)
        self.assertEqual(rates[3], ("50%", "37.5%"))
        self.assertEqual(rates[5], ("100%", "75%"))

    def test_seal_and_slow_on_shields(self):
        from test_shield_status import CUTOFFS

        image, offsets, _, _ = en.build(development=True)
        for start, end in ((0x4F4A00, 0x4F4A48), (0x4F4C40, 0x4F4CAD),
                           (0x4EE5C0, 0x4EE629), (0x47EE80, 0x47EEC0)):
            self.assertEqual(image[start:end], self.original[start:end])
        self.assertEqual(image[0x4EE5E0:0x4EE5E9], bytes(CUTOFFS["E"]))
        self.assertEqual(image[0x4EE620:0x4EE629], bytes(CUTOFFS["L"]))
        guide = fusion_guide.render(image)
        for seal, donors, label in ((28, ("Sealing Staff",), "[Seal] May seal foes."),
                                    (29, ("Poison Herb", "Slow Staff"), "[Slow] May slow foes.")):
            text_id = tx.word(image, 0x4B0080 + 2*seal)
            self.assertEqual(text_id, tx.word(image, 0x4B0000 + 2*(seal+5)))
            text = tx.decode(image, offsets[text_id], en.LIMIT, self.alphabet, extended=True).text
            self.assertEqual(text, label + "{end}")
            name, effect = label[1:].split("] ")
            for donor in donors:
                self.assertIn(f"| Shield | {donor} | {name} | {effect} |", guide)
        rates = fusion_guide.shield_seal_slow_rates(image)
        self.assertEqual(rates[0], ("6.25%", "9.375%"))
        self.assertEqual(rates[3], ("37.5%", "50%"))
        self.assertEqual(rates, [(slow, seal) for seal, slow in fusion_guide.seal_slow_rates(image)])

    def test_hex_on_swords_and_shields(self):
        from test_hex import CODES, LIMITS

        image, offsets, _, _ = en.build(development=True)
        # Preserve the six conditional rolls, Hex detection, slot counting
        # and the part of Seal that clears the target's confusion.
        for start, end in ((0x47ED00, 0x47EEC0), (0x47E000, 0x47E020),
                           (0x4ED640, 0x4ED660), (0x4EE780, 0x4EE7A0),
                           (0x4F2F00, 0x4F2FE0), (0x4A8800, 0x4A8817)):
            self.assertEqual(image[start:end], self.original[start:end])
        for gear, table in (("sword", 0x4B0000), ("shield", 0x4B0080)):
            self.assertEqual([tx.word(image, table+2*n) for n in CODES[gear]],
                             [2981, 2982, 2983, 2984, 2987, 2986, 2962])
        text = tx.decode(image, offsets[2962], en.LIMIT, self.alphabet, extended=True).text
        self.assertEqual(text, "[Hex] May cause multiple ailments.{end}")
        self.assertEqual(fusion_guide.hex_rates(image),
                         list(zip(LIMITS["sword"], LIMITS["shield"], strict=True)))
        guide = fusion_guide.render(image)
        for row in ("| Slow | 2/64 | 3/64 |", "| Seal | 3/64 | 2/64 |"):
            self.assertIn(row, guide.splitlines())

    def test_bestiary_and_records(self):
        image, offsets, _, _ = en.build(development=True)
        widths = {c: image[en.SIZES+2*i] if i else 3 for i, c in en.LATIN.items()}

        def entry(i):
            return tx.decode(image, offsets[i], en.LIMIT, self.alphabet, extended=True)

        names = set(range(511, 644))
        for level, base in enumerate((452, 645, 705, 2561)):
            names.update(range(base, base+59))
            extra = 2826 + 32*level
            names.update(range(extra, extra+16))
            for i in range(extra-9, extra):
                self.assertEqual(entry(i).text, "{line}{end}", i)
        self.assertEqual(len(names), 433)
        for i in names:
            name = entry(i).text.removesuffix("{end}")
            self.assertTrue(name.strip(), i)
            self.assertLessEqual(sum(widths[c] for c in name), 99, i)
        for i, name in ((527, "Shopkeeper"), (2561, "Gitan Mamul"),
                        (2826, "Lantern Puffer"), (2905, "Keyaki"), (2906, "ki")):
            self.assertEqual(entry(i).text, name+"{end}", i)
        for i in (2905, 3464):
            self.assertEqual(entry(i).end, entry(i+1).end)
        self.assertEqual(offsets[3465], offsets[3464]+2)
        self.assertTrue(entry(3465).text.startswith('3Normal'))

        # Ranking numbers and names are drawn at fixed tile positions.
        # Include the invisible spacing commands in the label advances.
        for i, advance in ((1270, 75), (1273, 13), (1275, 10), (1278, 8),
                           (1301, 21), (1309, 65)):
            text = entry(i).text.removesuffix("{end}")
            pad = sum(int(v, 16) for v in re.findall(r"\{fn:(....)\}", text))
            letters = re.sub(r"\{fn:....\}", "", text)
            self.assertEqual(pad + sum(widths[c] for c in letters), advance, i)

    def test_arrow_messages(self):
        image, offsets, _, _ = en.build(development=True)

        def text(i):
            return tx.decode(image, offsets[i], en.LIMIT, self.alphabet, extended=True).text

        # Preserve shot selection, accuracy and the two hit-message callers.
        for start, end in ((0x26A94, 0x26C39), (0x2286F, 0x228D3), (0x33396, 0x33612)):
            self.assertEqual(image[start:end], self.original[start:end])
        self.assertEqual([i for i in range(224) if image[0x341D5+i] == 4], list(range(16, 22)))
        self.assertEqual(text(190), "{strvar:80} hit {strvar:86}!{line}{end}")
        self.assertEqual(text(20), "{strvar:80}{line}hit {strvar:86}.{line}{end}")
        self.assertEqual(text(1375), text(1376))
        self.assertIn("recover missed shots", text(1375))
        self.assertIn("Pierce foes and vanish", text(1377))

    def test_dungeon_messages(self):
        image, offsets, _, _ = en.build(development=True)
        widths = {c: image[en.SIZES+2*i] if i else 3 for i, c in en.LATIN.items()}

        def text(i):
            return tx.decode(image, offsets[i], en.LIMIT, self.alphabet, extended=True).text

        # The second line is reserved for damage. An extra line in ID 44
        # interrupts continuous attacks even though no overflow hook fires.
        self.assertEqual(text(44), "{strvar:86} hit {strvar:86}!{line}{end}")
        self.assertLessEqual(2*99 + sum(widths[c] for c in " hit !"), 224)
        for i in (8, 9, 32, 38, 44, 57, 61):
            self.assertEqual(text(i).count("{line}"), 1)
        self.assertIn("{strvar:87}", text(61))
        self.assertIn("Took", text(8))
        self.assertIn("Dealt", text(9))
        # The Hermit's spell and its countdown share a name. Keep the
        # colon aligned with Confused on the Status tab.
        self.assertEqual(text(48), "{strvar:86} cast a{line}life-sapping spell!{line}{end}")
        self.assertEqual(text(4007), "Sapped{fn:000E}:{event:E6FF}{end}")
        self.assertEqual(sum(widths[c] for c in "Sapped") + 14,
                         sum(widths[c] for c in "Confused"))
        # Echo can blind the caster, and one reflected cast can drain
        # either one or three levels. Both messages have shared callers.
        self.assertEqual(text(153), "Blinded!{sound:A200}{line}{end}")
        self.assertEqual(text(302), "{sound:9E00}{strvar:86} leveled down!{line}{end}")
        self.assertEqual(image[0x34C00:0x34C40], self.original[0x34C00:0x34C40])
        for i in range(364):
            self.assertTrue(re.sub(r"\{[^}]+\}", "", text(i)).isascii(), i)
        for i in (2, 183, 296, 303):
            self.assertEqual(text(i), self.entry(i).text)
        # Class 4 hits use the bare arrow name. The replay also checks
        # that ID 1185 (stack count) only appears in the item menus.
        arrow_width = max(sum(widths[c] for c in text(n).removesuffix("{end}"))
                          for n in range(780, 786))
        self.assertEqual(arrow_width, sum(widths[c] for c in "Poison Arrows"))
        for key, value in en.json.loads(en.DUNGEON.read_text()).items():
            i = int(key)
            self.assertEqual(text(i), value)
            if i == 2528:  # English trap commands need different column padding.
                self.assertEqual(value, "{fn:0004}Take{fn:000E}Step{line}"
                                        "{fn:0004}Edit{fn:0010}Quit{line}{end}")
                continue
            self.assertEqual(re.findall(r"\{(?!line\})[^}]+\}", value),
                             re.findall(r"\{(?!line\}|glyph:)[^}]+\}", self.entry(i).text), i)
            for line in re.split(r"\{(?:line|break|next|clear)\}", value):
                static = re.sub(r"\{[^}]+\}", "", line)
                # Reserve room for actor names, plain item names and traps.
                # Decorated equipment and arbitrary events need live checks.
                size = sum(widths[c] for c in static)
                for arg in re.findall(r"\{strvar:(..)\}", line):
                    if i == 190 and arg == "80":
                        size += arrow_width
                    else:
                        size += 99 if arg in ("86", "87") else 128
                if i in (253, 2418, 2419, 2529):
                    size += 87 * line.count("{event:FEFF}")
                self.assertLessEqual(size, 224, i)
        for i in range(2784, 2815):
            if i == 2787:
                self.assertEqual(text(i), "{line}{end}")
                self.assertEqual(text(i+496), "{line}{end}")
                continue
            label = text(i).removesuffix("{end}")
            pad = 87 - sum(widths[c] for c in label)
            self.assertGreater(pad, 0)
            self.assertEqual(text(i+496), label+f"{{fn:{pad:04X}}}{{event:FAFF}}{{end}}")

    def test_prompt_layout(self):
        image, offsets, _, _ = en.build(development=True)
        widths = {c: image[en.SIZES+2*n] if n else 3 for n, c in en.LATIN.items()}

        def text(i):
            return tx.decode(image, offsets[i], en.LIMIT, self.alphabet, extended=True).text

        def width(label):
            spacing = sum(int(n, 16) for n in re.findall(r"\{fn:(....)\}", label))
            return spacing + sum(widths[c] for c in re.sub(r"\{fn:....\}", "", label))

        # The signed number cursor advances 18 pixels each time. The
        # digit renderer consumes 7 pixels even for a narrow digit.
        for i, sign in ((412, "+"), (413, "-")):
            first, gap, end = text(i).split("{numvar:11}")
            self.assertIn(sign, first)
            self.assertEqual((width(first), 7 + width(gap), end), (27, 18, "{end}"))

        prompt = text(2473)
        self.assertTrue(prompt.startswith("{clear}{strvar:00}"))
        self.assertTrue(prompt.endswith("{clear}{line}{end}"))
        lines = prompt[7:].removesuffix("{clear}{line}{end}").split("{line}")
        self.assertEqual(len(lines), 3)
        for line in lines:
            self.assertLessEqual(width(line.replace("{strvar:00}", text(585)[:-5])), 210)

        # Every name is padded to 87 pixels. FA supplies its marker,
        # then the 8-pixel gap brings the next cell to the cursor.
        pos = 0x4BFAFF
        self.assertEqual((tx.word(image, pos), tx.word(image, pos+2)), (3265, 3264))
        self.assertEqual(tuple(image[pos+8:pos+11]), (2, 6, 120))
        for i in (3266, 3267, 3268):
            self.assertEqual(87 + width(text(i)[:-5]) + 8, 120)
        lines = text(3264)[:-5].split("{line}")
        self.assertEqual(len(lines), 6)
        for row, line in enumerate(lines):
            prefix = "{fn:0004}{event:FBFF}{fn:0008}"
            self.assertEqual(line, prefix + ("Break trap" if row == 5 else "{event:FBFF}"))
        self.assertLessEqual(4 + 120 + width("Break trap"), 8*image[pos+6])

        # Both Fullness prompts use the same single-column Monster menu.
        choices = text(2754).removesuffix("{end}").split("{line}")
        for pos, prompt in ((0x4BFBF6, 2753), (0x4BFC03, 2755)):
            self.assertEqual((tx.word(image, pos), tx.word(image, pos+2)), (prompt, 2754))
            self.assertEqual(tuple(image[pos+8:pos+11]), (1, len(choices), 48))
            for label in choices:
                self.assertLessEqual(width(label), image[pos+10])

    def test_development_script(self):
        image, offsets, _, _ = en.build(development=True)
        # Use the same font slots as the live Mesen guard. Decoding only
        # through this subset also checks icon indices hidden by markup.
        alphabet = {index: self.alphabet[index] for index in en.LATIN.keys() | SYMBOLS}
        for i, addr in enumerate(offsets):
            if 1202 <= i <= 1235:  # Unused original spell table, separately checked.
                continue
            text = tx.decode(image, addr, en.LIMIT, alphabet, extended=True).text
            visible = re.sub(r"\{[^}]+\}", "", text)
            if i in (414, 417, 3409, 3410):
                self.assertEqual(text, self.entry(i).text, i)
            else:
                self.assertTrue(visible.replace("　", "").isascii(), i)
            if "{icon:046A:" in text:
                self.assertIn(i, (3243, 3358))
                self.assertEqual(text.count("{icon:046A:"), 4)
            self.assertNotIn("{glyph:", text, i)

    def test_player_instructions(self):
        image, offsets, _, _ = en.build(development=True)

        def words(i):
            text = tx.decode(image, offsets[i], en.LIMIT, self.alphabet, extended=True).text
            return text.replace("{line}", " ")

        self.assertIn("joke", words(822+595))
        self.assertIn("No boost if scribed.", words(885+595))
        self.assertIn("Use Put to return unpaid goods", words(2284))
        self.assertNotIn("Suspend", words(2284))
        # In Fei's puzzles Suspend really does take Shiren back to the inn.
        for i in (2124, 2126):
            self.assertIn("choose Suspend", words(i))

    def test_live_font_guard(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "glyphs.tsv"
            valid = "12\tglyph\t20\n13\tglyph\t1078\n14\tcommand\t53\n15\tsymbol\t39\n"
            path.write_text(valid)
            verify_glyphs(path)
            for kind, index in [("glyph", 0x430), ("glyph", en.SPARE+20),
                                ("command", 54), ("symbol", 41)]:
                path.write_text(valid + f"16\t{kind}\t{index}\n")
                with self.assertRaisesRegex(ValueError, f"frame 16 unreviewed {kind}"):
                    verify_glyphs(path)
            path.write_text("12\tcommand\t6\n")
            with self.assertRaisesRegex(ValueError, "No font activity"):
                verify_glyphs(path)

    def test_clear_badges(self):
        image, offsets, _, _ = en.build(development=True)
        for i in range(3084, 3094):
            entry = tx.decode(image, offsets[i], en.LIMIT, self.alphabet, extended=True)
            self.assertEqual(entry.raw, self.entry(i).raw)
        start = en.BITMAP + tx.word(image, en.OFFSETS + 2*0x436)
        self.assertEqual(start, 0x1CE380)
        self.assertEqual(image[en.SIZES+2*0x436:en.SIZES+2*0x437], bytes([17, 13]))
        self.assertEqual(self.image[start:start+26], self.original[start:start+26])
        self.assertNotEqual(image[start:start+26], self.original[start:start+26])
        self.assertEqual(image[0x1CE2E0:start], self.original[0x1CE2E0:start])
        self.assertEqual(image[start+26:0x1CE400], self.original[start+26:0x1CE400])

    def test_history_and_choices(self):
        image, offsets, _, _ = en.build(development=True)
        widths = {c: image[en.SIZES+2*i] if i else 3 for i, c in en.LATIN.items()}

        def text(i):
            return tx.decode(image, offsets[i], en.LIMIT, self.alphabet, extended=True).text

        def width(label):
            return sum(widths[c] for c in label)

        # Rank parts can mix independently. Keep the 192-pixel diary row
        # within bounds even for the longest combination.
        prefixes = [base+n for base in (3584, 3648, 3712) for n in range(32)] + [3839]
        suffixes = [*range(3776, 3796), *range(3808, 3812), 3824]
        for i in prefixes + suffixes:
            label = text(i).removesuffix("{end}")
            self.assertTrue(label.strip() and label.isascii(), i)
            self.assertEqual(label.endswith(" "), i in prefixes, i)
        longest = max(width(text(i)[:-5]) for i in prefixes)
        longest += max(width(text(i)[:-5]) for i in suffixes)
        self.assertLessEqual(width("Rank") + 16 + longest, 192)
        for i in range(3584, 3840):
            if i not in prefixes and i not in suffixes:
                self.assertEqual(text(i), self.entry(i).text, i)
        for i in range(3506, 3515):
            self.assertEqual(text(i).split("{event:")[1], self.entry(i).text.split("{event:")[1])

        # Every puzzle cell has its own flag lookup. The 100th needs
        # three digits. The last practice start uses D0 instead of D6.
        for i, start, flag in ((2510, 1, "D5"), (2550, 51, "D1")):
            lines = text(i).removesuffix("{line}{end}").split("{line}")
            self.assertEqual(len(lines), 10)
            for row, line in enumerate(lines):
                self.assertEqual(line.count("{event:"+flag+"FF}"), 5)
                labels = re.findall(r"(\d+)F", re.sub(r"\{[^}]+\}", "", line))
                self.assertEqual(list(map(int, labels)), [start+row+10*j for j in range(5)])
        self.assertEqual(text(3245).count("{event:D6FF}"), 8)
        self.assertIn("{event:D0FF}From 91F", text(3245))
        self.assertIn(text(3358).removesuffix("{end}"), text(3243))
        self.assertEqual(text(3358), self.entry(3358).text)

        # The native debug selector has ragged final columns. Check
        # the rendered width against the descriptor in ROM, in tiles.
        for i in range(428, 439):
            pos = 0x4BF800 + 13*(i-427)
            self.assertEqual(tx.word(image, pos+2), i)
            lines = text(i).removesuffix("{end}").split("{line}")
            self.assertEqual(len(lines), image[pos+9])
            for line in lines:
                pad = sum(int(v, 16) for v in re.findall(r"\{fn:(....)\}", line))
                labels = re.sub(r"\{fn:....\}", "", line)
                self.assertLessEqual(pad + width(labels), 8*image[pos+6], (i, line))

    def test_valley_inn(self):
        image, offsets, _, _ = en.build(development=True)
        widths = {c: image[en.SIZES+2*i] if i else 3 for i, c in en.LATIN.items()}

        def text(i):
            return tx.decode(image, offsets[i], en.LIMIT, self.alphabet, extended=True).text

        # The displaced guest now speaks through 3248. ID 1673 is an event.
        self.assertEqual(text(1673), self.entry(1673).text)
        self.assertIn("Guest:", text(3248))
        self.assertEqual(text(2354), self.entry(2354).text)
        self.assertIn("Hold B", text(2221))
        self.assertIn("{fn:80}{sound:4F00}{strvar:81}", text(2130))
        self.assertIn("{fn:02}", text(2258))
        for i in (*range(1671, 1684), *range(2090, 2137), *range(2219, 2244),
                  *range(2257, 2264), 2271, *range(2276, 2283), 2285, 2286, 3165, 3166):
            msg = text(i)
            self.assertTrue(msg.isascii(), i)
            if i in (1673, 2115, 2121):
                continue
            self.assertTrue(msg.endswith("{line}{end}"), i)
            for page in msg.removesuffix("{line}{end}").split("{clear}"):
                lines = re.split(r"\{(?:line|next)\}", page)
                self.assertLessEqual(len(lines), 4, i)
                for line in lines:
                    label = line.replace("{strvar:81}", "W"*6)
                    pixels = 128 * label.count("{strvar:80}")
                    pixels += sum(widths[c] for c in re.sub(r"\{[^}]+\}", "", label))
                    self.assertTrue(0 < pixels <= 210, (i, line))

        for i in range(2340, 2366):
            lines = text(i).removesuffix("{line}{end}").split("{line}")
            self.assertLessEqual(len(lines), 2)
            for line in lines:
                pad, label = line.split("}")
                center = int(pad[4:], 16) + sum(widths[c] for c in label)/2
                self.assertAlmostEqual(center, 112, delta=2, msg=i)

    def check_dialogue(self, filename):
        image, offsets, _, _ = en.build(development=True)
        source = en.json.loads(en.town.SOURCE.with_name(filename).read_text())
        controls = r"\{(?!line\})[^}]+\}"
        for key in source:
            i = int(key)
            message = tx.decode(image, offsets[i], en.LIMIT, self.alphabet, extended=True).text
            original = self.entry(i).text
            self.assertTrue(message.isascii(), i)
            self.assertEqual(re.findall(controls, message), re.findall(controls, original), i)
            self.assertEqual(message.endswith("{line}{end}"), original.endswith("{line}{end}"), i)
            for ending in ("{clear}", "{fn:02}", "{next}"):
                if original.endswith(ending+"{end}"):
                    self.assertTrue(message.endswith(ending+"{end}"), i)
        return image, offsets

    def test_bamboo_dialogue(self):
        image, offsets = self.check_dialogue("bamboo.json")
        for i in (*range(1656, 1671), *range(1738, 1759), *range(1795, 1889),
                  *range(1995, 2027), *range(2312, 2338)):
            msg = tx.decode(image, offsets[i], en.LIMIT, self.alphabet, extended=True).text
            self.assertTrue(msg.isascii(), i)
        # The four option combinations are scripts that call the same three
        # translated choices. Never replace them with a single fixed menu.
        for i in range(2330, 2334):
            self.assertEqual(tx.decode(image, offsets[i], en.LIMIT, self.alphabet,
                                       extended=True).text, self.entry(i).text)

    def test_summit_dialogue(self):
        image, offsets = self.check_dialogue("summit.json")

        def message(i):
            return tx.decode(image, offsets[i], en.LIMIT, self.alphabet, extended=True).text

        for i in (*range(1716, 1725), *range(1759, 1795), *range(1889, 1995),
                  *range(2060, 2085), *range(2157, 2173), *range(2181, 2184),
                  *range(2253, 2256), *range(2267, 2271), *range(2294, 2304),
                  2338, 2339, *range(2531, 2536)):
            self.assertTrue(message(i).isascii(), i)
        self.assertIn("{numvar:10}", message(1763))
        self.assertTrue(message(2160).endswith("{line}{fn:7F78}{end}"))
        self.assertIn("{strvar:01}!", message(2170))
        # The repeat rescue prompt already occupies two of the four lines.
        self.assertEqual(message(2532).count("{line}"), 1)
        self.assertIn("{strvar:00} meat!", message(2535))
        for n, dish in enumerate(("Peetan Ramen", "Gaze Noodles", "Grilled Todo")):
            choice = message(1918).split("{line}")[n]
            self.assertIn(dish, choice)
            self.assertIn(f"{300+100*n} Gitan", choice)
            for base in (1919, 1922, 1925):
                self.assertIn(dish, message(base+n))

    def test_valley_dialogue(self):
        image, offsets = self.check_dialogue("valley.json")

        def message(i):
            return tx.decode(image, offsets[i], en.LIMIT, self.alphabet, extended=True).text

        for i in range(1656, 2366):
            self.assertNotRegex(re.sub(r"\{[^}]*\}", "", message(i)), r"[ぁ-ヿ一-鿿]", i)
        for i in (1717, 2030, 2034, 2036, 2040):
            self.assertTrue(message(i).startswith(message(517).removesuffix("{end}")+":"), i)
        self.assertIn("Surala", message(2034))
        self.assertIn("Crisis Scroll", message(2052))
        self.assertIn("Send item", message(1736))
        for i, place in [(1725, "Valley Inn"), (1732, "Summit Town"), (1734, "Boulder Valley")]:
            for n in (i, 1731 if i == 1725 else i+1):
                self.assertIn(place, message(n).replace("{line}", " "))
        self.assertTrue(message(1699).endswith("{line}{fn:02}{end}"))

    def test_story(self):
        image, offsets, _, _ = en.build(development=True)
        # Scene pointers, subtitle IDs and delays all stay native.
        self.assertEqual(image[0x467F5:0x46951], self.original[0x467F5:0x46951])
        widths = {c: image[en.SIZES+2*n] if n else 3 for n, c in en.LATIN.items()}
        controls = r"\{(?!line\}|fn:00[0-9A-F]{2}\})[^}]+\}"
        for i in (*range(1589, 1656), *range(2191, 2201)):
            message = tx.decode(image, offsets[i], en.LIMIT, self.alphabet, extended=True).text
            original = self.entry(i).text
            if i in (1589, 1617, 1619, 1625, 1627):
                self.assertEqual(message, original, i)
                continue
            self.assertTrue(message.isascii(), i)
            self.assertEqual(re.findall(controls, message), re.findall(controls, original), i)
            self.assertEqual(message.endswith("{line}{end}"), original.endswith("{line}{end}"), i)
            if i >= 2191 and not 2194 <= i <= 2199:
                continue
            span, limit = (256, 2) if i < 2191 else (224, 4)
            body = message.partition("{clear}{fn:81}")[0].removeprefix("{fn:80}")
            for page in body.removesuffix("{end}").removesuffix("{line}").split("{clear}"):
                lines = page.split("{line}")
                self.assertLessEqual(len(lines), limit, i)
                for line in filter(None, lines):
                    pad, label = line.split("}", 1)
                    start = int(pad[4:], 16)
                    width = sum(widths[c] for c in label.replace("{strvar:81}", "WWWWWW"))
                    self.assertTrue(0 < start < 128 and start + width <= span - 8, i)
        for text, span, limit in [("W"*13+"{strvar:81}", 256, 2),
                                  ("W{line}W{line}W", 256, 2),
                                  ("W{line}"*4+"W", 224, 4)]:
            with self.assertRaises(ValueError):
                en.town.centered(text, widths, span, limit)

    def test_opening_cards_and_title(self):
        image, _, _, _ = en.build(development=True)
        for lo, hi in ((0x190546, 0x194506), (0x194546, 0x196546),
                       (0x46989, 0x46A11), (0x46AF3, 0x46B03), (0x4C600, 0x4C760)):
            self.assertEqual(image[lo:hi], self.reference[lo:hi])
            self.assertEqual(self.image[lo:hi], self.original[lo:hi])
        self.assertEqual(image[0x44B61:0x44B63], bytes.fromhex("80 06"))
        self.assertEqual(self.image[0x44B61:0x44B63], bytes.fromhex("d0 06"))
        # Each card points to two terminated lists of 24-pixel strips.
        cells = []
        for i in range(8):
            pos = 0x40000 + tx.word(image, 0x46AF3 + 2*i)
            end = image.index(255, pos, pos+48)
            self.assertEqual((end-pos) % 3, 0)
            for j in range(pos, end, 3):
                cell, x, y = image[j:j+3]
                self.assertLessEqual(x+24, 256)
                self.assertEqual(y, 136 if i % 2 else 96)
                cells.append(cell)
        self.assertEqual(cells, list(range(53)))
        # Leave the native loaders and logo animation intact.
        for lo, hi in ((0x46CAC, 0x47F21), (0x196546, 0x196DCA)):
            self.assertEqual(image[lo:hi], self.original[lo:hi])

    def test_scoreboard(self):
        image, _, _, _ = en.build(development=True)
        board = en.scoreboard
        self.assertEqual(image[0x34003F:0x340042], bytes.fromhex("00 aa d9"))
        self.assertEqual(self.image[0x34003F:0x340042], bytes.fromhex("27 ac f4"))
        self.assertEqual(image[board.ORDINAL:board.ORDINAL+30],
                         bytes([16, 14]) + bytes(24) + bytes.fromhex("00300030"))
        self.assertEqual(image[board.SOURCE:board.END], self.original[board.SOURCE:board.END])
        # Only replace whole commands. Command 09 counts each tile toward
        # the DMA window and FF supplies every row without a backreference.
        src, dst = board.SOURCE, board.DEST
        tiles = set()
        for start, end, first, count, _, _ in board.RUNS:
            self.assertLessEqual(src, start)
            self.assertEqual(image[dst:dst+start-src], self.original[src:start])
            dst += start-src
            src = end
            for tile in range(first, first+count):
                self.assertNotIn(tile, tiles)
                tiles.add(tile)
                self.assertEqual(image[dst:dst+3], bytes([9, 0, 255]))
                dst += 35
        self.assertEqual(image[dst:0x19BDEA], self.original[src:board.END])
        self.assertEqual(len(tiles), 59)
        self.assertEqual(len(tiles - {t for t in board.PAPER if t > 81}), 50)
        self.assertEqual(self.original[board.DEST:0x19BDEA], b"\xff"*(0x19BDEA-board.DEST))

    def test_staff_roll(self):
        image, _, _, _ = en.build(development=True)
        self.assertEqual(self.image[0x196DCA:0x19D000], self.original[0x196DCA:0x19D000])
        # Preserve the scroll code, original Japanese rows, FD2FSMB edits
        # and the five remaining bytes before the copyright tiles.
        for lo, hi in ((0x42BBC, 0x42E76), (0x44DE2, 0x44E02),
                       (0x198F1E, 0x19A052), (0x19A06E, 0x19AA00),
                       (0x19BDEA, 0x19C000), (0x19CFFB, 0x19D000)):
            self.assertEqual(image[lo:hi], self.original[lo:hi])
        self.assertEqual(tx.word(image, 0x198F1C), 0xFFFF)
        for i in range(169):
            ptr = 0x198DCA + 2*i
            pos = 0x190000 + tx.word(image, ptr)
            self.assertTrue(0x19C000 <= pos < 0x19D000)
            width = tx.word(image, pos+1)
            self.assertTrue(0 < width <= 32-image[pos])
            end = pos + 3 + 2*width
            self.assertLessEqual(end, 0x19D000)
            tiles = [tx.word(image, j) for j in range(pos+3, end, 2)]
            if 155 <= i <= 158:
                self.assertEqual((image[pos], width), (9, 14))
                first = 0x2D80 + 16*(i-155)
                self.assertEqual(tiles, list(range(first, first+14)))
                continue
            # Compare every other row and the actual glyphs it displays.
            self.assertEqual(tx.word(self.reference, ptr), pos & 0xFFFF)
            self.assertEqual(image[pos:end], self.reference[pos:end])
            for tile in set(tiles):
                self.assertLess(tile & 1023, 512)
                at = 0x196DCA + (tile & 1023)*16
                self.assertEqual(image[at:at+16], self.reference[at:at+16])

    def test_copyright_graphics(self):
        image, _, _, _ = en.build(development=True)
        self.assertEqual(image[0x3401D7:0x3401DD], bytes.fromhex("00 d0 d9 00 e0 d9"))
        self.assertEqual(self.image[0x3401D7:0x3401DD], self.original[0x3401D7:0x3401DD])
        # Independently decode the subset of native attribute commands
        # used in this screen and compare all 1,024 tilemap entries.
        self.assertEqual(image[0x19E000], 0x0E)
        indices = image[0x19E001:0x19E401]
        self.assertEqual(indices, self.reference[0x3AA401:0x3AA801])
        self.assertEqual(image[0x19E401:0x19E409], bytes.fromhex("3f ff")*4)
        stream = iter(image[0x19E409:0x19F000])

        def unpack(mask, shift):
            result = []
            while len(result) < 1024:
                op = next(stream)
                if op < 64:
                    result.extend([0] * (1 + (next(stream) if op == 63 else op)))
                elif op < 128:
                    self.assertEqual(op & 0xE0, 0x60)
                    result.extend([(op << shift) & mask, 0])
                else:
                    self.assertEqual(op & 0xE0, 0x80)
                    result.extend([(op << shift) & mask] * (2 + (op & (7 if shift else 3))))
            self.assertEqual(len(result), 1024)
            return result

        palette = unpack(0x1C, 0)
        for i in range(32, len(palette)):
            palette[i] ^= palette[i-32]
        flips = unpack(0xC0, 3)
        self.assertEqual(bytes(p | f for p, f in zip(palette, flips)),
                         self.reference[0x3A9C01:0x3AA001])
        pos = 0x19D000 + 27
        for i in range(1, max(indices)+1):
            src = 0x3A8E00 + i*32
            self.assertEqual(image[pos], 0x20)
            self.assertEqual(image[pos+1:pos+33], self.reference[src:src+32])
            pos += 33
        self.assertEqual(image[pos], 0)

    def test_storefront_tiles(self):
        image, _, _, _ = en.build(development=True)
        signs = en.storefronts
        # The loader at CPU $80:D6F7 uses one-based atlas IDs. Skip the
        # initial colors and variable palette groups before each tile list.
        tile_lists = []
        for pos in range(0x200000, 0x200159, 3):
            header = int.from_bytes(image[pos:pos+3], "little") - 0xC00000
            p = header + 1 + 2 * (1 + (image[header] & 7))
            for _ in range(image[header] >> 4):
                p += 1 + 2 * (1 + (image[p] & 15))
            count = tx.word(image, p) & 1023
            tile_lists.append({tx.word(image, p+2+2*i) for i in range(count)})

        occupied, graphics = set(), set()
        self.assertEqual(set(signs.ICONS), set(signs.PAIRS))
        for name, (top, bottom) in signs.PAIRS.items():
            tiles = {top, top+1, bottom, bottom+1}
            self.assertFalse(tiles & occupied, name)
            occupied.update(tiles)
            # Check that no other tileset loads a fragment of the icon.
            uses = [len(ids & tiles) for ids in tile_lists if ids & tiles]
            self.assertEqual(set(uses), {4}, name)
            pixels = b"".join(image[p:p+64] for p in signs.offsets(name))
            self.assertEqual(pixels, signs.graphic(name))
            graphics.add(pixels)
            for p in signs.offsets(name):
                self.assertEqual(self.image[p:p+64], self.original[p:p+64])
        self.assertEqual(len(occupied), 40)
        self.assertEqual(len(graphics), 10)

    def test_town_banners(self):
        image, _, _, _ = en.build(development=True)
        bank = en.TITLE_BANK
        self.assertEqual(image[0x5CD21], bank >> 16)
        self.assertEqual(self.image[0x5CD21], 0xDC)
        self.assertEqual(self.image[0x4D5922:0x4D5A12], self.original[0x4D5922:0x4D5A12])
        for start, end in [(0, 0x2000), (0xF790, 0x10000)]:
            self.assertEqual(image[bank+start:bank+end], self.original[0x1C0000+start:0x1C0000+end])
        occupied = set()
        for i in range(1, 29):
            pos = 0x4D5800 + 10*i
            if i > 2:
                self.assertEqual(self.image[pos:pos+10], self.original[pos:pos+10])
            record = image[pos:pos+10]
            cells = [c for c in record[1:] if c < 0xF0]
            source = en.title_strips(self.reference, i)
            if i == 4:
                source = source[:9] + source[-9:]
            if i == 11:
                source = source[11:26]
            if i == 12:
                source = source[10:] + [bytes(24)]
            if i == 16:
                source = en.title_strips(self.reference, 11)[19:25] + source[14:26]
            if i in (18, 19):
                name = source[15:23] if i == 18 else source[12:20]
                if i == 19:
                    name[-1] = bytes(v & 0xC0 for v in name[-1])
                source = name + en.title_strips(self.reference, 18)[:6] + [bytes(24)]
            if i == 20:
                source = source[5:18] + [bytes(24)]*2
            strips = []
            for cell in cells:
                self.assertNotIn(cell, occupied)
                occupied.add(cell)
                dest = bank + tx.word(image, 0x4D1700+2*cell)
                self.assertTrue(bank+0x2000 <= dest <= bank+0xF790-76)
                plane = image[dest+2:dest+34]+image[dest+35:dest+67]+image[dest+68:dest+76]
                if i <= 17 and i not in (11, 12, 16):
                    src = 0x1B0000 + tx.word(self.reference, 0x1B6000+2*(cell-128))
                    self.assertEqual(plane, self.reference[src:src+144:2])
                for x in (0, 8, 16):
                    strips.append(b"".join(plane[y+x:y+x+8] for y in (0, 24, 48)))
            if i <= 24:
                self.assertEqual(strips, source, i)
                continue
            # Leave a blank column between the floor and title, and keep
            # all three tiles of the last cell within the 32-column map.
            self.assertGreaterEqual(record[0], 7 if i == 25 else 5)
            self.assertLessEqual(record[0] + 3*len(cells), 32)
            for y in range(24):
                row = "".join(f"{s[y]:08b}" for s in strips)
                src = "".join(f"{s[y]:08b}" for s in source)
                if i == 25:
                    self.assertEqual(row[4:46], src[1:43])  # Fei's
                    self.assertEqual(row[56:66], src[55:65])  # P
                    self.assertEqual(row[77:85], row[87:95])  # zz
                    self.assertEqual(row[97:110], src[97:110])  # le
                elif i == 26:
                    self.assertEqual(row, src[56:175] + "0")
                elif i == 27:
                    self.assertEqual(row[3:75], src[127:199])
                    self.assertEqual(row[85:133], src[2:50])
                else:
                    self.assertEqual(row, src[143:191] + "0"*9 + src[2:41])

    def test_guest_menu_matches_title_cards(self):
        image, offsets, _, _ = en.build(development=True)
        checked = set()
        for _, menu, routes in GROUPS:
            if menu == 3245:  # Practice offers floor numbers, all for Trial Dojo.
                self.assertEqual({record for _, _, record in routes}, {73})
                continue
            # The menu is printed across rows and selected down each column.
            _, rows = en.journal.PAIRS[menu]
            labels = [label for column in zip(*rows, strict=True) for label in column]
            for label, (_, area, record) in zip(labels, routes, strict=True):
                self.assertEqual(image[0x4C8A00+area], record)
                index = 3358 if record == 98 else en.area_titles.CARDS[record][0]
                text = tx.decode(image, offsets[index], en.LIMIT, self.alphabet, extended=True).text
                self.assertEqual(text, label+"{end}", (menu, area, record))
                checked.add(record)
        self.assertEqual(len(checked), 24)

    def test_additional_area_cards(self):
        image, _, _, _ = en.build(development=True)
        # Discover the illustrated records in the Japanese ROM, including
        # those after the long runs of empty layouts.
        records = {i for i in range(128)
                   if min(self.original[0x4D5801+10*i:0x4D580A+10*i]) < 0xF0}
        self.assertEqual(len(records), 61)
        self.assertEqual(records, set(range(1, 29)) | set(en.area_titles.CARDS) | {98})
        mapping = image[0x4C8A00:0x4C8B00]
        self.assertEqual(mapping, self.original[0x4C8A00:0x4C8B00])
        self.assertTrue(records <= set(mapping))
        slots = {}
        for i in range(128):
            pos = 0x4D5800 + 10*i
            record = image[pos:pos+10]
            if i not in records:
                self.assertEqual(record, self.original[pos:pos+10])
                continue
            table = 0x4D1700 if i < 64 else en.EXTRA_TITLE_POINTERS
            if i == 98:
                self.assertEqual(record, self.original[pos:pos+10])
                self.assertEqual(record[1:5], b"\x7a"*4)
                self.assertEqual(tx.word(image, table+2*0x7A), tx.word(self.original, 0x4D17F4))
                continue
            cells = [c for c in record[1:] if c < 0xF0]
            self.assertTrue(cells)
            if i >= 30:
                self.assertEqual(cells, list(record[1:1+len(cells)]))
                self.assertGreaterEqual(record[0], 5)
                self.assertLessEqual(record[0]+3*len(cells), 32)
            for cell in cells:
                offset = tx.word(image, table + 2*cell)
                self.assertTrue(0x2000 <= offset <= en.EXTRA_TITLE_POINTERS-en.TITLE_BANK-76)
                self.assertEqual((offset-0x2000) % 76, 0)
                start = en.TITLE_BANK + offset
                block = image[start:start+76]
                self.assertEqual([block[j] for j in (0, 1, 34, 67)], [2, 0, 0, 0x54])
                slots[table, cell] = offset
        self.assertEqual(len(slots), len(set(slots.values())))
        # Keep the native cell decoder. Only the pointer lookup changes.
        self.assertEqual(image[0x5CD0D], 0x20)
        helper = 0x50000 + tx.word(image, 0x5CD0E)
        self.assertEqual(image[helper:helper+3], bytes.fromhex("e0 80 02"))
        self.assertIn(b"\xbf"+en.EXTRA_TITLE_POINTERS.to_bytes(3, "little"), image[helper:helper+20])
        self.assertEqual(image[0x5CD13:0x5CD20], self.original[0x5CD13:0x5CD20])

    def test_puzzle_number(self):
        image, _, _, _ = en.build(development=True)
        # The final two Fei floor records both enable the number flag.
        self.assertEqual(image[0x61833:0x61845], bytes.fromhex(
            "08 63 08 63 48 01 00 01 01 08 64 08 64 48 01 00 01 01"))
        self.assertEqual(image[0x4C8A48], 25)
        self.assertEqual(image[0x5CCE3:0x5CCEB], bytes.fromhex("20 b0 cd fa 68 20 00 f7"))
        # The ordinary tens path jumps straight to the original renderer.
        target = 0x5F705 + image[0x5F704]
        self.assertEqual(image[target:target+3], bytes.fromhex("4c b0 cd"))
        self.assertEqual(image[0xE9AC:0xE9AF], bytes.fromhex("20 00 fd"))
        self.assertEqual(image[0xFD07:0xFD0A], bytes.fromhex("4c 48 ea"))
        # The blanking loop now clears the extra column on both HUD rows.
        self.assertEqual(image[0xDFBC:0xDFCA],
                         bytes.fromhex("a0 08 00 c2 20 a9 a0 02 99 26 92 99 66 92"))
        self.assertEqual(image[0x408000:0x40FFDC], self.original[0x408000:0x40FFDC])
        for lo, hi in ((0x5CCE3, 0x5CCEB), (0x5F700, 0x5F717), (0xDFBC, 0xDFCA),
                       (0xE9AC, 0xE9AF), (0xFD00, 0xFD2D)):
            self.assertEqual(self.image[lo:hi], self.original[lo:hi])

    def test_town_layout_guards(self):
        widths = {"W": 14, " ": 3}
        self.assertIn("{line}{strvar:81}", en.town.dialogue("W"*10+" {strvar:81}", widths))
        with self.assertRaises(ValueError):
            en.town.dialogue("W{next}W{line}W{line}W{line}W", widths)
        with self.assertRaises(ValueError):
            en.town.sign("W"*16, widths)
        with self.assertRaises(ValueError):
            en.town.sign("W{line}W{line}W", widths)

    def test_word_wrap(self):
        widths = {"a": 5, "b": 3, " ": 3}
        self.assertEqual(en.items.wrap("a b b", widths, 11), "a b{line}b{end}")
        with self.assertRaises(ValueError):
            en.items.wrap("aaa", widths, 11)
        with self.assertRaises(ValueError):
            en.items.wrap("a a a a", widths, 6)


if __name__ == "__main__":
    unittest.main()
