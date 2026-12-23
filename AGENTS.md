# Notes for coding agents

To use the package, read [README.md](README.md), first the part "For AI agents and scripts". This file is for changes to the code.

## Where things are

- `ff_calendar_toolkit/api.py`: `get_events`, the public Python function.
- `ff_calendar_toolkit/service.py`: `load_events` picks the source. `ScrapeService` writes the files.
- `ff_calendar_toolkit/weekly.py`: the weekly export, used by `week`.
- `ff_calendar_toolkit/scraper.py`: the calendar page in Chrome, used by months.
- `ff_calendar_toolkit/normalize.py`: timezone conversion and filters.
- `ff_calendar_toolkit/runtime.py`: options from the command line, environment, `config.yaml` and defaults.
- `ff_calendar_toolkit/alerts/`: rules, matching, sending and the record of sent alerts.

## Rules

- Both sources must return the same fields, listed in `NORMALIZED_FIELDS` in `config.py`.
- Tests must not call Forex Factory or send messages. Use saved text and mocks.
- Do not add code that bypasses a security check on the website.
- Do not commit `.env`, `news/` or `state/`.
- When you change an option, a field or an error, change the README too.

## Test

```bash
pip install -e .
python -m unittest discover tests
```
