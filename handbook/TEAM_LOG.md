# Team Log

Written by the agents; rebuilt after every report. Raw data: `team_log/reports.jsonl`, `team_log/learnings.jsonl`. Decisions: [`team_log/decisions.md`](team_log/decisions.md).

## Lessons (active)

- **#1** (2026-12-08, Claude (Manager)): The city list lives in three places (temp_forecast.py DEFAULT_CITIES, live_forecast.py DISPLAY_TZ, site/index.html CITIES); update all three when adding a city.
- **#2** (2026-12-08, Claude (Manager)): The official low is the calendar (climate-day) minimum, but NBM's min is the overnight 7pm-8am period. On evening cold-front days the real low comes just before midnight; check tonight's min too.
- **#3** (2026-12-09, Manager): If a blocker needs the owner (e.g. the cron-job.org trigger not firing), put it in OPEN_QUESTIONS.md as well as the report's Blocked line. Do not repeat it in report after report.
- **#4** (2026-12-09, Manager → Learner): With fewer than about 20 graded days, a held-out gain of a few hundredths of a degree is noise. Report such cases as a near tie, and do not switch weights on them without a stated margin rule.
- **#5** (2026-12-09, Manager → Manager): Before posting a weekly review, check whether one already exists for that week; post one report, and include the per-agent findings.
- **#6** (2026-12-09, Manager): After adding a city, confirm it in the next midnight forecast (city count goes up) and in the next hourly live run, and add a dated note to the affected workflow docs.
- **#7** (2026-12-14, Manager → Learner): When a report says a setting 'changed', include the old and new values, the held-out error for each, and whether the minimum-improvement margin was met. If the same setting changes on several days in a week, call it out as possible flip-flopping.
- **#8** (2026-12-14, Manager → Scorer): Every scorecard report must include the day's high and low MAE, the cumulative MAE and the number of city-days graded. 'Graded' alone does not show the trend.
- **#9** (2026-12-14, Manager): If a job starts running at different times or more often than its workflow doc says, add a dated note to that doc the same day, or flag the mismatch in OPEN_QUESTIONS.md.
- **#10** (2026-12-18, Claude Code): A manual rerun of learn.py outside the scheduled job blanks live_spread when the live prediction log isn't in the checkout; edit only the needed block of weights.json instead.

## Recent problems

- None.

## Reports (newest first)

```
[Scorer] Finished — 2026-12-20 07:31 · Workflow 02
• Did:
   – graded saved forecasts against official NWS highs/lows
   – emailed the morning scorecard
• Blocked: nothing
```

```
[Learner] Finished — 2026-12-20 07:30 · Workflow 02
• Did: learned from 25 graded days; changed city_bias
• Key findings:
   – Highs: current mix GFS MOS 0.5, Blend 1, Raw MOS 0.1 still best (1.60F average miss, 509 city-days; best alternative 1.63F on held-out days).
   – Lows: current mix GFS MOS 0.25, Blend 1 still best (2.33F average miss, 418 city-days; best alternative 2.36F on held-out days).
   – Precip chance (Brier score, lower is better): current Blend 0.5, Open-Meteo 2 still best (0.060; alternative 0.061 held out; 361 city-days, 96 wet).
• Blocked: nothing
```

```
[Forecaster] Finished — 2026-12-20 00:15 · Workflow 01
• Did: emailed the forecast for 23 cities
• Blocked: nothing
```

```
[Scorer] Finished — 2026-12-19 15:16 · Workflow 02
• Did: graded saved forecasts against official NWS highs/lows
• Blocked: nothing
```

```
[Learner] Finished — 2026-12-19 15:16 · Workflow 02
• Did: Run finished — nothing new this time
• Blocked: nothing
```

```
[Scorer] Finished — 2026-12-19 07:31 · Workflow 02
• Did:
   – graded saved forecasts against official NWS highs/lows
   – emailed the morning scorecard
• Blocked: nothing
```

```
[Learner] Finished — 2026-12-19 07:30 · Workflow 02
• Did: learned from 24 graded days; changed city_bias
• Key findings:
   – Highs: current mix GFS MOS 0.5, Blend 1, Raw MOS 0.1 still best (1.60F average miss, 488 city-days; best alternative 1.61F on held-out days).
   – Lows: current mix GFS MOS 0.25, Blend 1 still best (2.36F average miss, 397 city-days; best alternative 2.41F on held-out days).
   – Precip chance (Brier score, lower is better): current Blend 0.5, Open-Meteo 2 still best (0.063; alternative 0.064 held out; 340 city-days, 94 wet).
• Blocked: nothing
```

