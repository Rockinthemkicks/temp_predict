# Workflow 05: Paper trading (no real orders)

**Goal:** Find out whether the bracket odds (brackets.py) beat Kalshi's prices, without spending anything.

**Who:** Paper trader.

**Schedule:** Starts when the midnight forecast run (`forecast.yml`) finishes, about 12:16 AM Denver; plus a second look at 13:45 UTC on GitHub's own timer, which is often late (`paper.yml`).

## Steps
1. `paper_trade.py settle`: fill in Kalshi's result and settled value for finished brackets; paper profit/loss.
2. `paper_trade.py snapshot`: price every open daily high/low bracket for our cities with our odds; log it. Paper-bet 1 contract on the single best bracket per city/side/day when our edge after the taker fee is >= 5 cents, the price is 3-97 cents, the spread is <= 10 cents, and it is before the cutoff (lows: 3 AM local, highs: 9 AM local on the target day).
3. `paper_trade.py report`: accuracy ours vs the market (Brier), paper profit, price movement from entry to the last snapshot before the cutoff, Kalshi value vs our official number.
4. `notify_picks.py`: one message with the new paper bets of this run (Telegram if its two secrets are set, otherwise email). No new bets, no message.

## Inputs and outputs
In: forecasts/<date>.csv, model/weights.json (brackets), Kalshi public market data (api.elections.kalshi.com, read-only, no account).
Out: paper_log.csv on the paper-log branch; report lines in the team log.

## How we know it worked
After several weeks: our Brier score below the market's on the same brackets, prices moving toward our side after entry, and positive paper profit. If our Brier is worse than the market's, there is no edge.

## Improvement notes
- 2026-12-18: Workflow created at the owner's request. NO REAL ORDERS. Kalshi settles on the station named in each market's rules, via The Weather Company. Chicago settles on Midway (CLIMDW) and Houston on Hobby (CLIHOU), not our O'Hare/Bush stations: those are logged, never bet. Fee formula assumed ceil(0.07 x P x (1-P)) per contract; check Kalshi's current fee schedule.
- 2026-12-18: Added Chicago Midway (KMDW) and Houston Hobby (KHOU), the stations Kalshi settles Chicago and Houston on (23 cities).
- 2026-12-24: The 07:45 UTC timer was late or skipped every day since launch, so no low was ever bet before its 3 AM cutoff. The snapshot now starts when the forecast run finishes. Bets are therefore priced earlier (about 12:20 AM Denver, not morning): don't pool results from before and after this change. Log fetch/save moved to .github/scripts/ (a failed push used to be reported as saved without the new rows). Entry, fee and settlement rules unchanged.
- 2026-12-24: New highs odds test (shadow_odds.py): unrounded forecast + actual miss shape, logged as shadow_p on every high bracket and scored next to the current odds and the market. Never used for bets or forecasts. Rule fixed at launch. 'Price moved our way' now compares snapshots before the cutoff; it used the last price after the result was known, which only repeated wins and losses.
- 2026-12-25: Owner asked for a notification whenever there is a fresh suggestion: added notify_picks.py as the last step. Forecasts, odds and betting rules unchanged.
