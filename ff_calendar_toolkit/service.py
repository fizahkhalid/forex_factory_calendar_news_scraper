import pytz

from .config import ICON_COLOR_MAP
from .console import AppConsole
from .models import RunOptions, ScrapeContext
from .normalize import filter_row, normalize_rows
from .storage import FileOutputStore
from .weekly import download_week, read_week


def load_events(
    month: str,
    currencies: list[str],
    impacts: list[str],
    target_timezone: str | None,
    headless: bool,
    console: AppConsole,
) -> tuple[list[dict], ScrapeContext]:
    unknown = set(impacts) - set(ICON_COLOR_MAP.values())
    if unknown:
        raise ValueError(
            f"Unknown impact {sorted(unknown)}. Use red (high), orange (medium), yellow (low) or gray (holiday)."
        )

    if target_timezone and target_timezone not in pytz.all_timezones_set:
        raise ValueError(f"Unknown timezone '{target_timezone}'. Use a tz database name such as Europe/London.")

    if month.lower() == "week":
        records, context = read_week(download_week(), target_timezone or "UTC")
        return [row for row in records if filter_row(row, currencies, impacts)], context

    # Selenium is slow to import, and only months need it.
    from .scraper import ForexFactoryScraper

    raw_rows, context = ForexFactoryScraper(console, headless=headless).scrape_month(month, target_timezone)
    console.step(f"Normalizing {len(raw_rows)} raw rows for {context.month_name} {context.year}")
    records = normalize_rows(
        raw_rows,
        context.year,
        context.source_timezone,
        target_timezone,
        currencies,
        impacts,
        context.scraped_at,
    )
    return records, context


class ScrapeService:
    def __init__(self, console: AppConsole | None = None) -> None:
        self.console = console or AppConsole()

    def run(self, options: RunOptions) -> int:
        store = FileOutputStore(options.output_dir)
        total_records = 0

        for index, month in enumerate(options.months):
            self.console.step(f"Loading '{month}'")
            records, context = load_events(
                month,
                options.allowed_currencies,
                options.allowed_impacts,
                options.target_timezone,
                options.headless,
                self.console,
            )
            self.console.step(
                f"Writing {len(records)} filtered rows as {options.output_format} output"
            )
            total_records += len(records)
            if index == 0:
                store.begin_run(options.output_format)
            result = store.write(records, context, options.output_format)
            self.console.success(
                f"{context.month_name} {context.year}: {len(records)} rows written "
                f"to {options.output_dir}"
            )
            self.console.step(
                f"Last-run artifacts: {', '.join(str(path) for path in result.last_run_paths)}"
            )

        self.console.success(f"Run finished with {total_records} rows across {len(options.months)} month(s)")
        return 0
