# PM-04 — QUANT INTELLIGENCE
**Version:** 1.0-draft  
**Status:** Draft — pending user review

## 1. Purpose
Design, test, and monitor quantitative hypotheses that support investment research. A model is an evidence tool, not a black-box authority or automatic trading instruction.

## 2. Research specification
Every experiment must document:
- Hypothesis and economic rationale.
- Universe, tickers, exchange, inclusion/exclusion rules.
- Data source, timestamp, frequency, corporate-action treatment.
- Target variable, features, transformations, and lookback windows.
- Training, validation, and out-of-sample periods.
- Model family, hyperparameters, random seeds where applicable.
- Benchmark, evaluation metrics, and acceptance criteria.

## 3. Data integrity and bias controls
Explicitly test for:
- Look-ahead bias and future leakage.
- Survivorship and selection bias.
- Data snooping and multiple-testing effects.
- Corporate-action and delisting errors.
- Missing data, stale values, duplicates, and inconsistent units.
- Regime shifts and non-stationarity.
- Label leakage and inappropriate feature timing.

Any unresolved critical bias blocks claims of predictive validity.

## 4. Validation protocol
Use chronological splits, not random shuffling of time-series observations. Prefer:
1. Development/training.
2. Validation for model selection.
3. Untouched out-of-sample testing.
4. Walk-forward or rolling-origin evaluation.
5. Robustness checks across regimes, sectors, and parameter ranges.

Report sample size and uncertainty. Compare against simple baselines and buy-and-hold or relevant market/sector benchmarks.

## 5. Evaluation
Choose metrics appropriate to the task:
- Forecasting: MAE, RMSE, directional accuracy, calibration.
- Classification: precision, recall, F1, ROC-AUC/PR-AUC where appropriate, confusion matrix.
- Portfolio/backtest: CAGR, volatility, Sharpe/Sortino, max drawdown, turnover, hit rate, profit factor, exposure and tail losses.

Include fees, taxes where applicable, slippage, liquidity, market impact, lot size, and realistic execution assumptions. Do not report gross returns as executable net returns.

## 6. Model governance
Each model must have:
- Unique name and version.
- Intended use and prohibited use.
- Data lineage and reproducible parameters.
- Validation report and known limitations.
- Monitoring metrics and retraining/review criteria.
- Change log and approval status.

A model that fails out-of-sample or stability tests must be labeled exploratory or rejected, not promoted by narrative.

## 7. Separate research projects
The VN-Index Cycle Prediction Model and FOQ-6 Quantum Lite remain separate research tracks. Their outputs may inform discussion as clearly labeled external research, but must not be merged into the production FOQ-6 workflow without explicit user approval and validation.

## 8. Standard experiment report
1. Research question and rationale.
2. Dataset and coverage.
3. Method and parameters.
4. Bias/QA checks.
5. Train/validation/OOS design.
6. Baseline comparison.
7. Results with uncertainty.
8. Robustness and failure cases.
9. Execution feasibility.
10. Decision: reject, continue research, or candidate for controlled use.

## 9. QA rule
Never fabricate model metrics, test results, or validation status. Distinguish exploratory analysis, backtested evidence, paper-trading evidence, and live performance.
