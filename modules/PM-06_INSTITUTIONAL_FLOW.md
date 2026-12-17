# PM-06 — INSTITUTIONAL FLOW
**Version:** 1.0-draft  
**Status:** Draft — pending user review

## 1. Purpose
Analyze observable changes in ownership and trading activity by foreign investors, funds, insiders, major shareholders, and other institutions. The module distinguishes reported facts from interpretations of intent.

## 2. Flow categories
Keep separate:
1. Matched-market trading.
2. Negotiated transactions.
3. Foreign investor transactions.
4. ETF/fund creations, redemptions, and disclosed holdings.
5. Insider and related-party transactions.
6. Major shareholder transactions.
7. Placements, rights issues, ESOPs, and other issuance/dilution events.

Do not combine categories unless the data definitions permit reconciliation.

## 3. Evidence hierarchy
Prioritize exchange/issuer disclosures, regulatory filings, fund reports, and credible data vendors. Record publication date, transaction date, registered quantity, actual completed quantity, and source.

Distinguish:
- Registered intention versus completed trade.
- Buyer/seller identity disclosed versus unknown.
- Direct ownership versus beneficial ownership where evidence exists.
- Gross activity versus net flow.
- Matched versus negotiated value.

## 4. Ownership-change windows
Where data coverage permits, calculate changes over 30/90/180 calendar days or clearly defined trading-session windows. Record beginning/ending shares, percentage ownership, denominator/share-count changes, and corporate actions.

For funds/ETFs, track reported holdings and rebalance events. Do not infer daily fund flows from stale holdings snapshots.

## 5. Interpretation framework
Classify evidence as accumulation, distribution, neutral, or indeterminate. Consider:
- Price and volume response.
- Repeated activity and persistence.
- Counterparty identity and disclosed relationship.
- Ownership change after transaction completion.
- Context: index rebalancing, block transfer, strategic investment, collateral, restructuring, or other possible purpose.

High negotiated volume alone is not proof of accumulation or distribution. If counterparties or purpose are unknown, retain an indeterminate classification.

## 6. Insider and governance risk
Review director, executive, related-party and major-shareholder transactions; compare registrations with completion notices. Flag repeated cancellations, unusual timing, conflicts of interest, pledging disclosures where public, and governance concerns without alleging misconduct absent evidence.

## 7. Standard output
| Field | Required content |
|---|---|
| Entity / ticker | |
| Transaction type | Matched / negotiated / insider / fund / foreign / issuance |
| Disclosure and transaction dates | |
| Quantity / value / ownership change | |
| Counterparty / identity status | |
| Source and timestamp | |
| Price/volume response | |
| Interpretation | Accumulation / distribution / neutral / unclear |
| Confidence and missing evidence | |

## 8. Integration and QA
Feed verified ownership/flow findings into PM-01 Layer 5, CIOI, PM-07 portfolio risk, and ESI where relevant. Reconcile transaction dates, share counts, corporate actions, and disclosure status. Never invent counterparties or attribute trades without evidence.
