# SI — SENTIMENT & RUMOR INTELLIGENCE
**Version:** 1.0-draft  
**Status:** Draft — pending user review  
**Scope:** HOSE-listed equities and market-wide/sector intelligence  
**Direct dependencies:** PM-05 (effective-dated taxonomy), PM-06 (relevant disclosed ownership-event records), PM-09 (validated source/time metadata).

## 1. Purpose
Detect, classify, verify and monitor information and crowd narratives that may influence market expectations and security prices. SI covers the whole HOSE market—not only Vin group names—including banking, securities, real estate, energy, materials, industrials, consumer, technology and other sectors represented in the effective-dated security universe.

SI is an evidence-management and market-reaction module. It does not certify rumors as facts, predict price direction from social activity alone, or authorize trades.

## 2. Core principles
1. Separate the claim, its source, verification status and market reaction.
2. Preserve original publication time, retrieval time, exact source reference and corrections.
3. Distinguish official disclosure, attributable market reporting and unverified chatter.
4. Repetition by many outlets is not multiple independent confirmations.
5. Record evidence both for and against a narrative.
6. Assess reaction relative to market and sector, not raw price movement alone.
7. Absence of confirmation is UNKNOWN, not proof of falsity.
8. Apply security/exchange classifications effective on the event date.

## 3. Coverage and source taxonomy
### 3.1 Coverage
- Market-wide: monetary/fiscal policy, regulation, rates, FX, liquidity, geopolitics and index flows.
- Sector: banks, securities, real estate, energy, oil & gas, chemicals/fertilizer, materials, industrials, transport, consumer, technology and other HOSE sectors.
- Issuer/security: earnings, contracts, projects, M&A, capital raising, debt, litigation, governance, leadership, insider/major-holder transactions and corporate actions.
- Ownership/flow: funds, foreign investors, negotiated transactions and disclosed ownership changes.

### 3.2 Source classes
| Class | Definition | Default treatment |
|---|---|---|
| OFFICIAL | Exchange, regulator, government, issuer filing, court or legally authoritative primary source | Highest source tier; check scope/date/completeness |
| COMPANY_CONFIRMED | Attributable issuer statement or archived IR response | Strong; distinguish formal filing from informal response |
| ATTRIBUTABLE_MEDIA | Identifiable newsroom/journalist with named source or documentary basis | Reported, not automatically verified |
| MARKET_COMMENTARY | Broker, analyst, expert or industry commentary | Interpretation unless supported by primary evidence |
| SOCIAL_UNVERIFIED | Anonymous posts, forums, chat groups or screenshots without provenance | Unverified; never restate as fact |
| USER_PROVIDED | Screenshot, message or document supplied by user | User-provided until independently verified |
| MODEL_DERIVED | Clustering, sentiment or reaction calculation | Derived output, not a source |

### 3.3 Verification states
VERIFIED; CORROBORATED; REPORTED; UNVERIFIED; DISPUTED; DENIED; RETRACTED/CORRECTED; EXPIRED.
Use VERIFIED only with authoritative primary evidence or sufficient direct documentary evidence. CORROBORATED requires genuinely independent attributable sources. DENIED records an explicit denial but does not erase the original claim. EXPIRED means no longer current/actionable, not necessarily false. Reposts, virality and price movement do not upgrade verification.

## 4. Required claim/event record
The machine-readable contract for this record is [si_claim_event.schema.json](../schemas/si_claim_event.schema.json) (schema version 0.2). The schema enforces the required fields below while keeping claim verification separate from market-observation data quality.

Each record contains:
- claim_id, event_id and related claim/cluster IDs;
- neutral claim summary; issuer/ticker(s), sector and market-wide scope;
- event category and expected transmission channel;
- source class, publisher/account, exact URL/document reference;
- published_at, observed_at, retrieved_at, timezone and chronology;
- verification state; supporting and contradicting evidence; independence assessment;
- expected direction (positive/negative/mixed/unknown) and rationale;
- materiality (low/medium/high/critical) and rationale;
- qualitative confidence and limitations;
- next verification step, source to check and review/expiry time;
- price/volume/sector reaction window and data provenance;
- correction history and timestamped status-change audit trail.

## 5. Sentiment measurement (separate from rumor verification)

### 5.1 Two independent axes
SI maintains two outputs that must never be collapsed:
- **Claim verification:** whether a factual claim is VERIFIED, CORROBORATED, REPORTED, UNVERIFIED, DISPUTED, DENIED, RETRACTED/CORRECTED or EXPIRED.
- **Expressed sentiment:** the direction and strength of an identifiable text/message author's expressed stance toward a named target (market, sector, issuer or security).

A verified fact can be discussed negatively; an unverified rumor can be discussed positively. Neither verification state nor price reaction changes the sentiment label. Sentiment is not a truth score, probability, recommendation or forecast.

