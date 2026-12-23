<h1 align="center">Forex Factory Calendar Scraper &amp; Alert System</h1>

<p align="center">
  Python scraper for the Forex Factory economic calendar.<br>
  Get the events in Python, CSV or JSON, and an alert on Discord, Telegram or any webhook before the ones you choose.
</p>

<p align="center">
  <a href="https://pypi.org/project/forex-factory-calendar/"><img src="https://img.shields.io/pypi/v/forex-factory-calendar" alt="PyPI version"></a>
  <a href="https://pypi.org/project/forex-factory-calendar/"><img src="https://img.shields.io/badge/python-3.10%2B-blue" alt="Python 3.10 or newer"></a>
  <a href="https://github.com/fizahkhalid/forex_factory_calendar_news_scraper/blob/main/LICENSE"><img src="https://img.shields.io/badge/license-MIT-green" alt="MIT license"></a>
</p>

**Get the events**

```python
from ff_calendar_toolkit import get_events

for event in get_events(currencies=["USD"], impacts=["red"], timezone="Europe/London"):
    print(event["day"], event["time"], event["event"], event["forecast"])
```

```text
Wed 13:30 Core PCE Price Index m/m 0.2%
Wed 13:30 Final GDP q/q 4.3%
```

**Get an alert before they happen**

```text
Forex Factory Alert
Rule: usd-high-impact
Event: Core PCE Price Index m/m
Currency: USD
Impact: red
When: 23/12/2026 13:30 Europe/London
Detail: https://www.forexfactory.com/...
```

