# FOQ-6 Phase 0.2B-1C-SSI — Access and Data-Rights Qualification

**Version:** 0.1-proposal  
**As-of date:** 2026-12-17  
**Status:** Draft — written provider clarification pending  
**Scope:** SSI MCP access eligibility, permitted use, retention, derived data and technical qualification prerequisites  
**Implementation boundary:** No SSI adapter, live request, credential handling, persistent capture or parser implementation is authorized by this dossier

## 1. Purpose and decision

This phase resolves the two prerequisites that must precede response-schema freeze:

1. a supported, actually usable and user-authorized route to SSI MCP; and
2. written clarity on the permitted use and lifecycle of SSI data in FOQ-6.

The official SSI pages reviewed on 2026-12-17 establish a read-only public-market-data service and OAuth2 sign-in through SSI's official page. They do not, in the public terms reviewed, answer all retention, derived-data, systematic backtesting, bulk-use or redistribution questions relevant to FOQ-6.

**Current decision: QUALIFICATION BLOCKED.** Public documentation is sufficient to describe the product and candidate access path, but not enough to authorize persistent data ingestion or to conclude that FOQ-6 has the requested data-use rights. Silence in the terms is treated as unresolved, not as permission and not as proof of prohibition.

This document is a qualification record and a provider clarification request. It is not legal advice, a license, a provider approval, or an implementation authorization.

## 2. Verified public facts

### 2.1 SSI product and authentication

The current SSI MCP documentation states:

- The documented endpoint is https://mcp.ssi.com.vn/mcp.
- A valid SSI customer account is required.
- Authentication is OAuth2 and must be completed on SSI's official sign-in page.
- The granted scope is read-only access to public market data.
- Phase 1 does not expose account balances, personal portfolio data or trading/order actions.
- SSI describes MCP access as free for eligible SSI customers; charges for the chosen AI platform are separate.
- SSI records technical logs for operations, monitoring and compliance and says it does not log passwords, OTPs or sensitive identifying information.
- SSI may suspend, change or terminate the service for maintenance, upgrades or regulatory requirements.

Official references are listed in section 11. These facts must be rechecked before any later access or implementation decision.

### 2.2 ChatGPT access eligibility

OpenAI's current Help Center article, checked on 2026-12-17, states that custom MCP server connections and full MCP support are available to ChatGPT Business and Enterprise/Edu customers on ChatGPT web. Business workspace admins/owners and Enterprise/Edu admins/owners or authorized users have different creation and publication controls.

The user's currently identified ChatGPT plan is Free. Therefore, the documented ChatGPT custom-MCP connection route is not currently available in this account. SSI's general list of ChatGPT as an MCP-compatible client does not override OpenAI's plan/workspace eligibility.

This finding is specific to the current published ChatGPT custom-MCP route. It does not prove that the SSI endpoint is technically inaccessible from every other MCP-compatible client. SSI's published connection instructions also name Claude and Grok. Any alternative client must be qualified separately; no alternative is presumed configured, connected or approved.

### 2.3 What the public terms do not settle

The SSI terms and related public pages reviewed describe eligible users, public-data scope, OAuth2, read-only permissions, fees, technical logging and SSI's service-control rights. They do not state a sufficiently specific rule for each FOQ-6 use below:

- persistent local storage of raw responses;
- caching, backups and retention duration;
- storage of normalized or transformed observations;
- retention of derived indicators, research outputs, model inputs or backtest results;
- systematic or bulk historical extraction;
- automated scheduled querying and rate limits for this use case;
- internal use for long-horizon investment research/backtesting;
- attribution requirements for stored or derived outputs;
- sharing data or outputs with third-party AI/cloud services;
- redistribution, publication or access by other users;
- deletion obligations after disconnection, authorization revocation or account closure;
- whether a separate written permission or commercial data agreement is required.

A free connection or a public-data description must not be interpreted as a blanket data license.

## 3. Access-path decision matrix

| Route | Current evidence | Status | Required next proof |
|---|---|---|---|
| ChatGPT Free + SSI custom MCP | OpenAI's published custom-MCP availability does not list Free | BLOCKED | A later official eligibility change or a different supported access route |
| ChatGPT Business / Enterprise / Edu web | Listed by OpenAI, subject to workspace permissions and admin controls | POTENTIALLY AVAILABLE; NOT CONFIGURED | Workspace eligibility, permission to create/test custom MCP, user authorization and successful tool discovery |
| Another SSI-listed client (e.g. Claude or Grok) | SSI publishes connection instructions for those clients | CANDIDATE ONLY | User's actual client/plan eligibility, supported OAuth flow, tool discovery and a sanitized schema/sample |
| Independent MCP host/client | MCP endpoint is published, but this project has not qualified a third-party host | NOT QUALIFIED | Host security review, OAuth redirect compatibility, data-processing terms and user approval |

