# Bracket probability calibration (2026-12-24)

Walk-forward replay: every day is predicted using only results known by the night before.
Brackets are every 2F range (both even and odd starts). A calibrated model's 'happened' column matches its 'predicted' column.

## Highs

Chosen: **bell curve, one spread for all cities** — fitted on 602 city-days over 29 days; average spread 2.17F, average lean +0.33F (actual minus forecast).

| Model | Log score (lower is better) | 2F bracket Brier |
|---|---|---|
| bell curve, one spread for all cities (chosen) | 2.202 | 0.0603 |
| bell curve, spread per city | 2.224 | 0.0605 |
| shape of past misses (fat tails), one spread for all cities | 2.195 | 0.0600 |
| shape of past misses (fat tails), spread per city | 2.196 | 0.0602 |

Replayed 462 city-days.

| Predicted | Brackets | Avg predicted | Happened |
|---|---|---|---|
| 0-10% | 2752 | 4% | 3% |
| 10-20% | 924 | 14% | 11% |
| 20-30% | 924 | 24% | 21% |
| 30-40% | 1386 | 34% | 39% |

| Range | Probability it held (whole degrees) | Actually held |
|---|---|---|
| Central 50% | 65% | 71% |
| Central 80% | 85% | 88% |
| Central 90% | 93% | 93% |

Most likely 2F bracket each day: predicted 36% on average, happened 44%.

## Lows

Chosen: **shape of past misses (fat tails), one spread for all cities** — fitted on 511 city-days over 27 days; average spread 2.92F, average lean -0.33F (actual minus forecast).

| Model | Log score (lower is better) | 2F bracket Brier |
|---|---|---|
| bell curve, one spread for all cities | 2.537 | 0.0654 |
| bell curve, spread per city | 2.527 | 0.0654 |
| shape of past misses (fat tails), one spread for all cities (chosen) | 2.437 | 0.0633 |
| shape of past misses (fat tails), spread per city | 2.452 | 0.0635 |

Replayed 390 city-days.

| Predicted | Brackets | Avg predicted | Happened |
|---|---|---|---|
| 0-10% | 4557 | 3% | 2% |
| 10-20% | 1162 | 16% | 15% |
| 20-30% | 849 | 25% | 28% |
| 30-40% | 739 | 32% | 34% |

| Range | Probability it held (whole degrees) | Actually held |
|---|---|---|
| Central 50% | 58% | 61% |
| Central 80% | 86% | 88% |
| Central 90% | 93% | 92% |

Most likely 2F bracket each day: predicted 33% on average, happened 37%.

