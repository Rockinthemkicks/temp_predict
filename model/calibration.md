# Bracket probability calibration (2026-12-27)

Walk-forward replay: every day is predicted using only results known by the night before.
Brackets are every 2F range (both even and odd starts). A calibrated model's 'happened' column matches its 'predicted' column.

## Highs

Chosen: **shape of past misses (fat tails), one spread for all cities** — fitted on 671 city-days over 32 days; average spread 2.45F, average lean +0.48F (actual minus forecast).

| Model | Log score (lower is better) | 2F bracket Brier |
|---|---|---|
| bell curve, one spread for all cities | 2.292 | 0.0604 |
| bell curve, spread per city | 2.312 | 0.0606 |
| shape of past misses (fat tails), one spread for all cities (chosen) | 2.257 | 0.0601 |
| shape of past misses (fat tails), spread per city | 2.248 | 0.0602 |

Replayed 531 city-days.

| Predicted | Brackets | Avg predicted | Happened |
|---|---|---|---|
| 0-10% | 4229 | 3% | 3% |
| 10-20% | 1349 | 14% | 14% |
| 20-30% | 693 | 24% | 23% |
| 30-40% | 1513 | 35% | 37% |
| 40-50% | 40 | 40% | 42% |

| Range | Probability it held (whole degrees) | Actually held |
|---|---|---|
| Central 50% | 67% | 70% |
| Central 80% | 84% | 86% |
| Central 90% | 92% | 92% |

Most likely 2F bracket each day: predicted 39% on average, happened 42%.

## Lows

Chosen: **shape of past misses (fat tails), one spread for all cities** — fitted on 579 city-days over 30 days; average spread 2.98F, average lean -0.26F (actual minus forecast).

| Model | Log score (lower is better) | 2F bracket Brier |
|---|---|---|
| bell curve, one spread for all cities | 2.552 | 0.0656 |
| bell curve, spread per city | 2.539 | 0.0655 |
| shape of past misses (fat tails), one spread for all cities (chosen) | 2.466 | 0.0638 |
| shape of past misses (fat tails), spread per city | 2.472 | 0.0639 |

Replayed 458 city-days.

| Predicted | Brackets | Avg predicted | Happened |
|---|---|---|---|
| 0-10% | 5464 | 3% | 2% |
| 10-20% | 1366 | 16% | 15% |
| 20-30% | 985 | 25% | 28% |
| 30-40% | 875 | 32% | 34% |

| Range | Probability it held (whole degrees) | Actually held |
|---|---|---|
| Central 50% | 58% | 60% |
| Central 80% | 86% | 88% |
| Central 90% | 93% | 91% |

Most likely 2F bracket each day: predicted 33% on average, happened 36%.

