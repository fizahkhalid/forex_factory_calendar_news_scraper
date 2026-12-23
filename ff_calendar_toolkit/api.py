from .config import (
    DEFAULT_ALLOWED_CURRENCY_CODES,
    DEFAULT_ALLOWED_IMPACT_COLORS,
    DEFAULT_HEADLESS,
    DEFAULT_TARGET_TIMEZONE,
)
from .console import AppConsole
from .service import load_events


def get_events(
    month: str = "week",
    currencies: list[str] | None = None,
    impacts: list[str] | None = None,
    timezone: str = DEFAULT_TARGET_TIMEZONE,
    headless: bool = DEFAULT_HEADLESS,
) -> list[dict]:
    """Return Forex Factory calendar events as a list of dicts. Writes no files.

    month: "week" reads the official weekly export: fast, no browser, no actual values.
        "this", "next", "march" or "2025-03" open the website in headless Chrome.
    currencies: codes such as ["USD", "JPY"]. Default: CAD, EUR, GBP, USD.
    impacts: "red" (high), "orange" (medium), "yellow" (low), "gray" (holiday).
        Default: red, orange, gray.
    timezone: tz database name such as "Europe/London". Default: UTC.

    Every value is a string. Keys: time ("13:30", "All Day" or "Tentative"), timezone,
    currency, impact, event, detail, actual, forecast, previous, day ("Fri"),
    date ("07/03/2025", day first), scraped_at.

    Raises CalendarNotFoundError if Forex Factory does not return the calendar,
    and ValueError for an unknown month, impact or timezone.
    """
    records, _ = load_events(
        month,
        currencies or DEFAULT_ALLOWED_CURRENCY_CODES,
        impacts or DEFAULT_ALLOWED_IMPACT_COLORS,
        timezone,
        headless,
        AppConsole(quiet=True),
    )
    return records
