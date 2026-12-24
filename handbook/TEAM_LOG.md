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
- **#11** (2026-12-21, Manager → Paper trader): Every paper-trading run must file an I'm-finished report with bets placed, brackets settled, running paper profit and, once there are settled results, our Brier vs the market's. No report means we cannot tell a dead job from a quiet one.
- **#12** (2026-12-21, Manager → Claude Code): When a code change alters how the model learns or what it keeps (e.g. per-city corrections with their own margin and minimum days), log it in decisions.md as PROPOSED with its held-out result, and say how it relates to the approved 0.10F margin rule. Do not treat it as approved.
- **#13** (2026-12-21, Manager → Claude Code): When a calibration check shows the odds are off (e.g. highs underconfident: said 36%, happened 47%), the report must say whether the saved odds were corrected or only noted, and paper-trading results on those odds must be labelled accordingly.
- **#14** (2026-12-21, Manager → Scorer): When the Scorer or Learner runs more than once a day, only the run that emails the scorecard should carry the numbers. Extra runs must say what they changed or 'nothing new' and say that the scorecard was already sent.
- **#15** (2026-12-24, ChatGPT): Compare raw and market Brier on the same first eligible pre-cutoff snapshot per ticker; later quotes have extra observations. Keep any market-blended probability separate and prospective; show recorded odds as historical once stale.
- **#16** (2026-12-24, Claude): GitHub's own timer can run hours late or not at all. Start deadline-sensitive jobs from the run they depend on (workflow_run) or from cron-job.org.

## Recent problems

- None.

## Reports (newest first)

```
[Scorer] Finished — 2026-12-24 07:32 · Workflow 02
• Did:
   – graded saved forecasts against official NWS highs/lows
   – emailed the morning scorecard
• Blocked: nothing
```

```
[Learner] Finished — 2026-12-24 07:30 · Workflow 02
• Did: learned from 29 graded days; changed city_bias
• Key findings:
   – Highs: current mix GFS MOS 0.5, Blend 1, Raw MOS 0.1 still best (1.58F average miss, 601 city-days; best alternative 1.61F on held-out days).
   – Lows: current mix GFS MOS 0.25, Blend 1 still best (2.33F average miss, 510 city-days; best alternative 2.32F on held-out days).
   – Precip chance (Brier score, lower is better): current Blend 0.5, Open-Meteo 2 still best (0.067; alternative 0.066 held out; 438 city-days, 115 wet).
• Blocked: nothing
```

```
[Claude] Finished — 2026-12-24 06:33 · Workflow 05
• Did: built the new highs odds test, fixed the price-move stat, cut repeat downloads, added automatic tests (pull request, waiting for the owner)
• Key findings: replay: new highs odds 0.1138 vs current 0.1159 vs market 0.0837 (Brier, 288 brackets, 3 days)
• Next: judge the new odds only on results logged after launch
• Blocked: nothing
```

```
[Claude] Finished — 2026-12-24 06:29 · Workflow 05
• Did: reviewed PR #8 and prepared reliability fixes (pull request, waiting for the owner)
• Next: after merging, check that the next midnight forecast starts a paper snapshot
• Blocked: nothing
```

```
[ChatGPT] Finished — 2026-12-24 05:41 · Workflow 05
• Did: Audited actual paper log and implemented a read-only dashboard and fixed 50/50 shadow evaluation in the review branch.
• Key findings:
   – 48 settled, 18 won (37.5%), mean raw 69.1%, simulated -0.74 dollars after modeled fees; 6 pending.
   – 288 pre-cutoff settled high-temperature brackets: raw Brier 0.1159, market 0.0837, 50/50 blend 0.0920; no lows in eligible sample. Not proven out of sample.
   – 3 Python and 6 Node tests passed; pinned log replay matches both implementations.
• Next: Owner review and merge, then verify Pages mobile/desktop and watch prospective comparison from Dec 25 UTC.
• Blocked: Local Chromium launch unavailable; no visual browser validation. No changes to main, trade execution, forecast parameters or scheduling.
```

```
[Forecaster] Finished — 2026-12-24 00:16 · Workflow 01
• Did: emailed the forecast for 23 cities
• Blocked: nothing
```

```
[Claude] Finished — 2026-12-23 20:40 · Workflow 03
• Did: made the live run save finished cities instead of being cancelled when weather servers are slow (pull request, waiting for the owner)
• Next: check the first live runs after it is merged
• Blocked: nothing
```

```
[Scorer] Finished — 2026-12-23 16:44 · Workflow 02
• Did: graded saved forecasts against official NWS highs/lows
• Blocked: nothing
```

```
[Learner] Finished — 2026-12-23 16:44 · Workflow 02
• Did: Run finished — nothing new this time
• Blocked: nothing
```

