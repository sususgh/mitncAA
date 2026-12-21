import unittest
from calendar_context import build_calendar_context

BASE = dict(instant="2026-12-21T19:09:00+08:00", lunar_date="test-date",
 year_ganzhi="丙午", month_ganzhi="庚子", day_ganzhi="甲子",
 hour_ganzhi="甲戌", hour_branch="戌", trigram="乾",
 calendar_profile="test-profile", dataset_sha384="a" * 96)

class CalendarContextTests(unittest.TestCase):
    def test_deterministic(self):
        self.assertEqual(build_calendar_context(**BASE), build_calendar_context(**BASE))
    def test_equivalent_instants(self):
        a = build_calendar_context(**BASE)
        b = build_calendar_context(**dict(BASE, instant="2026-12-21T11:09:00Z"))
        self.assertEqual(a["context_sha384"], b["context_sha384"])
    def test_requires_timezone(self):
        with self.assertRaises(ValueError):
            build_calendar_context(**dict(BASE, instant="2026-12-21T19:09:00"))
    def test_rejects_bad_ganzhi(self):
        with self.assertRaises(ValueError):
            build_calendar_context(**dict(BASE, day_ganzhi="甲甲"))

if __name__ == "__main__":
    unittest.main()