### 5.2 Per-item annotation
For each eligible item, retain raw text/reference under applicable access and privacy rules, language, publication time, author/source identity token (pseudonymized where appropriate), target entity, topic, annotator/model version and quality flags. Assign polarity:
- **-2:** strongly negative;
- **-1:** moderately negative;
- **0:** neutral, factual-only, balanced or no discernible stance;
- **+1:** moderately positive;
- **+2:** strongly positive;
- **UNSCORABLE:** sarcasm/ambiguity, insufficient context, spam, duplicate, unrelated content or low language confidence.

Also record stance target and topic (e.g. earnings, governance, policy, valuation, liquidity, project, macro). A message may have different sentiment toward different targets; do not transfer sentiment from a sector to every constituent automatically. Mixed opinions should be marked MIXED or split into separately supported target/topic annotations, not forced into one polarity.

### 5.3 Aggregate sentiment index
For a defined target and time window, calculate a descriptive sentiment index only from eligible, deduplicated items. For item j:
- p(j) is the polarity score in [-2,+2];
- q(j) is a documented inclusion/quality weight in [0,1], based on relevance, language/annotation confidence and spam/duplicate screening—not whether the claim is true;
- d(j) is a recency weight in (0,1], using a declared half-life and the item publication timestamp;
- a(j) is an independence/author-cluster weight that prevents prolific reposting or coordinated duplicates from dominating.

Then:

[
SentimentIndex = 100\times
\frac{\sum_j p(j)q(j)d(j)a(j)}
{2\sum_j q(j)d(j)a(j)}
]

Define recency as `d(j) = 2^(-age_days(j) / half_life_days)` using the declared publication timestamp and a positive, versioned half-life. For each author cluster and source-family cluster, let `n_author(j)` and `n_source_family(j)` be eligible item counts in the same target/topic/window cluster. Set `a(j) = 1 / max(1, n_author(j), n_source_family(j))`; this caps the aggregate influence of a prolific author/source family within that cluster. If a stable author token is unavailable, record the limitation and use source-family clustering only; do not infer identity or deanonymize users. Exact cluster keys, deduplication rules and window boundaries are versioned calculation parameters.

The index ranges from -100 to +100. If the denominator is zero, return NOT_AVAILABLE, never 0. Publish the positive/neutral/negative item shares, eligible sample count, unique author/source-family count, coverage window, half-life, target/topic and missingness alongside the index. Show separate issuer, sector and market-wide aggregates; disclose whether items were equally weighted within author clusters.

**Canonical q(j) rubric (v1.0-draft):** compute q(j) as the product of three independently recorded factors, each in [0,1]: relevance (0.00 unrelated; 0.50 partially relevant/ambiguous target; 1.00 directly relevant to the declared target/topic), annotation confidence (0.00 abstain/invalid; 0.50 low-confidence but interpretable; 0.75 moderate; 1.00 high-confidence human- or validated-model annotation), and content integrity (0.00 spam/manipulated/duplicate rejected; 0.50 materially incomplete/context-poor; 0.75 usable with limitation; 1.00 original, context-sufficient item). q(j)=relevance×annotation_confidence×content_integrity. A rejected duplicate/spam or UNSCORABLE item is excluded (q=0); it is not assigned neutral polarity. Store all three factors and rubric_version per item. These are inclusion-quality weights, not probabilities or truth scores. Calibration of this rubric requires PM-04 review before any predictive interpretation.

Verification class is displayed alongside sentiment but is not a hidden polarity multiplier. Do not weight a negative rumor as more negative because it is viral or unverified. Report verified/official, attributable reporting and unverified chatter sentiment strata separately where sample size permits.

### 5.4 Coverage, confidence and limitations
Label sample coverage HIGH/MEDIUM/LOW/UNKNOWN using declared source coverage and sample sufficiency rules; do not claim the score represents all investors or the whole market. Minimum sample thresholds and recency half-lives must be configured and versioned before production; until empirically reviewed, show the raw sample and descriptive score as **experimental**, not calibrated. Platform/API access gaps, moderation, bot activity, coordinated campaigns, language, sarcasm and selection bias must be surfaced. No numeric confidence/probability is permitted without PM-04 calibration and validation.

### 5.5 Human review and model governance
Model-generated polarity is a draft annotation. Retain model/version, prompt/rule version and confidence/uncertainty; sample-audit against human labels by language, sector and polarity. Track precision/recall or agreement on a labeled validation set before production use. Provide abstention for ambiguous cases and a correction workflow. Do not infer a person's political views, identity or sensitive attributes. Never attempt to deanonymize anonymous posters.

## 6. Materiality and transmission
Assess scope, financial channel (revenue, margin, funding, asset quality, debt, cash flow, dilution, terminal value), policy/legal channel, timing, surprise versus expectations, source credibility and reversibility. Explain the transmission path and affected period. Do not assign direction without rationale.

