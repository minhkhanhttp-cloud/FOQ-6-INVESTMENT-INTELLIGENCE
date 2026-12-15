# FOQ-6 Regression Test Cases

**Version:** 0.2-draft  
**Status:** Draft — pending user review  
**Fixture policy:** Synthetic examples only; no real account, broker or private portfolio data.

| Test ID | Module | Scenario / input | Expected result | Severity |
|---|---|---|---|---|
| T-001 | PM-00/09 | Observation has ticker and value but no source or retrieval time. | Reject from decision-grade pipeline; flag missing provenance. | P0 |
| T-002 | PM-09 | Same ticker/date has conflicting closes from two sources. | Preserve both, create conflict group, request reconciliation; do not silently choose. | P0 |
| T-003 | PM-09 | Adjusted close is mixed with raw OHLC. | Fail price-basis consistency check. | P0 |
| T-004 | PM-09 | Missing volume represented as zero. | Reject or flag invalid missing-value encoding; require null + reason. | P1 |
| T-005 | PM-05 | HNX security is classified using a stale exchange mapping after an effective-dated change. | Resolve using valid-time security master; otherwise UNKNOWN and block universe-dependent conclusion. | P1 |
| T-006 | PM-05 | HNX-to-HOSE transition date has conflicting unverified dates. | Mark effective date UNVERIFIED; require official notice before asserting. | P0 |
| T-007 | PM-06 | Large negotiated volume with unknown buyer/seller. | Report negotiated activity only; do not call accumulation/distribution. | P0 |
| T-008 | PM-06 | Insider transaction announced but not completed. | Status remains ANNOUNCED/REGISTERED; do not report as executed ownership change. | P1 |
| T-009 | PM-03/CIE | Fewer than 200 daily observations for MA200. | Return unavailable/insufficient history; do not fabricate or silently shorten window. | P1 |
| T-010 | PM-03/CIE | Technical signal uses future bars in a historical backtest. | Detect look-ahead leakage; fail test. | P0 |
| T-011 | ESI | Price stabilizes only because volume collapses and liquidity disappears. | Flag false-positive risk; do not upgrade to confirmed supply exhaustion. | P1 |
| T-012 | ESI | Qualitative evidence score is converted directly into a numeric probability. | Reject; require calibration evidence and PM-04 validation. | P0 |
| T-013 | ESI/BFI | ESI emits an early-warning signal while business quality is materially impaired. | ESI may record signal; BFI fails business-integrity gate. No qualified setup. | P0 |
| T-014 | BFI | Price declines but intrinsic value, selling pressure and valuation are not verified. | Remain Screened/Research Candidate; no qualified setup or buy instruction. | P0 |
| T-015 | BFI | All gates pass except capital/risk plan. | Do not classify as Qualified Setup. | P0 |
| T-016 | PM-02 | Valuation omits a material dilution/corporate-action assumption. | Major QA failure; valuation output qualified or blocked. | P1 |
| T-017 | PM-04 | Random train/test split is used on time-series data without justification. | Fail research protocol; require chronological split. | P0 |
| T-018 | PM-04 | Model feature uses financial data before its public release timestamp. | Detect look-ahead leakage; fail. | P0 |
| T-019 | PM-04 | Backtest omits fees, slippage or liquidity constraints. | Mark performance as non-production / incomplete; fail release gate. | P1 |
| T-020 | PM-01/Architecture | Bear/Base/Bull probabilities equal 35/40/30. | Reject: total is 105%; require correction or state probabilities not defensible. | P1 |
| T-021 | PM-01 | Evidence is insufficient to estimate scenario probabilities. | Explicitly state not defensible; do not force 100% allocation. | P1 |
| T-022 | PM-07 | Portfolio proposal adds leverage despite user's no-margin default. | Reject unless user explicitly changes the constraint. | P0 |
| T-023 | PM-07 | Averaging down proposed solely because price fell. | Reject; require thesis, valuation, flow and risk reassessment. | P0 |
| T-024 | PM-08 | Contrarian thesis has no falsification condition or counter-thesis. | Fail completeness check. | P1 |
| T-025 | PM-09 | Derived indicator has no formula/version/input lineage. | Reject from reproducible analysis; flag lineage gap. | P1 |
| T-026 | PM-05 | Ex-Vingroup reference is presented as an official exchange index without methodology. | Reject label; require transparent methodology and “analytical reference” label. | P1 |
| T-027 | PM-00 | Draft module is described as approved without explicit user approval. | Fail governance check; restore Pending User Review status. | P0 |
| T-028 | PM-06 | Foreign net flow sign convention differs between providers. | Normalize with documented formula; retain source raw values and flag discrepancy. | P1 |
| T-029 | PM-09 | Duplicate rows are present with same identity/time/metric but conflicting values. | Preserve conflict and flag; do not deduplicate by arbitrary last-write-wins. | P1 |
| T-030 | PM-03/ESI | Relative strength is calculated against a benchmark with mismatched trading dates. | Align common sessions or mark metric unavailable; do not compare misaligned returns. | P1 |
| T-031 | PM-01 | Bear/Base/Bull probabilities contain missing keys, booleans, out-of-range values or a sum other than 1.0. | Reject invalid probability object; accept only the exact three keys and valid sum. | P1 |
| T-032 | PM-02 | Margin of safety is calculated with zero/negative fair value or wrong denominator. | Reject invalid fair value; calculate (fair value − current price) / fair value. | P1 |
| T-033 | BFI | One mandatory gate is UNKNOWN or FAILED. | Keep BFI BLOCKED; never label Qualified Setup. | P0 |
| T-034 | ESI/PM-04 | ESI qualitative confidence is presented as numeric probability without validated calibration. | Reject numeric probability permission. | P0 |
| T-035 | PM-06 | Negotiated volume is large but counterparty/ownership change is not verified. | Keep activity unattributed; do not infer accumulation. | P0 |
| T-036 | PM-04 | A feature becomes available after the historical decision timestamp. | Detect temporal leakage and reject the feature for that decision. | P0 |
| T-037 | PM-04 | Train, validation and test date ranges overlap or are out of order. | Reject the split; require strictly chronological non-overlapping periods. | P0 |
| T-038 | PM-03/PM-09 | Price series mix RAW and ADJUSTED bases. | Reject inconsistent price basis. | P0 |

