# Bracket probability calibration (2026-12-30)

Walk-forward replay: every day is predicted using only results known by the night before.
Brackets are every 2F range (both even and odd starts). A calibrated model's 'happened' column matches its 'predicted' column.

## Highs

Chosen: **shape of past misses (fat tails), one spread for all cities** — fitted on 740 city-days over 35 days; average spread 2.43F, average lean +0.46F (actual minus forecast).

| Model | Log score (lower is better) | 2F bracket Brier |
|---|---|---|
| bell curve, one spread for all cities | 2.284 | 0.0606 |
| bell curve, spread per city | 2.302 | 0.0607 |
| shape of past misses (fat tails), one spread for all cities (chosen) | 2.252 | 0.0603 |
| shape of past misses (fat tails), spread per city | 2.244 | 0.0604 |

Replayed 600 city-days.

| Predicted | Brackets | Avg predicted | Happened |
|---|---|---|---|
| 0-10% | 4896 | 3% | 3% |
| 10-20% | 1510 | 14% | 14% |
| 20-30% | 785 | 24% | 22% |
| 30-40% | 1720 | 35% | 37% |
| 40-50% | 40 | 40% | 42% |

| Range | Probability it held (whole degrees) | Actually held |
|---|---|---|
| Central 50% | 67% | 70% |
| Central 80% | 84% | 86% |
| Central 90% | 92% | 92% |

Most likely 2F bracket each day: predicted 39% on average, happened 42%.

## Lows

Chosen: **shape of past misses (fat tails), one spread for all cities** — fitted on 648 city-days over 33 days; average spread 2.92F, average lean -0.22F (actual minus forecast).

| Model | Log score (lower is better) | 2F bracket Brier |
|---|---|---|
| bell curve, one spread for all cities | 2.527 | 0.0654 |
| bell curve, spread per city | 2.507 | 0.0653 |
| shape of past misses (fat tails), one spread for all cities (chosen) | 2.449 | 0.0637 |
| shape of past misses (fat tails), spread per city | 2.437 | 0.0638 |

Replayed 527 city-days.

| Predicted | Brackets | Avg predicted | Happened |
|---|---|---|---|
| 0-10% | 6807 | 3% | 2% |
| 10-20% | 1533 | 15% | 15% |
| 20-30% | 1164 | 25% | 27% |
| 30-40% | 992 | 32% | 34% |

| Range | Probability it held (whole degrees) | Actually held |
|---|---|---|
| Central 50% | 59% | 61% |
| Central 80% | 86% | 88% |
| Central 90% | 92% | 92% |

Most likely 2F bracket each day: predicted 33% on average, happened 37%.

