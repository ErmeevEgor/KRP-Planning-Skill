import sys
from datetime import date
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "portable-skills" / "krp-planning" / "scripts"))

from krp_math import daily_capacity, effective_task_fte, duration_workdays, finish_date_inclusive, next_workday, networkdays


class KRPFormulaTests(unittest.TestCase):
    def test_daily_capacity(self):
        self.assertEqual(daily_capacity(0.75), 6.0)

    def test_duration_rounds_up(self):
        self.assertEqual(duration_workdays(45, 0.75), 8)
        self.assertEqual(duration_workdays(6, 0.75), 1)
        self.assertEqual(duration_workdays(0, 0.75), 0)

    def test_team_fte_does_not_auto_parallelize_single_task(self):
        self.assertEqual(effective_task_fte(4.0), 1.0)
        self.assertEqual(duration_workdays(18, 4.0), 3)

    def test_parallelizable_task_can_use_confirmed_team_capacity(self):
        self.assertEqual(effective_task_fte(4.0, parallelism_limit=3.0), 3.0)
        self.assertEqual(duration_workdays(18, 4.0, parallelism_limit=3.0), 1)

    def test_finish_inclusive(self):
        # Monday, 1 day -> Monday
        self.assertEqual(finish_date_inclusive(date(2026, 11, 2), 1), date(2026, 11, 2))

    def test_holiday_is_skipped(self):
        holidays = {date(2026, 11, 4)}
        # Mon 2 Nov, 4 workdays => Fri 6 Nov because Wed 4 is a holiday
        self.assertEqual(finish_date_inclusive(date(2026, 11, 2), 4, holidays), date(2026, 11, 6))

    def test_next_workday(self):
        # Friday -> Monday
        self.assertEqual(next_workday(date(2026, 11, 6)), date(2026, 11, 9))

    def test_networkdays(self):
        holidays = {date(2026, 11, 4)}
        self.assertEqual(networkdays(date(2026, 11, 2), date(2026, 11, 6), holidays), 4)


if __name__ == "__main__":
    unittest.main()
