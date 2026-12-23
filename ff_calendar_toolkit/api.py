from .config import (
    DEFAULT_ALLOWED_CURRENCY_CODES,
    DEFAULT_ALLOWED_IMPACT_COLORS,
    DEFAULT_TARGET_TIMEZONE,
)
from .console import AppConsole
from .normalize import normalize_rows
from .scraper import ForexFactoryScraper


def get_events(
    month: str = "this",
    currencies: list[str] | None = None,
    impacts: list[str] | None = None,
    timezone: str = DEFAULT_TARGET_TIMEZONE,
    headless: bool = True,
) -> list[dict]:
    """Scrape one month and return its events. month: this, next, march or 2025-03."""
    scraper = ForexFactoryScraper(AppConsole(quiet=True), headless=headless)
    rows, context = scraper.scrape_month(month, timezone)
    return normalize_rows(
        rows,
        context.year,
        context.source_timezone,
        timezone,
        currencies or DEFAULT_ALLOWED_CURRENCY_CODES,
        impacts or DEFAULT_ALLOWED_IMPACT_COLORS,
        context.scraped_at,
    )