No route may be marked CONNECTED until a user completes authorization in the official SSI flow and the client exposes the real registered tool metadata. Credentials must never be requested in chat, stored in this repository, or copied into logs.

## 4. Data-rights clarification matrix

The following are separate rights questions. A positive answer to one must not be assumed to answer another.

| Data/use category | FOQ-6 requirement | Public SSI terms reviewed | Decision |
|---|---|---|---|
| Manual read-only query for public market data | Retrieve public price/index/fundamental data after OAuth | Expressly within the described MCP service scope | Permitted at product-scope level, subject to valid account/client terms |
| Transient processing in an AI/client session | Temporarily parse and analyze a response without an FOQ-6 persistent store | Platform/client processing is not fully described in SSI terms | Clarification required |
| Raw response persistence | Save exact provider bytes, query metadata, timestamp and hash for provenance/replay | No specific permission, duration or deletion rule identified | BLOCKED pending written clarification |
| Local cache and backups | Retain copies to reduce repeated requests or enable reproducibility | No specific permission or expiry rule identified | BLOCKED pending written clarification |
| Normalized/derived data | Store cleaned OHLCV, matched/negotiated volumes or mapped canonical observations | No explicit retention right identified | BLOCKED pending written clarification |
| Derived analytics | Retain indicators, features, model inputs, chart calculations and research outputs derived from SSI values | No explicit permission boundary identified | BLOCKED pending written clarification |
| Historical backtesting | Reuse accumulated observations for chronological, walk-forward or out-of-sample tests | No explicit permission identified | BLOCKED pending written clarification |
| Systematic/bulk retrieval | Collect all pilot sessions or long historical ranges; paginate repeated requests | Public guide documents tool limits, not a FOQ-6 bulk-use license | BLOCKED pending written clarification |
| Scheduled acquisition | Background refresh, polling or unattended jobs | No FOQ-6 automation permission identified | OUT OF SCOPE; separate approval required |
| Attribution | Display SSI source attribution in internal reports and derived outputs | No complete attribution specification identified | Clarification required |
| Sharing with third-party services | Process responses through an AI/LLM, cloud storage or hosted application | SSI public terms do not fully define downstream processor permissions | Clarification required |
| Redistribution/publication | Share raw/normalized datasets, publish reports or provide third-party access | No explicit redistribution license identified | BLOCKED; no redistribution intended or authorized |
| Private source repository | Include real payloads or data-derived fixtures in a Git repository | No repository-specific rights identified | Do not commit real payloads; use synthetic fixtures only |
| Revocation/deletion | Handle cached/raw/derived data after OAuth revocation or SSI account closure | Access revocation is described; downstream deletion rules are not | Clarification required |

**Default control until an answer is received:** no durable SSI payload storage, no real SSI payload in GitHub/CI, no bulk collection, no scheduled acquisition, no distribution and no claim that normalized SSI observations are replayable. CI continues to use synthetic data only.

## 5. Formal questions to SSI

The provider response should answer the following questions explicitly and identify the governing document or contract clause where possible.

### A. Eligibility and connection

1. Is any valid SSI customer account sufficient for personal, read-only use of SSI MCP, or are there account types, service tiers, jurisdictions or client restrictions?
2. Is the documented endpoint intended for individual users connecting through supported AI clients only, or may a user authorize a privately operated MCP host/client for personal research?
3. Are there per-user request limits, rate limits, concurrency limits, pagination limits or fair-use restrictions beyond the per-tool historical windows in the tool guide?
4. Does SSI provide a stable tool/schema version or change-notification policy so a client can detect breaking changes safely?

### B. Permitted data use and retention

5. May a subscriber retain raw SSI MCP responses in a private local database for personal internal investment research? If yes, what maximum retention period, security controls, deletion obligations and backup rules apply?
6. May the subscriber retain normalized or transformed market observations (for example daily OHLC, matched volume and negotiated volume) after normalization? Are these treated differently from raw responses?
7. May the subscriber retain derived indicators, research calculations, model features and historical backtest results that were computed using SSI data, without retaining the original payload?
8. Is long-term historical collection or repeated pagination for backtesting permitted? If so, what request-rate, date-window, attribution or licensing limits apply?
9. Does SSI distinguish individual interactive lookups from automated, systematic or bulk retrieval? Is a separate written approval or commercial data agreement required for the latter?

### C. Sharing, processing and deletion