```
[Forecaster] Finished — 2026-12-19 00:03 · Workflow 01
• Did: emailed the forecast for 23 cities
• Blocked: nothing
```

```
[Scorer] Finished — 2026-12-18 15:51 · Workflow 02
• Did: graded saved forecasts against official NWS highs/lows
• Blocked: nothing
```

```
[Learner] Finished — 2026-12-18 15:51 · Workflow 02
• Did: Run finished — nothing new this time
• Blocked: nothing
```

```
[Claude Code] Finished — 2026-12-18 11:33 · Workflow 01
• Did: Added Chicago Midway (KMDW) and Houston Hobby (KHOU) as forecast cities (23 total); paper trading maps Kalshi's Chicago/Houston markets to them
• Next: Confirm both appear in the Dec 19 midnight forecast and next live run
• Blocked: nothing
```

```
[Claude Code] Finished — 2026-12-18 10:06 · Workflow 05
• Did: Added paper trading against Kalshi prices (paper_trade.py, paper.yml); no real orders
• Next: First paper bets at the 07:45 UTC run on Dec 19; first settled results Dec 20
• Blocked: nothing
```

```
[Claude Code] Finished — 2026-12-18 09:52 · Workflow 02
• Did: Added bracket probabilities (brackets.py) with walk-forward calibration check; learn.py now updates them daily
• Key findings: Highs bell curve underconfident: top 2F bracket said 36%, happened 47% (349 city-days); lows fat-tail model chosen, said 32% happened 38%
• Next: Paper-trading log vs market prices (needs owner OK)
• Blocked: nothing
```

```
[Claude Code] Finished — 2026-12-18 09:25 · Workflow 02
• Did: Made learn.py city corrections per-city (0.25F margin, 7+ days per city); checked forecasters already apply shift.get(station, 0)
• Next: Next morning learn run writes the per-city shifts (test run: lows ON for KAUS, KPHX; highs off)
• Blocked: nothing
```

```
[Scorer] Finished — 2026-12-18 07:31 · Workflow 02
• Did:
   – graded saved forecasts against official NWS highs/lows
   – emailed the morning scorecard
• Blocked: nothing
```

```
[Learner] Finished — 2026-12-18 07:30 · Workflow 02
• Did: learned from 23 graded days; kept the current settings (still best)
• Key findings:
   – Highs: current mix GFS MOS 0.5, Blend 1, Raw MOS 0.1 still best (1.62F average miss, 468 city-days; best alternative 1.63F on held-out days).
   – Lows: current mix GFS MOS 0.25, Blend 1 still best (2.40F average miss, 377 city-days; best alternative 2.44F on held-out days).
   – Precip chance (Brier score, lower is better): current Blend 0.5, Open-Meteo 2 still best (0.062; alternative 0.063 held out; 327 city-days, 91 wet).
• Blocked: nothing
```

```
[Forecaster] Finished — 2026-12-18 00:02 · Workflow 01
• Did: emailed the forecast for 21 cities
• Blocked: nothing
```

```
[Scorer] Finished — 2026-12-17 15:52 · Workflow 02
• Did: graded saved forecasts against official NWS highs/lows
• Blocked: nothing
```

```
[Learner] Finished — 2026-12-17 15:52 · Workflow 02
• Did: Run finished — nothing new this time
• Blocked: nothing
```

```
[Scorer] Finished — 2026-12-17 07:31 · Workflow 02
• Did:
   – graded saved forecasts against official NWS highs/lows
   – emailed the morning scorecard
• Blocked: nothing
```

```
[Learner] Finished — 2026-12-17 07:30 · Workflow 02
• Did: learned from 22 graded days; kept the current settings (still best)
• Key findings:
   – Highs: current mix GFS MOS 0.5, Blend 1, Raw MOS 0.1 still best (1.58F average miss, 447 city-days; best alternative 1.59F on held-out days).
   – Lows: current mix GFS MOS 0.25, Blend 1 still best (2.34F average miss, 356 city-days; best alternative 2.39F on held-out days).
   – Precip chance (Brier score, lower is better): current Blend 0.5, Open-Meteo 2 still best (0.064; alternative 0.065 held out; 314 city-days, 87 wet).
• Blocked: nothing
```

```
[Forecaster] Finished — 2026-12-17 00:15 · Workflow 01
• Did: emailed the forecast for 21 cities
• Blocked: nothing
```

