# Bracket probability calibration (2026-12-26)

Walk-forward replay: every day is predicted using only results known by the night before.
Brackets are every 2F range (both even and odd starts). A calibrated model's 'happened' column matches its 'predicted' column.

## Highs

Chosen: **shape of past misses (fat tails), spread per city** — fitted on 648 city-days over 31 days; average spread 2.35F, average lean +0.42F (actual minus forecast).

| Model | Log score (lower is better) | 2F bracket Brier |
|---|---|---|
| bell curve, one spread for all cities | 2.255 | 0.0604 |
| bell curve, spread per city | 2.274 | 0.0605 |
| shape of past misses (fat tails), one spread for all cities | 2.236 | 0.0600 |
| shape of past misses (fat tails), spread per city (chosen) | 2.226 | 0.0602 |

Replayed 508 city-days.

| Predicted | Brackets | Avg predicted | Happened |
|---|---|---|---|
| 0-10% | 4145 | 3% | 3% |
| 10-20% | 1156 | 15% | 14% |
| 20-30% | 781 | 25% | 26% |
| 30-40% | 1094 | 35% | 37% |
| 40-50% | 284 | 42% | 39% |

| Range | Probability it held (whole degrees) | Actually held |
|---|---|---|
| Central 50% | 66% | 70% |
| Central 80% | 85% | 86% |
| Central 90% | 93% | 93% |

Most likely 2F bracket each day: predicted 39% on average, happened 42%.

## Lows

Chosen: **shape of past misses (fat tails), one spread for all cities** — fitted on 556 city-days over 29 days; average spread 2.98F, average lean -0.26F (actual minus forecast).

| Model | Log score (lower is better) | 2F bracket Brier |
|---|---|---|
| bell curve, one spread for all cities | 2.555 | 0.0656 |
| bell curve, spread per city | 2.540 | 0.0654 |
| shape of past misses (fat tails), one spread for all cities (chosen) | 2.465 | 0.0636 |
| shape of past misses (fat tails), spread per city | 2.467 | 0.0637 |

Replayed 435 city-days.

| Predicted | Brackets | Avg predicted | Happened |
|---|---|---|---|
| 0-10% | 5155 | 3% | 2% |
| 10-20% | 1345 | 15% | 14% |
| 20-30% | 961 | 25% | 28% |
| 30-40% | 787 | 32% | 34% |

| Range | Probability it held (whole degrees) | Actually held |
|---|---|---|
| Central 50% | 58% | 60% |
| Central 80% | 86% | 88% |
| Central 90% | 93% | 91% |

Most likely 2F bracket each day: predicted 33% on average, happened 36%.

