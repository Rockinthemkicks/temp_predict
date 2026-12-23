# Bracket probability calibration (2026-12-23)

Walk-forward replay: every day is predicted using only results known by the night before.
Brackets are every 2F range (both even and odd starts). A calibrated model's 'happened' column matches its 'predicted' column.

## Highs

Chosen: **bell curve, one spread for all cities** — fitted on 579 city-days over 28 days; average spread 2.19F, average lean +0.36F (actual minus forecast).

| Model | Log score (lower is better) | 2F bracket Brier |
|---|---|---|
| bell curve, one spread for all cities (chosen) | 2.208 | 0.0604 |
| bell curve, spread per city | 2.233 | 0.0606 |
| shape of past misses (fat tails), one spread for all cities | 2.200 | 0.0600 |
| shape of past misses (fat tails), spread per city | 2.202 | 0.0602 |

Replayed 439 city-days.

| Predicted | Brackets | Avg predicted | Happened |
|---|---|---|---|
| 0-10% | 2614 | 4% | 3% |
| 10-20% | 878 | 14% | 11% |
| 20-30% | 878 | 24% | 20% |
| 30-40% | 1317 | 34% | 39% |

| Range | Probability it held (whole degrees) | Actually held |
|---|---|---|
| Central 50% | 65% | 71% |
| Central 80% | 85% | 87% |
| Central 90% | 93% | 92% |

Most likely 2F bracket each day: predicted 36% on average, happened 45%.

## Lows

Chosen: **shape of past misses (fat tails), one spread for all cities** — fitted on 488 city-days over 26 days; average spread 2.84F, average lean -0.43F (actual minus forecast).

| Model | Log score (lower is better) | 2F bracket Brier |
|---|---|---|
| bell curve, one spread for all cities | 2.519 | 0.0654 |
| bell curve, spread per city | 2.506 | 0.0653 |
| shape of past misses (fat tails), one spread for all cities (chosen) | 2.413 | 0.0632 |
| shape of past misses (fat tails), spread per city | 2.424 | 0.0633 |

Replayed 367 city-days.

| Predicted | Brackets | Avg predicted | Happened |
|---|---|---|---|
| 0-10% | 4274 | 3% | 2% |
| 10-20% | 1141 | 15% | 14% |
| 20-30% | 804 | 25% | 29% |
| 30-40% | 672 | 32% | 35% |

| Range | Probability it held (whole degrees) | Actually held |
|---|---|---|
| Central 50% | 58% | 63% |
| Central 80% | 86% | 89% |
| Central 90% | 93% | 92% |

Most likely 2F bracket each day: predicted 33% on average, happened 37%.

