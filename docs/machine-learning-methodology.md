# Machine-learning methodology

## Features

All features at time *t* use observations available at or before *t*. Daily and lagged returns are percentage close changes. SMA 5/20/50 are rolling arithmetic means; EMA 12/26 use exponentially declining weights. RSI 14 uses Wilder-style exponentially smoothed gains and losses. MACD is EMA12 − EMA26 and its signal is a 9-period EMA. Bollinger bands are SMA20 ± two rolling standard deviations; width divides their difference by SMA20. Volatility is the 20-session return standard deviation annualized by √252. Momentum is close minus its 10-session lag and ROC is the equivalent percentage change. Volume change and its 20-session average describe activity. Price/SMA distance is close/SMA20 − 1. High-low range is (high-low)/close and open-close range is (close-open)/open.

Incomplete rolling-window rows are removed only after calculations. `Future_Return` is explicitly absent from `FEATURE_COLUMNS`.

## Labels and evaluation

Defaults are a five-session horizon, BUY above +2%, SELL below −2%, and HOLD between them:

`future_return = close[t + 5] / close[t] - 1`

Rows without a future close have no target and are excluded from fitting. Complete observations are split chronologically into 70% training, 15% validation, and 15% testing; they are never shuffled. Logistic Regression (training-fitted scaling and balanced class weights), Random Forest (balanced subsampling), and Gradient Boosting are compared. The winner maximizes validation macro F1, reducing dominance by the usually larger HOLD class. Accuracy, macro precision/recall/F1, per-class metrics, confusion matrix, sample counts, periods, distribution, parameters, thresholds, and features are recorded. The winning model is evaluated once on the later untouched test set.

Confidence is the selected classifier's class probability; it is neither an expected return nor a guarantee of correctness. These probabilities are not calibrated in the current version.

## Backtest

The backtest uses only the test period, and skips its first `prediction_horizon` rows because validation labels look that far ahead. A signal from day *t* is held from the close of *t* to the close of *t + 1*: BUY is +1, HOLD is 0 and SELL is -1. Each change of position costs 10 basis points per unit by default, so moving from BUY to SELL costs twice as much as moving from BUY to HOLD.

The model is compared with buy-and-hold and with fixed rules that score the 50/200-day trend (2 points), RSI (2), MACD (1) and price against its 20-day average (1). The rules say BUY at half or more of the available points, and SELL at minus half or less. Sharpe ratio is the mean daily return divided by its standard deviation, annualized by √252, with no risk-free rate.
