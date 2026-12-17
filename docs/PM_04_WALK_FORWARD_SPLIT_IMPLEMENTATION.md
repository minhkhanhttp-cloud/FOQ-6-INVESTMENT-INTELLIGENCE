# PM-04 Walk-Forward Split Utility — implementation slice 0.1

**Status:** Draft implementation; provider-neutral research guardrail.

## Purpose

Generate deterministic chronological train/validation/test folds for time-series research. This helper enforces ordering and separation; it does not train a model, select hyperparameters, evaluate predictive power or certify a strategy.

## Contract

- Input is a strictly ascending, unique list of ISO calendar dates, one per observation/session.
- Training size, validation size and test size are positive observation counts.
- An explicit embargo can exclude observations between train/validation and validation/test.
- Default step size advances by validation + test + both embargo gaps, preventing overlap between evaluation windows.
- A smaller explicit step size is rejected to prevent overlapping validation/test windows.
- Expanding mode grows the training window from the first observation; rolling mode keeps a fixed-size training window.
- Output uses half-open index ranges [start_index, end_index) and includes date boundaries for reproducibility.
- Insufficient history returns no partial fold; caller must not treat an empty list as model validation.

## Limits

- The caller must supply a point-in-time correct, survivorship-aware dataset and confirm that one date corresponds to one valid observation/session.
- This utility does not enforce feature publication timestamps; use feature_available_at_decision for point-in-time availability checks.
- It does not implement purging for overlapping labels, cross-sectional grouping, corporate-action handling, cost models or PM-04 performance metrics.
- Generated folds are a split plan only, not validation results.

## Tests

Regression tests cover expanding/rolling windows, embargo separation, non-overlapping evaluation windows, invalid chronology, duplicate dates and insufficient history.
