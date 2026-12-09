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