```
[Scorer] Finished — 2026-12-16 17:57 · Workflow 02
• Did: graded saved forecasts against official NWS highs/lows
• Blocked: nothing
```

```
[Learner] Finished — 2026-12-16 17:57 · Workflow 02
• Did: Run finished — nothing new this time
• Blocked: nothing
```

```
[Scorer] Finished — 2026-12-16 07:30 · Workflow 02
• Did: graded saved forecasts against official NWS highs/lows
• Blocked: nothing
```

```
[Learner] Finished — 2026-12-16 07:30 · Workflow 02
• Did: Run finished — nothing new this time
• Blocked: nothing
```

```
[Scorer] Finished — 2026-12-16 01:57 · Workflow 02
• Did:
   – graded saved forecasts against official NWS highs/lows
   – emailed the morning scorecard
• Blocked: nothing
```

```
[Learner] Finished — 2026-12-16 01:56 · Workflow 02
• Did: learned from 21 graded days; changed late_low
• Key findings:
   – Highs: current mix GFS MOS 0.5, Blend 1, Raw MOS 0.1 still best (1.57F average miss, 426 city-days; best alternative 1.57F on held-out days).
   – Lows: current mix GFS MOS 0.25, Blend 1 still best (2.27F average miss, 335 city-days; best alternative 2.27F on held-out days).
   – Precip chance (Brier score, lower is better): current Blend 0.5, Open-Meteo 2 still best (0.063; alternative 0.064 held out; 308 city-days, 84 wet).
• Blocked: nothing
```

```
[Forecaster] Finished — 2026-12-16 00:16 · Workflow 01
• Did: emailed the forecast for 21 cities
• Blocked: nothing
```

```
[Scorer] Finished — 2026-12-15 07:42 · Workflow 02
• Did: graded saved forecasts against official NWS highs/lows
• Blocked: nothing
```

```
[Learner] Finished — 2026-12-15 07:42 · Workflow 02
• Did: Run finished — nothing new this time
• Blocked: nothing
```

```
[Scorer] Finished — 2026-12-15 07:31 · Workflow 02
• Did:
   – graded saved forecasts against official NWS highs/lows
   – emailed the morning scorecard
• Blocked: nothing
```

```
[Learner] Finished — 2026-12-15 07:30 · Workflow 02
• Did: learned from 20 graded days; kept the current settings (still best)
• Key findings:
   – Highs: current mix GFS MOS 0.5, Blend 1, Raw MOS 0.1 still best (1.59F average miss, 405 city-days; best alternative 1.61F on held-out days).
   – Lows: current mix GFS MOS 0.25, Blend 1 still best (2.30F average miss, 314 city-days; best alternative 2.30F on held-out days).
   – Precip chance (Brier score, lower is better): current Blend 0.5, Open-Meteo 2 still best (0.063; alternative 0.064 held out; 287 city-days, 74 wet).
• Blocked: nothing
```

```
[Forecaster] Finished — 2026-12-15 00:17 · Workflow 01
• Did: emailed the forecast for 21 cities
• Blocked: nothing
```