10. May the response be processed by the AI/LLM platform selected by the subscriber as part of the documented MCP flow? Are additional restrictions applicable to cloud/third-party subprocessors?
11. What attribution must accompany internally stored observations, derived research outputs or reports?
12. May any raw or transformed data be shared with another person, team, application, public/private repository or external service? If not, what restrictions apply to derived outputs?
13. When OAuth access is revoked or an SSI account is closed, what deletion requirements apply to copies already retained by the subscriber, caches, backups and derived data?

### D. Written authorization

14. If the standard MCP terms do not cover the above use, which SSI department can issue a written clarification or data-use addendum/license? Please identify the approved contact route and any applicable fee.

A generic confirmation that “SSI MCP is free” or “the data is public” is not sufficient to close these questions. The answer must identify which data categories and activities are permitted, restricted or subject to additional approval.

## 6. Draft request to SSI support

Use SSI's official support route referenced by the SSI MCP FAQ/connection documentation. SSI's official Contact Center notice states that, from 2026-10-03, the single support number is **1900 545 471**, operating 24/7; the published call charge is 1,000 VND/minute. Ask the Contact Center to route this request to the SSI MCP product/technical owner and the team responsible for data-use terms. Official notice: https://www.ssi.com.vn/khach-hang-ca-nhan/huong-dan-giao-dich-qua-ssi-contact-center. This request has **not** been sent by this repository change.

**Subject:** Request for written clarification — SSI MCP data use, storage and personal investment research

Dear SSI MCP Support Team,

I am an SSI customer evaluating the official SSI MCP service for a private investment-research project focused on Vietnamese listed equities and market indices.

The intended pilot is limited to public end-of-day market data for VIB, DPM, PVT and VNINDEX. Access would be read-only through SSI's official OAuth flow. I do not intend to access brokerage balances or personal account information, place orders, bypass technical controls, or redistribute raw SSI data.

Before connecting a client for the pilot or implementing any data parser, I would appreciate SSI's written clarification on the following:

1. Whether a valid SSI customer account may use SSI MCP for personal internal investment research through a supported AI client or a privately operated MCP host.
2. Whether raw responses may be retained in a private local database, and any retention, backup, security or deletion limits.
3. Whether normalized observations and derived analytics (including indicators and historical backtest results) may be retained when raw payloads are not redistributed.
4. Whether historical pagination, systematic retrieval or scheduled requests are allowed, and the applicable rate limits or additional licensing requirements.
5. Whether SSI imposes attribution or restrictions on processing data through the selected AI/LLM platform or other cloud services.
6. What obligations apply after OAuth revocation or account closure.
7. Whether a separate written approval, data-use addendum or commercial license is required for any of these uses, and which SSI department can provide it.

I will not store real SSI payloads or begin systematic acquisition until these points are clarified. Any test material can be limited to a small, user-initiated sample, subject to SSI's instructions, and credentials will only be entered on SSI's official authentication page.

Please point me to the applicable terms, policy or written authorization that governs these uses.

Thank you for your assistance.

Kind regards,

[Customer name]  
[SSI customer identifier — include only if SSI requests it through its official secure channel; do not place it in GitHub or an ordinary email unless SSI instructs]

**Security note:** Never include an SSI password, OTP, API token, OAuth code, browser cookie or session file in this email or in the repository. Do not include account identifiers unless SSI requests them through an appropriate secure channel.

## 7. Evidence required to close access qualification

The evidence record must contain:

- the exact client and plan/workspace used;
- confirmation that the client supports the published SSI endpoint and completes OAuth only on SSI's official page;
- a successful tool-discovery result from that client, showing exact registered tool identifiers and input schemas;
- the client's actual response schema or a sanitized sample for the EOD pilot tools;
- the schema/metadata capture date and version or immutable hash;
- confirmation that no password, OTP, bearer token, refresh token, cookie, authorization header or account-private content is present in the evidence;
- a written SSI answer covering the requested data-use categories, or an approved narrower use contract;
- the selected storage mode and retention/deletion behavior;
- an independently approved source-reconciliation sample and tolerance plan.

A screenshot that merely shows SSI MCP as a listed or connected app does not prove response-schema coverage or data-retention permission.

## 8. Conditions before response-schema freeze

Response-schema freeze is a later, separate decision. It may begin only when all of the following are available:

