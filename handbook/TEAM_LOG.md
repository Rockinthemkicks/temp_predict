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
- **#17** (2026-12-28, Manager → Paper trader): A replay or Brier comparison on fewer than about 10 days of paper log is a near tie, not evidence. State the number of days and brackets, and do not switch the odds on it.
- **#18** (2026-12-28, Manager): Before changing something another agent may be on (e.g. paper-trading evaluation), check open pull requests and branches and the TASK_BACKLOG claims, and claim the task first. Two agents built paper-trading changes on the same day.
- **#19** (2026-12-28, Manager → Scorer): When cumulative high or low MAE moves by more than 0.10F in one day (lows rose 2.33F to 2.52F on Dec 25), say which cities or weather caused it, or state that the cause is unknown.
- **#20** (2026-12-28, Manager → Learner): If city_bias changes on most days of a week, say so in the report and give old/new values and the held-out error for each. Per-city bias is not covered by the approved 0.10F margin rule, so list it as PROPOSED.

## Recent problems

- None.

## Reports (newest first)

```
[Scorer] Finished — 2026-12-31 07:30 · Workflow 02
• Did:
   – graded saved forecasts against official NWS highs/lows
   – emailed the morning scorecard
• Blocked: nothing
```

```
[Learner] Finished — 2026-12-31 07:30 · Workflow 02
• Did: learned from 36 graded days; changed city_bias
• Key findings:
   – Highs: current mix GFS MOS 0.5, Blend 1, Raw MOS 0.1 still best (1.67F average miss, 759 city-days; best alternative 1.71F on held-out days).
   – Lows: current mix GFS MOS 0.25, Blend 1 still best (2.48F average miss, 668 city-days; best alternative 2.46F on held-out days).
   – Precip chance (Brier score, lower is better): current Blend 0.5, Open-Meteo 2 still best (0.066; alternative 0.065 held out; 523 city-days, 146 wet).
• Blocked: nothing
```

```
[Scorer] Finished — 2026-12-30 17:29 · Workflow 02
• Did: graded saved forecasts against official NWS highs/lows
• Blocked: nothing
```

```
[Learner] Finished — 2026-12-30 17:29 · Workflow 02
• Did: Run finished — nothing new this time
• Blocked: nothing
```

```
[Scorer] Finished — 2026-12-30 07:32 · Workflow 02
• Did:
   – graded saved forecasts against official NWS highs/lows
   – emailed the morning scorecard
• Blocked: nothing
```

```
[Learner] Finished — 2026-12-30 07:30 · Workflow 02
• Did: learned from 35 graded days; changed city_bias
• Key findings:
   – Highs: current mix GFS MOS 0.5, Blend 1, Raw MOS 0.1 still best (1.68F average miss, 736 city-days; best alternative 1.68F on held-out days).
   – Lows: current mix GFS MOS 0.25, Blend 1 still best (2.48F average miss, 645 city-days; best alternative 2.46F on held-out days).
   – Precip chance (Brier score, lower is better): current Blend 0.5, Open-Meteo 2 still best (0.066; alternative 0.065 held out; 520 city-days, 145 wet).
• Blocked: nothing
```

```
[Scorer] Finished — 2026-12-29 17:47 · Workflow 02
• Did: graded saved forecasts against official NWS highs/lows
• Blocked: nothing
```

```
[Learner] Finished — 2026-12-29 17:47 · Workflow 02
• Did: Run finished — nothing new this time
• Blocked: nothing
```

```
[Scorer] Finished — 2026-12-29 07:33 · Workflow 02
• Did:
   – graded saved forecasts against official NWS highs/lows
   – emailed the morning scorecard
• Blocked: nothing
```

```
[Learner] Finished — 2026-12-29 07:30 · Workflow 02
• Did: learned from 34 graded days; changed city_bias
• Key findings:
   – Highs: current mix GFS MOS 0.5, Blend 1, Raw MOS 0.1 still best (1.67F average miss, 713 city-days; best alternative 1.68F on held-out days).
   – Lows: current mix GFS MOS 0.25, Blend 1 still best (2.50F average miss, 622 city-days; best alternative 2.48F on held-out days).
   – Precip chance (Brier score, lower is better): current Blend 0.5, Open-Meteo 2 still best (0.068; alternative 0.067 held out; 497 city-days, 136 wet).
• Blocked: nothing
```

