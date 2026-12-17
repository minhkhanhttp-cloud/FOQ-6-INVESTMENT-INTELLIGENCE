# PM-04 Label-Horizon Purging

## Purpose
The existing `label_available_at_fit` guard prevents a model from using a label whose outcome window has not completed by fit time. That check alone does not prevent a training observation's label horizon from overlapping a later validation or test period.

## Deterministic purge rule
For an evaluation boundary (T), retain a training row only when its label end time is strictly earlier than (T). Purge rows where `label_end_at >= T`. Equality is deliberately purged to avoid boundary-touching leakage. All timestamps must be ISO-8601 values with explicit UTC offsets.

The helper `purge_overlapping_label_horizons` returns retained and purged input indices, preserving source order and leaving input data unchanged. Callers remain responsible for supplying the true label end timestamp for each training row and for applying the rule independently at every validation/test boundary.

## Scope and limits
- This is a deterministic split guard, not a model-training pipeline.
- It does not infer label horizons from returns or prices.
- It does not replace the separate embargo window in walk-forward split generation.
- It does not automatically rewrite datasets or silently discard rows; the caller receives explicit indices.
- Missing or malformed timestamps fail closed with `ValueError`.
