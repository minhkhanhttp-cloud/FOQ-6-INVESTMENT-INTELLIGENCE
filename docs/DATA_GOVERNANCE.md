# Data Governance

## Required metadata

For each dataset, record:
- dataset name and description;
- ticker/universe and market;
- date range and frequency;
- source and source URL or document reference;
- retrieval timestamp and timezone;
- units, adjustment basis, and corporate-action treatment;
- missing values, known limitations, and validation status.

## Rules

- Prefer primary disclosures for company facts and official market sources for exchange data.
- SSI MCP is the preferred primary provider for Vietnamese market data when the required field is available, fresh and semantically qualified, reflecting the user's explicit preference. Cross-check material facts against official exchange publications and issuer disclosures. Vietstock Finance is a supplementary comparison source; VNDirect MCP and other qualified providers are secondary alternatives. This operational priority does not supersede official-source authority or field-level validation.
- Do not assume MCP access or a free/public-data label grants durable storage, bulk extraction, backtesting, redistribution or retention rights. Record the applicable terms and obtain explicit provider clarification/license where needed before persistent collection. See `PHASE_0_2B_1A_SSI_PROVIDER_QUALIFICATION.md`.
- Preserve raw inputs separately from cleaned and derived datasets.
- Never mix adjusted and unadjusted prices without explicit labeling.
- Do not commit credentials, personal identifiers, brokerage account data, or private user datasets.
- Record all transformations so results can be reproduced.

## Canonical contract

Use `DATA_DICTIONARY.md` as the shared field/unit/provenance definition and `../schemas/market_observation.schema.json` as the draft machine-readable observation schema. Preserve raw, normalized and derived layers separately. Every derived record must retain formula/version, input lineage, lookback window and calculation timestamp. See `MODULE_INTERFACES.md` for cross-module handoff and blocking rules.
