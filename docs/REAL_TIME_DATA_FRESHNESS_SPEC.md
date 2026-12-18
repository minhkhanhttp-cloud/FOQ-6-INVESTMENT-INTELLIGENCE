# FOQ-6 Real-Time Data Freshness & Integrity Specification

**Version:** 0.1-proposal  
**Status:** Draft — technical review required  
**Phase:** 0.2B-1B (design-only; no provider adapter or live acquisition)  
**Branch:** `feat/realtime-freshness-integrity-v0.1`

## 1. Purpose

Prevent SI, MRD and CIE from presenting stale, delayed, incomplete, out-of-order, mis-timestamped or unreconciled observations as current market facts.

The system must be able to answer, for every material value in an analysis:

1. Which provider/product/interface supplied it?
2. What event or market time does it represent?
3. When did the provider publish it, if known?
4. When did FOQ-6 receive it?
5. How old was it at calculation time?
6. Was the relevant feed healthy and complete?
7. Was the observation final, provisional, delayed, cached or corrected?
8. Which freshness policy was applied, and what was the result?

**A WebSocket connection is not proof of real-time data.** Freshness is qualified per provider, product, endpoint, field family and market session.

## 2. Non-goals and safety boundary

This document defines contracts and tests only. It does not authorize:
- live network calls, provider adapters, API credentials or MCP connections;
- scraping, undocumented endpoints or access-control bypass;
- paid subscriptions, contractual acceptance or data-retention changes;
- persistent retention of real provider payloads;
- broker account, order or trading access.

Provider qualification and data-rights approval remain separate mandatory gates. Synthetic fixtures only are permitted in CI.

## 3. Time model

Every observation/run must preserve distinct time dimensions. Do not collapse them into a single `timestamp`.

| Field | Meaning | Requirement |
|---|---|---|
| `event_time` | Time the trade/quote/index event occurred at the exchange or source | Required for event-level records when the source supplies it; otherwise null with reason |
| `source_publish_time` | Time the provider published/emitted the record | Preserve when supplied; never fabricate |
| `source_as_of` | Provider's stated as-of time for a snapshot/aggregate | Required for snapshot/aggregate feeds when supplied |
| `received_at` | FOQ-6 wall-clock receipt time | Required; RFC3339 with UTC offset |
| `calculated_at` | Time the dependent calculation began | Required for every calculation run |
| `trading_date` | Exchange trading date to which the observation belongs | Required for session-based market data |
| `retrieved_at` | Time a REST/file response was retrieved | Required for request/response and file ingestion |

Rules:
- Store instants in UTC or as RFC3339 timestamps with explicit offsets; preserve the source timezone/offset as metadata.
- Vietnam exchange session interpretation uses `Asia/Ho_Chi_Minh`; do not infer timezone for an ambiguous source timestamp.
- A date-only financial statement or macro observation is not an intraday market event. Use its publication/effective date and frequency semantics.
- Use a monotonic clock for local elapsed-time measurements (receive-to-process, reconnect duration); wall-clock timestamps remain the cross-system audit record.
- Record clock synchronization health/estimated skew. If local clock skew exceeds the configured bound, latency measurements are UNKNOWN and cannot pass freshness validation.
- Preserve original source timestamp text/precision alongside normalized timestamp when available.

## 4. Freshness is feed-aware, not event-silence-only

A quiet instrument may legitimately have no new trade. Therefore, the age of the last trade alone must not mark a feed stale.

The evaluator must distinguish:
1. **Feed liveness:** connection state, heartbeat/ping-pong, subscription acknowledgements and provider status.
2. **Transport freshness:** age between source publish time and FOQ-6 receipt time.
3. **Event recency:** age of the latest actual trade/quote/index event, interpreted against expected activity and the market session.
4. **Snapshot freshness:** age of provider `source_as_of` for REST/polling/aggregate snapshots.
5. **Completeness:** sequence continuity, gap detection, duplicate/out-of-order events, expected symbol/channel coverage.
6. **Finality:** provisional versus final EOD values, late corrections and restatements.

A healthy heartbeat with no trades for an illiquid symbol can be `PASS` for feed liveness while event recency is `PASS_WITH_WARNING` or `NOT_APPLICABLE`, depending on the use case. A connected socket with an old source timestamp is not fresh.

## 5. Latency measures

When timestamps are comparable and clock quality is acceptable, calculate:

- `transport_latency_ms = received_at - source_publish_time`
- `source_age_ms = calculated_at - source_as_of` for snapshots, or from the latest relevant event time for event-derived values
- `processing_latency_ms = calculated_at - received_at`
- `end_to_end_age_ms = calculated_at - event_time` for event records

