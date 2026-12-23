import unittest
from unittest.mock import Mock, patch

from ff_calendar_toolkit import get_events
from ff_calendar_toolkit.console import AppConsole
from ff_calendar_toolkit.models import ScrapeContext
from ff_calendar_toolkit.scraper import CalendarNotFoundError, ForexFactoryScraper


class MonthTests(unittest.TestCase):
    def setUp(self):
        self.scraper = ForexFactoryScraper(AppConsole(quiet=True))

    def test_year_and_month(self):
        self.assertEqual(self.scraper.resolve_month("2025-03"), ("March", "2025", 3))
        self.assertEqual(self.scraper.calendar_month("2025-03"), "mar.2025")

    def test_other_months_keep_their_url(self):
        for month in ("this", "next", "march"):
            self.assertEqual(self.scraper.calendar_month(month), month)

    def test_unknown_month_says_what_is_allowed(self):
        with self.assertRaisesRegex(ValueError, "YYYY-MM"):
            self.scraper.resolve_month("2025/03")

    def test_page_without_calendar_says_what_came_back(self):
        driver = Mock(title="Just a moment...")
        driver.find_elements.return_value = []
        with self.assertRaisesRegex(CalendarNotFoundError, "Just a moment"):
            self.scraper.parse_table(driver, "March")

    def test_get_events_filters_and_converts(self):
        rows = [
            {"date": "Fri Mar 7", "time": "8:30am", "currency": "USD", "impact": "red", "event": "NFP"},
            {"date": "empty", "time": "empty", "currency": "JPY", "impact": "red", "event": "Other"},
        ]
        context = ScrapeContext("2025-03", "March", "2025-03", "2025", "America/New_York", "UTC", "now")
        with patch.object(ForexFactoryScraper, "scrape_month", return_value=(rows, context)):
            events = get_events("2025-03", currencies=["USD"])
        self.assertEqual([(e["event"], e["date"], e["time"]) for e in events], [("NFP", "07/03/2025", "13:30")])


if __name__ == "__main__":
    unittest.main()