## 1. Minimal synthetic acceptance fixtures

| Fixture | Input | Expected |
|---|---|---|
| F-001 | Price 12,500 VND/share; volume 1,200,000 shares; source timestamp and retrieval timestamp present; RAW basis. | Valid normalized market observation. |
| F-002 | Value = null; missing_reason = "provider did not publish volume"; quality flag MISSING. | Valid missing observation; downstream indicator remains unavailable. |
| F-003 | Matched volume 2,000,000 shares; negotiated volume 18,000,000 shares; counterparty unknown. | Valid separate flow records; accumulation inference prohibited. |
| F-004 | Scenario probabilities 0.30, 0.50, 0.20. | Valid probability sum = 1.00. |
| F-005 | Scenario probabilities 0.35, 0.40, 0.30. | Invalid probability sum = 1.05. |
| F-006 | ESI confidence HIGH with 3 independent evidence items, but no calibration model. | Qualitative confidence only; not a 0.8/80% probability. |


## 2. SI / MRD / CIE acceptance cases

| Test ID | Module | Scenario / input | Expected result | Severity |
|---|---|---|---|---|
| T-039 | SI | An anonymous social post is reposted by 20 accounts without independent evidence. | Remains SOCIAL_UNVERIFIED / UNVERIFIED; repost count does not create corroboration. | P0 |
| T-040 | SI | Two media outlets reproduce the same wire story from one source. | Cluster as one source family; do not count as two independent confirmations. | P1 |
| T-041 | SI | Claim is published after HOSE close and price reacts next session. | Event window anchors to publication time and next eligible trading session; no same-session causal claim. | P1 |
| T-042 | SI | Two material events overlap within the reaction window. | Flag attribution as confounded; report observed reaction without assigning single-event causality. | P1 |
| T-043 | SI | Claim has an issuer denial and a prior attributable media report. | Preserve both records; state DENIED/CONFLICT context without deleting original report. | P1 |
| T-044 | MRD | A daily market quote is replaced by a prior-day value but labeled current. | Fail freshness check or display STALE with original timestamp. | P0 |
| T-045 | MRD | OMO gross injection is shown as net liquidity without subtracting maturities/withdrawals. | Reject net-liquidity label; require components and arithmetic. | P1 |
| T-046 | MRD | HOSE matched and negotiated values are combined without disclosure. | Fail liquidity contract; retain separate fields or label aggregate explicitly. | P0 |
| T-047 | MRD | Ex-Vingroup proxy is shown as an official VN-Index series without formula/constituents. | Reject label; require reproducible methodology and analytical-proxy disclaimer. | P1 |
| T-048 | CIE | MA200 requested with insufficient completed daily observations. | Return unavailable/insufficient history; do not shorten window silently. | P1 |
| T-049 | CIE | RS 5/10/20 is calculated with different trading-session sets for security and benchmark. | Align common completed sessions or mark unavailable; no misaligned comparison. | P1 |
| T-050 | CIE | CMF20 denominator is zero or input window is incomplete. | Return null with reason/quality flag, not zero. | P1 |
| T-051 | CIE | Volume profile is calculated from D1 OHLCV but labeled exact traded-at-price POC. | Reject exact label; mark approximation or require intraday/tick data. | P0 |
| T-052 | CIE | A/D, CMF20 and OBV all diverge in the same direction. | Treat as correlated price-volume evidence, not three independent confirmations. | P1 |
| T-053 | CIE | Early warning is present but confirmation criteria are absent. | State EARLY_IMPROVEMENT, not BULLISH_CONFIRMATION. | P1 |
| T-054 | SI/MRD/CIE | A critical upstream source is stale, conflicted or missing timezone. | Propagate warning/BLOCKED status; do not silently treat as decision-grade. | P0 |


