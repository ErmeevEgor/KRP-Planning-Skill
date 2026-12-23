import sys
import unittest
from decimal import Decimal as D
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "portable-skills/krp-planning/scripts"))
from krp_scope import selected, split, variance


class Scope(unittest.TestCase):
    def test_cycle(self):
        for hours, quarter in [(124, 31), (86, D("21.5")), (62, D("15.5"))]:
            self.assertEqual(split(hours, [25, 50, 25]), (quarter, 2*quarter, quarter))
        for shares in ([25, 50, 30], [-1, 51, 50]):
            self.assertRaises(ValueError, split, 86, shares)

    def test_inclusion(self):
        rows = [("base", 1, 54), ("reserve", 0, 32), ("unknown", 0, None)]
        self.assertEqual(selected(rows), 54)
        self.assertEqual(selected(rows + [("new", 1, 3)]), 57)
        self.assertRaises(ValueError, selected, rows + [("new", 1, None)])
        self.assertRaises(ValueError, selected, rows + rows)

    def test_billing(self):
        lines = [(12, 36000), (24, 96000), (16, 48000)]
        self.assertEqual(sum(variance(h, 6000, a) for h, a in lines), 132000)
        self.assertRaises(ValueError, variance, 12, 6000, 36000, 6)
        self.assertEqual(variance(12, 6000, 36000, 6, "approved discount"), 0)

    def test_routes(self):
        def routes(n=15, units=10, meetings=2):
            common = selected([("fixed", 1, 114), ("units", 1, units),
                               ("meetings", 1, meetings*12)])
            return common, common + n*D("6.5") + sum(split(124, [25, 50, 25]))
        self.assertEqual(routes(), (148, D("369.5")))
        self.assertEqual(routes(n=14), (148, 363))
        self.assertEqual(routes(units=11), (149, D("370.5")))
        self.assertEqual(routes(meetings=3), (160, D("381.5")))
