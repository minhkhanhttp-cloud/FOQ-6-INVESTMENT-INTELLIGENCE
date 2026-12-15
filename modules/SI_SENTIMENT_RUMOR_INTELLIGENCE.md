# SI — SENTIMENT & RUMOR INTELLIGENCE
**Version:** 1.0-draft  
**Status:** Draft — pending user review  
**Scope:** HOSE-listed equities and market-wide/sector intelligence  
**Dependencies:** PM-05, PM-06, PM-09, MRD, CIE and PM-08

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

## 5. Materiality and transmission
Assess scope, financial channel (revenue, margin, funding, asset quality, debt, cash flow, dilution, terminal value), policy/legal channel, timing, surprise versus expectations, source credibility and reversibility. Explain the transmission path and affected period. Do not assign direction without rationale.

## 6. Market-reaction measurement
For material claims, compare affected security/sector with relevant benchmarks:
- returns over event session, next session, 3 sessions and 5 sessions;
- abnormal return versus VN-Index and sector benchmark using aligned sessions;
- volume ratio versus declared rolling baseline; matched and negotiated volume remain separate;
- turnover/liquidity, breadth, sector participation and follow-through;
- volatility and gap behavior where reliable.

Record whether publication occurred during trading, after close, on a holiday or during a halt. Flag overlapping events and confounders. Temporal coincidence is not proof of causality.

## 7. Narrative velocity
Track first known publication, number of independent source families (not repost count), time to corroboration/denial, spread across market/sector/issuer channels, acceleration of independent references and narrative mutations. Any velocity measure is descriptive and must disclose collection coverage. Social volume is not truth or proof of institutional positioning.

## 8. Workflow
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

## 9. Standard output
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

## 10. Safety and QA
- Do not publish personal data, private allegations or unsupported accusations.
- Do not identify anonymous sources or infer identities.
- Do not present rumor as fact in headlines or downstream modules.
- Do not count syndicated copies as independent corroboration.
- Do not infer insider trading, accumulation, manipulation or beneficial ownership from price/volume alone.
- Preserve denials/corrections; never delete the original audit record.
- Block decision-grade use when issuer identity, timestamps or provenance are materially uncertain.
- Label sentiment samples incomplete when platform coverage is partial.
- Qualitative confidence is not a calibrated probability.

## 11. Acceptance criteria
Every record has source class, verification state and timezone-aware timeline; reposts do not inflate corroboration; reaction calculations specify benchmark/window/price and volume basis; confounded events and incomplete coverage are flagged; a rumor alone cannot create a trade instruction or override PM-01/02/07.