1. A user-authorized client actually exposes the SSI tool metadata.
2. The exact registered tool names, request JSON schemas, response JSON schemas and pagination semantics are captured.
3. A permitted sample is available for VIB, DPM, PVT and VNINDEX, or the provider supplies an equivalent schema/resource.
4. Every field used by FOQ-6 has a confirmed path, type, unit, null/zero meaning and timestamp/price/volume definition.
5. SSI's correction, session-finalization, rate-limit and historical-coverage semantics are documented.
6. SSI has clarified whether the sample/schema itself may be retained and turned into synthetic tests. If not, use a documented, non-retained inspection workflow and synthetic fixtures that do not reproduce provider values.
7. The canonical FOQ-6 schema can represent missing/unknown provider semantics without fabricated zeros or inferred fields.
8. The user explicitly accepts the provider-specific access and mapping decision.

The frozen schema record must include the provider/tool identifier, input schema, output schema, version/hash, capture date, source documentation reference, known optional fields, null semantics, pagination contract and explicit unsupported fields. A tool description alone is not a response schema.

## 9. Conditions before parser implementation

No parser is authorized by this phase. After section 8 is complete and separately accepted, a distinct implementation proposal may specify:

- deterministic parsing of the frozen response schema;
- validation of required/optional fields and unknown fields;
- explicit null, zero, absent and not-applicable handling;
- pagination completeness and duplicate detection;
- instrument identity and effective-dated exchange mapping;
- separate matched and negotiated volume;
- RAW/ADJUSTED price-basis controls;
- timestamp/timezone validation;
- lineage, provenance and conflict retention;
- synthetic offline regression fixtures;
- error/quarantine behavior for schema drift and incomplete responses.

Real response bodies must not be committed as fixtures unless SSI expressly permits that use. No network request, scheduled acquisition, bulk collection, persistent storage or production adapter is included here.

## 10. Gate status as of 2026-12-17

| Gate | Status | Evidence / remaining work |
|---|---|---|
| SSI product scope and official endpoint | DOCUMENTED | SSI overview and connection guide |
| Valid SSI account / OAuth2 requirement | DOCUMENTED | SSI terms and security guide |
| Read-only public-data boundary | DOCUMENTED | SSI terms |
| ChatGPT custom MCP eligibility on current Free plan | BLOCKED | OpenAI documentation currently lists Business and Enterprise/Edu web |
| Alternative client route | NOT TESTED | Select and qualify a supported client; user completes official OAuth |
| SSI written retention/data-use clarification | PENDING | Submit section 6 and retain written response |
| Raw-payload storage permission | UNRESOLVED | No explicit permission identified in reviewed public terms |
| Derived-data/backtesting permission | UNRESOLVED | Written scope required |
| Bulk/systematic retrieval permission | UNRESOLVED | Written scope and rate limits required |
| Redistribution/third-party processing | UNRESOLVED | Written scope required |
| Authorized tool input/response schema capture | PENDING | Requires connected, authorized client or provider-supplied schemas |
| Pilot sample coverage and reconciliation | PENDING | Requires authorized schema/sample and independent comparison |
| Response-schema freeze | NOT STARTED | All prior gates must pass |
| Parser implementation | NOT AUTHORIZED | Separate user-approved implementation decision required |

### Go/no-go rules

- **GO — transient/manual qualification only:** only if SSI's terms or written response permit the exact transient inspection, the user has a valid supported client, the official OAuth flow is completed, and the user separately approves the test. No durable copy or systematic retrieval.
- **GO — persistent internal research:** only if written SSI permission explicitly covers the intended raw/derived data categories, retention duration, backtesting and any third-party processing, and the user approves the storage design.
- **NO-GO:** if permission remains ambiguous, the access route is unsupported, the required response schema cannot be obtained lawfully, or any required field semantics remain unknown.

## 11. Official references

- SSI MCP overview: https://mcp.ssi.com.vn/docs/
- SSI connection guide: https://mcp.ssi.com.vn/docs/ket-noi/
- SSI terms of use: https://mcp.ssi.com.vn/docs/dieu-khoan-su-dung/
- SSI connection security: https://mcp.ssi.com.vn/docs/bao-mat/
- SSI FAQ: https://mcp.ssi.com.vn/docs/faq/
- SSI Contact Center notice (effective 2026-10-03): https://www.ssi.com.vn/khach-hang-ca-nhan/huong-dan-giao-dich-qua-ssi-contact-center
- SSI tool guide: https://mcp.ssi.com.vn/docs/huong-dan-tool/
- OpenAI Help Center — Connecting custom MCP servers in ChatGPT: https://help.openai.com/en/articles/12584461-connecting-custom-mcp-servers-in-chatgpt
- Previous SSI qualification dossier: docs/PHASE_0_2B_1A_SSI_PROVIDER_QUALIFICATION.md
- Previous SSI field-mapping proposal: PR #12, docs/PHASE_0_2B_1B_SSI_FIELD_MAPPING.md

All external product, plan, terms and data-rights facts must be rechecked when the provider responds and before any implementation decision.
