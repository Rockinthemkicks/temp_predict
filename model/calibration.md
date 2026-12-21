# Bracket probability calibration (2026-12-21)

Walk-forward replay: every day is predicted using only results known by the night before.
Brackets are every 2F range (both even and odd starts). A calibrated model's 'happened' column matches its 'predicted' column.

## Highs

Chosen: **bell curve, one spread for all cities** — fitted on 533 city-days over 26 days; average spread 2.21F, average lean +0.37F (actual minus forecast).

| Model | Log score (lower is better) | 2F bracket Brier |
|---|---|---|
| bell curve, one spread for all cities (chosen) | 2.223 | 0.0604 |
| bell curve, spread per city | 2.249 | 0.0606 |
| shape of past misses (fat tails), one spread for all cities | 2.212 | 0.0600 |
| shape of past misses (fat tails), spread per city | 2.212 | 0.0601 |

Replayed 393 city-days.

| Predicted | Brackets | Avg predicted | Happened |
|---|---|---|---|
| 0-10% | 2338 | 4% | 3% |
| 10-20% | 786 | 14% | 11% |
| 20-30% | 786 | 24% | 19% |
| 30-40% | 1179 | 34% | 39% |

| Range | Probability it held (whole degrees) | Actually held |
|---|---|---|
| Central 50% | 65% | 71% |
| Central 80% | 85% | 86% |
| Central 90% | 94% | 92% |

Most likely 2F bracket each day: predicted 36% on average, happened 47%.

## Lows

Chosen: **shape of past misses (fat tails), one spread for all cities** — fitted on 442 city-days over 24 days; average spread 2.83F, average lean -0.48F (actual minus forecast).

| Model | Log score (lower is better) | 2F bracket Brier |
|---|---|---|
| bell curve, one spread for all cities | 2.515 | 0.0652 |
| bell curve, spread per city | 2.498 | 0.0650 |
| shape of past misses (fat tails), one spread for all cities (chosen) | 2.384 | 0.0627 |
| shape of past misses (fat tails), spread per city | 2.392 | 0.0627 |

Replayed 321 city-days.

| Predicted | Brackets | Avg predicted | Happened |
|---|---|---|---|
| 0-10% | 3742 | 3% | 2% |
| 10-20% | 983 | 15% | 14% |
| 20-30% | 773 | 25% | 29% |
| 30-40% | 539 | 32% | 36% |

| Range | Probability it held (whole degrees) | Actually held |
|---|---|---|
| Central 50% | 58% | 64% |
| Central 80% | 86% | 89% |
| Central 90% | 93% | 93% |

Most likely 2F bracket each day: predicted 33% on average, happened 39%.