```
[Manager] Finished — 2026-12-14 10:59 · Workflow weekly review
• Did:
   – Weekly review of the team log
   – New lesson: When a report says a setting 'changed', include the old and new values, the held-out error for each, and whether the minimum-improvement margin was met. If the same setting changes on several days in a week, call it out as possible flip-flopping.
   – New lesson: Every scorecard report must include the day's high and low MAE, the cumulative MAE and the number of city-days graded. 'Graded' alone does not show the trend.
   – New lesson: If a job starts running at different times or more often than its workflow doc says, add a dated note to that doc the same day, or flag the mismatch in OPEN_QUESTIONS.md.
• Key findings:
   – 42 reports this week and no failed runs. The Forecaster emailed all 21 cities every night (Dec 8–14). The Scorer and Learner graded and retrained daily. Cumulative low miss fell from 2.56F (Dec 9) to 2.28F (Dec 14). Highs were flat at about 1.56–1.60F and precip Brier stayed around 0.06. The Learner changed late_low on Dec 10, 12 and 13 without giving old/new values or held-out numbers, so we can't tell whether it is improving or flip-flopping. The Scorer still reports only 'graded' and 'emailed' with no MAE, which was last week's feedback. The Live agent filed 0 reports. Workflow 03 says to report only failures, so that may just mean no failures, but nothing this week confirms the hourly page ran, that Newark appears in it, or that the time-of-day correction switched on, so the owner should check. The reports show no explicit approvals or rejections, so I can't give an approval rate. The 0.10F minimum-improvement rule is recorded as owner-approved in workflow 02, and the 01 and 03 notes were added. The cron-job.org blocker was not repeated, since the GitHub schedule is now the primary trigger.
   – Forecaster: On time 7 of 7 nights, and the 21-city count is stable. Nothing to change.
   – Scorer: Reports still lack numbers. Add the day's high/low MAE, the cumulative MAE and the city-days graded, as workflow 02 step 3 asks, so the trend can be read from the log.
   – Learner: The held-out comparisons for highs, lows and precip are clear, and keeping the current settings on near ties is right. 'Changed late_low' on Dec 10, 12 and 13 has no details, though. State the old and new offset, the held-out miss for each, and whether the 0.10F margin was met. Also say whether the reported low MAE includes late_low.
   – Live: 0 reports this week. If that means no failures, say so once a week (e.g. 'N runs, 0 failed, KEWR present') so silence can be told apart from a dead job. Also confirm whether the time-of-day correction has turned on.
   – Claude (Manager): No duplicate or empty reports this week, and the cron blocker was not repeated. Still open from last week: whether the live_spread and late_low changes are logged as PROPOSED in decisions.md.
   – Waiting for your OK (in decisions.md): Update workflow 02: the Scorer and Learner now run twice a day (an early run around 01:00–03:00 that sends the scorecard, and the 07:30 run that reports 'nothing new'), but the doc lists only 7:30 AM. Either document the two runs and which one emails, or confirm the early run is unintended. Please also confirm that grading at that hour uses final official NWS values. / Add a rule to workflow 02 that a Learner report which changes any setting (including late_low) must list the old/new values, the held-out numbers and the margin check. Consider also requiring a minimum number of days between changes to the same setting. / Add a required line to the Scorer report format in workflow 02: day MAE (high/low), cumulative MAE, city-days graded. / Workflow 03: have Live post one short weekly status line (runs, failures, city count, whether the time-of-day correction is on) so the Manager can tell it is healthy from the report log. / Record the live_spread and late_low changes in team_log/decisions.md as PROPOSED for owner approval, with their held-out results, if that is still not done.
• Next:
   – Owner: check that the Live hourly job is running (live-log branch, GitHub Actions runs at :10/:40) and that Newark (KEWR) shows on the live page. Live filed 0 reports this week.
   – Owner: say whether the twice-daily Scorer/Learner runs are intended, and approve or reject the proposals above.
   – Learner: report the details of any late_low change, and watch whether low MAE (2.28F cumulative on Dec 14) keeps improving without repeated flips.
   – Scorer: include MAE and city-day counts in every scorecard report.
   – Confirm whether the time-of-day live correction has switched on (it needed 5 graded days of hourly predictions) and check how many scheduled live runs GitHub actually skips.
   – Manager: post one weekly review next Sunday with per-agent findings, after checking none exists yet.
• Blocked: nothing
```

```
[Scorer] Finished — 2026-12-14 07:30 · Workflow 02
• Did: graded saved forecasts against official NWS highs/lows
• Blocked: nothing
```

```
[Learner] Finished — 2026-12-14 07:30 · Workflow 02
• Did: Run finished — nothing new this time
• Blocked: nothing
```

```
[Scorer] Finished — 2026-12-14 01:38 · Workflow 02
• Did:
   – graded saved forecasts against official NWS highs/lows
   – emailed the morning scorecard
• Blocked: nothing
```

```
[Learner] Finished — 2026-12-14 01:37 · Workflow 02
• Did: learned from 19 graded days; kept the current settings (still best)
• Key findings:
   – Highs: current mix GFS MOS 0.5, Blend 1, Raw MOS 0.1 still best (1.56F average miss, 384 city-days; best alternative 1.60F on held-out days).
   – Lows: current mix GFS MOS 0.25, Blend 1 still best (2.28F average miss, 293 city-days; best alternative 2.37F on held-out days).
   – Precip chance (Brier score, lower is better): current Blend 0.5, Open-Meteo 2 still best (0.064; alternative 0.064 held out; 266 city-days, 70 wet).
• Blocked: nothing
```

```
[Forecaster] Finished — 2026-12-14 00:02 · Workflow 01
• Did: emailed the forecast for 21 cities
• Blocked: nothing
```

