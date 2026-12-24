# Workflow 03: Live forecast

**Goal:** Hourly live page.

**Who:** Live.

**Schedule:** Hourly.

## Steps
1. Update predictions; publish page.
2. Report only failures.

## Inputs and outputs
Out: GitHub Pages, live-log branch.

## How we know it worked
Page updated hourly.

## Improvement notes
- 2026-12-07: Workflow doc created with the Agent Handbook.
- 2026-12-08: Owner asked for a real-time view she can open anytime, with precipitation, an hourly chart, likely ranges and midnight-vs-NWS comparison, installable as a phone app. site/index.html now computes today's live estimates in the browser on every open (NWS observations + Open-Meteo hourly path + the midnight forecast CSV from GitHub), the same method as live_forecast.py. It is a PWA (manifest + sw.js). The hourly job still logs predictions and deploys the page; the page no longer depends on it being on time. Cron-job.org dispatch has not fired since 2026-12-06 (only GitHub's schedule runs, a few times a day).
- 2026-12-08: GitHub schedule now runs at :10 and :40 (more graded hourly predictions for learning; GitHub skips many scheduled runs).
- 2026-12-09: The cron-job.org hourly trigger is gone; GitHub's own schedule (:10 and :40) is the primary trigger and ran 32 times in 2 days. Re-adding cron-job.org is optional (agent-hq SCHEDULES.md).
- 2026-12-18: Added Chicago Midway (KMDW) and Houston Hobby (KHOU), the stations Kalshi settles Chicago and Houston on (23 cities).
- 2026-12-23: 11 hourly runs hit the 20-minute limit and lost all their predictions because the weather servers were slow. live_forecast.py now starts no new city after 14 minutes, saves what's finished, begins with a different city each hour, and tries the shared Open-Meteo call again after a minute.
- 2026-12-24: When the page can't get the hourly forecast it retries once, then shows the midnight forecast (or the observed value marked 'so far') with a notice; it used to call the temperature observed so far 'locked in'. The live log uses the same safer fetch/save scripts as the paper log.
