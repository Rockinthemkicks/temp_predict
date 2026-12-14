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

## Recent problems

- None.

## Reports (newest first)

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

```
[Scorer] Finished — 2026-12-13 07:30 · Workflow 02
• Did: graded saved forecasts against official NWS highs/lows
• Blocked: nothing
```

```
[Learner] Finished — 2026-12-13 07:30 · Workflow 02
• Did: Run finished — nothing new this time
• Blocked: nothing
```

```
[Scorer] Finished — 2026-12-13 01:00 · Workflow 02
• Did:
   – graded saved forecasts against official NWS highs/lows
   – emailed the morning scorecard
• Blocked: nothing
```

```
[Learner] Finished — 2026-12-13 00:59 · Workflow 02
• Did: learned from 18 graded days; changed late_low
• Key findings:
   – Highs: current mix GFS MOS 0.5, Blend 1, Raw MOS 0.1 still best (1.57F average miss, 363 city-days; best alternative 1.65F on held-out days).
   – Lows: current mix GFS MOS 0.25, Blend 1 still best (2.29F average miss, 272 city-days; best alternative 2.36F on held-out days).
   – Precip chance (Brier score, lower is better): current Blend 0.5, Open-Meteo 2 still best (0.061; alternative 0.061 held out; 247 city-days, 69 wet).
• Blocked: nothing
```

```
[Forecaster] Finished — 2026-12-13 00:02 · Workflow 01
• Did: emailed the forecast for 21 cities
• Blocked: nothing
```

```
[Scorer] Finished — 2026-12-12 07:30 · Workflow 02
• Did: graded saved forecasts against official NWS highs/lows
• Blocked: nothing
```

```
[Learner] Finished — 2026-12-12 07:30 · Workflow 02
• Did: Run finished — nothing new this time
• Blocked: nothing
```

```
[Scorer] Finished — 2026-12-12 03:10 · Workflow 02
• Did:
   – graded saved forecasts against official NWS highs/lows
   – emailed the morning scorecard
• Blocked: nothing
```

```
[Learner] Finished — 2026-12-12 03:10 · Workflow 02
• Did: learned from 17 graded days; changed late_low
• Key findings:
   – Highs: current mix GFS MOS 0.5, Blend 1, Raw MOS 0.1 still best (1.59F average miss, 342 city-days; best alternative 1.63F on held-out days).
   – Lows: current mix GFS MOS 0.25, Blend 1 still best (2.35F average miss, 251 city-days; best alternative 2.39F on held-out days).
   – Precip chance (Brier score, lower is better): current Blend 0.5, Open-Meteo 2 still best (0.058; alternative 0.059 held out; 239 city-days, 67 wet).
• Blocked: nothing
```

```
[Forecaster] Finished — 2026-12-12 00:11 · Workflow 01
• Did: emailed the forecast for 21 cities
• Blocked: nothing
```

```
[Scorer] Finished — 2026-12-11 07:30 · Workflow 02
• Did: graded saved forecasts against official NWS highs/lows
• Blocked: nothing
```

```
[Learner] Finished — 2026-12-11 07:30 · Workflow 02
• Did: Run finished — nothing new this time
• Blocked: nothing
```

```
[Scorer] Finished — 2026-12-11 02:47 · Workflow 02
• Did:
   – graded saved forecasts against official NWS highs/lows
   – emailed the morning scorecard
• Blocked: nothing
```

```
[Learner] Finished — 2026-12-11 02:46 · Workflow 02
• Did: learned from 16 graded days; kept the current settings (still best)
• Key findings:
   – Highs: current mix GFS MOS 0.5, Blend 1, Raw MOS 0.1 still best (1.58F average miss, 321 city-days; best alternative 1.64F on held-out days).
   – Lows: current mix GFS MOS 0.25, Blend 1 still best (2.36F average miss, 230 city-days; best alternative 2.36F on held-out days).
   – Precip chance (Brier score, lower is better): current Blend 0.5, Open-Meteo 2 still best (0.060; alternative 0.060 held out; 228 city-days, 67 wet).
• Blocked: nothing
```

```
[Forecaster] Finished — 2026-12-11 00:15 · Workflow 01
• Did: emailed the forecast for 21 cities
• Blocked: nothing
```

```
[Scorer] Finished — 2026-12-10 07:30 · Workflow 02
• Did: graded saved forecasts against official NWS highs/lows
• Blocked: nothing
```

```
[Learner] Finished — 2026-12-10 07:30 · Workflow 02
• Did: Run finished — nothing new this time
• Blocked: nothing
```