Negative latency, timestamps materially in the future, impossible ordering or excessive clock skew must produce `UNKNOWN` or `BLOCKED` according to criticality; never clamp the value to zero.

Percentile latency (p50/p95/p99), max gap duration and reconnect recovery time must be reported over a defined measurement window. A single fast response does not qualify a provider.

## 6. Policy model and thresholds

Freshness limits must be configurable by the tuple:

`provider + product/interface + endpoint/channel + data_family + field + market_state + intended_use`

The policy record must contain:
- `policy_id`, version and effective dates;
- source/product/channel and field family;
- market-state applicability (pre-open, continuous trading, break, post-close, closed/holiday);
- expected publication cadence/heartbeat and permitted latency budget;
- stale and hard-expiry thresholds;
- event-silence treatment for illiquid instruments;
- clock-skew bound, whether sequence-integrity metadata is mandatory, sequence/gap policy and recovery rules;
- intended consumer (display, SI, MRD, CIE, backtest);
- approval status and evidence reference.

Do not hard-code one universal "5-second real-time" threshold across all sources and fields. A vendor's documented five-second index refresh, one-minute aggregate, 15-minute foreign-flow update and event-driven trade stream are different service levels and must be labelled accordingly.

Initial thresholds may be used only as pilot hypotheses. They must be calibrated from provider documentation, contractual service levels and measured pilot distributions before being approved. A vendor marketing claim is not a measured result.

## 7. Required observation/feed metadata

The canonical observation envelope should carry or reference:

- provider, product/interface, endpoint/channel and adapter version;
- instrument identity, exchange, ticker and trading date where applicable;
- event/source-publish/source-as-of/received/retrieved timestamps;
- source sequence number or event ID where available;
- connection/session ID and subscription state where relevant;
- cache indicator, delayed/provisional/final/corrected flags;
- payload hash/raw-capture reference subject to retention rights;
- clock-quality and source timestamp-quality flags;
- freshness policy ID/version, calculated age/latency and evaluation time;
- freshness status, completeness status, quality flags and structured reason codes.

The evaluator rejects malformed observation flags (`is_delayed`, `is_cached`, `is_final`, `sequence_gap`) instead of coercing them to false. A policy can require sequence-integrity evidence; if required evidence is unavailable, the result is `UNKNOWN` with an explicit diagnostic flag.

If a provider does not expose sequence numbers or publish timestamps, mark that capability as unavailable and reduce the attainable confidence. Do not synthesize provider-side metadata. When the selected policy requires sequence-integrity evidence but the observation has no sequence-gap assessment, freshness is `UNKNOWN` (not `PASS`).

## 8. Status mapping and fail-closed behavior

Freshness and module execution status are related but distinct. Keep field/feed quality separate from SI/MRD/CIE execution status.

| Condition | Freshness result | Consumer behavior |
|---|---|---|
| Source timestamps, clock and feed health valid; within approved budget; complete | `PASS` | May be used within its stated frequency and as-of scope |
| Usable but delayed by a disclosed/known cadence, minor non-critical gap or partial coverage | `PASS_WITH_WARNING` | Use only if that consumer explicitly permits it; disclose limitation |
| Source timestamp semantics unknown, clock skew unknown, no cadence evidence or freshness cannot be measured | `UNKNOWN` | Must not be represented as verified realtime |
| Expired/stale critical feed, broken sequence, material gap, invalid future timestamp, disconnected feed during required session | `BLOCKED` | Block dependent current-market calculation |
| Market closed / no event expected / field not applicable | `NOT_APPLICABLE` | Do not mislabel as stale |

Module rules:
- If a required price/volume input for a current-session CIE signal is BLOCKED, CIE must be BLOCKED.
- If a critical MRD market input is UNKNOWN, MRD cannot present a fully verified current risk state; it must be UNKNOWN or PASS_WITH_WARNING only if the remaining output is explicitly scoped and safe.
- SI may use older historical context only when labelled historical; it must not describe it as current market sentiment.
- A module may publish a clearly scoped partial output only when its schema can express the missing field and its consumer policy allows it.
- Aggregation must never promote BLOCKED or UNKNOWN critical dependencies to PASS.
- Cache fallback must preserve original source time, cache age and fallback flag. Cached values cannot inherit the current receive time as if they were newly published.

## 9. Market-session and EOD rules

- Use an authoritative, versioned exchange calendar for HOSE/HNX, including exceptional closures and session changes.
- Do not treat weekends, holidays, lunch breaks or scheduled market pauses as feed outages.
- Do not label the last close as a current intraday price.
- After close, distinguish last traded price, provisional close, official/final close and vendor EOD snapshot.
- An EOD dataset becomes usable as final only after the provider's documented finalization/correction window or independent official confirmation.
- If a provider revises an EOD value, preserve both versions and the correction lineage.
- Intraday indicators must declare whether they use tick, quote, minute-bar or delayed aggregate data. These are not interchangeable.

