# Forex Factory Calendar for Python

Get the [Forex Factory](https://www.forexfactory.com/calendar) economic calendar as Python dicts, CSV or JSON, and get an alert on Discord, Telegram or a webhook before each event.

```bash
pip install forex-factory-calendar
```

```python
from ff_calendar_toolkit import get_events

for event in get_events(currencies=["USD"], impacts=["red"], timezone="Europe/London"):
    print(event["day"], event["time"], event["event"], event["forecast"])
```

```
Wed 13:30 Core PCE Price Index m/m 0.2%
Wed 13:30 Final GDP q/q 4.3%
```

- This week's events come from Forex Factory's own weekly export: no browser, no API key
- Full months, past or future, through headless Chrome
- Filters by currency and impact, and converts times to your timezone
- Alert rules by currency, impact, event name, keyword or weekday
- Runs from Python, the command line or Docker

This is an unofficial project. It is not connected to Forex Factory.

## Command line

```bash
ff-calendar scrape                                        # this week, default filters
ff-calendar scrape --currencies USD JPY --impacts red orange --timezone Asia/Tokyo
ff-calendar scrape --months 2025-03 --format csv          # one full month, needs Chrome
ff-calendar --help
```

The files are written to `news/` in the current folder:

```
news/last_run/     only the files of the last run
news/monthly/      one file for each week or month, updated on each run
news/history/      a copy of every run
```

## Week or month

| | `week` (default) | `this`, `next`, `march`, `2025-03` |
|---|---|---|
| Source | Official weekly export | The calendar page, in headless Chrome |
| Needs | Nothing else | Google Chrome |
| Speed | About a second | A minute or more for each month |
| Actual results | No, the field is empty | Yes |
| Tentative events | Have a guessed time and are not marked | Have the time `Tentative` |
| Works every time | Yes, if the export is online | No. Forex Factory can show a security check. This project does not bypass it. |

Download the export at most once an hour.

## Event fields

Every value is a string. A missing value is an empty string.

| Field | Example | Notes |
|---|---|---|
| `date` | `07/03/2025` | Day first, in your timezone |
| `time` | `13:30` | 24 hours, or `All Day` or `Tentative` |
| `timezone` | `Europe/London` | The timezone of `date` and `time` |
| `day` | `Fri` | |
| `currency` | `USD` | |
| `impact` | `red` | See the table below |
| `event` | `Core CPI m/m` | |
| `actual` | `0.2%` | Always empty for `week` |
| `forecast` | `0.3%` | |
| `previous` | `0.4%` | |
| `detail` | `https://www.forexfactory.com/...` | |
| `scraped_at` | `2025-03-01T08:00:00+00:00` | UTC |

| Impact | Meaning |
|---|---|
| `red` | High |
| `orange` | Medium |
| `yellow` | Low |
| `gray` | Holiday or not economic |

Defaults: currencies `CAD EUR GBP USD`, impacts `red orange gray`, timezone `UTC`.

## Alerts

`ff-calendar alerts-check` reads the files in `news/` and sends the alerts that are due. Each alert is sent once. You need three files in the folder where you run it.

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

Then:

```bash
ff-calendar test-notify     # sends a real test message
ff-calendar scrape
ff-calendar alerts-check
```

To keep it running, use Docker (below) or cron:

```cron
0 6 * * *    cd /path/to/folder && ff-calendar scrape
*/5 * * * *  cd /path/to/folder && ff-calendar alerts-check
```

An alert can only be sent for an event that passed your `scrape` filters.

### Rules

One YAML file for each rule in `rules/`. All `match` fields are optional, and an event must pass all of them.

| Field | Example |
|---|---|
| `currencies` | `[USD, EUR]` |
| `impacts` | `[red, orange]` |
| `event_names` | `["Core CPI m/m"]`, the exact name |
| `event_keywords` | `[CPI, Non-Farm]`, a part of the name |
| `weekdays` | `[Mon, Wed]` |

Set `enabled: false` in a rule or a connector to turn it off.

### Where alerts go

**Discord**

A webhook is a special URL that lets this script post messages directly to a channel. No bot account or coding required.

How to create one:

1. Open Discord and go to the channel where you want alerts (e.g. `#forex-alerts`)
2. Click the gear icon next to the channel name to open **Edit Channel**
3. In the left menu click **Integrations**
4. Click **Create Webhook** (or **New Webhook** if one already exists)
5. Give it a name like `Forex Factory Alerts` and optionally upload an avatar
6. Click **Copy Webhook URL**
7. Paste it into your `.env` as shown below

Keep the webhook URL private. Anyone with it can post to your channel.

```yaml
- id: discord_main
  type: discord
  enabled: true
  webhook_url_env: DISCORD_WEBHOOK_URL
```

```env
DISCORD_WEBHOOK_URL=https://discord.com/api/webhooks/1234567890/xxxx
```

**Telegram**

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

**Webhook**

Sends a JSON payload with `message`, `rule`, `event`, and `event_time` fields. Supports an optional auth header.

```yaml
- id: webhook_main
  type: webhook
  enabled: true
  url_env: ALERT_WEBHOOK_URL
  auth_header_name: Authorization
  auth_header_env: ALERT_WEBHOOK_AUTH
```

## Run it all the time with Docker

```bash
git clone https://github.com/fizahkhalid/forex_factory_calendar_news_scraper.git
cd forex_factory_calendar_news_scraper
cp .env.example .env          # add your secrets
# turn on your connectors in config.yaml, edit rules/
./scripts/refresh_docker.sh refresh
```

This starts one container that updates the calendar each day and one that checks the alerts.

```bash
./scripts/refresh_docker.sh status
./scripts/refresh_docker.sh restart
./scripts/refresh_docker.sh down
```

The logs are in `state/logs/`.

## Viewer

A local page to browse the data and edit rules:

```bash
pip install "forex-factory-calendar[viewer]"
ff-calendar view
```

## Configuration

`config.yaml` is optional. Order: command line, then environment variables, then `config.yaml`, then the defaults shown here.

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

## For AI agents and scripts

- Use `get_events()` for data. It returns a list of dicts and writes no files.
- Start with `week`. Use a month only for past data, future months or actual results.
- Impacts are colors. `high` gives an error that lists the allowed values.
- `date` is day first: `07/03/2025` is 7 March. Skip `All Day` and `Tentative` before you parse `time`.
- An empty list means that no event passed the filters. A failure raises `CalendarNotFoundError` (no calendar came back) or `ValueError` (wrong month or impact).
- `ff-calendar` exits with 0 when it worked and 1 when it failed. Read the data from `news/last_run/*.json`, not from the printed text.
- `test-notify` and `alerts-check` send real messages.

## Problems

| Problem | What to do |
|---|---|
| `Forex Factory did not return the calendar` | Use `week`, or try the month again later. |
| `Could not download the weekly export` | Wait before you try again. Too many downloads can be blocked. |
| An event is missing | Check the filters. Low impact (`yellow`) and currencies such as JPY are off by default. |
| No alert arrives | Run `ff-calendar test-notify`, then check that the event is in `news/`. |

Found something else? [Open an issue](https://github.com/fizahkhalid/forex_factory_calendar_news_scraper/issues).

## Work on the code

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[viewer]"
python -m unittest discover tests
```

`local_api.py` is a small local API for the saved files. It needs `pip install -r requirements.txt`.

## Terms

MIT license for the code. The calendar data belongs to Forex Factory. Its [notices](https://www.forexfactory.com/notices) do not allow you to copy or republish the data, so read them before you use this in a product.
