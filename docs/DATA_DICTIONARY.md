# FOQ-6 Canonical Data Dictionary

**Version:** 0.1-draft  
**Status:** Draft — pending user review  
**Timezone default:** Asia/Ho_Chi_Minh  
**Purpose:** Shared field definitions for ingestion, validation, analysis, testing and audit trails.

## 1. Identity and time fields

| Field | Type | Required | Definition |
|---|---|---:|---|
| observation_id | string | Yes | Unique immutable ID for one observation/record. |
| instrument_id | string | Yes for security data | Stable internal/security identifier; do not rely on ticker alone. |
| ticker | string | Yes for security data | Trading symbol as observed on the relevant date. |
| issuer_name | string | Conditional | Issuer/legal entity name. |
| exchange | enum/string | Yes for listed securities | Exchange at observation effective date: HOSE, HNX, UPCOM, OTHER, UNKNOWN. |
| market | string | Yes | Market/country, e.g. VN; structurally required by market_observation.schema.json. |
| observed_at | datetime with offset/null | Conditional | Event/market observation time, ISO 8601 with offset. May be null/omitted only when the metric has no single event-time instant; provide an applicable trading_date, published_at or effective interval and explain the time basis in quality_flags. |
| trading_date | date | Conditional | Exchange trading date, YYYY-MM-DD. |
| retrieved_at | datetime with offset | Yes | When the system retrieved the record. |
| published_at | datetime with offset | Conditional | When source published the information. |
| effective_from / effective_to | date | Conditional | Valid-time interval for classifications, corporate actions or membership. |

## 2. Value, unit and adjustment fields

| Field | Type | Required | Definition |
|---|---|---:|---|
| metric | string | Yes | Canonical metric name, e.g. close, volume, net_foreign_flow. |
| value | number/string/null | Yes | Raw value; null is allowed only with an explicit missingness reason. |
| unit | string | Yes | Explicit unit: VND/share, shares, VND, percent, ratio, index_points, USD/barrel, etc. |
| currency | ISO 4217 string | Conditional | Currency of value; do not infer from ticker. |
| price_basis | enum | Conditional | RAW, ADJUSTED, TOTAL_RETURN, NOT_APPLICABLE, UNKNOWN. |
| adjustment_method | string/null | Conditional | Corporate-action adjustment methodology/version. |
| frequency | enum/string | Yes | TICK, 1D, 1W, 1M, QUARTERLY, EVENT, etc. |
| interval_start / interval_end | datetime/date | Conditional | Window represented by an aggregate. |

## 3. Provenance and quality

| Field | Type | Required | Definition |
|---|---|---:|---|
| source_name | string | Yes | Publisher/provider or USER_PROVIDED. |
| source_url | string/null | Recommended | Exact source URL or document reference. |
| source_type | enum | Yes | OFFICIAL, COMPANY_FILING, MARKET_DATA, BROKER, USER_PROVIDED, MEDIA, UNVERIFIED, MODEL_DERIVED. |
| source_timestamp | datetime/null | Conditional | Timestamp stated by source. |
| retrieval_method | string | Recommended | API, webpage, file upload, screenshot transcription, manual entry, etc. |
| verification_status | enum | Yes | VERIFIED, CROSS_CHECKED, USER_CONFIRMED, UNVERIFIED, CONFLICTED, STALE, REJECTED. |
| quality_flags | array[string] | Yes | Zero or more warnings, e.g. MISSING, STALE, DUPLICATE, UNIT_MISMATCH. |
| missing_reason | string/null | Conditional | Required when value is null. |
| conflict_group_id | string/null | Conditional | Links conflicting observations that must not be silently collapsed. |
| lineage | array[string] | Yes | IDs of source observations used to derive this record. |

## 4. Canonical units and conventions

- Equity price: VND per share unless explicitly stated otherwise.
- Equity volume: shares; distinguish matched volume from negotiated volume.
- Transaction value: VND; retain source currency and original unit if conversion occurs.
- Ratios: store as decimal ratios or percentages consistently per metric definition; never mix without explicit conversion.
- Rates/yields: percent per annum unless the metric says otherwise.
- Dates: ISO 8601; timestamps include UTC offset. Default display timezone is Asia/Ho_Chi_Minh.
- Missing numeric values: null plus missing_reason; never use 0 as a substitute for missing.
- Adjusted and unadjusted prices are separate series; never overwrite raw observations.
- Derived metrics must carry formula/version, input observation IDs, lookback window and calculation timestamp.

## 5. Flow and ownership conventions

- matched_volume and negotiated_volume are separate metrics.
- foreign_buy_volume, foreign_sell_volume and foreign_net_volume are separate metrics; record sign convention.
- beneficial_owner is UNKNOWN unless an authoritative source identifies it.
- transaction_status distinguishes ANNOUNCED, REGISTERED, EXECUTED, SETTLED, CANCELLED, UNKNOWN.
- A block/negotiated print alone does not establish accumulation, distribution, buyer identity or beneficial ownership.

## 6. Scenario and signal conventions

- Canonical scenario order: BEAR, BASE, BULL.
- Scenario probabilities are decimal fractions in [0,1] and must sum to 1.0 within a declared rounding tolerance, only when evidence supports quantification.
- ESI confidence is qualitative by default: LOW, MODERATE, HIGH, with evidence and limitations. Do not relabel it as a probability.
- BFI statuses: SCREENED, RESEARCH_CANDIDATE, WATCHLIST, SETUP_DEVELOPING, QUALIFIED_SETUP, INVALIDATED, CLOSED.
- Evidence labels: FACT, USER_PROVIDED, DERIVED, ASSUMPTION, FORECAST, OPINION, UNVERIFIED_REPORT.

