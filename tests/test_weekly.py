import unittest
from unittest.mock import patch
from urllib.error import URLError

from ff_calendar_toolkit import CalendarNotFoundError, get_events
from ff_calendar_toolkit.weekly import read_week

EXPORT = """Title,Country,Date,Time,Impact,Forecast,Previous,URL
Core PCE,USD,12-28-2026,1:30pm,High,0.2%,0.3%,https://example.test/1
Late Data,JPY,12-31-2026,11:50pm,Low,1,2,https://example.test/2
Bank Holiday,NZD,12-31-2026,8:00pm,Holiday,,,https://example.test/4
Bank Holiday,EUR,01-01-2027,7:02am,Holiday,,,https://example.test/3
"""


class WeeklyTests(unittest.TestCase):
    def test_times_dates_and_holidays(self):
        records, context = read_week(EXPORT, "Asia/Karachi")
        self.assertEqual(
            [(r["day"], r["date"], r["time"], r["impact"]) for r in records],
            [
                ("Mon", "28/12/2026", "18:30", "red"),
                ("Fri", "01/01/2027", "04:50", "yellow"),
                ("Fri", "01/01/2027", "All Day", "gray"),
                ("Fri", "01/01/2027", "All Day", "gray"),
            ],
        )
        self.assertEqual(context.month_slug, "week-2026-12-27")

    def test_get_events_reads_the_week_and_filters(self):
        with patch("ff_calendar_toolkit.service.download_week", return_value=EXPORT):
            self.assertEqual([e["event"] for e in get_events()], ["Core PCE", "Bank Holiday"])
            self.assertEqual([e["event"] for e in get_events(currencies=["JPY"], impacts=["yellow"])], ["Late Data"])

    def test_unknown_timezone(self):
        with self.assertRaisesRegex(ValueError, "Europe/Londn"):
            get_events(timezone="Europe/Londn")

    def test_unknown_impact_says_what_is_allowed(self):
        with self.assertRaisesRegex(ValueError, "red \\(high\\)"):
            get_events(impacts=["high"])

    def test_failed_download_and_new_format(self):
        with patch("ff_calendar_toolkit.weekly.request.urlopen", side_effect=URLError("no network")):
            with self.assertRaisesRegex(CalendarNotFoundError, "no network"):
                get_events()
        with self.assertRaises(CalendarNotFoundError):
            read_week("<html></html>", "UTC")


if __name__ == "__main__":
    unittest.main()