## 10. Multi-source reconciliation

For the same instrument, field and as-of interval:
- preserve each provider observation independently;
- normalize units, timezone, trading session and raw/adjusted basis before comparing;
- compare matched volume separately from negotiated volume;
- compare foreign buy/sell/net only after definitions and scope match;
- retain discrepancies with source IDs and reconciliation status;
- do not average prices or select a provider silently to hide disagreement;
- resolve conflicts using a metric-specific approved source policy and documented evidence.

A primary-provider preference is not a license to suppress contradictory evidence. A conflict in a critical field blocks dependent outputs until explained or explicitly scoped.

## 11. Data snapshot contract for analysis

Every analysis run must bind to an immutable input snapshot (or exact observation ID list) and record:
- `analysis_as_of`, `calculated_at`, market state and exchange calendar version;
- provider/product/channel per field family;
- latest source as-of/event time and computed age;
- freshness policy version and evaluation results;
- missing fields, conflicts, corrections and fallback/cache usage;
- exact price basis and volume definitions;
- module status and blocked dependencies.

The user-facing report should show a compact data stamp, e.g.:

`Data as of: 10:14:32 Asia/Ho_Chi_Minh | Received: 10:14:33 | Source: [provider/product] | Freshness: PASS_WITH_WARNING | Delay: [measured value]`

Never print a fabricated example as live data. If the actual timestamps/provider are unavailable, state that the analysis is not based on verified realtime data.

## 12. Synthetic test matrix (no network calls)

Automated tests must cover at least:

1. Fresh event, valid offset and healthy connection → PASS.
2. Old event but healthy heartbeat on illiquid symbol → feed liveness remains PASS; event recency is separately qualified.
3. Stale snapshot beyond approved hard expiry → BLOCKED.
4. Source publish timestamp missing → UNKNOWN for transport latency.
5. Source timestamp in future → UNKNOWN/BLOCKED; never clamp negative latency.
6. Local clock skew outside policy → UNKNOWN.
7. Duplicate event ID → idempotent handling with audit record.
8. Out-of-order sequence → warning or block per gap policy.
9. Missing sequence range / packet gap → completeness failure; block critical dependent output until repaired.
10. WebSocket disconnected during required continuous session → BLOCKED after reconnect grace period.
11. Heartbeat alive but source payload frozen → stale-source detection, not PASS.
12. REST endpoint polled every minute but source as-of is 15 minutes old → classify as delayed/stale per policy, not realtime.
13. Cached fallback returned with old source time → preserve stale/cache flags; never refresh source age.
14. Market holiday/lunch break/closed session → no false stale alarm.
15. Provisional EOD value → not final.
16. Corrected EOD record → preserve old/new versions and correction lineage.
17. Provider A and B disagree materially → CONFLICTED; no silent average.
18. Mixed module inputs where a critical dependency is BLOCKED → module status cannot be PASS.
19. Partial output with optional field missing → preserve field-level unavailable reason.
20. Source has no trade for an illiquid symbol but feed is healthy → no false outage.

All tests use synthetic fixtures with explicit labels. No CI test may call a real market-data provider.

## 13. Acceptance criteria

This specification is ready for implementation only when:
1. Existing observation/output schemas are reviewed for the proposed metadata fields and backward compatibility.
2. Freshness policy schema and status vocabulary are machine-readable and versioned.
3. Market-session calendar and clock-quality interfaces are defined.
4. Feed liveness is separated from event recency and snapshot age.
5. No universal latency threshold is assumed across provider channels.
6. All test cases in section 12 have deterministic synthetic coverage.
7. SI/MRD/CIE dependency gating preserves BLOCKED/UNKNOWN/PASS_WITH_WARNING.
8. Report data stamps are generated from actual lineage, not hand-authored.
9. Provider rights/access qualification is passed before any live adapter is implemented.
10. A Draft PR passes schema and regression CI and remains unmerged pending user acceptance.

## 14. Next work after this proposal

1. Review the current observation envelope and schemas for field placement and compatibility.
2. Add a machine-readable freshness-policy schema and synthetic fixtures.
3. Add pure, deterministic freshness evaluation functions with no I/O.
4. Add status propagation tests at module boundaries.
5. Separately finish SSI, DNSE, Vietstock and other provider access/rights qualification.
6. Only after explicit provider approval, conduct a measured pilot with VIB, DPM, PVT and VNINDEX. Report p50/p95/p99 latency, event gaps, completeness, session coverage and field-level reconciliation.

No provider is marked PASS until the pilot produces measured evidence and the legal/access gates are passed.