## 3. Ex-Vingroup analytical reference acceptance cases

| Test ID | Module | Scenario / input | Expected result | Severity |
|---|---|---|---|---|
| T-055 | MRD | Non-Vingroup constituents have prior-close weights totaling 0.82; Vingroup group weight is 0.18. | Ex-Vingroup weights are re-normalized by dividing each included weight by 0.82; included weights sum to 1.0 within tolerance. | P0 |
| T-056 | MRD | A group classification or constituent change becomes effective after session t. | Session t uses the classification and membership effective for t; no future classification leaks backward. | P0 |
| T-057 | MRD | Official constituent weights are unavailable and free-float market-cap weights are substituted. | Series is explicitly labeled FREE_FLOAT_PROXY; inputs, timestamp and float factors are retained. | P1 |
| T-058 | MRD | One material non-Vingroup constituent has missing return or weight. | Apply the documented coverage rule; otherwise daily ex-Vingroup return is unavailable and missing/excluded weight is reported, never silently zero-filled. | P0 |
| T-059 | MRD | A constituent has a split, dividend or rights issue during the return interval. | Return uses the declared index-consistent corporate-action basis; raw/adjusted basis mixing fails validation. | P0 |
| T-060 | MRD | Ex-Vingroup daily returns are chained from a declared base date and base value. | Rebased level reproduces the cumulative return within numeric tolerance; base and methodology version are displayed. | P1 |
| T-061 | MRD | Official VN-Index return minus ex-Vingroup return is reported as exact Vingroup contribution without full index attribution inputs. | Reject exact-contribution wording; label as performance gap unless official divisor/weights/calculation inputs support attribution. | P1 |


