# Bracket probability calibration (2026-12-20)

Walk-forward replay: every day is predicted using only results known by the night before.
Brackets are every 2F range (both even and odd starts). A calibrated model's 'happened' column matches its 'predicted' column.

## Highs

Chosen: **bell curve, one spread for all cities** — fitted on 510 city-days over 25 days; average spread 2.24F, average lean +0.36F (actual minus forecast).

| Model | Log score (lower is better) | 2F bracket Brier |
|---|---|---|
| bell curve, one spread for all cities (chosen) | 2.241 | 0.0607 |
| bell curve, spread per city | 2.270 | 0.0609 |
| shape of past misses (fat tails), one spread for all cities | 2.231 | 0.0603 |
| shape of past misses (fat tails), spread per city | 2.232 | 0.0605 |

Replayed 370 city-days.

| Predicted | Brackets | Avg predicted | Happened |
|---|---|---|---|
| 0-10% | 2200 | 4% | 4% |
| 10-20% | 740 | 14% | 11% |
| 20-30% | 740 | 24% | 19% |
| 30-40% | 1110 | 34% | 39% |

| Range | Probability it held (whole degrees) | Actually held |
|---|---|---|
| Central 50% | 65% | 70% |
| Central 80% | 85% | 85% |
| Central 90% | 94% | 91% |

Most likely 2F bracket each day: predicted 36% on average, happened 47%.

## Lows

Chosen: **shape of past misses (fat tails), one spread for all cities** — fitted on 419 city-days over 23 days; average spread 2.86F, average lean -0.42F (actual minus forecast).

| Model | Log score (lower is better) | 2F bracket Brier |
|---|---|---|
| bell curve, one spread for all cities | 2.538 | 0.0653 |
| bell curve, spread per city | 2.520 | 0.0651 |
| shape of past misses (fat tails), one spread for all cities (chosen) | 2.392 | 0.0625 |
| shape of past misses (fat tails), spread per city | 2.401 | 0.0625 |

Replayed 298 city-days.

| Predicted | Brackets | Avg predicted | Happened |
|---|---|---|---|
| 0-10% | 3493 | 3% | 2% |
| 10-20% | 867 | 15% | 13% |
| 20-30% | 728 | 25% | 27% |
| 30-40% | 512 | 32% | 38% |

| Range | Probability it held (whole degrees) | Actually held |
|---|---|---|
| Central 50% | 57% | 63% |
| Central 80% | 86% | 89% |
| Central 90% | 93% | 92% |

Most likely 2F bracket each day: predicted 33% on average, happened 40%.

