# Agent handoff — Temperature forecast

The last agent to work here leaves notes for the next one: what it did, what's half-done, what to do next, and anything surprising.

## 2026-12-07 — Claude (setup)
- Added the Agent Handbook, workflow docs, team log and I'm finished reports.
- Next: read CURRENT_STATE.md and TASK_BACKLOG.md, then continue the top open task.

## 2026-12-08 — Claude (Manager)
- Added Newark, NJ (KEWR) at the owner's request: DEFAULT_CITIES and CITY_STD_UTC_OFFSET in temp_forecast.py, DISPLAY_TZ in live_forecast.py. First forecast from the midnight run on 2026-12-09; live page picks it up on the next hourly run.
- Not tested end-to-end here (data sites unreachable from the agent sandbox); check the next live/forecast run includes KEWR.
- Rebuilt site/index.html as an installable app (PWA) that computes the live high/low/rain in the browser on open. City list is now in THREE places: temp_forecast.py DEFAULT_CITIES, live_forecast.py DISPLAY_TZ, site/index.html CITIES. Confidence spreads (SIGMA) are hardcoded from the Nov 29-Dec 6 live log; refit when more is graded.
- Open issue: cron-job.org hourly dispatch for live.yml stopped after 2026-12-06 (owner must check the job/token on cron-job.org).
- Closed the learning loop for the app: learn.py writes live_spread; the app reads model/weights.json (live_bias + live_spread) from GitHub on each open. live.yml schedule now :10 and :40.
- 2026-12-08 pm: Added 'late_low' (evening cold-front lows): low = min(usual low, tonight's NBM min + learned offset). New CSV column nbm_next_low (from the same NBM run). learn.py tests it daily (leave-one-day-out) and switches it off if it stops helping. Enabled today: held-out low miss 1.88F vs 2.42F. App anchors tonight's hours to nbm_next_low too.

## 2026-12-18 — Claude Code
- learn.py city corrections are now gated per city instead of all-or-nothing: a city gets its shift only if its own replay error beats no correction by CITY_GATE_MARGIN_F (0.25F) over at least CITY_GATE_MIN_DAYS (7) graded days. weights.json city_bias[side].shift now lists only the cities that passed; temp_forecast.py and live_forecast.py already apply shift.get(station, 0) when enabled, so no change was needed there.
- Tested in a scratch copy on 24 graded days: highs off for every city (1.62F vs 1.62F); lows ON for KAUS -2.3F and KPHX +2.0F (all cities 2.43F vs 2.51F). Today's learn had already run, so the repo's model/weights.json is unchanged until the next morning run.
- Later 2026-12-18, owner asked to apply now: set city_bias in model/weights.json by hand (lows: KAUS -2.3F, KPHX +2.0F; highs off), with a note in learning_log.md. Did not rerun learn.py for real: without the live prediction log in the checkout, a rerun blanks live_spread.
