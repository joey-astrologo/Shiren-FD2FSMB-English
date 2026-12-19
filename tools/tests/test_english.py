"""Checks for the English pilot against the local, verified Japanese and English inputs."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_english as en
import extract_text as tx
import reinsert_text as rt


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


if __name__ == "__main__":
    unittest.main()
