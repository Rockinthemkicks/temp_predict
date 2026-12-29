# Bracket probability calibration (2026-12-29)

Walk-forward replay: every day is predicted using only results known by the night before.
Brackets are every 2F range (both even and odd starts). A calibrated model's 'happened' column matches its 'predicted' column.

## Highs

Chosen: **shape of past misses (fat tails), one spread for all cities** — fitted on 717 city-days over 34 days; average spread 2.42F, average lean +0.49F (actual minus forecast).

| Model | Log score (lower is better) | 2F bracket Brier |
|---|---|---|
| bell curve, one spread for all cities | 2.278 | 0.0604 |
| bell curve, spread per city | 2.296 | 0.0605 |
| shape of past misses (fat tails), one spread for all cities (chosen) | 2.246 | 0.0601 |
| shape of past misses (fat tails), spread per city | 2.238 | 0.0602 |

Replayed 577 city-days.

| Predicted | Brackets | Avg predicted | Happened |
|---|---|---|---|
| 0-10% | 4666 | 3% | 3% |
| 10-20% | 1464 | 14% | 14% |
| 20-30% | 739 | 24% | 23% |
| 30-40% | 1651 | 35% | 37% |
| 40-50% | 40 | 40% | 42% |

| Range | Probability it held (whole degrees) | Actually held |
|---|---|---|
| Central 50% | 67% | 70% |
| Central 80% | 84% | 86% |
| Central 90% | 92% | 92% |

Most likely 2F bracket each day: predicted 39% on average, happened 42%.

## Lows

Chosen: **shape of past misses (fat tails), one spread for all cities** — fitted on 625 city-days over 32 days; average spread 2.95F, average lean -0.28F (actual minus forecast).

| Model | Log score (lower is better) | 2F bracket Brier |
|---|---|---|
| bell curve, one spread for all cities | 2.535 | 0.0656 |
| bell curve, spread per city | 2.522 | 0.0656 |
| shape of past misses (fat tails), one spread for all cities (chosen) | 2.458 | 0.0639 |
| shape of past misses (fat tails), spread per city | 2.463 | 0.0640 |

Replayed 504 city-days.

| Predicted | Brackets | Avg predicted | Happened |
|---|---|---|---|
| 0-10% | 6126 | 3% | 2% |
| 10-20% | 1524 | 16% | 15% |
| 20-30% | 1099 | 25% | 27% |
| 30-40% | 925 | 32% | 34% |

| Range | Probability it held (whole degrees) | Actually held |
|---|---|---|
| Central 50% | 58% | 60% |
| Central 80% | 86% | 87% |
| Central 90% | 93% | 92% |

Most likely 2F bracket each day: predicted 33% on average, happened 37%.

