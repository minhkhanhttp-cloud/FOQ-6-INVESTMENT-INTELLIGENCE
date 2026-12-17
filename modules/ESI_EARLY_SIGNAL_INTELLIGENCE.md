# ESI — EARLY SIGNAL INTELLIGENCE
**Version:** 1.0-draft  
**Status:** Draft — pending user review  
**Governance:** PM-00.  
**Direct dependencies:** PM-02, PM-03, PM-05, PM-06, PM-08, PM-09, SI, MRD and CIE.  
**Downstream consumers:** BFI and PM-01 (integration); ESI does not depend on either.

## 1. Purpose
Detect early changes in price behavior, supply/demand, liquidity, relative strength, and observable ownership/flow before conventional confirmation becomes obvious. ESI is an early-warning and hypothesis-generation process. It does not promise to identify the exact bottom or top and must not independently authorize a trade.

## 2. Core principles
1. Detect change, not merely a low price or a large percentage decline.
2. Separate early warning from confirmation.
3. Seek multiple independent evidence sources; avoid counting correlated indicators as separate proof.
4. Distinguish genuine supply absorption from low liquidity or lack of buyers.
5. Every signal must have a hypothesis, evidence, confidence, confirmation trigger, and invalidation condition.
6. Evaluate the signal against business fundamentals, valuation, market regime, and portfolio risk.
7. No margin by default and no mechanical averaging down.

## 3. Signal families

### 3.1 Price-behavior change
Potential observations:
- Downtrend deceleration or reduced downside follow-through.
- Repeated tests of a price zone with progressively smaller downside response.
- Higher low or reclaim of a short-term reference level.
- Relative resilience during market weakness.
- Failed breakdown followed by recovery, provided the price/volume data is valid.

These are observations, not standalone buy signals.

### 3.2 Supply-pressure exhaustion
Potential observations:
- Lower selling volume on renewed tests of support.
- Reduced price impact despite comparable sell-side activity.
- Repeated absorption near a defined zone.
- Narrowing daily ranges or downside gaps that fail to extend.
- Selling pressure waning across several sessions rather than a single quiet session.

Do not interpret falling volume automatically as supply exhaustion; it may reflect disappearing demand or illiquidity.

### 3.3 Relative-strength improvement
Compare stock performance with VN-Index and a relevant sector benchmark over consistent 5/10/20-session windows. Flag cases where relative strength improves while the index is weak, sideways, or declining. Disclose benchmark and calculation method.

### 3.4 Volume and flow divergence
Where data is available, examine:
- Price versus matched volume.
- OBV, A/D, and CMF20 with documented formulas.
- Volume on up sessions versus down sessions.
- Foreign flow, institutional disclosures, and negotiated transactions separately.
- Price response to known large transactions.

Do not infer accumulation from a single indicator or unexplained block trade.

### 3.5 Fundamental or event early change
Flag material changes in:
- Management guidance, orders, capacity, pricing, margins, or utilization.
- Regulatory/policy environment.
- Insider/major-holder disclosures.
- Capital raising, refinancing, debt, litigation, or governance.
- Industry-cycle indicators and macro transmission channels.

Separate confirmed disclosures from media reports, market chatter, and unverified rumors.

## 4. Evidence scoring framework
Use a transparent qualitative score unless a quantitative scoring model has been separately validated.

For each signal family record:
- Direction: improving / deteriorating / neutral / unclear.
- Evidence quality: high / medium / low.
- Independence: independent / partly overlapping / highly correlated.
- Persistence: single observation / repeated / sustained.
- Status: early warning / strengthening / confirmed / invalidated.

Do not sum ordinal labels into a pseudo-precise probability. A numerical score may be introduced only after its formula, sample, calibration, and out-of-sample performance are documented under PM-04.

## 5. Signal lifecycle
1. **Screen:** identify an unusual change in price, volume, relative strength, or event information.
2. **Validate data:** check ticker, exchange, timestamp, corporate actions, matched/negotiated split, and source.
3. **Form hypothesis:** state what may be changing in supply/demand or fundamentals.
4. **Seek independent evidence:** test price behavior, flow, relative strength, disclosures, and sector/market context.
5. **Define confirmation:** specify what observable event would strengthen the hypothesis.
6. **Define invalidation:** specify what would show the signal has failed.
7. **Route outputs downstream:** PM-02/03/05/06/08 provide upstream evidence; BFI may evaluate bottom-fishing eligibility; PM-01 consumes ESI as a downstream integration input; PM-07 applies portfolio controls only after the integrated assessment and BFI eligibility are available.
8. **Monitor:** update the signal as evidence changes; close or invalidate stale signals.

## 6. ESI signal record
| Field | Required content |
|---|---|
| Ticker / exchange | |
| Observation date/time | |
| Signal family | Price / supply / relative strength / flow / fundamental event |
| Hypothesis | What may be changing? |
| Evidence and sources | Data, timestamps, source quality |
| Evidence independence | Independent / overlapping |
| Status | Early warning / strengthening / confirmed / invalidated |
| Confirmation trigger | Observable condition |
| Invalidation condition | Observable condition |
| Horizon | Expected period for the hypothesis to play out |
| Confidence / limitations | Qualitative and evidence-based |
| Next action | Monitor / investigate / route to BFI / no action |

## 7. Relationship with BFI
ESI can identify a potential change in selling pressure or relative strength. BFI must additionally verify that business value is sufficiently intact, valuation offers margin of safety, downside is tolerable, and a disciplined capital plan exists. An ESI signal alone is never a BFI approval.

## 8. Common false positives
- Volume collapse caused by absent buyers.
- A temporary short-covering rally in a continuing downtrend.
- One-off negotiated transactions without ownership evidence.
- Price stabilization caused by trading restrictions or illiquidity.
- Technical divergence during a fundamental deterioration.
- Rumor-driven spikes without official confirmation.
- Benchmark distortion or misaligned trading dates.

## 9. Standard output
Summarize: observed change; hypothesis; evidence for and against; signal status; confirmation and invalidation; relevant fundamental/valuation context; risk implications; and next monitoring action.

## 10. QA and governance
Use PM-09 data controls. Preserve raw observations and calculation parameters. Do not retroactively relabel an unsuccessful signal as successful. Any quantitative threshold must be versioned and tested under PM-04 before production use.
