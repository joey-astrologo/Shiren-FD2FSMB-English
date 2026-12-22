"""Keep the v2.48 guide synchronized with the English patch and ROM tables."""
import collections
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_wiki as wiki
from test_clear_records import DUNGEONS
from test_guest import GROUPS, PRACTICE
from test_guest_clears import FINAL
from journal import PAIRS


class Guide(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = wiki.build()

    def test_site_files(self):
        self.assertEqual(wiki.DATA.read_text(), wiki.export(self.data))
        root = wiki.DATA.parent
        paths = [p for p in root.rglob("*") if p.name != ".DS_Store"]
        self.assertEqual({p.relative_to(root).as_posix() for p in paths},
                         {".nojekyll", "index.html", "wiki.css", "wiki.js", "data.js"})
        self.assertTrue(all(p.is_file() and not p.is_symlink() for p in paths))

    def test_ranked_floors(self):
        routes = self.data["floors"]
        self.assertEqual(tuple(wiki.DUNGEONS), DUNGEONS)
        board = wiki.lines("journal.json")["2543"].removesuffix("{end}").split("{line}")
        self.assertEqual(list(routes), board)
        self.assertEqual(list(map(len, routes.values())), [30,99,99,99,99,50,99,99,99,99])
        known = {row[0] for row in self.data["monsters"]}
        for floors in routes.values():
            for pool in floors:
                self.assertTrue(pool and set(pool) <= known, pool)
        self.assertIn("Kid Tengu", routes["Impasse Valley"][0])

    def test_guest_destinations(self):
        script = (wiki.DATA.parent / "wiki.js").read_text()
        self.assertEqual(sum(len(g[2]) for g in GROUPS), 33)
        for (category, menu, choices), goals in zip(GROUPS, FINAL, strict=True):
            self.assertIn('"'+category+'"', script)
            if category == "Practice":
                self.assertEqual(tuple(n+8 for n in PRACTICE), goals)
                for n in PRACTICE:
                    self.assertIn(f"{n}F", script)
                continue
            names = [item for row in PAIRS[menu][1] for item in row]
            self.assertEqual(len(names),len(choices))
            for name in names:
                if name.startswith("{icon"):
                    name = "Four scrambled symbols"
                self.assertIn('["'+name+'",', script)

    def test_catalog(self):
        items = self.data["items"]
        self.assertEqual(len(items),212)
        self.assertEqual({r[0] for r in items if r[8]}, {
            "Lure Herb", "Awakening Herb", "Healing Herb", "Far Throw Herb",
            "Hard Peach", "Fresh Peach", "Soft Peach", "Rotten Peach",
            "Time Bomb Scroll", "Hand Trap Pot"})
        for name, group, desc, buy, sell, seals, slots, spell, special in items:
            self.assertTrue(name and desc and "{" not in desc)
            if group in wiki.GEAR:
                self.assertLessEqual(len(seals.split(", ")) if seals else 0, slots)
                self.assertLessEqual(slots, 8)
        spells = {r[0]:r[7] for r in items if r[7]}
        self.assertEqual(spells, {r["name"]:r["spell"] for r in wiki.tsv("spells.tsv")})
        self.assertEqual(len(spells),35)
        self.assertEqual(len(spells["Monster House Scroll"].split()),6)
        self.assertEqual(spells["Introduction Letter"],"Letter")
        self.assertTrue(all(1 <= len(w) <= 6 for s in spells.values() for w in s.split()))

    def test_gara_destinations(self):
        # The two town rides branch back to the original script. Additional
        # destinations are (route, starting floor) in column-major menu order.
        rom = wiki.fusion.DEFAULT_ROM.read_bytes()
        rides = rom[0x4984C0:0x4984D0]
        labels = list(zip(*PAIRS[2544][1]))
        extras = {}
        for index, route in enumerate(rides[::2]):
            if not route:
                self.assertIn(index, (0, 4))
                continue
            self.assertEqual(rides[2*index+1], 1)
            extras[route] = labels[index//4][index%4]
        self.assertEqual(set(extras), set(DUNGEONS[4:]))
        for route, label in extras.items():
            self.assertTrue(wiki.DUNGEONS[route].startswith(label), label)

    def test_monsters(self):
        families = collections.Counter(m[1] for m in self.data["monsters"])
        self.assertEqual(len(families),63)
        self.assertEqual(set(families.values()),{4})
        self.assertEqual(set(families), {a for a,_,t in self.data["tactics"] if t})
        self.assertIn("Chicken (companion)",families)
        self.assertIn("Chicken",families)
        self.assertEqual(len(self.data["houses"]),8)
        self.assertEqual(len(set(self.data["traps"])),30)
        self.assertFalse(any("Toss" in m[7] for m in self.data["monsters"] if m[1]=="Bean Bandit"))

    def test_equipment(self):
        self.assertEqual(len(self.data["recipes"]),178)
        self.assertEqual(len(self.data["combos"]),34)
        self.assertEqual(len(self.data["seals"]),125)
        self.assertEqual(self.data["chances"][0][0],"6.25%")
        self.assertEqual(self.data["chances"][3][2:],(("50%","37.5%"),("37.5%","50%")))
        self.assertEqual(self.data["hexRates"][-1],(3,2))

    def test_meat_bonuses(self):
        # Food God Shrine rewards in the three distinct forms from test_results.
        rows = self.data["meat"]
        self.assertEqual(len(rows), 234)
        self.assertEqual({name: (attack, defense) for name, _, source, attack, defense, *_ in rows
                          if source == "Shrine reward" or name == "Face-First Warrior Meat"},
                         {"Face-First Warrior Meat": (20, 10), "Guard Meat": (100, 0),
                          "Guard Dog Meat": (50, 25)})
        self.assertNotIn("Mashoku Bug Meat", {row[0] for row in rows})
        self.assertEqual([r[3:5] for r in rows if r[0] in ("Mamul Meat", "Burrow Mamul Meat",
                                                          "Cave Mamul Meat", "Gitan Mamul Meat")],
                         [[0, 0], [1, 1], [30, 15], [30, 15]])

    def test_price_steps(self):
        increments = self.data["increments"]
        self.assertEqual(set(increments), {r[0] for r in self.data["items"]
                                           if r[1] in ("Sword", "Shield", "Staff", "Pot")})
        self.assertEqual(increments["Holding Pot"], (0, 0))
        self.assertEqual(increments["Sealing Staff"], (100, 50))
        katana = next(row for row in self.data["items"] if row[0] == "Katana")
        self.assertEqual([base + 2*step for base,step in zip(katana[3:5], increments["Katana"])],
                         [960, 360])
