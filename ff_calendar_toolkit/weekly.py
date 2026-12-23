import csv
import io
from datetime import datetime, timedelta, timezone
from urllib import request
from urllib.error import URLError

from .models import CalendarNotFoundError, ScrapeContext
from .normalize import convert_time_zone

WEEKLY_EXPORT_URL = "https://nfs.faireconomy.media/ff_calendar_thisweek.csv"
WEEKLY_EXPORT_IMPACTS = {"High": "red", "Medium": "orange", "Low": "yellow", "Holiday": "gray"}


def download_week() -> str:
    export = request.Request(WEEKLY_EXPORT_URL, headers={"User-Agent": "forex-factory-calendar"})
    try:
        with request.urlopen(export, timeout=30) as response:
            return response.read().decode("utf-8")
    except (URLError, TimeoutError) as exc:
        raise CalendarNotFoundError(
            f"Could not download the Forex Factory weekly export: {exc}. Try again later."
        ) from exc


def read_week(text: str, target_timezone: str) -> tuple[list[dict], ScrapeContext]:
    rows = list(csv.DictReader(io.StringIO(text)))
    if not rows or "Title" not in rows[0]:
        raise CalendarNotFoundError("The Forex Factory weekly export has no events or a new format.")

    scraped_at = datetime.now(timezone.utc).isoformat()
    records = [_read_row(row, target_timezone, scraped_at) for row in rows]

    first_day = datetime.strptime(rows[0]["Date"], "%m-%d-%Y")
    sunday = first_day - timedelta(days=first_day.isoweekday() % 7)
    context = ScrapeContext(
        month_param="week",
        month_name=f"Week of {sunday.day} {sunday:%B}",
        month_slug=f"week-{sunday:%Y-%m-%d}",
        year=str(sunday.year),
        source_timezone="UTC",
        target_timezone=target_timezone,
        scraped_at=scraped_at,
    )
    return records, context


def _read_row(row: dict, target_timezone: str, scraped_at: str) -> dict:
    utc_date = datetime.strptime(row["Date"], "%m-%d-%Y").strftime("%d/%m/%Y")
    event_time, date, day = convert_time_zone(utc_date, row["Time"], "UTC", target_timezone)
    # Holidays have a made-up time. It still gives the date the website shows in this timezone.
    if row["Impact"] == "Holiday":
        event_time = "All Day"
    return {
        "time": event_time,
        "timezone": target_timezone,
        "currency": row["Country"],
        "impact": WEEKLY_EXPORT_IMPACTS.get(row["Impact"], ""),
        "event": row["Title"],
        "detail": row["URL"],
        "actual": "",
        "forecast": row["Forecast"],
        "previous": row["Previous"],
        "day": day,
        "date": date,
        "scraped_at": scraped_at,
    }
