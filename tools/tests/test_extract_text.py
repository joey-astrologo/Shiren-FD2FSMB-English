"""Run with python3.11 -m unittest discover -s tools/tests."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import extract_text as tx


class Tokens(unittest.TestCase):
    def read(self, hex_bytes, extended=True):
        data = bytes.fromhex(hex_bytes)
        alphabet = {0: "　", 0xFF: "絵", 0x3FF: "繁", 0x410: "聖"}
        return tx.decode(data, 0, len(data), alphabet, extended=extended)

    def test_embedded_ff(self):
        item = self.read("00 f0ff f3ff f41004 f5ff00 fd01ff fc00ff fc7fff fc02 fb80 fe ff 00")
        self.assertEqual(item.text, "　絵繁聖{call:FF00}{sound:01FF}{fn:00FF}{fn:7FFF}{fn:02}{strvar:80}{line}{end}")
        self.assertEqual(item.raw[-1], 255)
        self.assertEqual(item.raw.count(0), 3)

    def test_extended_events(self):
        self.assertEqual(self.read("fa ff ff fe ff").text, "{event:FFFF}{line}{end}")
        self.assertEqual(self.read("fa bf ff").text, "{event:BF}{end}")
        self.assertEqual(self.read("fa c0 ff ff").text, "{event:C0FF}{end}")
        self.assertEqual(self.read("fa c0 ff", extended=False).text, "{event:C0}{end}")

    def test_errors(self):
        for raw in ("f4 10", "f3 ff", "fa fe ff", "fd 10 ff", "fc 00", "01 ff"):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                self.read(raw)


class JapaneseBaseline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.roms = tx.japanese(tx.ROOT / "build/shirento1.1.ips")
        alphabet = tx.glyphs()
        cls.v10, cls.np, cls.hack = [
            tx.extract(data, alphabet, count, split, extended=count == 4096)
            for data, count, split in zip(cls.roms, (2380, 2380, 4096), (2275, 2275, 2223))
        ]

    def test_physical_coverage(self):
        for rom, entries, end in zip(self.roms, (self.v10, self.np, self.hack),
                                     (0x3F1075, 0x3F1076, 0x3F6C0A)):
            self.assertEqual(entries[-1].end, end)
            payload = b"".join(e.raw[:len(e.raw)-e.overlap] + e.gap for e in entries)
            self.assertEqual(payload, rom[entries[0].start:end])
            self.assertTrue(all(e.text.endswith("{end}") for e in entries))

    def test_pointers_and_events(self):
        self.assertEqual(self.hack[2219].start, 0x3EFECC)
        self.assertEqual(self.hack[2354].start, 0x3F222F)
        self.assertEqual(self.hack[2222].end, self.hack[2223].start)
        self.assertEqual(self.hack[2223].start, 0x3F002C)
        self.assertEqual(self.hack[371].text, "{event:F9FF}{end}")
        self.assertIn("渓谷の宿場入口", self.hack[2354].text)
        self.assertIn("すれちがいたい時", self.hack[2219].text)
        self.assertIn("情報", self.hack[3392].text)

    def test_shared_bytes(self):
        self.assertEqual({i: e.overlap for i, e in enumerate(self.hack) if e.overlap},
                         {0: 9, 182: 1, 2905: 2, 3464: 14})
        self.assertEqual({i: len(e.gap) for i, e in enumerate(self.hack) if e.gap},
                         {183: 53, 1673: 58, 3401: 19, 3465: 2, 4076: 1})
        self.assertEqual(self.hack[183].text, "{end}")
        self.assertEqual(self.hack[2905].text, "ケヤキ{end}")
        self.assertEqual(self.hack[2906].text, "キ{end}")

    def test_worklist(self):
        changed = [i for i, (a, b) in enumerate(zip(self.v10, self.np)) if a.raw != b.raw]
        self.assertEqual(changed, [169, 2160, 2165])
        english = tx.english_reference()
        rows = list(tx.worklist(self.hack, self.v10, self.np, english))
        self.assertEqual([row["id"] for row in rows], list(range(4096)))
        self.assertEqual(sum(row["vs_np"] == "same" for row in rows), 2126)
        self.assertEqual(sum(row["vs_v10"] == "same" for row in rows), 2123)
        self.assertEqual(sum(not row["matching_v10_ids"] for row in rows), 1178)
        self.assertEqual(rows[183]["action"], "layout review")
        self.assertEqual(rows[2380]["english_id"], "")
        if english:
            self.assertEqual(rows[391]["action"], "reference review")
            self.assertEqual(rows[399]["action"], "reference review")
            self.assertIn("{bank-gap}", rows[1879]["english_reference"])
            self.assertIn("Entrance to the Valley Inn", rows[2354]["english_reference"])
            self.assertEqual(rows[679]["english_id"], 486)
            self.assertEqual(rows[527]["english_id"], "")


if __name__ == "__main__":
    unittest.main()