## 7. Market-reaction measurement
For material claims, compare affected security/sector with relevant benchmarks:
- returns over event session, next session, 3 sessions and 5 sessions;
- abnormal return versus VN-Index and sector benchmark using aligned sessions;
- volume ratio versus declared rolling baseline; matched and negotiated volume remain separate;
- turnover/liquidity, breadth, sector participation and follow-through;
- volatility and gap behavior where reliable.

Record whether publication occurred during trading, after close, on a holiday or during a halt. Flag overlapping events and confounders. Temporal coincidence is not proof of causality.

## 8. Narrative velocity
Track first known publication, number of independent source families (not repost count), time to corroboration/denial, spread across market/sector/issuer channels, acceleration of independent references and narrative mutations. Any velocity measure is descriptive and must disclose collection coverage. Social volume is not truth or proof of institutional positioning.

## 9. Workflow
1. Ingest and preserve original text/reference.
2. Normalize entities, ticker, sector, event type and timestamps.
3. De-duplicate syndications/reposts; cluster variants without erasing distinct claims.
4. Classify source tier and verification state.
5. Seek primary evidence and independent corroboration/contradiction.
6. Assess materiality and transmission to earnings, valuation, cash flow, policy or risk.
7. Measure price, volume, breadth and relative reaction with aligned windows.
8. Update lifecycle: emerging → monitored → corroborated/verified/disputed/denied → resolved/expired.
9. Route material items to PM-01/02/05/06/08, MRD or CIE.
10. Preserve a timestamped audit trail for every status change.

## 10. Standard output
| Field | Required output |
|---|---|
| Market/sector/ticker | Affected universe on event date |
| Claim | Neutral concise statement |
| Source/verification | Explicit class and state |
| Timeline | Published, observed, retrieved and update times |
| Evidence | Supporting, contradicting and independence |
| Materiality | Level and rationale |
| Transmission | Earnings, valuation, policy, liquidity, ownership or sentiment |
| Expected direction | Positive/negative/mixed/unknown with rationale |
| Market reaction | Relative return, volume, breadth and event windows |
| Confounders | Concurrent news, regime, liquidity, trading calendar |
| Action | Verify, monitor, escalate or close; never auto-trade |

## 11. Canonical status and event-reaction contract

SI must keep two separate status axes:
- Observation/source data quality: use the shared observation `verification_status` (VERIFIED, CROSS_CHECKED, USER_CONFIRMED, UNVERIFIED, CONFLICTED, STALE, REJECTED) only for the quality of the underlying record.
- Claim truth/verification: use `claim_verification_status` (VERIFIED, CORROBORATED, REPORTED, UNVERIFIED, DISPUTED, DENIED, RETRACTED_CORRECTED, EXPIRED).

Never merge these enums. A source may be validly captured while its claim remains unverified. DENIED preserves the denial and original claim history; EXPIRED is not equivalent to false. Reposts and price reaction never increase verification.

For event reaction, use aligned exchange sessions and a consistent price/return basis. The default descriptive abnormal return is `AR_N = R_security,N - R_benchmark,N`, reported in percentage points for event session 0 and post-event +1/+3/+5 sessions. If an item is published after close, during a holiday or while the security is halted, session 0 is the next eligible session. Report sector-adjusted AR separately when a reliable sector benchmark exists. This is market-adjusted descriptive AR, not a beta-adjusted market model; do not imply causality. Overlapping events and confounders must be flagged.

SI depends on PM-09, PM-05 taxonomy and PM-06 disclosed event records. SI does not depend on MRD or CIE; MRD/ESI/PM-01 may consume SI outputs downstream.

## 12. Safety and QA
- Do not publish personal data, private allegations or unsupported accusations.
- Do not identify anonymous sources or infer identities.
- Do not present rumor as fact in headlines or downstream modules.
- Do not count syndicated copies as independent corroboration.
- Do not infer insider trading, accumulation, manipulation or beneficial ownership from price/volume alone.
- Preserve denials/corrections; never delete the original audit record.
- Block decision-grade use when issuer identity, timestamps or provenance are materially uncertain.
- Label sentiment samples incomplete when platform coverage is partial.
- Qualitative confidence is not a calibrated probability.

## 13. Acceptance criteria
Every record has source class, verification state and timezone-aware timeline; sentiment polarity is stored separately from verification; aggregates disclose formula, target, window, half-life, sample count and coverage; duplicate/author clustering prevents repost domination; ambiguous items abstain; model annotations are versioned and audited; no uncalibrated probability is emitted; reaction calculations specify benchmark/window/price and volume basis; confounded events and incomplete coverage are flagged; a rumor or sentiment score alone cannot create a trade instruction or override PM-01/02/07.