See [Alerts](#alerts) to set it up.

## Features

- **Alerts** on Discord, Telegram or a webhook, minutes before an event. Rules by currency, impact, name, keyword or weekday
- **This week in about a second**, with no browser and no API key
- **Full months**, past or future, through headless Chrome
- **Filters** by currency and impact, with times in your timezone
- **CSV and JSON** files, with a history of every run
- **Docker Compose** setup that runs it all day

## Installation

```bash
pip install forex-factory-calendar
```

Full months also need Google Chrome.

## Usage

### Python

```python
get_events()                                    # this week
get_events("2025-03", currencies=["USD"])       # one month
get_events(impacts=["red", "orange"], timezone="Asia/Tokyo")
```

Each event is a dict of strings:

| Field | Example | Notes |
|---|---|---|
| `date` | `07/03/2025` | Day first |
| `day` | `Fri` | |
| `time` | `13:30` | Or `All Day`, `Tentative` |
| `timezone` | `UTC` | |
| `currency` | `USD` | |
| `impact` | `red` | `red` high, `orange` medium, `yellow` low, `gray` holiday |
| `event` | `Core CPI m/m` | |
| `actual` | `0.2%` | Months only |
| `forecast` | `0.3%` | |
| `previous` | `0.4%` | |
| `detail` | `https://www.forexfactory.com/...` | |
| `scraped_at` | `2025-03-01T08:00:00+00:00` | UTC |

`get_events` raises `CalendarNotFoundError` if no calendar came back, and `ValueError` for a wrong month, impact or timezone.

### Command line

```bash
ff-calendar scrape                                      # this week
ff-calendar scrape --months this next 2025-03           # full months
ff-calendar scrape --currencies USD JPY --impacts red   # filters
ff-calendar --help
```

The files go to `news/`: `last_run/` has the latest run, `monthly/` has one file for each week or month, and `history/` keeps every run.

### Week or month

| | `week` (default) | `this`, `next`, `march`, `2025-03` |
|---|---|---|
| Source | Forex Factory's weekly export | The calendar page |
| Speed | About a second | A minute or more for each month |
| Needs Chrome | No | Yes |
| Actual results | No | Yes |
| Tentative events | Have a guessed time | Marked `Tentative` |

The site sometimes does not show the calendar to an automated browser, so a month can fail.

## Alerts

Put three files in one folder.

`config.yaml`:

```yaml
alerts:
  connectors:
    - id: discord_main
      type: discord
      webhook_url_env: DISCORD_WEBHOOK_URL
```

`.env`:

```env
DISCORD_WEBHOOK_URL=https://discord.com/api/webhooks/1234567890/xxxx
```

`rules/usd-high-impact.yaml`:

```yaml
name: usd-high-impact
match:
  currencies: [USD]
  impacts: [red]
trigger:
  minutes_before: 10
deliver:
  - discord_main
```

Then run this in the folder:

```bash
ff-calendar test-notify     # sends a test message
ff-calendar scrape          # gets the events
ff-calendar alerts-check    # sends the alerts that are due
```

Run `scrape` each day and `alerts-check` every 5 minutes, with cron or [Docker](#docker). Each alert is sent once.

A rule can match on `currencies`, `impacts`, `event_names` (exact), `event_keywords` (part of the name) and `weekdays`. An event must pass all the fields you set.

<details>
<summary><b>Set up Discord</b></summary>

A webhook is a special URL that lets this script post messages directly to a channel. No bot account or coding required.

How to create one:

1. Open Discord and go to the channel where you want alerts (e.g. `#forex-alerts`)
2. Click the gear icon next to the channel name to open **Edit Channel**
3. In the left menu click **Integrations**
4. Click **Create Webhook** (or **New Webhook** if one already exists)
5. Give it a name like `Forex Factory Alerts` and optionally upload an avatar
6. Click **Copy Webhook URL**
7. Paste it into your `.env` as `DISCORD_WEBHOOK_URL`

Keep the webhook URL private. Anyone with it can post to your channel.

</details>

<details>
<summary><b>Set up Telegram</b></summary>

Create a bot via [@BotFather](https://t.me/BotFather) (`/newbot`). Get your chat ID by messaging the bot, then calling `https://api.telegram.org/bot<TOKEN>/getUpdates`. Group chat IDs are negative.

```yaml
- id: telegram_main
  type: telegram
  enabled: true
  bot_token_env: TELEGRAM_BOT_TOKEN
  chat_id_env: TELEGRAM_CHAT_ID
```

```env
TELEGRAM_BOT_TOKEN=123456:ABC-DEF
TELEGRAM_CHAT_ID=-1001234567890
```

</details>

<details>
<summary><b>Set up a webhook</b></summary>

Sends a JSON payload with `message`, `rule`, `event`, and `event_time` fields. Supports an optional auth header.

```yaml
- id: webhook_main
  type: webhook
  enabled: true
  url_env: ALERT_WEBHOOK_URL
  auth_header_name: Authorization
  auth_header_env: ALERT_WEBHOOK_AUTH
```

</details>

## Docker

```bash
git clone https://github.com/fizahkhalid/forex_factory_calendar_news_scraper.git
cd forex_factory_calendar_news_scraper
cp .env.example .env     # then add your secrets, and turn on connectors in config.yaml
./scripts/refresh_docker.sh refresh
```

One container updates the calendar each day and one checks the alerts. Use `status`, `restart` or `down` in place of `refresh` to manage them.

## Viewer

Browse the events and edit the rules in your browser:

```bash
pip install "forex-factory-calendar[viewer]"
ff-calendar view
```

## Configuration

Command line options come first, then environment variables, then `config.yaml`, then the defaults.

<details>
<summary><b>All options in config.yaml</b></summary>

```yaml
months: [week]              # week | this | next | march | 2025-03
output_format: both         # csv | json | both
output_dir: news
timezone: UTC               # any tz database name
allowed_currencies: [CAD, EUR, GBP, USD]
allowed_impacts: [red, orange, gray]
headless: true
schedule_preset: daily      # Docker only: hourly | daily | weekly | monthly
viewer_host: 127.0.0.1
viewer_port: 8501

alerts:
  rules_dir: rules
  state_dir: state/alerts
  schedule_preset: every_5_minutes   # Docker only: every_1_minute | every_5_minutes | every_10_minutes | hourly
  retry_attempts: 3
  retry_backoff_seconds: 1
  message_prefix: "Forex Factory Alert"
  connectors: []
```

For another Docker schedule, set `CRON_SCHEDULE` or `FF_ALERT_CRON_SCHEDULE` in `.env`.

</details>

## Troubleshooting

| Problem | What to do |
|---|---|
| `Forex Factory did not return the calendar` | Use `week`, or try the month again later. |
| `Could not download the Forex Factory weekly export` | Wait before you try again. Once an hour is enough. |
| An event is missing | Check the filters. The defaults are `CAD EUR GBP USD` and `red orange gray`. |
| No alert arrives | Run `ff-calendar test-notify`, then check that the event is in `news/`. |

## Contributing

Issues and pull requests are welcome. To run the tests:

```bash
pip install -e .
python -m unittest discover tests
```

---

For educational use. Respect Forex Factory's terms of service.
