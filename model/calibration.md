# Bracket probability calibration (2026-12-25)

Walk-forward replay: every day is predicted using only results known by the night before.
Brackets are every 2F range (both even and odd starts). A calibrated model's 'happened' column matches its 'predicted' column.

## Highs

Chosen: **shape of past misses (fat tails), spread per city** — fitted on 625 city-days over 30 days; average spread 2.31F, average lean +0.41F (actual minus forecast).

| Model | Log score (lower is better) | 2F bracket Brier |
|---|---|---|
| bell curve, one spread for all cities | 2.253 | 0.0605 |
| bell curve, spread per city | 2.273 | 0.0607 |
| shape of past misses (fat tails), one spread for all cities | 2.233 | 0.0602 |
| shape of past misses (fat tails), spread per city (chosen) | 2.227 | 0.0604 |

Replayed 485 city-days.

| Predicted | Brackets | Avg predicted | Happened |
|---|---|---|---|
| 0-10% | 3958 | 3% | 3% |
| 10-20% | 1102 | 15% | 14% |
| 20-30% | 749 | 25% | 26% |
| 30-40% | 1041 | 35% | 37% |
| 40-50% | 273 | 42% | 40% |

| Range | Probability it held (whole degrees) | Actually held |
|---|---|---|
| Central 50% | 66% | 70% |
| Central 80% | 85% | 86% |
| Central 90% | 93% | 93% |

Most likely 2F bracket each day: predicted 39% on average, happened 42%.

## Lows

Chosen: **shape of past misses (fat tails), one spread for all cities** — fitted on 534 city-days over 28 days; average spread 2.96F, average lean -0.31F (actual minus forecast).

| Model | Log score (lower is better) | 2F bracket Brier |
|---|---|---|
| bell curve, one spread for all cities | 2.551 | 0.0657 |
| bell curve, spread per city | 2.538 | 0.0656 |
| shape of past misses (fat tails), one spread for all cities (chosen) | 2.460 | 0.0637 |
| shape of past misses (fat tails), spread per city | 2.469 | 0.0638 |

Replayed 413 city-days.

| Predicted | Brackets | Avg predicted | Happened |
|---|---|---|---|
| 0-10% | 4869 | 3% | 2% |
| 10-20% | 1279 | 15% | 14% |
| 20-30% | 917 | 25% | 28% |
| 30-40% | 743 | 32% | 34% |

| Range | Probability it held (whole degrees) | Actually held |
|---|---|---|
| Central 50% | 58% | 61% |
| Central 80% | 86% | 87% |
| Central 90% | 93% | 92% |

Most likely 2F bracket each day: predicted 33% on average, happened 36%.

