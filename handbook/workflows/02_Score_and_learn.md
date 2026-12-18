# Workflow 02: Score and learn

**Goal:** Grade forecasts and improve the model.

**Who:** Scorer + Learner.

**Schedule:** 7:30 AM Denver.

## Steps
1. learn.py
2. score_forecasts.py
3. Report MAE trend.

## Inputs and outputs
Out: scores/, model/.

## How we know it worked
Error trends down over weeks.

## Improvement notes
- 2026-12-07: Workflow doc created with the Agent Handbook.
- 2026-12-08: learn.py now also learns live_spread (typical miss of the live high/low by time left in the day, after the time-of-day lean) into weights.json. It only sets the width of the app's likely ranges; it never changes a forecast number. The app (site/index.html) now reads weights.json on every open and applies live_bias and live_spread.
- 2026-12-08: learn.py also learns late_low (evening cold-front lows). First check: on, offset +5F, held-out low miss 1.88F vs 2.42F.
- 2026-12-18: learn.py also learns bracket probabilities (brackets.py): the spread of misses of the current recipe, picked by walk-forward replay (simplest model unless another beats it by 0.02 log score), saved as "brackets" in weights.json, with the calibration check in model/calibration.md. `python3 brackets.py` prints 2F bracket odds for the latest saved forecast. Not yet in the forecast email.
- 2026-12-09: Minimum improvement: a model change needs at least 0.10°F better held-out error (learn.py TEMP_MARGIN_F, was 0.03), on top of the 5-graded-day minimum. (Owner-approved.)
