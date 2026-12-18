# Workflow 01: Daily forecast

**Goal:** Tomorrow's highs/lows emailed by midnight.

**Who:** Forecaster.

**Schedule:** cron-job.org at 12:00 AM Denver.

## Steps
1. Forecast all cities.
2. Email.
3. Save forecast; report.

## Inputs and outputs
Out: forecasts/*.csv, email.

## How we know it worked
Email arrives; file saved.

## Improvement notes
- 2026-12-07: Workflow doc created with the Agent Handbook.
- 2026-12-09: 21 cities now (Newark added). When adding a city, update all three city lists (lesson 1).
- 2026-12-18: Added Chicago Midway (KMDW) and Houston Hobby (KHOU), the stations Kalshi settles Chicago and Houston on (23 cities).
