
## 2026-12-05
Changed: precip

- Highs: current mix Blend 1, GFS MOS 1, Raw MOS 0.25 still best (1.53F average miss, 220 city-days; best alternative 1.51F on held-out days).
- Lows: current mix Blend 1 still best (2.05F average miss, 139 city-days; best alternative 2.04F on held-out days).
- Precip chance (Brier score, lower is better): switched to Blend 0.5, Open-Meteo 2 -- held-out 0.053 vs 0.055 now.
- Precip amount (average miss): current Blend 1, GFS MOS 0.25, Open-Meteo 0.25 still best (0.063"; alternative 0.069" held out; 133 city-days, 36 wet).
- City corrections for highs: off (replay: 1.59F with vs 1.58F without).
- City corrections for lows: off (replay: 2.46F with vs 2.41F without).
- Live highs: 0 graded days of hourly updates so far; learning starts at 5.
- Live lows: 0 graded days of hourly updates so far; learning starts at 5.

## 2026-12-06
No changes.

- Highs: current mix GFS MOS 1, Blend 1, Raw MOS 0.25 still best (1.53F average miss, 220 city-days; best alternative 1.51F on held-out days).
- Lows: current mix Blend 1 still best (2.05F average miss, 139 city-days; best alternative 2.04F on held-out days).
- Precip chance (Brier score, lower is better): current Blend 0.5, Open-Meteo 2 still best (0.053; alternative 0.053 held out; 133 city-days, 36 wet).
- Precip amount (average miss): current GFS MOS 0.25, Blend 1, Open-Meteo 0.25 still best (0.063"; alternative 0.069" held out; 133 city-days, 36 wet).
- City corrections for highs: off (replay: 1.59F with vs 1.58F without).
- City corrections for lows: off (replay: 2.46F with vs 2.41F without).
- Live highs: 0 graded days of hourly updates so far; learning starts at 5.
- Live lows: 0 graded days of hourly updates so far; learning starts at 5.

## 2026-12-07
Changed: precip, temp

- Highs: switched mix to Blend 1, GFS MOS 0.5, Raw MOS 0.1 -- held-out miss 1.50F vs 1.56F now (240 city-days).
- Lows: current mix Blend 1 still best (2.13F average miss, 149 city-days; best alternative 2.13F on held-out days).
- Precip chance (Brier score, lower is better): current Blend 0.5, Open-Meteo 2 still best (0.054; alternative 0.055 held out; 152 city-days, 44 wet).
- Precip amount (average miss): switched to Blend 0.5, GFS MOS 0.5 -- held-out 0.067" vs 0.069" now.
- City corrections for highs: off (replay: 1.52F with vs 1.51F without).
- City corrections for lows: off (replay: 2.55F with vs 2.51F without).
- Live highs: 1 graded days of hourly updates so far; learning starts at 5.
- Live lows: 1 graded days of hourly updates so far; learning starts at 5.

## 2026-12-08
Changed: temp

- Highs: current mix GFS MOS 0.5, Blend 1, Raw MOS 0.1 still best (1.53F average miss, 260 city-days; best alternative 1.55F on held-out days).
- Lows: switched mix to Blend 1, GFS MOS 0.25 -- held-out miss 2.38F vs 2.43F now (169 city-days).
- Precip chance (Brier score, lower is better): current Blend 0.5, Open-Meteo 2 still best (0.065; alternative 0.066 held out; 171 city-days, 57 wet).
- Precip amount (average miss): current GFS MOS 0.5, Blend 0.5 still best (0.071"; alternative 0.075" held out; 171 city-days, 57 wet).
- City corrections for highs: off (replay: 1.55F with vs 1.54F without).
- City corrections for lows: off (replay: 2.83F with vs 2.82F without).
- Live highs: 2 graded days of hourly updates so far; learning starts at 5.
- Live lows: 2 graded days of hourly updates so far; learning starts at 5.

## 2026-12-08 (afternoon, added by Claude at the owner's request)
Changed: late_low

- Evening cold-front lows: ON -- held-out miss 1.88F vs 2.42F without (offset +5F; 127 city-days, 0 with tonight's low saved from the same run; the fallback uses the next day's later Blend run, so this test is slightly generous). learn.py re-checks this every morning and turns it off if it stops beating the forecast without it.

## 2026-12-09
No changes.

