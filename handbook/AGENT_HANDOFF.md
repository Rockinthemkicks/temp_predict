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

## 2026-12-18 — Claude Code (bracket probabilities)
- Owner wants to use the forecast for Kalshi temperature brackets. Added brackets.py + a learn.py step: replays the current recipe (mix + city shift + late-low), fits the miss spread, compares 4 models walk-forward (fit only on days >= 2 days before), keeps the simplest unless beaten by 0.02 log score. Saved in weights.json "brackets"; report in model/calibration.md.
- First result (24 graded days): highs use a single bell curve but are UNDERCONFIDENT (top 2F bracket said 36%, happened 47%); fat-tail shape model was better calibrated but only 0.012 better in log score, under the margin. Lows use the fat-tail shape (clearly better). Re-check as days accumulate.
- Not wired into the email or live page yet. Kalshi settlement stations may differ from ours (e.g. Chicago market may settle on Midway, we forecast O'Hare) -- owner to verify per market.
- Next (PROPOSED in backlog): paper-trading log against market prices.

## 2026-12-18 — Claude Code (paper trading)
- Added paper_trade.py + .github/workflows/paper.yml (workflow 05): logs every open Kalshi daily high/low bracket for our cities with our odds and paper-bets the best edge per city/side/day under cutoffs (lows before 3 AM local, highs before 9 AM local). NO real orders; Kalshi public data only. Log on the paper-log branch.
- Kalshi API facts (checked live): prices are *_dollars strings; volume is volume_fp; strike_type between/greater/less ("greater than 52" = 53 or above); middle brackets start on even degrees; settled markets have status "finalized" and expiration_value = the settled temperature.
- First settled results arrive after Dec 19's markets settle (Dec 20 morning). The first runs that can bet: 07:45 UTC Dec 19 (lows + highs) and 13:45 UTC (highs).
- Chicago (Midway) and Houston (Hobby) settle on other stations: logged, never bet. Question in OPEN_QUESTIONS.md.

## 2026-12-18 — Claude Code (Midway + Hobby)
- Added Chicago Midway (KMDW) and Houston Hobby (KHOU) at the owner's request: temp_forecast.py DEFAULT_CITIES + CITY_STD_UTC_OFFSET, live_forecast.py DISPLAY_TZ, site/index.html CITIES; paper_trade.py now maps Kalshi's Chicago/Houston series to them. O'Hare and Bush stay.
- Not tested end-to-end here (weather data sites unreachable from the agent sandbox). Check the midnight forecast for Dec 19 lists 23 cities, the next live run includes both, and the Dec 20 scorecard grades them.
- New cities have no history: no city correction, and bracket odds use the all-city spread until they have graded days.

## 2026-12-23 — Claude (live run timeouts)
- live.yml was cancelled 11 times on Dec 23. In the logs, Iowa Mesonet MOS calls alone took 40-100 s; only one of the 11 runs shows an Open-Meteo 429. Added LIVE_TIME_BUDGET (840 s), a 90 s retry budget for live.yml, a rotating start city and one delayed retry of the shared Open-Meteo call.
- Skipped cities are marked in latest.json and left out of live_log.csv.
- Tested with simulated slow servers only (weather sites unreachable from the agent sandbox). Check the first runs after merging; a partial run shows a "ran out of time" warning.

## 2026-12-24 — ChatGPT (paper-trading audit and UI)
- Reviewed `paper-log` at commit 32d16f3e7b828672e080e6b0de97c2d1cd78bf95: 54 recorded paper bets, 48 graded (18 won, 30 lost, 37.5%), 6 pending; after estimated fees -$0.74 on $18.74 risked (-3.95%). Mean raw predicted selected-side hit probability 69.1%; only high-temperature positions, 0 low-temperature positions. Latest snapshot 2026-12-23T15:12 UTC.
- On the first eligible pre-cutoff settled quote per ticker (288, all highs; 3 target days), raw Brier 0.1159; market midpoint 0.0837; fixed 50/50 blend 0.0920 (20.7% lower than raw, still worse than market). This retrospective test is not evidence of a durable edge or independent forecasting skill; bracket outcomes within the same day/city are dependent.
- Implemented `site/paper-dashboard.js` / CSS, PWA cache v3 and `paper_shadow.py` (called by the existing report only). Existing raw forecast, paper-log contents, settlement and entry strategy are unchanged. The dashboard distinguishes captured quotes (not live prices) from history, hides stale signals after 2 hours or local cutoff, shows raw / market / experimental buy-side probabilities, fee and modeled edge, and separates replay from prospective first-eligible observations starting Dec 25 UTC. No real orders.
- Local validation: Python unit tests (3), Node tests (6, including UI rendering with simulated DOM), syntax checks and actual log replay parity passed. Chromium launch unavailable in this workspace; verify mobile/desktop visually and live GitHub Pages fetch/PWA update after review and deployment. The forecast API integrations were not called in testing.
- Next: Owner review/merge; monitor prospective scores over multiple weeks and distinct dates, station settlement consistency, paper P/L and calibration before any strategy change. Check why the early snapshot is missing/no lows in the inspected log, and verify the fee assumption; no scheduler, fee or production probability changes made.

- Owner approved activation of PR #8 on 2026-12-24. After merge, confirm the scheduled live.yml Pages deployment actually uses the merged revision.

## 2026-12-24 - Claude (review of PR #8 and reliability fixes)
- PR #8 deployed 13:25 UTC and its numbers replay correctly. The 50/50 blend (0.0920) still loses to the market alone (0.0837).
- This pull request: paper snapshot starts after the forecast run; log scripts that can't lose or overwrite saved rows; live page fallback without the hourly forecast; dashboard keeps its data after a failed refresh. No forecast, probability or betting rule changed.
- After merging, check: a paper run starts after the next midnight forecast and logs rows for lows.
- Follow-up pull request the same day: new highs odds test, price-move stat, conditional downloads, automatic tests.
- Replay of the new highs odds: log score 2.174 vs 2.202 (462 city-days, better on 15 of 22 days); on 288 Kalshi brackets over 3 days, Brier 0.1138 vs 0.1159 current and 0.0837 market. Judge it on new results only, over several weeks. Adopting it for forecasts or bets needs the owner's approval.

## 2026-12-25 - Claude (suggestion notifications)
- notify_picks.py sends one message per paper run that recorded new bets: Telegram if TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID are set, otherwise the forecast's Gmail. Real sending was not tested from the sandbox.
- After merging, check the next paper run (after the midnight forecast) ends with 'Sent N suggestions by ...'.