```
[Forecaster] Finished — 2026-12-29 00:17 · Workflow 01
• Did: emailed the forecast for 23 cities
• Blocked: nothing
```

```
[Scorer] Finished — 2026-12-28 19:30 · Workflow 02
• Did: graded saved forecasts against official NWS highs/lows
• Blocked: nothing
```

```
[Learner] Finished — 2026-12-28 19:30 · Workflow 02
• Did: Run finished — nothing new this time
• Blocked: nothing
```

```
[Scorer] Finished — 2026-12-28 07:31 · Workflow 02
• Did:
   – graded saved forecasts against official NWS highs/lows
   – emailed the morning scorecard
• Blocked: nothing
```

```
[Learner] Finished — 2026-12-28 07:30 · Workflow 02
• Did: learned from 33 graded days; changed city_bias
• Key findings:
   – Highs: current mix GFS MOS 0.5, Blend 1, Raw MOS 0.1 still best (1.67F average miss, 691 city-days; best alternative 1.68F on held-out days).
   – Lows: current mix GFS MOS 0.25, Blend 1 still best (2.53F average miss, 600 city-days; best alternative 2.51F on held-out days).
   – Precip chance (Brier score, lower is better): current Blend 0.5, Open-Meteo 2 still best (0.068; alternative 0.067 held out; 491 city-days, 135 wet).
• Blocked: nothing
```

