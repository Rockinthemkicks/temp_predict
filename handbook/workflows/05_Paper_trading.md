# Workflow 05: Paper trading (no real orders)

**Goal:** Find out whether the bracket odds (brackets.py) beat Kalshi's prices, without spending anything.

**Who:** Paper trader.

**Schedule:** 07:45 and 13:45 UTC (`paper.yml`), i.e. just after the midnight forecast and before 9 AM Eastern.

## Steps
1. `paper_trade.py settle`: fill in Kalshi's result and settled value for finished brackets; paper profit/loss.
2. `paper_trade.py snapshot`: price every open daily high/low bracket for our cities with our odds; log it. Paper-bet 1 contract on the single best bracket per city/side/day when our edge after the taker fee is >= 5 cents, the price is 3-97 cents, the spread is <= 10 cents, and it is before the cutoff (lows: 3 AM local, highs: 9 AM local on the target day).
3. `paper_trade.py report`: accuracy ours vs the market (Brier), paper profit, price movement after entry, Kalshi value vs our official number.

## Inputs and outputs
In: forecasts/<date>.csv, model/weights.json (brackets), Kalshi public market data (api.elections.kalshi.com, read-only, no account).
Out: paper_log.csv on the paper-log branch; report lines in the team log.

## How we know it worked
After several weeks: our Brier score below the market's on the same brackets, prices moving toward our side after entry, and positive paper profit. If our Brier is worse than the market's, there is no edge.

## Improvement notes
- 2026-12-18: Workflow created at the owner's request. NO REAL ORDERS. Kalshi settles on the station named in each market's rules, via The Weather Company. Chicago settles on Midway (CLIMDW) and Houston on Hobby (CLIHOU), not our O'Hare/Bush stations: those are logged, never bet. Fee formula assumed ceil(0.07 x P x (1-P)) per contract; check Kalshi's current fee schedule.
- 2026-12-18: Added Chicago Midway (KMDW) and Houston Hobby (KHOU), the stations Kalshi settles Chicago and Houston on (23 cities).