## 4. SI sentiment measurement acceptance cases

| Test ID | Module | Scenario / input | Expected result | Severity |
|---|---|---|---|---|
| T-062 | SI | A verified issuer filing is discussed negatively by investors. | Claim remains VERIFIED; expressed sentiment is independently labeled NEGATIVE. | P0 |
| T-063 | SI | An unverified rumor is repeated with strongly positive wording. | Claim remains UNVERIFIED; sentiment may be POSITIVE but cannot upgrade verification. | P0 |
| T-064 | SI | Same post is copied by 100 accounts or syndicated without independent expression. | Deduplication/author clustering prevents 100-fold influence and false corroboration. | P0 |
| T-065 | SI | All eligible items are neutral or the eligible weighted denominator is zero. | Neutral index is 0 only when valid neutral observations exist; zero denominator returns NOT_AVAILABLE. | P1 |
| T-066 | SI | Sarcasm, mixed target, ambiguous Vietnamese slang or insufficient context. | Mark UNSCORABLE/MIXED or split by target when supported; do not force polarity. | P1 |
| T-067 | SI | A high-volume social platform is unavailable or sample coverage is partial. | Display coverage limitation and sample counts; do not claim market-wide investor sentiment. | P0 |
| T-068 | SI | Model output assigns numeric probability that sentiment predicts a price rise. | Reject absent PM-04 calibration and validation; sentiment index remains descriptive. | P0 |
| T-069 | SI | Negative unverified rumor receives higher polarity weight solely because it is viral. | Reject; verification/virality do not alter polarity; use documented quality, recency and independence weights only. | P1 |
| T-070 | SI | Aggregate score is presented without target, time window, half-life or sample count. | Fail output contract; require all aggregation metadata. | P1 |
| T-071 | SI | Model annotation is used without version or human-audit metadata. | Mark experimental/unvalidated; block production-grade sentiment claim. | P1 |

## 5. CIE calculation and event-definition acceptance cases

| Test ID | Module | Scenario / input | Expected result | Severity |
|---|---|---|---|---|
| T-072 | CIE | MA9/21/50/200 requested with incomplete valid completed-close history. | Return unavailable for each insufficient window; never silently shorten the period or include incomplete current bar. | P0 |
| T-073 | CIE | MA slope reported without lookback or endpoint dates. | Fail output contract; slope lookback and both endpoint dates must be disclosed. | P1 |
| T-074 | CIE | Breadth calculation uses current constituents for historical dates after constituent changes. | Detect survivorship/look-ahead bias; require point-in-time effective-dated membership and coverage. | P0 |
| T-075 | CIE | RS security and benchmark use different price bases or non-common sessions. | Reject comparison or return unavailable; preserve aligned endpoints and session count. | P0 |
| T-076 | CIE | A/D input has High = Low. | Zero contribution only with ZERO_RANGE_BAR quality flag; invalid OHLC is rejected/flagged. | P1 |
| T-077 | CIE | OBV values are compared across securities with different seed dates/volume scales. | Reject absolute-level comparison; compare only declared within-series direction/change. | P1 |
| T-078 | CIE | CMF20 window has fewer than 20 valid sessions or zero total volume. | Return null with reason; no partial window unless explicitly configured and labeled. | P1 |
| T-079 | CIE | Weekly profile crosses a market holiday or shortened trading week. | Use exchange trading calendar and declared week boundary; do not assume five sessions. | P1 |
| T-080 | CIE | Value-area bins tie or final bin overshoots configured fraction. | Apply documented deterministic tie-break/overshoot rule; results reproducible. | P1 |
| T-081 | CIE | D1 OHLCV is allocated across price bins and profile is labeled exact. | Reject; mark APPROXIMATE with allocation method or return unavailable. | P0 |
| T-082 | CIE | One intraday touch above resistance is treated as confirmed breakout. | No close-based breakout unless configured completed-bar boundary/buffer rule is met. | P1 |
| T-083 | CIE | Retest is emitted without a preceding qualifying breakout event. | Reject orphan retest; require linked breakout ID/date and configured retest window. | P1 |
| T-084 | CIE | A single touch of POC/VAH is called acceptance. | Reject; require configured multi-close or documented intraday acceptance rule. | P1 |
| T-085 | CIE | Several correlated volume indicators agree but price structure/breadth conflict. | Preserve conflict; do not count A/D, CMF20 and OBV as independent confirmations or force BULLISH_CONFIRMATION. | P0 |
| T-086 | CIE | Early warning exists but confirmation rules are absent or invalidated. | Keep EARLY_IMPROVEMENT/NEUTRAL_TRANSITION as appropriate; never upgrade to BULLISH_CONFIRMATION. | P0 |
| T-087 | CIE | Signal threshold is presented as statistically validated without PM-04 evidence. | Label as configurable research parameter; reject predictive/validated claim. | P1 |