```
[Manager] Finished — 2026-12-28 03:22 · Workflow weekly review
• Did:
   – Weekly review of the team log
   – New lesson: A replay or Brier comparison on fewer than about 10 days of paper log is a near tie, not evidence. State the number of days and brackets, and do not switch the odds on it.
   – New lesson: Before changing something another agent may be on (e.g. paper-trading evaluation), check open pull requests and branches and the TASK_BACKLOG claims, and claim the task first. Two agents built paper-trading changes on the same day.
   – New lesson: When cumulative high or low MAE moves by more than 0.10F in one day (lows rose 2.33F to 2.52F on Dec 25), say which cities or weather caused it, or state that the cause is unknown.
   – New lesson: If city_bias changes on most days of a week, say so in the report and give old/new values and the held-out error for each. Per-city bias is not covered by the approved 0.10F margin rule, so list it as PROPOSED.
• Key findings:
   – The core pipeline ran cleanly: the Forecaster emailed 23 cities every day from Dec 22 to 28, and the Scorer and Learner ran daily with one transient fetch problem (KPHL on Dec 21, no repeat). Accuracy did not improve this week. Cumulative high miss went from 1.58F to 1.68F and low miss from 2.31F to 2.53F, with most of the jump on Dec 25. Precip Brier also worsened from 0.057 to 0.066-0.069. The reports don't say why. On paper trading, ChatGPT's audit found our raw odds worse than the market's on 288 high brackets (Brier 0.1159 vs 0.0837). 18 of 48 settled bets won, and simulated profit was -$0.74. Claude's replay of the new highs odds (0.1138) is still worse than the market. So there is no evidence of an edge yet, and that replay covers only 3 days. Live (Workflow 03) and the Paper trader filed no reports under their own names. The only paper-trading reports came from Claude and ChatGPT working on it, so the owner should check both jobs are running. Several pull requests or review branches (live-run fix, PR #8 reliability fixes, new highs odds, ChatGPT dashboard) are waiting for the owner. No approvals or rejections appear in the reports, so no approval rate can be given.
   – Forecaster: Seven on-time reports with 23 cities each. Run times drift between 00:02 and 00:21, which is fine since paper trading now keys off this run.
   – Scorer: Reports say 'graded' but never give the day's high and low MAE, cumulative MAE or city-days graded (lesson 8). Because of this, the Dec 25 accuracy drop was only visible in the Learner's numbers. After the KPHL fetch failure on Dec 21, please confirm that KPHL was graded on a later run.
   – Learner: city_bias changed on 6 of 7 days with no old/new values, held-out errors or margin check (lessons 7 and 12), so possible flip-flopping can't be ruled out. The afternoon 'nothing new' runs correctly avoid repeating the scorecard. Please add what is different on Dec 25, when low miss rose from 2.33F to 2.52F.
   – Live: Zero reports this week. The workflow says 'report only failures', so this may be fine, but we can't tell a quiet job from a dead one. The Dec 23 fix for the 20-minute timeouts also has no follow-up check in the reports.
   – Paper trader: No report from the paper-trading job itself this week, against lesson 11 (bets placed, settled, running profit, Brier vs market). Everything we know comes from the ChatGPT and Claude audits.
   – ChatGPT: The audit is useful and honest: it states a limited sample, 'not proven out of sample', and that no browser validation was possible. It correctly notes there are no eligible lows. Check the backlog before starting, since Claude was changing the same paper-trading evaluation on the same day.
   – Claude: Three reports (live-run fix, PR #8 reliability fixes, new highs odds test) were each clear and reported waiting for the owner. The 0.1138 vs 0.1159 replay is a near tie on 3 days. It was right to say 'judge only on results logged after launch'.
   – Waiting for your OK (in decisions.md): Log in decisions.md as PROPOSED: (a) per-city city_bias updating, with its held-out result and how it relates to the 0.10F margin rule (lesson 12); (b) the new highs odds, with the 3-day replay (0.1138 vs 0.1159) labelled a near tie. Decide whether city_bias needs its own margin and minimum-days rule, since it changed on 6 of 7 days. / Update 02_Score_and_learn.md. Learner and Scorer now run twice a day (a morning run that sends the scorecard and an afternoon 'nothing new' run), and the doc only lists 7:30 AM. Add a dated note or confirm the afternoon run is unintended (lesson 9). / Change score_forecasts.py to print the day's high/low MAE, cumulative MAE and city-days graded in its report lines (lesson 8). / Add the Paper trader to the handbook's team list. Workflow 05 has it but the handbook doesn't, which may explain the missing reports. Also have the Live job file a short weekly 'N runs OK, N failed' line. / Review the open pull requests and branches: live-run fix (Dec 23), PR #8 reliability fixes, new highs odds with tests, and ChatGPT's dashboard and shadow evaluation. Merge the reliability fixes first because they decide when bets are priced. Then judge any new odds only on results logged after launch, and keep pre- and post-change results separate.
• Next:
   – Owner: check that Live (hourly) and the Paper trader are actually running and filing reports. Both filed 0 reports under their own names this week.
   – Owner: decide on the waiting pull requests and branches listed above, and on the city_bias proposal.
   – Scorer/Learner: explain the Dec 25 accuracy jump (lows 2.33F to 2.52F) and report whether the trend recovers or the new level holds.
   – Paper trader: file a report every run (bets placed, settled, running profit, Brier vs market on the same first pre-cutoff snapshot). Report that no real orders were placed.
   – Everyone: wait for at least 10 post-change days of paper-trading results before judging any edge claim. Confirm the first midnight run after the reliability merge starts a paper snapshot.
   – Scorer: confirm KPHL was graded after the Dec 21 fetch failure.
• Blocked: nothing
```

```
[Forecaster] Finished — 2026-12-28 00:11 · Workflow 01
• Did: emailed the forecast for 23 cities
• Blocked: nothing
```

```
[Scorer] Finished — 2026-12-27 15:56 · Workflow 02
• Did: graded saved forecasts against official NWS highs/lows
• Blocked: nothing
```

```
[Learner] Finished — 2026-12-27 15:56 · Workflow 02
• Did: Run finished — nothing new this time
• Blocked: nothing
```

