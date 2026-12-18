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