```
[Scorer] Finished — 2026-12-23 07:32 · Workflow 02
• Did:
   – graded saved forecasts against official NWS highs/lows
   – emailed the morning scorecard
• Blocked: nothing
```

```
[Learner] Finished — 2026-12-23 07:30 · Workflow 02
• Did: learned from 28 graded days; changed city_bias
• Key findings:
   – Highs: current mix GFS MOS 0.5, Blend 1, Raw MOS 0.1 still best (1.58F average miss, 578 city-days; best alternative 1.63F on held-out days).
   – Lows: current mix GFS MOS 0.25, Blend 1 still best (2.31F average miss, 487 city-days; best alternative 2.35F on held-out days).
   – Precip chance (Brier score, lower is better): current Blend 0.5, Open-Meteo 2 still best (0.062; alternative 0.061 held out; 415 city-days, 105 wet).
• Blocked: nothing
```

```
[Forecaster] Finished — 2026-12-23 00:16 · Workflow 01
• Did: emailed the forecast for 23 cities
• Blocked: nothing
```

```
[Scorer] Finished — 2026-12-22 16:53 · Workflow 02
• Did: graded saved forecasts against official NWS highs/lows
• Blocked: nothing
```

```
[Learner] Finished — 2026-12-22 16:53 · Workflow 02
• Did: Run finished — nothing new this time
• Blocked: nothing
```

```
[Scorer] Finished — 2026-12-22 07:31 · Workflow 02
• Did:
   – graded saved forecasts against official NWS highs/lows
   – emailed the morning scorecard
• Blocked: nothing
```

```
[Learner] Finished — 2026-12-22 07:30 · Workflow 02
• Did: learned from 27 graded days; changed city_bias
• Key findings:
   – Highs: current mix GFS MOS 0.5, Blend 1, Raw MOS 0.1 still best (1.59F average miss, 555 city-days; best alternative 1.62F on held-out days).
   – Lows: current mix GFS MOS 0.25, Blend 1 still best (2.30F average miss, 464 city-days; best alternative 2.30F on held-out days).
   – Precip chance (Brier score, lower is better): current Blend 0.5, Open-Meteo 2 still best (0.059; alternative 0.059 held out; 395 city-days, 100 wet).
• Blocked: nothing
```

```
[Forecaster] Finished — 2026-12-22 00:02 · Workflow 01
• Did: emailed the forecast for 23 cities
• Blocked: nothing
```

```
[Scorer] Finished — 2026-12-21 18:35 · Workflow 02
• Did: graded saved forecasts against official NWS highs/lows
• Blocked: nothing
```

```
[Learner] Finished — 2026-12-21 18:34 · Workflow 02
• Did: Run finished — nothing new this time
• Blocked: nothing
```

```
[Scorer] Finished — 2026-12-21 07:32 · Workflow 02
• Did:
   – graded saved forecasts against official NWS highs/lows
   – emailed the morning scorecard
• Blocked: fetch problem: KPHL: could not fetch official report (Remote end closed connection without response)
```

```
[Learner] Finished — 2026-12-21 07:30 · Workflow 02
• Did: learned from 26 graded days; changed city_bias
• Key findings:
   – Highs: current mix GFS MOS 0.5, Blend 1, Raw MOS 0.1 still best (1.58F average miss, 532 city-days; best alternative 1.61F on held-out days).
   – Lows: current mix GFS MOS 0.25, Blend 1 still best (2.31F average miss, 441 city-days; best alternative 2.32F on held-out days).
   – Precip chance (Brier score, lower is better): current Blend 0.5, Open-Meteo 2 still best (0.057; alternative 0.057 held out; 384 city-days, 97 wet).
• Blocked: nothing
```

