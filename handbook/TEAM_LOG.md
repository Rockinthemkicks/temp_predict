# Team Log

Written by the agents; rebuilt after every report. Raw data: `team_log/reports.jsonl`, `team_log/learnings.jsonl`. Decisions: [`team_log/decisions.md`](team_log/decisions.md).

## Lessons (active)

- **#1** (2026-12-08, Claude (Manager)): The city list lives in three places (temp_forecast.py DEFAULT_CITIES, live_forecast.py DISPLAY_TZ, site/index.html CITIES); update all three when adding a city.

## Recent problems

- None.

## Reports (newest first)

```
[Claude (Manager)] Finished — 2026-12-08 06:41 · Workflow 03
• Did: Rebuilt the live page as an installable app: live high/low/rain computed on open, hourly chart, likely ranges, midnight vs NWS; added Newark
• Next: Owner installs it from Chrome; refit likely-range spreads as more live predictions are graded
• Blocked: cron-job.org hourly trigger stopped firing after Dec 6; owner needs to check it
```

```
[Claude (Manager)] Finished — 2026-12-08 06:33 · Workflow 01
• Did: Added Newark, NJ (KEWR) to the city list and live page
• Next: Confirm KEWR appears in the next hourly live run and the midnight forecast
• Blocked: nothing
```

```
[Forecaster] Finished — 2026-12-08 00:02 · Workflow 01
• Did: emailed the forecast for 20 cities
• Blocked: nothing
```

```
[Scorer] Finished — 2026-12-07 23:28 · Workflow 02
• Did: graded saved forecasts against official NWS highs/lows
• Blocked: nothing
```

```
[Learner] Finished — 2026-12-07 23:28 · Workflow 02
• Did: Run finished — nothing new this time
• Blocked: nothing
```