```
[Scorer] Finished — 2026-12-10 01:21 · Workflow 02
• Did:
   – graded saved forecasts against official NWS highs/lows
   – emailed the morning scorecard
• Blocked: nothing
```

```
[Learner] Finished — 2026-12-10 01:21 · Workflow 02
• Did: learned from 15 graded days; changed late_low
• Key findings:
   – Highs: current mix GFS MOS 0.5, Blend 1, Raw MOS 0.1 still best (1.60F average miss, 300 city-days; best alternative 1.66F on held-out days).
   – Lows: current mix GFS MOS 0.25, Blend 1 still best (2.44F average miss, 209 city-days; best alternative 2.44F on held-out days).
   – Precip chance (Brier score, lower is better): current Blend 0.5, Open-Meteo 2 still best (0.063; alternative 0.063 held out; 209 city-days, 64 wet).
• Blocked: nothing
```

```
[Forecaster] Finished — 2026-12-10 00:15 · Workflow 01
• Did: emailed the forecast for 21 cities
• Blocked: nothing
```

```
[Manager] Finished — 2026-12-09 15:40 · Workflow weekly review
• Did:
   – Weekly review of the team log
   – New lesson: If a blocker needs the owner (e.g. the cron-job.org trigger not firing), put it in OPEN_QUESTIONS.md as well as the report's Blocked line. Do not repeat it in report after report.
   – New lesson: With fewer than about 20 graded days, a held-out gain of a few hundredths of a degree is noise. Report such cases as a near tie, and do not switch weights on them without a stated margin rule.
   – New lesson: Before posting a weekly review, check whether one already exists for that week; post one report, and include the per-agent findings.
   – New lesson: After adding a city, confirm it in the next midnight forecast (city count goes up) and in the next hourly live run, and add a dated note to the affected workflow docs.
• Key findings:
   – The week had no failed runs. The Forecaster emailed on schedule (20 cities, then 21 after Newark was added), and the Scorer and Learner graded and retrained each morning. Manager-driven work this week: the installable live app, live_spread learning, and the late_low fix for evening cold fronts. The late_low fix beat the held-out test (low miss 1.88F vs 2.42F). Weak spots: the cron-job.org hourly trigger has been dead since Dec 6 and was reported as blocked three times with no resolution. The model-mix changes rest on only 13-14 graded days with tiny margins. The two weekly-review reports were near-empty duplicates posted 16 minutes apart.
   – Forecaster: Ran on time both nights and the city count went from 20 to 21, which confirms Newark reached the midnight forecast. Nothing to change.
   – Scorer: Reports say only 'graded' and 'emailed'. Workflow 02 step 3 asks for the MAE trend, so add the day's high/low MAE and the number of city-days graded to the report.
   – Learner: Clear reports with held-out comparisons. The Dec 8 low-mix switch won by only 0.05F (2.38 vs 2.43) on 13 days, and by Dec 9 the mix had changed again. Call margins this small a near tie and say so in the report. Also state whether late_low is included in the reported low MAE, since lows rose from 2.43 to 2.56F average miss.
   – Claude (Manager): Good fixes this week: the app, live_spread, late_low and Newark. The cron-job.org blocker was repeated in three reports without reaching OPEN_QUESTIONS.md. The weekly review also posted twice with no per-agent content, so run it once and fill in the findings.
   – Waiting for your OK (in decisions.md): Add a minimum-improvement rule to workflow 02 for changing model weights (e.g. at least 0.1F held-out gain, or at least 20 graded days). This prevents flip-flopping on noise and fits the hard limit that model changes must beat the current model on scored history. / Record the live_spread and late_low changes in team_log/decisions.md as PROPOSED for the owner to approve, with their held-out results. They were applied directly and the log has no entry for them. / Update workflow 01 with a dated improvement note for the 21-city list (Newark added) and the lesson-1 checklist for the three city lists. / Add a fallback for the dead cron-job.org hourly trigger: either the owner re-enables it, or workflow 03 is updated to say the GitHub schedule (:10 and :40) is the primary trigger.
• Next:
   – Owner: check or re-enable the cron-job.org hourly trigger (silent since Dec 6), or approve making the GitHub schedule the primary trigger.
   – Confirm the time-of-day correction switches on once 5 days of hourly predictions are graded (only 2 had been when last reported), and check how many scheduled runs GitHub actually skips.
   – Watch whether the late_low setting keeps beating the held-out test as more days accumulate, and whether low MAE (2.56F on Dec 9) improves.
   – Confirm Newark (KEWR) appears in the hourly live run and in the live page.
   – Scorer reports should include the MAE numbers and graded city-day counts so the trend is readable from the log.
• Blocked: nothing
```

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