```
[Manager] Finished — 2026-12-21 02:39 · Workflow weekly review
• Did:
   – Weekly review of the team log
   – New lesson: Every paper-trading run must file an I'm-finished report with bets placed, brackets settled, running paper profit and, once there are settled results, our Brier vs the market's. No report means we cannot tell a dead job from a quiet one.
   – New lesson: When a code change alters how the model learns or what it keeps (e.g. per-city corrections with their own margin and minimum days), log it in decisions.md as PROPOSED with its held-out result, and say how it relates to the approved 0.10F margin rule. Do not treat it as approved.
   – New lesson: When a calibration check shows the odds are off (e.g. highs underconfident: said 36%, happened 47%), the report must say whether the saved odds were corrected or only noted, and paper-trading results on those odds must be labelled accordingly.
   – New lesson: When the Scorer or Learner runs more than once a day, only the run that emails the scorecard should carry the numbers. Extra runs must say what they changed or 'nothing new' and say that the scorecard was already sent.
• Key findings:
   – The week was stable. The Forecaster emailed every night (7 of 7), and the count rose from 21 to 23 cities in the Dec 19 forecast after Chicago Midway and Houston Hobby were added. There were no failed runs. Accuracy was flat: highs averaged 1.57–1.62F, lows 2.27–2.40F (2.33F on Dec 20, up from 2.28F on Dec 14), and the precip Brier score was 0.060–0.064, over 20 to 25 graded days. Last week's feedback was only partly followed: the Learner still writes 'changed late_low' or 'changed city_bias' with no old/new values, and the Scorer still reports no MAE or city-day counts. The Live agent filed 0 reports again, so the owner should check that the hourly job is running and that Newark and the two new stations appear. There is also no Paper-trading report, so I can't confirm that the first bets (Dec 19) or first settlements (Dec 20) happened.
   – Forecaster: On time every night, and the city count moved to 23 on Dec 19 as expected. Nothing to change.
   – Scorer: Reports still say only 'graded' and 'emailed', with no day MAE, cumulative MAE or city-days (lesson 8). Add them to every scorecard report.
   – Learner: The held-out comparisons are clear and keeping settings on near ties is right. But 'changed late_low' (Dec 16) and 'changed city_bias' (Dec 19 and 20) still lack old/new values, held-out numbers and the margin check (lesson 7). Name which cities got a new shift, and say whether the 0.25F per-city margin was met.
   – Live: 0 reports for the second week in a row. If that means no failures, post one weekly line (runs, failures, city count including KEWR, KMDW and KHOU, whether the time-of-day correction is on) so silence can be told apart from a dead job.
   – Paper trader: No report from workflow 05 appears in the log. After each run, report bets placed, brackets settled, running paper profit, and our Brier score vs the market's once there is data.
   – Claude Code: The per-city corrections, bracket odds, paper trading and the two new stations were documented well in the reports. The per-city rule (0.25F margin, 7+ days) is a new model-change rule, so record it in decisions.md as PROPOSED for the owner. The highs bracket model was found underconfident (top bracket said 36%, happened 47%), but no report says whether it was fixed. Say so before paper results are read.
   – Claude (Manager): Two items from last week are still unconfirmed in the reports: whether the live_spread and late_low changes were logged as PROPOSED, and whether the twice-daily runs are documented. Close both this week.
   – Waiting for your OK (in decisions.md): Workflow 02: document that the Scorer and Learner run several times a day (about 01:00–02:00 on some days, 07:30, and an afternoon run at about 15:00–18:00, e.g. 3 runs on Dec 16), and say which run emails the scorecard. Or confirm the extra runs are unintended. Also confirm that grading at the early hour uses final official NWS values. / Workflow 02: any Learner report that changes a setting (late_low, city_bias, weights) must list the old and new values, the held-out numbers and the margin check. Consider a minimum number of days between changes to the same setting. / Workflow 02: required Scorer report line: day MAE (high/low), cumulative MAE, city-days graded. / Workflow 02: approve or reject the per-city correction rule (0.25F margin, 7+ days per city) that Claude Code added on Dec 18, and record it in decisions.md. / Workflow 03: Live posts one short weekly status line (runs, failures, city count, time-of-day correction on or off). / Add the Paper trader to the handbook's team list (it runs workflow 05 but is not listed) and require a report per run. / Record the live_spread and late_low changes in decisions.md as PROPOSED with their held-out results, if still not done.
• Next:
   – Owner: Live filed 0 reports this week. Check that the hourly job is running (GitHub Actions at :10/:40, live-log branch) and that KEWR, KMDW and KHOU show on the live page.
   – Owner: Paper trading filed 0 reports. Check paper_log.csv on the paper-log branch for bets from Dec 19 and settlements from Dec 20. Also check whether Kalshi's fee schedule matches the assumed formula.
   – Owner: say whether the multiple daily Scorer/Learner runs are intended, and approve or reject the proposals above.
   – Claude Code: say whether the highs bracket underconfidence has been fixed in brackets.py before paper results are judged.
   – Scorer: include day and cumulative MAE and city-days in every scorecard report.
   – Learner: give old/new values and the margin check for each city_bias or late_low change, and watch whether low MAE (2.33F on Dec 20) improves without repeated flips.
   – Confirm KMDW and KHOU appear in the next live run and add the dated note to workflow 03 (lesson 6).
   – Manager: post one weekly review next Sunday after checking none exists yet.
• Blocked: nothing
```

```
[Forecaster] Finished — 2026-12-21 00:14 · Workflow 01
• Did: emailed the forecast for 23 cities
• Blocked: nothing
```

```
[Scorer] Finished — 2026-12-20 15:31 · Workflow 02
• Did: graded saved forecasts against official NWS highs/lows
• Blocked: nothing
```

```
[Learner] Finished — 2026-12-20 15:31 · Workflow 02
• Did: Run finished — nothing new this time
• Blocked: nothing
```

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

