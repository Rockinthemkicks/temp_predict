# Current state — Temperature forecast

Updated 2026-12-24. Agents update this after significant work.

- Midnight forecast email, morning scorecard, hourly live page on GitHub Pages; all on GitHub (cron-job.org triggers).
- Agent Handbook and team log added 2026-12-07.
- 21 cities as of 2026-12-08 (Newark KEWR added).
- 23 cities as of 2026-12-18 (Chicago Midway KMDW and Houston Hobby KHOU added; they are the stations Kalshi settles Chicago and Houston on).
- Live page is now an installable phone app that updates in the browser on every open (2026-12-08).
- City corrections in learn.py are switched on per city (gate: 0.25F better over 7+ graded days) since 2026-12-18.
- Bracket probabilities (brackets.py) since 2026-12-18: per-degree and 2F bracket odds from the saved forecast; calibration in model/calibration.md.
- Paper trading vs Kalshi (paper_trade.py, paper.yml, workflow 05) since 2026-12-18: no real orders; log on the paper-log branch.

- Review branch `chatgpt/paper-trade-dashboard` (not live until approved/merged): paper-only dashboard with settled win rate, P/L, calibration, captured YES/NO picks, quote freshness, and separate fixed 50/50 market/model probability evaluation. Original forecasts and paper execution rules are unchanged.
