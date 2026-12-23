# PM-04 Walk-Forward Split Utility — implementation slice 0.2

**Status:** Draft implementation; provider-neutral research guardrail.

## Purpose

Generate deterministic chronological train/validation/test folds for time-series research and provide explicit point-in-time guards for feature and label availability. These helpers enforce data-timing constraints; they do not train a model, select hyperparameters, evaluate predictive power or certify a strategy.

## Contract

- Input is a strictly ascending, unique list of ISO calendar dates, one per observation/session.
- Training size, validation size and test size are positive observation counts.
- An explicit embargo can exclude observations between train/validation and validation/test.
- Default step size advances by validation + test + both embargo gaps, preventing overlap between evaluation windows.
- A smaller explicit step size is rejected to prevent overlapping validation/test windows.
- Expanding mode grows the training window from the first observation; rolling mode keeps a fixed-size training window.
- Output uses half-open index ranges [start_index, end_index) and includes date boundaries for reproducibility.
- Insufficient history returns no partial fold; caller must not treat an empty list as model validation.
- `feature_available_at_decision` permits a feature only when its timezone-aware publication/availability timestamp is no later than the decision timestamp.
- `label_available_at_fit` permits a training label only when its full outcome window has ended no later than the model-fit timestamp. Timestamp comparisons are performed as instants across explicit UTC offsets; naive timestamps are rejected.

## Limits

- The caller must supply a point-in-time correct, survivorship-aware dataset and confirm that one date corresponds to one valid observation/session.
- The label guard checks label resolution time only. It does not automatically identify overlapping label horizons across samples or purge them from folds; callers must implement and test purging based on the actual label definition.
- It does not implement cross-sectional grouping, corporate-action handling, cost models or PM-04 performance metrics.
- Generated folds are a split plan only, not validation results. Passing timing guards does not establish predictive validity.

## Tests

Regression tests cover expanding/rolling windows, embargo separation, non-overlapping evaluation windows, invalid chronology, duplicate dates, insufficient history, feature publication timing, label outcome timing, timezone-offset equivalence and malformed/naive timestamps.