- Highs: current mix GFS MOS 0.5, Blend 1, Raw MOS 0.1 still best (1.59F average miss, 280 city-days; best alternative 1.70F on held-out days).
- Lows: current mix GFS MOS 0.25, Blend 1 still best (2.56F average miss, 189 city-days; best alternative 2.64F on held-out days).
- Precip chance (Brier score, lower is better): current Blend 0.5, Open-Meteo 2 still best (0.062; alternative 0.063 held out; 190 city-days, 61 wet).
- Precip amount (average miss): current GFS MOS 0.5, Blend 0.5 still best (0.067"; alternative 0.071" held out; 190 city-days, 61 wet).
- City corrections for highs: off (replay: 1.61F with vs 1.62F without).
- City corrections for lows: off (replay: 3.04F with vs 3.05F without).
- Live highs: 3 graded days of hourly updates so far; learning starts at 5.
- Live lows: 3 graded days of hourly updates so far; learning starts at 5.
- Evening cold-front lows: ON -- held-out miss 1.88F vs 2.42F without (offset +5F; 127 city-days, 0 with tonight's low saved from the same run).
- Live high likely-range width: 18-24 h left ±1.9F, 12-18 h left ±3.3F, 6-12 h left ±3.3F, 0-6 h left ±2.5F.
- Live low likely-range width: 18-24 h left ±2.0F, 12-18 h left ±2.1F, 6-12 h left ±2.1F, 0-6 h left ±1.6F.

## 2026-12-10
Changed: late_low

- Highs: current mix GFS MOS 0.5, Blend 1, Raw MOS 0.1 still best (1.60F average miss, 300 city-days; best alternative 1.66F on held-out days).
- Lows: current mix GFS MOS 0.25, Blend 1 still best (2.44F average miss, 209 city-days; best alternative 2.44F on held-out days).
- Precip chance (Brier score, lower is better): current Blend 0.5, Open-Meteo 2 still best (0.063; alternative 0.063 held out; 209 city-days, 64 wet).
- Precip amount (average miss): current GFS MOS 0.5, Blend 0.5 still best (0.062"; alternative 0.066" held out; 209 city-days, 64 wet).
- City corrections for highs: off (replay: 1.62F with vs 1.63F without).
- City corrections for lows: off (replay: 2.82F with vs 2.81F without).
- Live highs: 4 graded days of hourly updates so far; learning starts at 5.
- Live lows: 4 graded days of hourly updates so far; learning starts at 5.
- Evening cold-front lows: ON -- held-out miss 1.90F vs 2.67F without (offset +6F; 147 city-days, 0 with tonight's low saved from the same run).
- Live high likely-range width: 18-24 h left ±2.1F, 12-18 h left ±2.8F, 6-12 h left ±2.0F, 0-6 h left ±1.6F.
- Live low likely-range width: 18-24 h left ±2.0F, 12-18 h left ±1.7F, 6-12 h left ±1.5F, 0-6 h left ±1.1F.

## 2026-12-11
No changes.

- Highs: current mix GFS MOS 0.5, Blend 1, Raw MOS 0.1 still best (1.58F average miss, 321 city-days; best alternative 1.64F on held-out days).
- Lows: current mix GFS MOS 0.25, Blend 1 still best (2.36F average miss, 230 city-days; best alternative 2.36F on held-out days).
- Precip chance (Brier score, lower is better): current Blend 0.5, Open-Meteo 2 still best (0.060; alternative 0.060 held out; 228 city-days, 67 wet).
- Precip amount (average miss): current GFS MOS 0.5, Blend 0.5 still best (0.058"; alternative 0.062" held out; 228 city-days, 67 wet).
- City corrections for highs: off (replay: 1.61F with vs 1.61F without).
- City corrections for lows: off (replay: 2.71F with vs 2.66F without).
- Live highs (5 days): average miss by time left in the day: 18-24 h left 1.3F; 12-18 h left 1.3F; 6-12 h left 0.8F; 0-6 h left 0.6F. Time-of-day correction off (0.96F with vs 0.94F without).
- Live lows (5 days): average miss by time left in the day: 18-24 h left 1.8F; 12-18 h left 1.2F; 6-12 h left 1.2F; 0-6 h left 0.8F. Time-of-day correction off (1.21F with vs 1.18F without).
- Evening cold-front lows: ON -- held-out miss 1.81F vs 2.41F without (offset +6F; 188 city-days, 21 with tonight's low saved from the same run).
- Live high likely-range width: 18-24 h left ±1.8F, 12-18 h left ±2.0F, 6-12 h left ±1.6F, 0-6 h left ±1.4F.
- Live low likely-range width: 18-24 h left ±2.2F, 12-18 h left ±2.0F, 6-12 h left ±2.0F, 0-6 h left ±1.4F.

## 2026-12-12
Changed: late_low

- Highs: current mix GFS MOS 0.5, Blend 1, Raw MOS 0.1 still best (1.59F average miss, 342 city-days; best alternative 1.63F on held-out days).
- Lows: current mix GFS MOS 0.25, Blend 1 still best (2.35F average miss, 251 city-days; best alternative 2.39F on held-out days).
- Precip chance (Brier score, lower is better): current Blend 0.5, Open-Meteo 2 still best (0.058; alternative 0.059 held out; 239 city-days, 67 wet).
- Precip amount (average miss): current GFS MOS 0.5, Blend 0.5 still best (0.056"; alternative 0.059" held out; 239 city-days, 67 wet).
- City corrections for highs: off (replay: 1.62F with vs 1.61F without).
- City corrections for lows: off (replay: 2.65F with vs 2.62F without).
- Live highs (6 days): average miss by time left in the day: 18-24 h left 1.7F; 12-18 h left 1.4F; 6-12 h left 0.8F; 0-6 h left 0.6F. Time-of-day correction off (1.08F with vs 1.02F without).
- Live lows (6 days): average miss by time left in the day: 18-24 h left 1.7F; 12-18 h left 1.2F; 6-12 h left 1.2F; 0-6 h left 1.0F. Time-of-day correction off (1.22F with vs 1.22F without).
- Evening cold-front lows: ON -- held-out miss 1.83F vs 2.39F without (offset +5F; 209 city-days, 42 with tonight's low saved from the same run).
- Live high likely-range width: 18-24 h left ±2.2F, 12-18 h left ±2.0F, 6-12 h left ±1.4F, 0-6 h left ±1.2F.
- Live low likely-range width: 18-24 h left ±2.1F, 12-18 h left ±1.9F, 6-12 h left ±1.9F, 0-6 h left ±1.5F.

## 2026-12-13
Changed: late_low

- Highs: current mix GFS MOS 0.5, Blend 1, Raw MOS 0.1 still best (1.57F average miss, 363 city-days; best alternative 1.65F on held-out days).
- Lows: current mix GFS MOS 0.25, Blend 1 still best (2.29F average miss, 272 city-days; best alternative 2.36F on held-out days).
- Precip chance (Brier score, lower is better): current Blend 0.5, Open-Meteo 2 still best (0.061; alternative 0.061 held out; 247 city-days, 69 wet).
- Precip amount (average miss): current GFS MOS 0.5, Blend 0.5 still best (0.054"; alternative 0.058" held out; 247 city-days, 69 wet).
- City corrections for highs: off (replay: 1.59F with vs 1.59F without).
- City corrections for lows: off (replay: 2.52F with vs 2.51F without).
- Live highs (7 days): average miss by time left in the day: 18-24 h left 1.6F; 12-18 h left 1.4F; 6-12 h left 0.8F; 0-6 h left 0.6F. Time-of-day correction off (1.08F with vs 1.03F without).
- Live lows (7 days): average miss by time left in the day: 18-24 h left 1.7F; 12-18 h left 1.2F; 6-12 h left 1.2F; 0-6 h left 0.9F. Time-of-day correction off (1.24F with vs 1.22F without).
- Evening cold-front lows: ON -- held-out miss 1.80F vs 2.31F without (offset +6F; 230 city-days, 63 with tonight's low saved from the same run).
- Live high likely-range width: 18-24 h left ±2.0F, 12-18 h left ±1.9F, 6-12 h left ±1.3F, 0-6 h left ±1.2F.
- Live low likely-range width: 18-24 h left ±2.1F, 12-18 h left ±1.8F, 6-12 h left ±1.9F, 0-6 h left ±1.5F.

## 2026-12-14
No changes.

- Highs: current mix GFS MOS 0.5, Blend 1, Raw MOS 0.1 still best (1.56F average miss, 384 city-days; best alternative 1.60F on held-out days).
- Lows: current mix GFS MOS 0.25, Blend 1 still best (2.28F average miss, 293 city-days; best alternative 2.37F on held-out days).
- Precip chance (Brier score, lower is better): current Blend 0.5, Open-Meteo 2 still best (0.064; alternative 0.064 held out; 266 city-days, 70 wet).
- Precip amount (average miss): current GFS MOS 0.5, Blend 0.5 still best (0.056"; alternative 0.058" held out; 266 city-days, 70 wet).
- City corrections for highs: off (replay: 1.58F with vs 1.57F without).
- City corrections for lows: off (replay: 2.48F with vs 2.48F without).
- Live highs (8 days): average miss by time left in the day: 18-24 h left 1.5F; 12-18 h left 1.4F; 6-12 h left 0.7F; 0-6 h left 0.5F. Time-of-day correction off (1.05F with vs 0.99F without).
- Live lows (8 days): average miss by time left in the day: 18-24 h left 1.8F; 12-18 h left 1.2F; 6-12 h left 1.1F; 0-6 h left 0.9F. Time-of-day correction off (1.25F with vs 1.21F without).
- Evening cold-front lows: ON -- held-out miss 1.78F vs 2.30F without (offset +6F; 251 city-days, 84 with tonight's low saved from the same run).
- Live high likely-range width: 18-24 h left ±1.9F, 12-18 h left ±1.8F, 6-12 h left ±1.2F, 0-6 h left ±1.1F.
- Live low likely-range width: 18-24 h left ±2.2F, 12-18 h left ±1.9F, 6-12 h left ±1.8F, 0-6 h left ±1.4F.

## 2026-12-15
No changes.

- Highs: current mix GFS MOS 0.5, Blend 1, Raw MOS 0.1 still best (1.59F average miss, 405 city-days; best alternative 1.61F on held-out days).
- Lows: current mix GFS MOS 0.25, Blend 1 still best (2.30F average miss, 314 city-days; best alternative 2.30F on held-out days).
- Precip chance (Brier score, lower is better): current Blend 0.5, Open-Meteo 2 still best (0.063; alternative 0.064 held out; 287 city-days, 74 wet).
- Precip amount (average miss): current GFS MOS 0.5, Blend 0.5 still best (0.059"; alternative 0.058" held out; 287 city-days, 74 wet).
- City corrections for highs: off (replay: 1.63F with vs 1.61F without).
- City corrections for lows: off (replay: 2.50F with vs 2.49F without).
- Live highs (9 days): average miss by time left in the day: 18-24 h left 1.7F; 12-18 h left 1.5F; 6-12 h left 0.7F; 0-6 h left 0.5F. Time-of-day correction off (1.10F with vs 1.06F without).
- Live lows (9 days): average miss by time left in the day: 18-24 h left 1.7F; 12-18 h left 1.2F; 6-12 h left 1.2F; 0-6 h left 0.9F. Time-of-day correction off (1.24F with vs 1.22F without).
- Evening cold-front lows: ON -- held-out miss 1.75F vs 2.32F without (offset +6F; 272 city-days, 105 with tonight's low saved from the same run).
- Live high likely-range width: 18-24 h left ±2.2F, 12-18 h left ±2.0F, 6-12 h left ±1.2F, 0-6 h left ±1.0F.
- Live low likely-range width: 18-24 h left ±2.2F, 12-18 h left ±1.9F, 6-12 h left ±1.8F, 0-6 h left ±1.4F.

## 2026-12-16
Changed: late_low

- Highs: current mix GFS MOS 0.5, Blend 1, Raw MOS 0.1 still best (1.57F average miss, 426 city-days; best alternative 1.57F on held-out days).
- Lows: current mix GFS MOS 0.25, Blend 1 still best (2.27F average miss, 335 city-days; best alternative 2.27F on held-out days).
- Precip chance (Brier score, lower is better): current Blend 0.5, Open-Meteo 2 still best (0.063; alternative 0.064 held out; 308 city-days, 84 wet).
- Precip amount (average miss): current GFS MOS 0.5, Blend 0.5 still best (0.067"; alternative 0.068" held out; 308 city-days, 84 wet).
- City corrections for highs: off (replay: 1.60F with vs 1.59F without).
- City corrections for lows: off (replay: 2.47F with vs 2.43F without).
- Live highs (10 days): average miss by time left in the day: 18-24 h left 1.7F; 12-18 h left 1.5F; 6-12 h left 0.7F; 0-6 h left 0.6F. Time-of-day correction off (1.14F with vs 1.08F without).
- Live lows (10 days): average miss by time left in the day: 18-24 h left 1.7F; 12-18 h left 1.4F; 6-12 h left 1.2F; 0-6 h left 0.9F. Time-of-day correction off (1.30F with vs 1.28F without).
- Evening cold-front lows: ON -- held-out miss 1.78F vs 2.28F without (offset +7F; 293 city-days, 126 with tonight's low saved from the same run).
- Live high likely-range width: 18-24 h left ±2.2F, 12-18 h left ±2.0F, 6-12 h left ±1.2F, 0-6 h left ±1.0F.
- Live low likely-range width: 18-24 h left ±2.3F, 12-18 h left ±2.2F, 6-12 h left ±1.9F, 0-6 h left ±1.4F.

## 2026-12-17
No changes.

- Highs: current mix GFS MOS 0.5, Blend 1, Raw MOS 0.1 still best (1.58F average miss, 447 city-days; best alternative 1.59F on held-out days).
- Lows: current mix GFS MOS 0.25, Blend 1 still best (2.34F average miss, 356 city-days; best alternative 2.39F on held-out days).
- Precip chance (Brier score, lower is better): current Blend 0.5, Open-Meteo 2 still best (0.064; alternative 0.065 held out; 314 city-days, 87 wet).
- Precip amount (average miss): current GFS MOS 0.5, Blend 0.5 still best (0.067"; alternative 0.068" held out; 314 city-days, 87 wet).
- City corrections for highs: off (replay: 1.61F with vs 1.60F without).
- City corrections for lows: off (replay: 2.55F with vs 2.51F without).
- Live highs (11 days): average miss by time left in the day: 18-24 h left 1.7F; 12-18 h left 1.5F; 6-12 h left 0.8F; 0-6 h left 0.6F. Time-of-day correction off (1.13F with vs 1.09F without).
- Live lows (11 days): average miss by time left in the day: 18-24 h left 1.8F; 12-18 h left 1.5F; 6-12 h left 1.2F; 0-6 h left 0.9F. Time-of-day correction off (1.34F with vs 1.33F without).
- Evening cold-front lows: ON -- held-out miss 1.75F vs 2.37F without (offset +7F; 314 city-days, 147 with tonight's low saved from the same run).
- Live high likely-range width: 18-24 h left ±2.2F, 12-18 h left ±1.9F, 6-12 h left ±1.3F, 0-6 h left ±1.0F.
- Live low likely-range width: 18-24 h left ±2.4F, 12-18 h left ±2.2F, 6-12 h left ±1.9F, 0-6 h left ±1.4F.

## 2026-12-18
No changes.

- Highs: current mix GFS MOS 0.5, Blend 1, Raw MOS 0.1 still best (1.62F average miss, 468 city-days; best alternative 1.63F on held-out days).
- Lows: current mix GFS MOS 0.25, Blend 1 still best (2.40F average miss, 377 city-days; best alternative 2.44F on held-out days).
- Precip chance (Brier score, lower is better): current Blend 0.5, Open-Meteo 2 still best (0.062; alternative 0.063 held out; 327 city-days, 91 wet).
- Precip amount (average miss): current GFS MOS 0.5, Blend 0.5 still best (0.065"; alternative 0.066" held out; 327 city-days, 91 wet).
- City corrections for highs: off (replay: 1.64F with vs 1.64F without).
- City corrections for lows: off (replay: 2.56F with vs 2.56F without).
- Live highs (12 days): average miss by time left in the day: 18-24 h left 1.6F; 12-18 h left 1.4F; 6-12 h left 0.8F; 0-6 h left 0.6F. Time-of-day correction off (1.14F with vs 1.10F without).
- Live lows (12 days): average miss by time left in the day: 18-24 h left 1.9F; 12-18 h left 1.6F; 6-12 h left 1.3F; 0-6 h left 0.9F. Time-of-day correction off (1.40F with vs 1.40F without).
- Evening cold-front lows: ON -- held-out miss 1.76F vs 2.43F without (offset +7F; 335 city-days, 168 with tonight's low saved from the same run).
- Live high likely-range width: 18-24 h left ±2.1F, 12-18 h left ±1.9F, 6-12 h left ±1.4F, 0-6 h left ±1.1F.
- Live low likely-range width: 18-24 h left ±2.5F, 12-18 h left ±2.5F, 6-12 h left ±2.0F, 0-6 h left ±1.4F.

## 2026-12-18 (per-city gate, applied by hand)
Changed: city_bias

- City corrections for highs: off for every city (none beat no correction by 0.25F). All cities: 1.62F vs 1.62F without (replay).
- City corrections for lows: ON for 2 of 21 cities -- KAUS -2.3F (3.07F vs 3.67F); KPHX +2.0F (1.93F vs 3.20F). All cities: 2.43F vs 2.51F without (replay).

## 2026-12-18 (bracket probabilities added)
Changed: brackets (new)

- Bracket odds for highs: using 'bell curve, one spread for all cities' (walk-forward log score 2.245; normal_pooled 2.245; normal_city 2.273; shape_pooled 2.233; shape_city 2.234). Most likely 2F bracket: said 36%, happened 47%. 80% range (really 85%) held the actual 86% of the time (349 city-days replayed).
- Bracket odds for lows: using 'shape of past misses (fat tails), one spread for all cities' (walk-forward log score 2.420; normal_pooled 2.566; normal_city 2.552; shape_pooled 2.420; shape_city 2.434). Most likely 2F bracket: said 32%, happened 38%. 80% range (really 86%) held the actual 88% of the time (277 city-days replayed).

## 2026-12-19
Changed: city_bias

- Highs: current mix GFS MOS 0.5, Blend 1, Raw MOS 0.1 still best (1.60F average miss, 488 city-days; best alternative 1.61F on held-out days).
- Lows: current mix GFS MOS 0.25, Blend 1 still best (2.36F average miss, 397 city-days; best alternative 2.41F on held-out days).
- Precip chance (Brier score, lower is better): current Blend 0.5, Open-Meteo 2 still best (0.063; alternative 0.064 held out; 340 city-days, 94 wet).
- Precip amount (average miss): current GFS MOS 0.5, Blend 0.5 still best (0.063"; alternative 0.064" held out; 340 city-days, 94 wet).
- City corrections for highs: off for every city (none beat no correction by 0.25F). All cities: 1.62F vs 1.62F without (replay).
- City corrections for lows: ON for 2 of 21 cities -- KAUS -2.4F (3.07F vs 3.67F); KPHX +2.1F (1.93F vs 3.20F). All cities: 2.43F vs 2.51F without (replay).
- Live highs (13 days): average miss by time left in the day: 18-24 h left 1.6F; 12-18 h left 1.4F; 6-12 h left 0.8F; 0-6 h left 0.6F. Time-of-day correction off (1.10F with vs 1.08F without).
- Live lows (13 days): average miss by time left in the day: 18-24 h left 1.9F; 12-18 h left 1.6F; 6-12 h left 1.3F; 0-6 h left 0.9F. Time-of-day correction off (1.40F with vs 1.40F without).
- Evening cold-front lows: ON -- held-out miss 1.74F vs 2.39F without (offset +7F; 355 city-days, 188 with tonight's low saved from the same run).
- Live high likely-range width: 18-24 h left ±2.1F, 12-18 h left ±1.9F, 6-12 h left ±1.4F, 0-6 h left ±1.1F.
- Live low likely-range width: 18-24 h left ±2.5F, 12-18 h left ±2.5F, 6-12 h left ±2.0F, 0-6 h left ±1.5F.
- Bracket odds for highs: using 'bell curve, one spread for all cities' (walk-forward log score 2.245; normal_pooled 2.245; normal_city 2.273; shape_pooled 2.233; shape_city 2.234). Most likely 2F bracket: said 36%, happened 47%. 80% range (really 85%) held the actual 86% of the time (349 city-days replayed).
- Bracket odds for lows: using 'shape of past misses (fat tails), one spread for all cities' (walk-forward log score 2.420; normal_pooled 2.566; normal_city 2.552; shape_pooled 2.420; shape_city 2.434). Most likely 2F bracket: said 32%, happened 38%. 80% range (really 86%) held the actual 88% of the time (277 city-days replayed).

## 2026-12-20
Changed: city_bias

- Highs: current mix GFS MOS 0.5, Blend 1, Raw MOS 0.1 still best (1.60F average miss, 509 city-days; best alternative 1.63F on held-out days).
- Lows: current mix GFS MOS 0.25, Blend 1 still best (2.33F average miss, 418 city-days; best alternative 2.36F on held-out days).
- Precip chance (Brier score, lower is better): current Blend 0.5, Open-Meteo 2 still best (0.060; alternative 0.061 held out; 361 city-days, 96 wet).
- Precip amount (average miss): current GFS MOS 0.5, Blend 0.5 still best (0.065"; alternative 0.065" held out; 361 city-days, 96 wet).
- City corrections for highs: off for every city (none beat no correction by 0.25F). All cities: 1.62F vs 1.62F without (replay).
- City corrections for lows: ON for 3 of 21 cities -- KAUS -2.5F (3.06F vs 3.75F); KMSY -1.5F (2.35F vs 2.65F); KPHX +2.2F (1.88F vs 3.19F). All cities: 2.36F vs 2.47F without (replay).
- Live highs (14 days): average miss by time left in the day: 18-24 h left 1.6F; 12-18 h left 1.4F; 6-12 h left 0.8F; 0-6 h left 0.6F. Time-of-day correction off (1.10F with vs 1.09F without).
- Live lows (14 days): average miss by time left in the day: 18-24 h left 1.9F; 12-18 h left 1.5F; 6-12 h left 1.2F; 0-6 h left 0.9F. Time-of-day correction off (1.37F with vs 1.36F without).
- Evening cold-front lows: ON -- held-out miss 1.74F vs 2.35F without (offset +7F; 377 city-days, 209 with tonight's low saved from the same run).
- Live high likely-range width: 18-24 h left ±2.1F, 12-18 h left ±1.9F, 6-12 h left ±1.4F, 0-6 h left ±1.1F.
- Live low likely-range width: 18-24 h left ±2.5F, 12-18 h left ±2.4F, 6-12 h left ±1.9F, 0-6 h left ±1.4F.
- Bracket odds for highs: using 'bell curve, one spread for all cities' (walk-forward log score 2.241; normal_pooled 2.241; normal_city 2.270; shape_pooled 2.231; shape_city 2.232). Most likely 2F bracket: said 36%, happened 47%. 80% range (really 85%) held the actual 85% of the time (370 city-days replayed).
- Bracket odds for lows: using 'shape of past misses (fat tails), one spread for all cities' (walk-forward log score 2.392; normal_pooled 2.538; normal_city 2.520; shape_pooled 2.392; shape_city 2.401). Most likely 2F bracket: said 33%, happened 40%. 80% range (really 86%) held the actual 89% of the time (298 city-days replayed).

## 2026-12-21
Changed: city_bias

- Highs: current mix GFS MOS 0.5, Blend 1, Raw MOS 0.1 still best (1.58F average miss, 532 city-days; best alternative 1.61F on held-out days).
- Lows: current mix GFS MOS 0.25, Blend 1 still best (2.31F average miss, 441 city-days; best alternative 2.32F on held-out days).
- Precip chance (Brier score, lower is better): current Blend 0.5, Open-Meteo 2 still best (0.057; alternative 0.057 held out; 384 city-days, 97 wet).
- Precip amount (average miss): current GFS MOS 0.5, Blend 0.5 still best (0.061"; alternative 0.062" held out; 384 city-days, 97 wet).
- City corrections for highs: off for every city (none beat no correction by 0.25F). All cities: 1.60F vs 1.60F without (replay).
- City corrections for lows: ON for 2 of 23 cities -- KAUS -2.6F (3.12F vs 3.88F); KPHX +2.2F (1.82F vs 3.06F). All cities: 2.35F vs 2.44F without (replay).
- Live highs (15 days): average miss by time left in the day: 18-24 h left 1.6F; 12-18 h left 1.4F; 6-12 h left 0.8F; 0-6 h left 0.6F. Time-of-day correction off (1.08F with vs 1.09F without).
- Live lows (15 days): average miss by time left in the day: 18-24 h left 1.9F; 12-18 h left 1.5F; 6-12 h left 1.2F; 0-6 h left 0.9F. Time-of-day correction off (1.37F with vs 1.37F without).
- Evening cold-front lows: ON -- held-out miss 1.75F vs 2.33F without (offset +7F; 400 city-days, 232 with tonight's low saved from the same run).
- Live high likely-range width: 18-24 h left ±2.1F, 12-18 h left ±1.9F, 6-12 h left ±1.3F, 0-6 h left ±1.1F.
- Live low likely-range width: 18-24 h left ±2.5F, 12-18 h left ±2.4F, 6-12 h left ±1.9F, 0-6 h left ±1.5F.
- Bracket odds for highs: using 'bell curve, one spread for all cities' (walk-forward log score 2.223; normal_pooled 2.223; normal_city 2.249; shape_pooled 2.212; shape_city 2.212). Most likely 2F bracket: said 36%, happened 47%. 80% range (really 85%) held the actual 86% of the time (393 city-days replayed).
- Bracket odds for lows: using 'shape of past misses (fat tails), one spread for all cities' (walk-forward log score 2.384; normal_pooled 2.515; normal_city 2.498; shape_pooled 2.384; shape_city 2.392). Most likely 2F bracket: said 33%, happened 39%. 80% range (really 86%) held the actual 89% of the time (321 city-days replayed).

## 2026-12-22
Changed: city_bias

- Highs: current mix GFS MOS 0.5, Blend 1, Raw MOS 0.1 still best (1.59F average miss, 555 city-days; best alternative 1.62F on held-out days).
- Lows: current mix GFS MOS 0.25, Blend 1 still best (2.30F average miss, 464 city-days; best alternative 2.30F on held-out days).
- Precip chance (Brier score, lower is better): current Blend 0.5, Open-Meteo 2 still best (0.059; alternative 0.059 held out; 395 city-days, 100 wet).
- Precip amount (average miss): current GFS MOS 0.5, Blend 0.5 still best (0.060"; alternative 0.062" held out; 395 city-days, 100 wet).
- City corrections for highs: off for every city (none beat no correction by 0.25F). All cities: 1.60F vs 1.60F without (replay).
- City corrections for lows: ON for 2 of 23 cities -- KAUS -2.2F (3.33F vs 3.94F); KPHX +2.2F (1.72F vs 3.00F). All cities: 2.33F vs 2.41F without (replay).
- Live highs (16 days): average miss by time left in the day: 18-24 h left 1.6F; 12-18 h left 1.4F; 6-12 h left 0.8F; 0-6 h left 0.6F. Time-of-day correction off (1.10F with vs 1.10F without).
- Live lows (16 days): average miss by time left in the day: 18-24 h left 1.9F; 12-18 h left 1.5F; 6-12 h left 1.2F; 0-6 h left 0.9F. Time-of-day correction off (1.37F with vs 1.37F without).
- Evening cold-front lows: ON -- held-out miss 1.78F vs 2.31F without (offset +7F; 423 city-days, 255 with tonight's low saved from the same run).
- Live high likely-range width: 18-24 h left ±2.1F, 12-18 h left ±1.9F, 6-12 h left ±1.3F, 0-6 h left ±1.1F.
- Live low likely-range width: 18-24 h left ±2.5F, 12-18 h left ±2.3F, 6-12 h left ±1.9F, 0-6 h left ±1.4F.
- Bracket odds for highs: using 'bell curve, one spread for all cities' (walk-forward log score 2.222; normal_pooled 2.222; normal_city 2.249; shape_pooled 2.214; shape_city 2.216). Most likely 2F bracket: said 36%, happened 46%. 80% range (really 86%) held the actual 87% of the time (416 city-days replayed).
- Bracket odds for lows: using 'shape of past misses (fat tails), one spread for all cities' (walk-forward log score 2.395; normal_pooled 2.513; normal_city 2.499; shape_pooled 2.395; shape_city 2.406). Most likely 2F bracket: said 33%, happened 39%. 80% range (really 86%) held the actual 89% of the time (344 city-days replayed).

## 2026-12-23
Changed: city_bias

- Highs: current mix GFS MOS 0.5, Blend 1, Raw MOS 0.1 still best (1.58F average miss, 578 city-days; best alternative 1.63F on held-out days).
- Lows: current mix GFS MOS 0.25, Blend 1 still best (2.31F average miss, 487 city-days; best alternative 2.35F on held-out days).
- Precip chance (Brier score, lower is better): current Blend 0.5, Open-Meteo 2 still best (0.062; alternative 0.061 held out; 415 city-days, 105 wet).
- Precip amount (average miss): current GFS MOS 0.5, Blend 0.5 still best (0.058"; alternative 0.059" held out; 415 city-days, 105 wet).
- City corrections for highs: off for every city (none beat no correction by 0.25F). All cities: 1.60F vs 1.60F without (replay).
- City corrections for lows: ON for 2 of 23 cities -- KAUS -2.0F (3.53F vs 4.00F); KPHX +2.1F (1.63F vs 2.95F). All cities: 2.35F vs 2.43F without (replay).
- Live highs (17 days): average miss by time left in the day: 18-24 h left 1.6F; 12-18 h left 1.5F; 6-12 h left 1.1F; 0-6 h left 0.7F. Time-of-day correction off (1.18F with vs 1.19F without).
- Live lows (17 days): average miss by time left in the day: 18-24 h left 2.0F; 12-18 h left 1.6F; 6-12 h left 1.5F; 0-6 h left 1.0F. Time-of-day correction off (1.52F with vs 1.51F without).
- Evening cold-front lows: ON -- held-out miss 1.82F vs 2.33F without (offset +7F; 446 city-days, 278 with tonight's low saved from the same run).
- Live high likely-range width: 18-24 h left ±2.1F, 12-18 h left ±1.9F, 6-12 h left ±1.9F, 0-6 h left ±1.5F.
- Live low likely-range width: 18-24 h left ±2.6F, 12-18 h left ±2.6F, 6-12 h left ±2.6F, 0-6 h left ±1.7F.
- Bracket odds for highs: using 'bell curve, one spread for all cities' (walk-forward log score 2.208; normal_pooled 2.208; normal_city 2.233; shape_pooled 2.200; shape_city 2.202). Most likely 2F bracket: said 36%, happened 45%. 80% range (really 85%) held the actual 87% of the time (439 city-days replayed).
- Bracket odds for lows: using 'shape of past misses (fat tails), one spread for all cities' (walk-forward log score 2.413; normal_pooled 2.519; normal_city 2.506; shape_pooled 2.413; shape_city 2.424). Most likely 2F bracket: said 33%, happened 37%. 80% range (really 86%) held the actual 89% of the time (367 city-days replayed).

## 2026-12-24
Changed: city_bias

- Highs: current mix GFS MOS 0.5, Blend 1, Raw MOS 0.1 still best (1.58F average miss, 601 city-days; best alternative 1.61F on held-out days).
- Lows: current mix GFS MOS 0.25, Blend 1 still best (2.33F average miss, 510 city-days; best alternative 2.32F on held-out days).
- Precip chance (Brier score, lower is better): current Blend 0.5, Open-Meteo 2 still best (0.067; alternative 0.066 held out; 438 city-days, 115 wet).
- Precip amount (average miss): current GFS MOS 0.5, Blend 0.5 still best (0.064"; alternative 0.065" held out; 438 city-days, 115 wet).
- City corrections for highs: off for every city (none beat no correction by 0.25F). All cities: 1.59F vs 1.59F without (replay).
- City corrections for lows: ON for 2 of 23 cities -- KAUS -2.2F (3.70F vs 4.25F); KPHX +2.1F (1.60F vs 2.95F). All cities: 2.36F vs 2.44F without (replay).
- Live highs (18 days): average miss by time left in the day: 18-24 h left 1.6F; 12-18 h left 1.4F; 6-12 h left 1.1F; 0-6 h left 0.7F. Time-of-day correction off (1.17F with vs 1.18F without).
- Live lows (18 days): average miss by time left in the day: 18-24 h left 2.0F; 12-18 h left 1.6F; 6-12 h left 1.5F; 0-6 h left 1.0F. Time-of-day correction off (1.53F with vs 1.52F without).
- Evening cold-front lows: ON -- held-out miss 1.85F vs 2.35F without (offset +7F; 469 city-days, 301 with tonight's low saved from the same run).
- Live high likely-range width: 18-24 h left ±2.1F, 12-18 h left ±1.9F, 6-12 h left ±1.9F, 0-6 h left ±1.5F.
- Live low likely-range width: 18-24 h left ±2.7F, 12-18 h left ±2.6F, 6-12 h left ±2.6F, 0-6 h left ±1.8F.
- Bracket odds for highs: using 'bell curve, one spread for all cities' (walk-forward log score 2.202; normal_pooled 2.202; normal_city 2.224; shape_pooled 2.195; shape_city 2.196). Most likely 2F bracket: said 36%, happened 44%. 80% range (really 85%) held the actual 88% of the time (462 city-days replayed).
- Bracket odds for lows: using 'shape of past misses (fat tails), one spread for all cities' (walk-forward log score 2.437; normal_pooled 2.537; normal_city 2.527; shape_pooled 2.437; shape_city 2.452). Most likely 2F bracket: said 33%, happened 37%. 80% range (really 86%) held the actual 88% of the time (390 city-days replayed).

## 2026-12-25
Changed: city_bias

- Highs: current mix GFS MOS 0.5, Blend 1, Raw MOS 0.1 still best (1.64F average miss, 624 city-days; best alternative 1.64F on held-out days).
- Lows: current mix GFS MOS 0.25, Blend 1 still best (2.52F average miss, 533 city-days; best alternative 2.49F on held-out days).
- Precip chance (Brier score, lower is better): current Blend 0.5, Open-Meteo 2 still best (0.068; alternative 0.067 held out; 451 city-days, 122 wet).
- Precip amount (average miss): current GFS MOS 0.5, Blend 0.5 still best (0.069"; alternative 0.071" held out; 451 city-days, 122 wet).
- City corrections for highs: off for every city (none beat no correction by 0.25F). All cities: 1.66F vs 1.66F without (replay).
- City corrections for lows: ON for 2 of 23 cities -- KAUS -2.4F (3.76F vs 4.38F); KPHX +2.2F (1.52F vs 2.90F). All cities: 2.55F vs 2.64F without (replay).
- Live highs (19 days): average miss by time left in the day: 18-24 h left 1.6F; 12-18 h left 1.4F; 6-12 h left 1.1F; 0-6 h left 0.7F. Time-of-day correction off (1.17F with vs 1.18F without).
- Live lows (19 days): average miss by time left in the day: 18-24 h left 2.0F; 12-18 h left 1.6F; 6-12 h left 1.6F; 0-6 h left 1.0F. Time-of-day correction off (1.54F with vs 1.54F without).
- Evening cold-front lows: ON -- held-out miss 1.89F vs 2.55F without (offset +7F; 492 city-days, 324 with tonight's low saved from the same run).
- Live high likely-range width: 18-24 h left ±2.0F, 12-18 h left ±1.9F, 6-12 h left ±1.9F, 0-6 h left ±1.5F.
- Live low likely-range width: 18-24 h left ±2.7F, 12-18 h left ±2.6F, 6-12 h left ±2.7F, 0-6 h left ±1.8F.
- Bracket odds for highs: using 'shape of past misses (fat tails), spread per city' (walk-forward log score 2.227; normal_pooled 2.253; normal_city 2.273; shape_pooled 2.233; shape_city 2.227). Most likely 2F bracket: said 39%, happened 42%. 80% range (really 85%) held the actual 86% of the time (485 city-days replayed).
- Bracket odds for lows: using 'shape of past misses (fat tails), one spread for all cities' (walk-forward log score 2.460; normal_pooled 2.551; normal_city 2.538; shape_pooled 2.460; shape_city 2.469). Most likely 2F bracket: said 33%, happened 36%. 80% range (really 86%) held the actual 87% of the time (413 city-days replayed).

## 2026-12-26
No changes.

- Highs: current mix GFS MOS 0.5, Blend 1, Raw MOS 0.1 still best (1.63F average miss, 645 city-days; best alternative 1.62F on held-out days).
- Lows: current mix GFS MOS 0.25, Blend 1 still best (2.55F average miss, 554 city-days; best alternative 2.53F on held-out days).
- Precip chance (Brier score, lower is better): current Blend 0.5, Open-Meteo 2 still best (0.069; alternative 0.069 held out; 458 city-days, 125 wet).
- Precip amount (average miss): current GFS MOS 0.5, Blend 0.5 still best (0.070"; alternative 0.070" held out; 458 city-days, 125 wet).
- City corrections for highs: off for every city (none beat no correction by 0.25F). All cities: 1.67F vs 1.67F without (replay).
- City corrections for lows: ON for 2 of 23 cities -- KAUS -2.4F (3.68F vs 4.18F); KPHX +2.2F (1.50F vs 2.91F). All cities: 2.59F vs 2.67F without (replay).
- Live highs (20 days): average miss by time left in the day: 18-24 h left 1.5F; 12-18 h left 1.4F; 6-12 h left 1.1F; 0-6 h left 0.7F. Time-of-day correction off (1.15F with vs 1.18F without).
- Live lows (20 days): average miss by time left in the day: 18-24 h left 2.0F; 12-18 h left 1.6F; 6-12 h left 1.6F; 0-6 h left 1.1F. Time-of-day correction off (1.55F with vs 1.56F without).
- Evening cold-front lows: ON -- held-out miss 1.90F vs 2.58F without (offset +7F; 513 city-days, 345 with tonight's low saved from the same run).
- Live high likely-range width: 18-24 h left ±2.0F, 12-18 h left ±1.9F, 6-12 h left ±2.0F, 0-6 h left ±1.4F.
- Live low likely-range width: 18-24 h left ±2.8F, 12-18 h left ±2.6F, 6-12 h left ±2.7F, 0-6 h left ±1.9F.
- Bracket odds for highs: using 'shape of past misses (fat tails), spread per city' (walk-forward log score 2.226; normal_pooled 2.255; normal_city 2.274; shape_pooled 2.236; shape_city 2.226). Most likely 2F bracket: said 39%, happened 42%. 80% range (really 85%) held the actual 86% of the time (508 city-days replayed).
- Bracket odds for lows: using 'shape of past misses (fat tails), one spread for all cities' (walk-forward log score 2.465; normal_pooled 2.555; normal_city 2.540; shape_pooled 2.465; shape_city 2.467). Most likely 2F bracket: said 33%, happened 36%. 80% range (really 86%) held the actual 88% of the time (435 city-days replayed).

## 2026-12-27
Changed: city_bias

- Highs: current mix GFS MOS 0.5, Blend 1, Raw MOS 0.1 still best (1.68F average miss, 668 city-days; best alternative 1.66F on held-out days).
- Lows: current mix GFS MOS 0.25, Blend 1 still best (2.53F average miss, 577 city-days; best alternative 2.52F on held-out days).
- Precip chance (Brier score, lower is better): current Blend 0.5, Open-Meteo 2 still best (0.066; alternative 0.066 held out; 481 city-days, 133 wet).
- Precip amount (average miss): current GFS MOS 0.5, Blend 0.5 still best (0.068"; alternative 0.070" held out; 481 city-days, 133 wet).
- City corrections for highs: off for every city (none beat no correction by 0.25F). All cities: 1.72F vs 1.72F without (replay).
- City corrections for lows: ON for 2 of 23 cities -- KAUS -2.2F (3.61F vs 4.00F); KPHX +2.1F (1.48F vs 2.83F). All cities: 2.57F vs 2.65F without (replay).
- Live highs (21 days): average miss by time left in the day: 18-24 h left 1.5F; 12-18 h left 1.4F; 6-12 h left 1.1F; 0-6 h left 0.7F. Time-of-day correction off (1.15F with vs 1.18F without).
- Live lows (21 days): average miss by time left in the day: 18-24 h left 2.0F; 12-18 h left 1.6F; 6-12 h left 1.5F; 0-6 h left 1.1F. Time-of-day correction off (1.54F with vs 1.55F without).
- Evening cold-front lows: ON -- held-out miss 1.91F vs 2.56F without (offset +7F; 537 city-days, 368 with tonight's low saved from the same run).
- Live high likely-range width: 18-24 h left ±2.0F, 12-18 h left ±1.9F, 6-12 h left ±2.0F, 0-6 h left ±1.4F.
- Live low likely-range width: 18-24 h left ±2.7F, 12-18 h left ±2.6F, 6-12 h left ±2.6F, 0-6 h left ±1.9F.
- Bracket odds for highs: using 'shape of past misses (fat tails), one spread for all cities' (walk-forward log score 2.257; normal_pooled 2.292; normal_city 2.312; shape_pooled 2.257; shape_city 2.248). Most likely 2F bracket: said 39%, happened 42%. 80% range (really 84%) held the actual 86% of the time (531 city-days replayed).
- Bracket odds for lows: using 'shape of past misses (fat tails), one spread for all cities' (walk-forward log score 2.466; normal_pooled 2.552; normal_city 2.539; shape_pooled 2.466; shape_city 2.472). Most likely 2F bracket: said 33%, happened 36%. 80% range (really 86%) held the actual 88% of the time (458 city-days replayed).

## 2026-12-28
Changed: city_bias

- Highs: current mix GFS MOS 0.5, Blend 1, Raw MOS 0.1 still best (1.67F average miss, 691 city-days; best alternative 1.68F on held-out days).
- Lows: current mix GFS MOS 0.25, Blend 1 still best (2.53F average miss, 600 city-days; best alternative 2.51F on held-out days).
- Precip chance (Brier score, lower is better): current Blend 0.5, Open-Meteo 2 still best (0.068; alternative 0.067 held out; 491 city-days, 135 wet).
- Precip amount (average miss): current GFS MOS 0.5, Blend 0.5 still best (0.067"; alternative 0.068" held out; 491 city-days, 135 wet).
- City corrections for highs: off for every city (none beat no correction by 0.25F). All cities: 1.71F vs 1.71F without (replay).
- City corrections for lows: ON for 2 of 23 cities -- KAUS -2.4F (3.62F vs 4.12F); KPHX +2.0F (1.58F vs 2.75F). All cities: 2.57F vs 2.64F without (replay).
- Live highs (22 days): average miss by time left in the day: 18-24 h left 1.5F; 12-18 h left 1.4F; 6-12 h left 1.1F; 0-6 h left 0.7F. Time-of-day correction off (1.16F with vs 1.19F without).
- Live lows (22 days): average miss by time left in the day: 18-24 h left 2.0F; 12-18 h left 1.6F; 6-12 h left 1.5F; 0-6 h left 1.1F. Time-of-day correction off (1.51F with vs 1.53F without).
- Evening cold-front lows: ON -- held-out miss 1.93F vs 2.56F without (offset +7F; 560 city-days, 391 with tonight's low saved from the same run).
- Live high likely-range width: 18-24 h left ±2.0F, 12-18 h left ±1.9F, 6-12 h left ±2.0F, 0-6 h left ±1.6F.
- Live low likely-range width: 18-24 h left ±2.7F, 12-18 h left ±2.6F, 6-12 h left ±2.6F, 0-6 h left ±1.8F.
- Bracket odds for highs: using 'shape of past misses (fat tails), one spread for all cities' (walk-forward log score 2.243; normal_pooled 2.278; normal_city 2.298; shape_pooled 2.243; shape_city 2.236). Most likely 2F bracket: said 39%, happened 42%. 80% range (really 84%) held the actual 86% of the time (554 city-days replayed).
- Bracket odds for lows: using 'shape of past misses (fat tails), one spread for all cities' (walk-forward log score 2.469; normal_pooled 2.548; normal_city 2.534; shape_pooled 2.469; shape_city 2.474). Most likely 2F bracket: said 33%, happened 37%. 80% range (really 86%) held the actual 87% of the time (481 city-days replayed).

## 2026-12-29
Changed: city_bias

- Highs: current mix GFS MOS 0.5, Blend 1, Raw MOS 0.1 still best (1.67F average miss, 713 city-days; best alternative 1.68F on held-out days).
- Lows: current mix GFS MOS 0.25, Blend 1 still best (2.50F average miss, 622 city-days; best alternative 2.48F on held-out days).
- Precip chance (Brier score, lower is better): current Blend 0.5, Open-Meteo 2 still best (0.068; alternative 0.067 held out; 497 city-days, 136 wet).
- Precip amount (average miss): current GFS MOS 0.5, Blend 0.5 still best (0.067"; alternative 0.068" held out; 497 city-days, 136 wet).
- City corrections for highs: off for every city (none beat no correction by 0.25F). All cities: 1.72F vs 1.72F without (replay).
- City corrections for lows: ON for 2 of 23 cities -- KAUS -2.3F (3.76F vs 4.32F); KPHX +1.9F (1.60F vs 2.64F). All cities: 2.54F vs 2.61F without (replay).
- Live highs (23 days): average miss by time left in the day: 18-24 h left 1.6F; 12-18 h left 1.5F; 6-12 h left 1.1F; 0-6 h left 0.7F. Time-of-day correction off (1.17F with vs 1.19F without).
- Live lows (23 days): average miss by time left in the day: 18-24 h left 2.0F; 12-18 h left 1.6F; 6-12 h left 1.5F; 0-6 h left 1.1F. Time-of-day correction off (1.52F with vs 1.53F without).
- Evening cold-front lows: ON -- held-out miss 1.91F vs 2.53F without (offset +7F; 582 city-days, 413 with tonight's low saved from the same run).
- Live high likely-range width: 18-24 h left ±2.1F, 12-18 h left ±1.9F, 6-12 h left ±1.9F, 0-6 h left ±1.5F.
- Live low likely-range width: 18-24 h left ±2.7F, 12-18 h left ±2.6F, 6-12 h left ±2.6F, 0-6 h left ±1.8F.
- Bracket odds for highs: using 'shape of past misses (fat tails), one spread for all cities' (walk-forward log score 2.246; normal_pooled 2.278; normal_city 2.296; shape_pooled 2.246; shape_city 2.238). Most likely 2F bracket: said 39%, happened 42%. 80% range (really 84%) held the actual 86% of the time (577 city-days replayed).
- Bracket odds for lows: using 'shape of past misses (fat tails), one spread for all cities' (walk-forward log score 2.458; normal_pooled 2.535; normal_city 2.522; shape_pooled 2.458; shape_city 2.463). Most likely 2F bracket: said 33%, happened 37%. 80% range (really 86%) held the actual 87% of the time (504 city-days replayed).

## 2026-12-30
Changed: city_bias

- Highs: current mix GFS MOS 0.5, Blend 1, Raw MOS 0.1 still best (1.68F average miss, 736 city-days; best alternative 1.68F on held-out days).
- Lows: current mix GFS MOS 0.25, Blend 1 still best (2.48F average miss, 645 city-days; best alternative 2.46F on held-out days).
- Precip chance (Brier score, lower is better): current Blend 0.5, Open-Meteo 2 still best (0.066; alternative 0.065 held out; 520 city-days, 145 wet).
- Precip amount (average miss): current GFS MOS 0.5, Blend 0.5 still best (0.068"; alternative 0.067" held out; 520 city-days, 145 wet).
- City corrections for highs: off for every city (none beat no correction by 0.25F). All cities: 1.72F vs 1.72F without (replay).
- City corrections for lows: ON for 3 of 23 cities -- KAUS -2.3F (3.73F vs 4.35F); KDEN -1.6F (3.82F vs 4.11F); KPHX +1.8F (1.54F vs 2.62F). All cities: 2.49F vs 2.58F without (replay).
- Live highs (24 days): average miss by time left in the day: 18-24 h left 1.6F; 12-18 h left 1.5F; 6-12 h left 1.1F; 0-6 h left 0.7F. Time-of-day correction off (1.18F with vs 1.20F without).
- Live lows (24 days): average miss by time left in the day: 18-24 h left 2.0F; 12-18 h left 1.6F; 6-12 h left 1.5F; 0-6 h left 1.1F. Time-of-day correction off (1.51F with vs 1.52F without).
- Evening cold-front lows: ON -- held-out miss 1.92F vs 2.50F without (offset +7F; 606 city-days, 436 with tonight's low saved from the same run).
- Live high likely-range width: 18-24 h left ±2.1F, 12-18 h left ±1.9F, 6-12 h left ±1.9F, 0-6 h left ±1.6F.
- Live low likely-range width: 18-24 h left ±2.7F, 12-18 h left ±2.6F, 6-12 h left ±2.6F, 0-6 h left ±1.8F.
- Bracket odds for highs: using 'shape of past misses (fat tails), one spread for all cities' (walk-forward log score 2.252; normal_pooled 2.284; normal_city 2.302; shape_pooled 2.252; shape_city 2.244). Most likely 2F bracket: said 39%, happened 42%. 80% range (really 84%) held the actual 86% of the time (600 city-days replayed).
- Bracket odds for lows: using 'shape of past misses (fat tails), one spread for all cities' (walk-forward log score 2.449; normal_pooled 2.527; normal_city 2.507; shape_pooled 2.449; shape_city 2.437). Most likely 2F bracket: said 33%, happened 37%. 80% range (really 86%) held the actual 88% of the time (527 city-days replayed).

## 2026-12-31
Changed: city_bias

- Highs: current mix GFS MOS 0.5, Blend 1, Raw MOS 0.1 still best (1.67F average miss, 759 city-days; best alternative 1.71F on held-out days).
- Lows: current mix GFS MOS 0.25, Blend 1 still best (2.48F average miss, 668 city-days; best alternative 2.46F on held-out days).
- Precip chance (Brier score, lower is better): current Blend 0.5, Open-Meteo 2 still best (0.066; alternative 0.065 held out; 523 city-days, 146 wet).
- Precip amount (average miss): current GFS MOS 0.5, Blend 0.5 still best (0.068"; alternative 0.067" held out; 523 city-days, 146 wet).
- City corrections for highs: off for every city (none beat no correction by 0.25F). All cities: 1.70F vs 1.70F without (replay).
- City corrections for lows: ON for 4 of 23 cities -- KAUS -2.5F (3.67F vs 4.37F); KDEN -1.6F (3.72F vs 4.03F); KOKC -1.7F (2.48F vs 2.78F); KPHX +1.8F (1.52F vs 2.63F). All cities: 2.47F vs 2.58F without (replay).
- Live highs (25 days): average miss by time left in the day: 18-24 h left 1.6F; 12-18 h left 1.5F; 6-12 h left 1.1F; 0-6 h left 0.8F. Time-of-day correction off (1.20F with vs 1.23F without).
- Live lows (25 days): average miss by time left in the day: 18-24 h left 2.0F; 12-18 h left 1.6F; 6-12 h left 1.6F; 0-6 h left 1.1F. Time-of-day correction off (1.53F with vs 1.55F without).
- Evening cold-front lows: ON -- held-out miss 1.93F vs 2.50F without (offset +7F; 629 city-days, 459 with tonight's low saved from the same run).
- Live high likely-range width: 18-24 h left ±2.1F, 12-18 h left ±1.9F, 6-12 h left ±2.0F, 0-6 h left ±1.8F.
- Live low likely-range width: 18-24 h left ±2.7F, 12-18 h left ±2.6F, 6-12 h left ±2.8F, 0-6 h left ±1.9F.
- Bracket odds for highs: using 'shape of past misses (fat tails), one spread for all cities' (walk-forward log score 2.242; normal_pooled 2.275; normal_city 2.294; shape_pooled 2.242; shape_city 2.235). Most likely 2F bracket: said 39%, happened 42%. 80% range (really 84%) held the actual 86% of the time (623 city-days replayed).
- Bracket odds for lows: using 'shape of past misses (fat tails), one spread for all cities' (walk-forward log score 2.443; normal_pooled 2.515; normal_city 2.495; shape_pooled 2.443; shape_city 2.430). Most likely 2F bracket: said 33%, happened 37%. 80% range (really 85%) held the actual 87% of the time (550 city-days replayed).

## 2027-01-01
Changed: city_bias

- Highs: current mix GFS MOS 0.5, Blend 1, Raw MOS 0.1 still best (1.67F average miss, 759 city-days; best alternative 1.71F on held-out days).
- Lows: current mix GFS MOS 0.25, Blend 1 still best (2.48F average miss, 668 city-days; best alternative 2.46F on held-out days).
- Precip chance (Brier score, lower is better): current Blend 0.5, Open-Meteo 2 still best (0.066; alternative 0.065 held out; 523 city-days, 146 wet).
- Precip amount (average miss): current GFS MOS 0.5, Blend 0.5 still best (0.068"; alternative 0.067" held out; 523 city-days, 146 wet).
- City corrections for highs: off for every city (none beat no correction by 0.25F). All cities: 1.70F vs 1.70F without (replay).
- City corrections for lows: ON for 4 of 23 cities -- KAUS -2.5F (3.67F vs 4.37F); KDEN -1.8F (3.72F vs 4.03F); KOKC -1.7F (2.48F vs 2.78F); KPHX +1.7F (1.52F vs 2.63F). All cities: 2.47F vs 2.58F without (replay).
- Live highs (25 days): average miss by time left in the day: 18-24 h left 1.6F; 12-18 h left 1.5F; 6-12 h left 1.1F; 0-6 h left 0.8F. Time-of-day correction off (1.20F with vs 1.23F without).
- Live lows (25 days): average miss by time left in the day: 18-24 h left 2.0F; 12-18 h left 1.6F; 6-12 h left 1.6F; 0-6 h left 1.1F. Time-of-day correction off (1.53F with vs 1.55F without).
- Evening cold-front lows: ON -- held-out miss 1.93F vs 2.50F without (offset +7F; 629 city-days, 459 with tonight's low saved from the same run).
- Live high likely-range width: 18-24 h left ±2.1F, 12-18 h left ±1.9F, 6-12 h left ±2.0F, 0-6 h left ±1.8F.
- Live low likely-range width: 18-24 h left ±2.7F, 12-18 h left ±2.6F, 6-12 h left ±2.8F, 0-6 h left ±1.9F.
- Bracket odds for highs: using 'shape of past misses (fat tails), one spread for all cities' (walk-forward log score 2.242; normal_pooled 2.275; normal_city 2.294; shape_pooled 2.242; shape_city 2.235). Most likely 2F bracket: said 39%, happened 42%. 80% range (really 84%) held the actual 86% of the time (623 city-days replayed).
- Bracket odds for lows: using 'shape of past misses (fat tails), one spread for all cities' (walk-forward log score 2.445; normal_pooled 2.516; normal_city 2.495; shape_pooled 2.445; shape_city 2.431). Most likely 2F bracket: said 33%, happened 37%. 80% range (really 85%) held the actual 88% of the time (550 city-days replayed).

## 2027-01-02
Changed: city_bias

- Highs: current mix GFS MOS 0.5, Blend 1, Raw MOS 0.1 still best (1.67F average miss, 759 city-days; best alternative 1.71F on held-out days).
- Lows: current mix GFS MOS 0.25, Blend 1 still best (2.48F average miss, 668 city-days; best alternative 2.46F on held-out days).
- Precip chance (Brier score, lower is better): current Blend 0.5, Open-Meteo 2 still best (0.066; alternative 0.065 held out; 523 city-days, 146 wet).
- Precip amount (average miss): current GFS MOS 0.5, Blend 0.5 still best (0.068"; alternative 0.067" held out; 523 city-days, 146 wet).
- City corrections for highs: off for every city (none beat no correction by 0.25F). All cities: 1.70F vs 1.70F without (replay).
- City corrections for lows: ON for 4 of 23 cities -- KAUS -2.4F (3.67F vs 4.37F); KDEN -1.9F (3.72F vs 4.03F); KOKC -1.8F (2.48F vs 2.78F); KPHX +1.6F (1.52F vs 2.63F). All cities: 2.47F vs 2.58F without (replay).
- Live highs (25 days): average miss by time left in the day: 18-24 h left 1.6F; 12-18 h left 1.5F; 6-12 h left 1.1F; 0-6 h left 0.8F. Time-of-day correction off (1.20F with vs 1.23F without).
- Live lows (25 days): average miss by time left in the day: 18-24 h left 2.0F; 12-18 h left 1.6F; 6-12 h left 1.6F; 0-6 h left 1.1F. Time-of-day correction off (1.53F with vs 1.55F without).
- Evening cold-front lows: ON -- held-out miss 1.93F vs 2.50F without (offset +7F; 629 city-days, 459 with tonight's low saved from the same run).
- Live high likely-range width: 18-24 h left ±2.1F, 12-18 h left ±1.9F, 6-12 h left ±2.0F, 0-6 h left ±1.8F.
- Live low likely-range width: 18-24 h left ±2.7F, 12-18 h left ±2.6F, 6-12 h left ±2.8F, 0-6 h left ±1.9F.
- Bracket odds for highs: using 'shape of past misses (fat tails), one spread for all cities' (walk-forward log score 2.242; normal_pooled 2.275; normal_city 2.294; shape_pooled 2.242; shape_city 2.235). Most likely 2F bracket: said 39%, happened 42%. 80% range (really 84%) held the actual 86% of the time (623 city-days replayed).
- Bracket odds for lows: using 'shape of past misses (fat tails), one spread for all cities' (walk-forward log score 2.445; normal_pooled 2.516; normal_city 2.496; shape_pooled 2.445; shape_city 2.433). Most likely 2F bracket: said 33%, happened 37%. 80% range (really 85%) held the actual 87% of the time (550 city-days replayed).
