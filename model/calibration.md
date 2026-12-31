# Bracket probability calibration (2026-12-31)

Walk-forward replay: every day is predicted using only results known by the night before.
Brackets are every 2F range (both even and odd starts). A calibrated model's 'happened' column matches its 'predicted' column.

## Highs

Chosen: **shape of past misses (fat tails), one spread for all cities** — fitted on 763 city-days over 36 days; average spread 2.41F, average lean +0.44F (actual minus forecast).

| Model | Log score (lower is better) | 2F bracket Brier |
|---|---|---|
| bell curve, one spread for all cities | 2.275 | 0.0605 |
| bell curve, spread per city | 2.294 | 0.0606 |
| shape of past misses (fat tails), one spread for all cities (chosen) | 2.242 | 0.0601 |
| shape of past misses (fat tails), spread per city | 2.235 | 0.0602 |

Replayed 623 city-days.

| Predicted | Brackets | Avg predicted | Happened |
|---|---|---|---|
| 0-10% | 5126 | 3% | 3% |
| 10-20% | 1556 | 14% | 14% |
| 20-30% | 831 | 24% | 22% |
| 30-40% | 1789 | 35% | 38% |
| 40-50% | 40 | 40% | 42% |

| Range | Probability it held (whole degrees) | Actually held |
|---|---|---|
| Central 50% | 67% | 71% |
| Central 80% | 84% | 86% |
| Central 90% | 92% | 92% |

Most likely 2F bracket each day: predicted 39% on average, happened 42%.

## Lows

Chosen: **shape of past misses (fat tails), one spread for all cities** — fitted on 671 city-days over 34 days; average spread 2.90F, average lean -0.16F (actual minus forecast).

| Model | Log score (lower is better) | 2F bracket Brier |
|---|---|---|
| bell curve, one spread for all cities | 2.515 | 0.0654 |
| bell curve, spread per city | 2.495 | 0.0653 |
| shape of past misses (fat tails), one spread for all cities (chosen) | 2.443 | 0.0638 |
| shape of past misses (fat tails), spread per city | 2.430 | 0.0639 |

Replayed 550 city-days.

| Predicted | Brackets | Avg predicted | Happened |
|---|---|---|---|
| 0-10% | 6863 | 3% | 2% |
| 10-20% | 1753 | 15% | 14% |
| 20-30% | 1230 | 25% | 27% |
| 30-40% | 1018 | 32% | 34% |

| Range | Probability it held (whole degrees) | Actually held |
|---|---|---|
| Central 50% | 61% | 64% |
| Central 80% | 85% | 87% |
| Central 90% | 92% | 93% |

Most likely 2F bracket each day: predicted 33% on average, happened 37%.

