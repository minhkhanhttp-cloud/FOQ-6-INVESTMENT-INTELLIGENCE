# PM-09 — QUALITY ASSURANCE
**Version:** 1.0-draft  
**Status:** Draft — pending user review

## 1. Purpose
Prevent data errors, unsupported claims, calculation mistakes, and misleading conclusions from entering investment analysis.

## 2. Market-data checks
For each ticker/market input verify:
- Ticker, exchange, trading date, timestamp and time zone.
- Open/high/low/close and adjusted versus unadjusted basis.
- Matched volume/value versus negotiated volume/value.
- Units, currency, decimal separators, and trading-session alignment.
- Corporate actions: dividends, splits, rights, bonus shares, and other adjustments.
- Missing sessions, duplicate records, stale quotes, suspensions, and outliers.

## 3. Source hierarchy and reconciliation
For Vietnam equities, prioritize Vietstock Finance and Vietstock StockChart as the user's preferred starting sources, while cross-checking official exchange/issuer disclosures and other credible sources when needed. Do not assume a preferred source is always complete.

For crypto, use the preferred 24HMoney source when appropriate and record venue, quote currency, and timestamp.

When sources disagree:
1. Display the conflicting values and source timestamps.
2. Check definitions, adjustments, trading venue, and data delay.
3. Identify the most authoritative applicable source.
4. Request user confirmation if a key input remains ambiguous.
5. Avoid a strong conclusion until material uncertainty is resolved.

## 4. Financial-statement checks
Verify:
- Reporting period and publication date.
- Consolidated versus parent-only statements.
- Audited, reviewed, or unaudited status.
- Currency and units.
- Restatements and accounting-policy changes.
- EPS denominator, share count, and dilution.
- Cash-flow reconciliation and one-off items.
- Comparability across periods and peers.

## 5. Uploaded-file checks
Before analyzing uploaded datasets inspect:
- File names, sheets, schema, date range, row counts.
- Data types, units, missing values, duplicates.
- Date sorting, frequency, and corporate-action treatment.
- Whether fields are raw, adjusted, calculated, or user-labeled.
- Alignment across files and tickers.

Do not infer missing columns or fabricate observations. Report any excluded rows and transformation rules.

## 6. Calculation and model checks
Recalculate key ratios and verify formulas, units, and denominators. For indicators, document parameters and initialization rules. For backtests, include chronological splits, look-ahead/survivorship controls, fees, taxes where applicable, slippage, liquidity, and execution feasibility.

Do not call a model validated based only on in-sample fit. See PM-04 for the validation protocol.

## 7. Claim and citation checks
For every material factual claim:
- Identify source and publication date.
- Distinguish primary source from commentary.
- Separate fact, user-provided input, calculation, assumption, forecast, and opinion.
- Ensure the source actually supports the claim.
- Label rumors and unverified reports.
- Avoid unsupported causal attribution.

## 8. Pre-publication checklist
- [ ] Correct ticker, exchange, date, and price basis.
- [ ] Source and retrieval timestamp recorded.
- [ ] Units and volume definitions checked.
- [ ] Corporate actions considered.
- [ ] Financial statement period and basis verified.
- [ ] Calculations independently checked.
- [ ] Forecast assumptions and sensitivities disclosed.
- [ ] Conflicting evidence and data gaps stated.
- [ ] Scenarios total 100% when probabilities are used.
- [ ] Action plan matches horizon, capital, and risk constraints.
- [ ] No unsupported certainty or fabricated validation claim.

## 9. Severity and response
- **Critical:** wrong ticker/date/price basis, material source error, leakage, or calculation flaw that could reverse the conclusion. Stop and correct before publication.
- **Major:** material missing data or unresolved inconsistency. Qualify the conclusion and request confirmation.
- **Minor:** formatting or non-decision-critical omissions. Correct and record as needed.

## 10. Standard QA record
Record the dataset/version, checks performed, exceptions found, corrections, unresolved limitations, reviewer status, and date. QA does not guarantee correctness; it documents controls and known residual risk.