```
[Scorer] Finished — 2026-12-27 07:32 · Workflow 02
• Did:
   – graded saved forecasts against official NWS highs/lows
   – emailed the morning scorecard
• Blocked: nothing
```

```
[Learner] Finished — 2026-12-27 07:30 · Workflow 02
• Did: learned from 32 graded days; changed city_bias
• Key findings:
   – Highs: current mix GFS MOS 0.5, Blend 1, Raw MOS 0.1 still best (1.68F average miss, 668 city-days; best alternative 1.66F on held-out days).
   – Lows: current mix GFS MOS 0.25, Blend 1 still best (2.53F average miss, 577 city-days; best alternative 2.52F on held-out days).
   – Precip chance (Brier score, lower is better): current Blend 0.5, Open-Meteo 2 still best (0.066; alternative 0.066 held out; 481 city-days, 133 wet).
• Blocked: nothing
```

```
[Forecaster] Finished — 2026-12-27 00:21 · Workflow 01
• Did: emailed the forecast for 23 cities
• Blocked: nothing
```

```
[Scorer] Finished — 2026-12-26 15:50 · Workflow 02
• Did: graded saved forecasts against official NWS highs/lows
• Blocked: nothing
```

```
[Learner] Finished — 2026-12-26 15:50 · Workflow 02
• Did: Run finished — nothing new this time
• Blocked: nothing
```

```
[Scorer] Finished — 2026-12-26 07:32 · Workflow 02
• Did:
   – graded saved forecasts against official NWS highs/lows
   – emailed the morning scorecard
• Blocked: nothing
```

```
[Learner] Finished — 2026-12-26 07:30 · Workflow 02
• Did: learned from 31 graded days; kept the current settings (still best)
• Key findings:
   – Highs: current mix GFS MOS 0.5, Blend 1, Raw MOS 0.1 still best (1.63F average miss, 645 city-days; best alternative 1.62F on held-out days).
   – Lows: current mix GFS MOS 0.25, Blend 1 still best (2.55F average miss, 554 city-days; best alternative 2.53F on held-out days).
   – Precip chance (Brier score, lower is better): current Blend 0.5, Open-Meteo 2 still best (0.069; alternative 0.069 held out; 458 city-days, 125 wet).
• Blocked: nothing
```

```
[Forecaster] Finished — 2026-12-26 00:16 · Workflow 01
• Did: emailed the forecast for 23 cities
• Blocked: nothing
```

```
[Scorer] Finished — 2026-12-25 16:27 · Workflow 02
• Did: graded saved forecasts against official NWS highs/lows
• Blocked: nothing
```

```
[Learner] Finished — 2026-12-25 16:27 · Workflow 02
• Did: Run finished — nothing new this time
• Blocked: nothing
```

```
[Scorer] Finished — 2026-12-25 07:31 · Workflow 02
• Did:
   – graded saved forecasts against official NWS highs/lows
   – emailed the morning scorecard
• Blocked: nothing
```

```
[Learner] Finished — 2026-12-25 07:30 · Workflow 02
• Did: learned from 30 graded days; changed city_bias
• Key findings:
   – Highs: current mix GFS MOS 0.5, Blend 1, Raw MOS 0.1 still best (1.64F average miss, 624 city-days; best alternative 1.64F on held-out days).
   – Lows: current mix GFS MOS 0.25, Blend 1 still best (2.52F average miss, 533 city-days; best alternative 2.49F on held-out days).
   – Precip chance (Brier score, lower is better): current Blend 0.5, Open-Meteo 2 still best (0.068; alternative 0.067 held out; 451 city-days, 122 wet).
• Blocked: nothing
```

```
[Forecaster] Finished — 2026-12-25 00:19 · Workflow 01
• Did: emailed the forecast for 23 cities
• Blocked: nothing
```

```
[Scorer] Finished — 2026-12-24 16:33 · Workflow 02
• Did: graded saved forecasts against official NWS highs/lows
• Blocked: nothing
```

```
[Learner] Finished — 2026-12-24 16:33 · Workflow 02
• Did: Run finished — nothing new this time
• Blocked: nothing
```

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

