"""Checks for the UTF-8 source, encoder and the v2.48 Japanese round trip."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import extract_text as tx
import reinsert_text as rt


class Reinsertion(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = tx.ips.DEFAULT_ROM.read_bytes()
        alphabet = tx.glyphs()
        cls.encoder = rt.Encoder(alphabet)
        cls.entries = tx.extract(cls.rom, alphabet, 4096, 2223, extended=True)
        cls.rows, cls.gaps = tx.japanese_source(cls.entries, alphabet)

    def modify(self, index, **fields):
        rows = self.rows.copy()
        rows[index] = dict(rows[index], **fields)
        return rows

    def test_full_round_trip(self):
        self.assertEqual(rt.rebuild(self.rom, self.rows, self.encoder), self.rom)
        self.assertEqual(len(self.gaps), 23)
        for entry, row in zip(self.entries, self.rows, strict=True):
            self.assertFalse(set(row) - {"id", "text", "gap", "overlap"})
            self.assertEqual(self.encoder.encode(row["text"]), entry.raw)
            gap = b"".join(self.encoder.encode(text) for text in row.get("gap", []))
            self.assertEqual(gap, entry.gap)

    def test_variant_glyphs(self):
        text = "ー{glyph:B6:ー}飢{glyph:F47204:飢}中{glyph:F0C2:中}{glyph:F44C03}{end}"
        self.assertEqual(self.encoder.encode(text),
                         bytes.fromhex("64 b6 f33f f47204 c2 f0c2 f44c03 ff"))

    def test_commands(self):
        text = "{call:1709}{sound:FF00}{fn:00FF}{fn:02}{event:FFFF}{line}{end}"
        self.assertEqual(self.encoder.encode(text), bytes.fromhex("f51709 fdff00 fc00ff fc02 faffff fe ff"))
        for bad in ("{line}", "{end}{end}", "{event:FE}{end}", "{fn:00}{end}",
                    "{numvar:1234}{end}", "{sound:01}{end}", "{call:01}{end}",
                    "{line:00}{end}", "{glyph:B6:中}{end}", "A{end}", "{unknown}{end}"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.encoder.encode(bad)

    def test_conflicting_shared_bytes(self):
        with self.assertRaisesRegex(ValueError, "ID 1 Shared bytes"):
            rt.pack(self.modify(1, text="　{end}"), self.encoder)
        with self.assertRaisesRegex(ValueError, "ID 0 Invalid overlap"):
            rt.pack(self.modify(0, overlap=-1), self.encoder)

    def test_invalid_structure(self):
        for rows in (self.rows[1:], self.rows[:-1], self.modify(0, id=1),
                     self.modify(0, hex="FF"), self.modify(0, gap=["{end}"]),
                     self.modify(-1, overlap=1)):
            with self.assertRaises(ValueError):
                rt.pack(rows, self.encoder)

    def test_bank_threshold_is_calculated(self):
        # Push ID 2222 from $FE:FFE4 to exactly $FF:0000 in memory only.
        rows = self.modify(2, text="　" * 28 + self.rows[2]["text"])
        pointers, _, threshold = rt.pack(rows, self.encoder)
        self.assertEqual(tx.word(pointers, 2 * 2222), 0)
        self.assertEqual(tx.word(pointers, 2 * 2223), 0x48)
        self.assertEqual(threshold, bytes.fromhex("ae08 ffff"))

    def test_changed_input_cannot_pass(self):
        changed = self.modify(2, text=self.rows[2]["text"].replace("80", "81"))
        with self.assertRaisesRegex(ValueError, "Mismatch at file 0x3E200C"):
            rt.rebuild(self.rom, changed, self.encoder)
        with self.assertRaisesRegex(ValueError, "Unexpected Japanese text end"):
            rt.rebuild(self.rom, self.modify(183, gap=[]), self.encoder)
        with self.assertRaisesRegex(ValueError, "verified Japanese"):
            rt.rebuild(self.rom[:-1], self.rows, self.encoder)


if __name__ == "__main__":
    unittest.main()