## 7. Data lifecycle

Preserve three layers:
1. **Raw:** immutable provider/user source representation.
2. **Normalized:** typed, unit-normalized, identity-resolved records with provenance.
3. **Derived:** indicators, aggregates, forecasts and model outputs with formulas and lineage.

Corrections create a new version/record and preserve the prior value and reason. Never silently rewrite history.


## 8. Separate data quality from claim verification (canonical)

The existing `verification_status` field on a market observation is the **data verification status** only. It answers whether the observation itself is adequately sourced, current and reconciled. It must not be used to represent whether a news claim or rumor is true.

For SI event/claim records, use the separate [si_claim_event.schema.json](../schemas/si_claim_event.schema.json) contract and its `claim_verification_status` field with exactly these values:
- `VERIFIED`
- `CORROBORATED`
- `REPORTED`
- `UNVERIFIED`
- `DISPUTED`
- `DENIED`
- `RETRACTED_CORRECTED`
- `EXPIRED`

Rules:
- `verification_status` remains the backward-compatible name for observation/data quality and retains its existing schema enum.
- `claim_verification_status` is only populated on SI claim/event records validated against `si_claim_event.schema.json`; it is not a substitute for observation-level `verification_status`. The schema also requires the claim/event metadata defined in SI section 4, including category/channel, publisher/source reference, expected direction and rationale, materiality and rationale, qualitative confidence/limitations, next verification action, review time, reaction windows/provenance/confounders and correction history.
- `DENIED` records an attributable denial and does not erase the original report.
- `EXPIRED` means no longer current/actionable, not necessarily false.
- Reposts, sentiment polarity, virality and price movement never upgrade claim verification.
- Missing/unknown values remain explicit; do not coerce UNKNOWN to neutral, false or verified.

## 9. Canonical shared calculation ownership

| Metric / output | Sole calculation owner | Consumers / interpretation |
|---|---|---|
| MA9/21/50/200, RS 5/10/20, A/D, CMF20, OBV, **Technical Breadth** (constituent percentages/counts above MA9/21/50/200), POC/VAH/VAL, technical event states | CIE | PM-03 defines analytical use; MRD may display without recalculation; ESI/BFI consume outputs |
| **Market Breadth** (advancing/declining/unchanged counts and sector-level breadth/rotation), macro changes, liquidity aggregates, regime, Ex-Vingroup analytical reference | MRD | PM-05/PM-01/ESI/BFI consume outputs; MRD may display CIE Technical Breadth without recalculating it |
| Claim verification, sentiment index, event-reaction observations | SI | MRD/ESI/PM-01 consume eligible outputs |
| Ownership/transaction attribution | PM-06 | CIE may show separately sourced volume context; ESI/BFI consume PM-06 attribution |
| Quantitative calibration and predictive threshold validation | PM-04 | All modules may cite validated model artifacts |

No consumer may silently recalculate a canonical metric with different parameters. Any alternative is a separately named/versioned metric with explicit methodology and lineage.

**Breadth ownership rule:** Market Breadth and Technical Breadth are distinct metrics with distinct owners. Market Breadth is calculated by MRD from validated market observations; Technical Breadth is calculated by CIE from effective-dated constituent prices/universe and moving-average outputs. Any combined dashboard must preserve both metric identities, lineage and owner; consumers must not silently recalculate either metric.

## 10. Canonical CIE volume basis

For CIE's default A/D, CMF20 and OBV outputs, use **matched volume**. Keep negotiated volume as a separate flow/activity field and do not combine it into the default indicator volume. A total-reported-volume variant is permitted only as a separately named/versioned sensitivity series, with component definitions and coverage disclosed. PM-06 remains the owner of transaction/ownership attribution; volume alone is not accumulation evidence.


## 11. SI, MRD and CIE calculation/output conventions

- SI per-item annotations use `si_sentiment_item.schema.json`; `q_weight` must equal the product of relevance, annotation confidence and content integrity and is checked numerically by unit tests. SI `timezone` is a required IANA timezone identifier; all SI date-time values use RFC3339 with an explicit UTC offset. `q(j)` is `relevance × annotation_confidence × content_integrity`, each component in [0,1], with its rubric version and component values retained.
- MRD OMO `net_impulse` is a settled-flow measure: settled gross injection minus settled gross withdrawal minus scheduled settled maturity and separately recorded settled early principal repayment. Announced/awarded-but-unsettled amounts are not realized flows. Outstanding balance is a stock and is reconciled separately; never add stock to flow.
- CIE canonical SMA windows use consecutive completed exchange sessions; a missing/invalid expected close blocks the canonical MA output. Alternate valid-observation windows must be separately named/versioned.
- CIE exact volume profile requires trade-level matched price/volume observations. Fixed-width binning, lower-price tie-breaks, adjacent-bin expansion and value-area overshoot are deterministic and versioned. D1 OHLCV allocations are APPROXIMATE only.
- Derived SI/MRD/CIE outputs use the corresponding `*_output.schema.json` contract. Every output records module, execution status, as-of timestamp, output/calculation versions, source lineage, quality flags and field-level status/reason for unavailable or blocked values.
