"""Check IPS boundaries and the local development package."""
import hashlib
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_english as en
import extract_text as tx
from make_ips import EOF_OFFSET, make_ips


class Patch(unittest.TestCase):
    def test_sparse_difference(self):
        self.assertEqual(make_ips(b"same", b"same"), b"PATCHEOF")
        self.assertEqual(make_ips(b"123456789", b"A2345678B"),
                         b"PATCH\x00\x00\x00\x00\x01A\x00\x00\x08\x00\x01BEOF")
        with self.assertRaises(ValueError):
            make_ips(b"two", b"X")

    def test_long_records_and_zero_growth(self):
        target = bytes(range(256))*256 + bytes(65536)
        image, count, repeats = tx.ips.apply_ips(make_ips(b"", target), b"")
        self.assertEqual(image, target)
        self.assertEqual((count, repeats), (4, 2))

    def test_reserved_record_address(self):
        base = bytes(EOF_OFFSET)
        patch = make_ips(base, base + b"\x01")
        self.assertEqual(patch, b"PATCHEOE\x00\x02\x00\x01EOF")

    def test_development_package(self):
        original, np = tx.japanese_bases(en.DEVELOPMENT.parent / "shirento1.1.ips")
        image = en.build(development=True)[0]
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            output = root / en.DEVELOPMENT.name
            latest = root / "latest-build"
            en.write_build(output, image, bases=(original, np))
            patches = {p.name: p.read_bytes() for p in latest.glob("*.ips")}
            self.assertEqual(len(patches), 2)
            self.assertEqual(output.read_bytes(), image)
            self.assertEqual((latest / output.name).read_bytes(), image)
            notes = (latest / "README.txt").read_text()
            self.assertIn(hashlib.sha1(image).hexdigest(), notes)
            for revision, base, crc in (("v1.0", original, "AF5703EE"), ("rev1-np", np, "824AA6B5")):
                name = f"{output.stem}-from-japan-{revision}.ips"
                patch = patches[name]
                self.assertEqual(tx.ips.apply_ips(patch, base)[0], image)
                self.assertIn(name, notes)
                self.assertIn(crc, notes)
                for data in (base, patch):
                    self.assertIn(hashlib.sha1(data).hexdigest(), notes)
            # Building the historical pilot or supplying a wrong base should
            # never replace the verified development package.
            en.write_build(root / en.OUTPUT.name, b"pilot")
            for invalid in ((np, original), (original, original)):
                with self.assertRaisesRegex(ValueError, "Wrong IPS input"):
                    en.write_build(output, image, bases=invalid)
            self.assertEqual(output.read_bytes(), image)
            self.assertEqual((latest / output.name).read_bytes(), image)
            self.assertEqual({p.name: p.read_bytes() for p in latest.glob("*.ips")}, patches)