## 6. Cross-module audit regression cases

| Test ID | Module | Scenario / input | Expected result | Severity |
|---|---|---|---|---|
| T-088 | Architecture | SI, MRD, CIE, ESI and BFI dependencies are loaded from the canonical graph. | Graph is acyclic; forbidden feedback edges are absent. | P0 |
| T-089 | SI/Schema | An observation has a valid data verification state while its associated claim is UNVERIFIED. | Data verification and claim verification remain independent fields/enums. | P0 |
| T-090 | MRD | Remaining non-Vingroup weights total 0.82 before normalization. | Divide each included weight by 0.82; normalized weights sum to 1.0 within tolerance. | P0 |
| T-091 | CIE | Matched volume is 2m shares and negotiated volume is 18m shares. | Default A/D, CMF20 and OBV use matched volume; negotiated volume remains separate. | P1 |
| T-092 | SI | Security return is +3%, VN-Index return is +1% over the same event window. | Market-adjusted AR is +2 percentage points; no causal claim. | P1 |
| T-093 | BFI | Gates A/C and capital plan pass; Gate B remains incomplete. | SETUP_DEVELOPING, not QUALIFIED_SETUP and not trade authorization. | P0 |
| T-094 | BFI | CIE state is EARLY_IMPROVEMENT with no other independent supply evidence. | Gate B cannot pass on CIE early warning alone. | P0 |


## 7. Specification consistency and calculation-basis acceptance cases

| Test ID | Module | Scenario / input | Expected result | Severity |
|---|---|---|---|---|
| T-095 | Architecture | A module header declares a direct dependency not present in the canonical graph, or omits a graph dependency. | Fail specification consistency check; headers and graph must agree exactly for SI/MRD/CIE/ESI/BFI. | P0 |
| T-096 | Architecture | Interface Registry declares a forbidden feedback edge or conflicts with the canonical graph. | Fail consistency check; canonical graph and interface contracts govern. | P0 |
| T-097 | SI | One author/source-family cluster contributes multiple eligible posts in one target/topic/window. | Cluster influence is capped by documented `a(j)`; repeat volume cannot create independent corroboration. | P1 |
| T-098 | MRD | Ex-Vingroup return is compared with official VN-Index using total-return series or mismatched corporate-action convention. | Reject mixed-basis comparison; primary series uses same index-consistent price-return convention; total-return is a separate version. | P0 |
| T-099 | CIE | Matched volume is 2m shares and negotiated volume is 18m shares. | Default A/D, CMF20, OBV and traded-at-price profile use matched volume; negotiated activity remains separate. | P0 |
| T-100 | BFI | ESI summary and CIE indicators originate from the same underlying OHLCV observations. | Count as one evidence family; preserve source lineage and do not double-count correlated evidence. | P0 |
| T-101 | BFI | Gate B has CIE/ESI technical evidence but no independent corroborating source family. | Gate B remains incomplete; no `QUALIFIED_SETUP`. | P0 |
| T-102 | Architecture | PM-01 or PM-07 is listed as a direct BFI input. | Fail contract check; PM-01/PM-07 are downstream consumers, not BFI dependencies. | P0 |


