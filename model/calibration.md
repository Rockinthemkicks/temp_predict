# Bracket probability calibration (2026-12-22)

Walk-forward replay: every day is predicted using only results known by the night before.
Brackets are every 2F range (both even and odd starts). A calibrated model's 'happened' column matches its 'predicted' column.

## Highs

Chosen: **bell curve, one spread for all cities** — fitted on 556 city-days over 27 days; average spread 2.21F, average lean +0.34F (actual minus forecast).

| Model | Log score (lower is better) | 2F bracket Brier |
|---|---|---|
| bell curve, one spread for all cities (chosen) | 2.222 | 0.0605 |
| bell curve, spread per city | 2.249 | 0.0608 |
| shape of past misses (fat tails), one spread for all cities | 2.214 | 0.0602 |
| shape of past misses (fat tails), spread per city | 2.216 | 0.0604 |

Replayed 416 city-days.

| Predicted | Brackets | Avg predicted | Happened |
|---|---|---|---|
| 0-10% | 2476 | 4% | 3% |
| 10-20% | 832 | 14% | 11% |
| 20-30% | 832 | 24% | 19% |
| 30-40% | 1248 | 34% | 39% |

| Range | Probability it held (whole degrees) | Actually held |
|---|---|---|
| Central 50% | 65% | 70% |
| Central 80% | 86% | 87% |
| Central 90% | 93% | 92% |

Most likely 2F bracket each day: predicted 36% on average, happened 46%.

## Lows

Chosen: **shape of past misses (fat tails), one spread for all cities** — fitted on 465 city-days over 25 days; average spread 2.82F, average lean -0.49F (actual minus forecast).

| Model | Log score (lower is better) | 2F bracket Brier |
|---|---|---|
| bell curve, one spread for all cities | 2.513 | 0.0653 |
| bell curve, spread per city | 2.499 | 0.0652 |
| shape of past misses (fat tails), one spread for all cities (chosen) | 2.395 | 0.0629 |
| shape of past misses (fat tails), spread per city | 2.406 | 0.0630 |

Replayed 344 city-days.

| Predicted | Brackets | Avg predicted | Happened |
|---|---|---|---|
| 0-10% | 3977 | 3% | 2% |
| 10-20% | 1072 | 15% | 14% |
| 20-30% | 779 | 25% | 30% |
| 30-40% | 605 | 32% | 35% |

| Range | Probability it held (whole degrees) | Actually held |
|---|---|---|
| Central 50% | 58% | 64% |
| Central 80% | 86% | 89% |
| Central 90% | 92% | 92% |

Most likely 2F bracket each day: predicted 33% on average, happened 39%.

