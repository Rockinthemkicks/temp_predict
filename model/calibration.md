# Bracket probability calibration (2026-12-28)

Walk-forward replay: every day is predicted using only results known by the night before.
Brackets are every 2F range (both even and odd starts). A calibrated model's 'happened' column matches its 'predicted' column.

## Highs

Chosen: **shape of past misses (fat tails), one spread for all cities** — fitted on 694 city-days over 33 days; average spread 2.42F, average lean +0.50F (actual minus forecast).

| Model | Log score (lower is better) | 2F bracket Brier |
|---|---|---|
| bell curve, one spread for all cities | 2.278 | 0.0603 |
| bell curve, spread per city | 2.298 | 0.0604 |
| shape of past misses (fat tails), one spread for all cities (chosen) | 2.243 | 0.0599 |
| shape of past misses (fat tails), spread per city | 2.236 | 0.0601 |

Replayed 554 city-days.

| Predicted | Brackets | Avg predicted | Happened |
|---|---|---|---|
| 0-10% | 4436 | 3% | 3% |
| 10-20% | 1395 | 14% | 14% |
| 20-30% | 716 | 24% | 23% |
| 30-40% | 1582 | 35% | 38% |
| 40-50% | 40 | 40% | 42% |

| Range | Probability it held (whole degrees) | Actually held |
|---|---|---|
| Central 50% | 67% | 71% |
| Central 80% | 84% | 86% |
| Central 90% | 92% | 92% |

Most likely 2F bracket each day: predicted 39% on average, happened 42%.

## Lows

Chosen: **shape of past misses (fat tails), one spread for all cities** — fitted on 602 city-days over 31 days; average spread 2.98F, average lean -0.25F (actual minus forecast).

| Model | Log score (lower is better) | 2F bracket Brier |
|---|---|---|
| bell curve, one spread for all cities | 2.548 | 0.0658 |
| bell curve, spread per city | 2.534 | 0.0657 |
| shape of past misses (fat tails), one spread for all cities (chosen) | 2.469 | 0.0640 |
| shape of past misses (fat tails), spread per city | 2.474 | 0.0641 |

Replayed 481 city-days.

| Predicted | Brackets | Avg predicted | Happened |
|---|---|---|---|
| 0-10% | 5827 | 3% | 2% |
| 10-20% | 1455 | 16% | 15% |
| 20-30% | 1053 | 25% | 27% |
| 30-40% | 879 | 32% | 34% |

| Range | Probability it held (whole degrees) | Actually held |
|---|---|---|
| Central 50% | 58% | 59% |
| Central 80% | 86% | 87% |
| Central 90% | 93% | 92% |

Most likely 2F bracket each day: predicted 33% on average, happened 37%.

