# Team Log

Written by the agents; rebuilt after every report. Raw data: `team_log/reports.jsonl`, `team_log/learnings.jsonl`. Decisions: [`team_log/decisions.md`](team_log/decisions.md).

## Lessons (active)

- **#1** (2026-12-08, Claude (Manager)): The city list lives in three places (temp_forecast.py DEFAULT_CITIES, live_forecast.py DISPLAY_TZ, site/index.html CITIES); update all three when adding a city.
- **#2** (2026-12-08, Claude (Manager)): The official low is the calendar (climate-day) minimum, but NBM's min is the overnight 7pm-8am period. On evening cold-front days the real low comes just before midnight; check tonight's min too.

## Recent problems

- None.

## Reports (newest first)

```
[Manager] Finished — 2026-12-09 15:26 · Workflow weekly review
• Did: Weekly review of the team log
• Key findings:
   – 15 reports from Claude (Manager), Forecaster, Learner, Manager, Scorer; 0 needed attention.
   – 2 active lessons.
• Blocked: nothing
```

```
[Manager] Finished — 2026-12-09 15:10 · Workflow weekly review
• Did: Weekly review of the team log
• Key findings:
   – 14 reports from Claude (Manager), Forecaster, Learner, Scorer; 0 needed attention.
   – 2 active lessons.
• Blocked: nothing
```

```
[Scorer] Finished — 2026-12-09 07:31 · Workflow 02
• Did:
   – graded saved forecasts against official NWS highs/lows
   – emailed the morning scorecard
• Blocked: nothing
```

```
[Learner] Finished — 2026-12-09 07:30 · Workflow 02
• Did: learned from 14 graded days; kept the current settings (still best)
• Key findings:
   – Highs: current mix GFS MOS 0.5, Blend 1, Raw MOS 0.1 still best (1.59F average miss, 280 city-days; best alternative 1.70F on held-out days).
   – Lows: current mix GFS MOS 0.25, Blend 1 still best (2.56F average miss, 189 city-days; best alternative 2.64F on held-out days).
   – Precip chance (Brier score, lower is better): current Blend 0.5, Open-Meteo 2 still best (0.062; alternative 0.063 held out; 190 city-days, 61 wet).
• Blocked: nothing
```

```
[Forecaster] Finished — 2026-12-09 00:12 · Workflow 01
• Did: emailed the forecast for 21 cities
• Blocked: nothing
```

```
[Scorer] Finished — 2026-12-08 21:09 · Workflow 02
• Did: graded saved forecasts against official NWS highs/lows
• Blocked: nothing
```

```
[Learner] Finished — 2026-12-08 21:09 · Workflow 02
• Did: Run finished — nothing new this time
• Blocked: nothing
```

```
[Claude (Manager)] Finished — 2026-12-08 15:15 · Workflow 02
• Did: Found and fixed lows missing evening cold fronts (late_low); learned setting, on after beating held-out test
• Next: Watch tomorrow's scorecard; learn.py re-tests it daily
• Blocked: cron-job.org hourly trigger
```

```
[Claude (Manager)] Finished — 2026-12-08 10:29 · Workflow 02
• Did: App now learns: reads retrained weights on open; learn.py adds live_spread; live runs twice an hour for more learning data
• Next: Time-of-day correction turns on once 5 days of hourly predictions are graded (2 so far)
• Blocked: cron-job.org hourly trigger still stopped
```

```
[Scorer] Finished — 2026-12-08 07:31 · Workflow 02
• Did:
   – graded saved forecasts against official NWS highs/lows
   – emailed the morning scorecard
• Blocked: nothing
```

```
[Learner] Finished — 2026-12-08 07:30 · Workflow 02
• Did: learned from 13 graded days; changed temp
• Key findings:
   – Highs: current mix GFS MOS 0.5, Blend 1, Raw MOS 0.1 still best (1.53F average miss, 260 city-days; best alternative 1.55F on held-out days).
   – Lows: switched mix to Blend 1, GFS MOS 0.25 -- held-out miss 2.38F vs 2.43F now (169 city-days).
   – Precip chance (Brier score, lower is better): current Blend 0.5, Open-Meteo 2 still best (0.065; alternative 0.066 held out; 171 city-days, 57 wet).
• Blocked: nothing
```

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