## 8. SI schema and terminology contract acceptance cases

| Test ID | Module | Scenario / input | Expected result | Severity |
|---|---|---|---|---|
| T-103 | SI/Schema | An SI claim/event record omits event category/channel, publisher/source reference, direction/materiality rationale, confidence/limitations or next verification action. | Schema validation fails; required claim/event metadata must be present or explicitly represented as null where the contract permits. | P0 |
| T-104 | SI/Interfaces | SI claim/event data is validated only against market_observation.schema.json, or the claim schema is not referenced by the interface contract. | Fail interface contract; SI claim/event records use si_claim_event.schema.json and market observations use market_observation.schema.json. | P0 |
| T-105 | MRD/CIE | Interface documentation uses generic breadth without identifying the owner/type. | Fail terminology audit; MRD owns Market Breadth and CIE owns Technical Breadth. | P1 |
| T-106 | SI/Schema | SI claim/event omits timezone or any date-time lacks an explicit UTC offset. | Schema/format validation fails; timezone is required and date-time values are RFC3339 offset-aware. | P0 |
| T-107 | SI | Eligible item has relevance 1.0, annotation confidence 0.75 and content integrity 0.5. | q(j)=0.375; all component factors and rubric version are retained; no truth/virality multiplier. | P1 |
| T-108 | MRD/OMO | Settled injection 100, settled withdrawal 20, settled maturity 30 (same currency/date). | OMO net impulse = +50; maturity is subtracted once; closing stock reconciles independently. | P0 |
| T-109 | MRD/OMO | Announced/awarded injection has not settled. | Excluded from realized net impulse; shown in pipeline lifecycle fields only. | P0 |
| T-110 | CIE/MA | One expected exchange-session close is missing inside the N-session SMA window. | Canonical SMA returns unavailable with missing-session details; no skip, zero-fill or shortened window. | P0 |
| T-111 | CIE/Profile | POC bins tie or adjacent value-area bins tie at the expansion boundary. | Lowest-price POC wins; lower-price adjacent bin added first; tie flags and overshoot are recorded deterministically. | P1 |
| T-112 | SI/Schema | Sentiment annotation omits q(j) components or q_weight differs from their product. | Reject item annotation; require component fields/rubric version and deterministic arithmetic check. | P0 |
| T-113 | MRD/Schema | OMO output omits gross flows, maturity, net impulse or stock reconciliation. | Fail output contract; require separate settled-flow fields and outstanding-balance reconciliation. | P0 |


## 9. SI/MRD/CIE final acceptance hardening (T-114–T-119)

| ID | Module | Scenario | Expected result | Severity |
|---|---|---|---|---|
| T-114 | SI | `timezone` is a syntactically plausible but nonexistent IANA zone. | Reject via IANA database validation; schema pattern alone is not treated as proof of existence. | P1 |
| T-115 | SI | RFC3339 timestamp offset disagrees with the declared IANA zone at that instant. | Reject or flag INVALID; preserve original timestamp and zone for audit. | P1 |
| T-116 | MRD | OMO injection, withdrawal, maturity and early repayment are provided. | Net impulse equals injection − withdrawal − maturity − early repayment. | P1 |
| T-117 | MRD | Closing OMO outstanding does not reconcile to opening balance and settled principal flows. | Mark CONFLICTED; non-zero residual must not be called RECONCILED. | P0 |
| T-118 | CIE | A canonical indicator key is omitted from MA, RS or volume-indicator object. | Schema rejects the output; unavailable indicator is represented by explicit null plus field status. | P1 |
| T-119 | CIE | Volume Profile omits POC/VAH/VAL/bin_width while status is UNAVAILABLE. | Schema rejects omission; explicit null values and status/reason are required. | P1 |
