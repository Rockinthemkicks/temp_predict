# Bracket probability calibration (2026-12-18)

Walk-forward replay: every day is predicted using only results known by the night before.
Brackets are every 2F range (both even and odd starts). A calibrated model's 'happened' column matches its 'predicted' column.

## Highs

Chosen: **bell curve, one spread for all cities** — fitted on 489 city-days over 24 days; average spread 2.25F, average lean +0.34F (actual minus forecast).

| Model | Log score (lower is better) | 2F bracket Brier |
|---|---|---|
| bell curve, one spread for all cities (chosen) | 2.245 | 0.0606 |
| bell curve, spread per city | 2.273 | 0.0608 |
| shape of past misses (fat tails), one spread for all cities | 2.233 | 0.0603 |
| shape of past misses (fat tails), spread per city | 2.234 | 0.0604 |

Replayed 349 city-days.

| Predicted | Brackets | Avg predicted | Happened |
|---|---|---|---|
| 0-10% | 2074 | 3% | 3% |
| 10-20% | 698 | 14% | 11% |
| 20-30% | 698 | 24% | 19% |
| 30-40% | 1047 | 34% | 39% |

| Range | Probability it held (whole degrees) | Actually held |
|---|---|---|
| Central 50% | 65% | 70% |
| Central 80% | 85% | 86% |
| Central 90% | 94% | 91% |

Most likely 2F bracket each day: predicted 36% on average, happened 47%.

## Lows

Chosen: **shape of past misses (fat tails), one spread for all cities** — fitted on 398 city-days over 22 days; average spread 2.91F, average lean -0.45F (actual minus forecast).

| Model | Log score (lower is better) | 2F bracket Brier |
|---|---|---|
| bell curve, one spread for all cities | 2.566 | 0.0658 |
| bell curve, spread per city | 2.552 | 0.0657 |
| shape of past misses (fat tails), one spread for all cities (chosen) | 2.420 | 0.0631 |
| shape of past misses (fat tails), spread per city | 2.434 | 0.0632 |

Replayed 277 city-days.

| Predicted | Brackets | Avg predicted | Happened |
|---|---|---|---|
| 0-10% | 3242 | 3% | 2% |
| 10-20% | 843 | 16% | 13% |
| 20-30% | 645 | 25% | 30% |
| 30-40% | 471 | 32% | 34% |

| Range | Probability it held (whole degrees) | Actually held |
|---|---|---|
| Central 50% | 58% | 62% |
| Central 80% | 86% | 88% |
| Central 90% | 93% | 92% |

Most likely 2F bracket each day: predicted 32% on average, happened 38%.

