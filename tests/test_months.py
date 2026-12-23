import unittest
from datetime import datetime
from unittest.mock import Mock, patch

from ff_calendar_toolkit import get_events
from ff_calendar_toolkit.console import AppConsole
from ff_calendar_toolkit.models import CalendarNotFoundError, ScrapeContext
from ff_calendar_toolkit.scraper import ForexFactoryScraper


class MonthTests(unittest.TestCase):
    def setUp(self):
        self.scraper = ForexFactoryScraper(AppConsole(quiet=True))

    def test_months(self):
        for text, expected in (("2025-03", "mar.2025"), ("march", f"mar.{datetime.now():%Y}"), ("this", f"{datetime.now():%b.%Y}")):
            self.assertEqual(f"{self.scraper.resolve_month(text):%b.%Y}".lower(), expected.lower())

    def test_next_month_after_december(self):
        with patch("ff_calendar_toolkit.scraper.datetime", wraps=datetime) as clock:
            clock.now.return_value = datetime(2026, 12, 31)
            self.assertEqual(f"{self.scraper.resolve_month('next'):%Y-%m}", "2027-01")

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
