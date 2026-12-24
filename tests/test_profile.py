import csv
import sys
import unittest
from decimal import Decimal as D
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "portable-skills/krp-planning"
sys.path.insert(0, str(SKILL / "scripts"))
from krp_profile import bounds, management, distribute


def table(name):
    with (SKILL / "templates" / name).open(encoding="utf-8") as source:
        rows = list(csv.DictReader(source))
    by_id = {row["ID"]: row for row in rows}
    assert len(rows) == len(by_id) and all(None not in row for row in rows)
    return by_id


class Profile(unittest.TestCase):
    def test_catalog(self):
        stages = table("stages.csv")
        norms = table("norms.csv")
        self.assertTrue(norms.keys() <= stages.keys())
        self.assertNotEqual(stages["О5"]["Этап"], stages["В5"]["Этап"])
        for col, expected in [("Мин", "6.25"), ("Макс", "6.75")]:
            self.assertEqual(sum(D(norms["М"+str(i)][col]) for i in range(6)), D(expected))
            self.assertEqual(D(norms["И1"][col])+D(norms["И2"][col]), 18)
            self.assertEqual(5*D(norms["В5"][col]), 20)

    def test_price(self):
        rows = [(100, True, None, None), (200, False, None, None)]
        self.assertEqual(bounds(rows), (260, 300, 340))
        rows.append((100, False, 0, D("0.35")))
        self.assertEqual(bounds(rows), (360, 400, 475))
        self.assertRaises(ValueError, bounds, [(None, False, None, None)])

    def test_rate_rounding(self):
        rows = [(171600, True, None, None), (316800, False, None, None),
                (184800, False, None, None)]
        self.assertEqual(bounds(rows, 6000), (570000, 673200, 780000))
        self.assertEqual(bounds([(171600, True, None, None)], 6000),
                         (174000, 171600, 174000))
        self.assertEqual(bounds([(171600, True, None, None)], 7000),
                         (175000, 171600, 175000))
        self.assertEqual(bounds([(180000, True, None, None)], 6000),
                         (180000, 180000, 180000))
        self.assertEqual(bounds([(D("184800"), False, None, None)], 6000),
                         (144000, 184800, 222000))
        self.assertRaises(ValueError, bounds, rows, 0)

    def test_pm(self):
        self.assertEqual(management(100, 4), 14)
        self.assertEqual(management(100, 4, True), 10)
        self.assertEqual(management(100, 12, True), 12)

    def test_display(self):
        for total in (10, 73500, D("0.02")):
            parts = distribute([1, 1, 1, 0], total)
            self.assertEqual(sum(parts), total)
            self.assertEqual(parts[-1], 0)
        self.assertIsNone(distribute([0], 10))
