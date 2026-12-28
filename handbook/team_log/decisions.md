# Decisions and changes

The owner decides. Claude records approved changes here (newest at the bottom) and the Manager adds
proposals marked PROPOSED. To approve one, tell Claude (or edit it to APPROVED / REJECTED).

### 2026-12-07 — approved by the owner
- APPROVED: Set up the Agent Handbook, workflow docs, team log and I'm finished reports for this project.
- APPROVED: One AI-agnostic knowledge base: each repo's `handbook/` for the project, the private `agent-hq` repo for portfolio-wide rules, goals and the approval queue.

### 2026-12-09 15:40 — proposed by the Manager (waiting for the owner)
- APPROVED (2026-12-09, owner): Add a minimum-improvement rule to workflow 02 for changing model weights (e.g. at least 0.1F held-out gain, or at least 20 graded days). This prevents flip-flopping on noise and fits the hard limit that model changes must beat the current model on scored history.
- APPROVED (2026-12-09, owner): Record the live_spread and late_low changes in team_log/decisions.md as PROPOSED for the owner to approve, with their held-out results. They were applied directly and the log has no entry for them.
- APPROVED (2026-12-09, owner): Update workflow 01 with a dated improvement note for the 21-city list (Newark added) and the lesson-1 checklist for the three city lists.
- APPROVED (2026-12-09, owner): Add a fallback for the dead cron-job.org hourly trigger: either the owner re-enables it, or workflow 03 is updated to say the GitHub schedule (:10 and :40) is the primary trigger.
- APPROVED (2026-12-09): Record of model changes applied directly earlier: the `live_spread` and `late_low` settings (commit b1ca21f 'Catch evening cold-front lows'). Future model changes go through the held-out rule in workflow 02.

### 2026-12-09 — owner approved all 4 proposals above; Claude implemented them (see workflow docs' Improvement notes).

### 2026-12-14 10:59 — proposed by the Manager (waiting for the owner)
- PROPOSED: Update workflow 02: the Scorer and Learner now run twice a day (an early run around 01:00–03:00 that sends the scorecard, and the 07:30 run that reports 'nothing new'), but the doc lists only 7:30 AM. Either document the two runs and which one emails, or confirm the early run is unintended. Please also confirm that grading at that hour uses final official NWS values.
- PROPOSED: Add a rule to workflow 02 that a Learner report which changes any setting (including late_low) must list the old/new values, the held-out numbers and the margin check. Consider also requiring a minimum number of days between changes to the same setting.
- PROPOSED: Add a required line to the Scorer report format in workflow 02: day MAE (high/low), cumulative MAE, city-days graded.
- PROPOSED: Workflow 03: have Live post one short weekly status line (runs, failures, city count, whether the time-of-day correction is on) so the Manager can tell it is healthy from the report log.
- PROPOSED: Record the live_spread and late_low changes in team_log/decisions.md as PROPOSED for owner approval, with their held-out results, if that is still not done.

### 2026-12-18 — owner decided (answered open question)
- APPROVED: Add Chicago Midway (KMDW) and Houston Hobby (KHOU) as forecast cities, alongside O'Hare and Bush, because Kalshi's Chicago and Houston markets settle on them. Paper trading now uses KMDW/KHOU for those markets.

### 2026-12-21 02:39 — proposed by the Manager (waiting for the owner)
- PROPOSED: Workflow 02: document that the Scorer and Learner run several times a day (about 01:00–02:00 on some days, 07:30, and an afternoon run at about 15:00–18:00, e.g. 3 runs on Dec 16), and say which run emails the scorecard. Or confirm the extra runs are unintended. Also confirm that grading at the early hour uses final official NWS values.
- PROPOSED: Workflow 02: any Learner report that changes a setting (late_low, city_bias, weights) must list the old and new values, the held-out numbers and the margin check. Consider a minimum number of days between changes to the same setting.
- PROPOSED: Workflow 02: required Scorer report line: day MAE (high/low), cumulative MAE, city-days graded.
- PROPOSED: Workflow 02: approve or reject the per-city correction rule (0.25F margin, 7+ days per city) that Claude Code added on Dec 18, and record it in decisions.md.
- PROPOSED: Workflow 03: Live posts one short weekly status line (runs, failures, city count, time-of-day correction on or off).
- PROPOSED: Add the Paper trader to the handbook's team list (it runs workflow 05 but is not listed) and require a report per run.
- PROPOSED: Record the live_spread and late_low changes in decisions.md as PROPOSED with their held-out results, if still not done.

### 2026-12-24 — proposed diagnostic only (owner review)
- PROPOSED: Keep a fixed 50/50 blend of raw probability and contemporaneous market YES midpoint alongside the original probability, without changing paper entries or forecasts. Historical pre-cutoff first-eligible Brier: raw 0.1159, blend 0.0920, market 0.0837 (288 brackets, 3 dates, all highs). Separate prospective evaluation begins Dec 25 UTC; review only after substantially more independent days and do not replace raw odds or claim an edge based on this replay. The dashboard may display both with the original raw model clearly labeled. No real-money orders.

### 2026-12-24 — owner approval
- APPROVED: Merge PR #8 and activate the paper-only dashboard and parallel fixed probability shadow evaluation. This approval is limited to display/reporting and experimental comparison; it does not approve replacement of raw odds, altered entry or settlement rules, scheduling changes, spending, or real-money orders.

### 2026-12-24 - owner approval (reliability fixes)
- APPROVED: Prepare a pull request fixing snapshot timing, the lost-save retry, the false 'locked in' display and the blank dashboard, with forecast and betting rules unchanged. Merging is the owner's decision.

### 2026-12-24 - owner approval (after merging PR #9)
- APPROVED: Run the new highs odds alongside the current ones as a test, without replacing them.
- APPROVED: Cleanups: fix the 'price moved our way' stat, stop re-downloading the unchanged paper log every 5 minutes, run the tests automatically on every change.

### 2026-12-28 03:22 — proposed by the Manager (waiting for the owner)
- PROPOSED: Log in decisions.md as PROPOSED: (a) per-city city_bias updating, with its held-out result and how it relates to the 0.10F margin rule (lesson 12); (b) the new highs odds, with the 3-day replay (0.1138 vs 0.1159) labelled a near tie. Decide whether city_bias needs its own margin and minimum-days rule, since it changed on 6 of 7 days.
- PROPOSED: Update 02_Score_and_learn.md. Learner and Scorer now run twice a day (a morning run that sends the scorecard and an afternoon 'nothing new' run), and the doc only lists 7:30 AM. Add a dated note or confirm the afternoon run is unintended (lesson 9).
- PROPOSED: Change score_forecasts.py to print the day's high/low MAE, cumulative MAE and city-days graded in its report lines (lesson 8).
- PROPOSED: Add the Paper trader to the handbook's team list. Workflow 05 has it but the handbook doesn't, which may explain the missing reports. Also have the Live job file a short weekly 'N runs OK, N failed' line.
- PROPOSED: Review the open pull requests and branches: live-run fix (Dec 23), PR #8 reliability fixes, new highs odds with tests, and ChatGPT's dashboard and shadow evaluation. Merge the reliability fixes first because they decide when bets are priced. Then judge any new odds only on results logged after launch, and keep pre- and post-change results separate.
