# Company relevance, business events and editorial priority

Implemented 2026-11-29 in `NORMALIZED_COMPANY_ASSESSMENT_V4`. Follow the
[reader/engine/writer contract](reader-engine-writer.md) and
[coverage protocol](coverage-diagnosis-and-source-pilot.md). This extends the
normalized experimental path; it does not switch the live feed to an LLM pipeline.

## Separate decisions

`relevant` records accepted company scope. `push_candidate` is the existing
editorial priority decision, not permission to deliver. `delivery_authorized`
is always false. Existing `selected` and `priority` fields remain compatible.
The writer packet carries these distinctions, source fact IDs, graph paths and
unknown parameters. Finalization rechecks the current engine decision and citations;
the writer cannot grant priority or delivery permission.

Scoped market documents (strategy, policy, assessment or outlook) can be related
to a company's reviewed data-center/AI-compute exposure without being an operating
development. The catalog requires a literal linked actor/action/object, market,
compatible profile event contract, valid graph route and review clocks. These
documents receive `SOURCE_CONTEXT` and no push priority. This is a bounded document
context family, not general support for every opinion, market or financing-risk story.
An optional comma after a fully extracted actor is punctuation, not another actor;
intervening named parties or unsupported modifiers still fail the role contract.

## Business catalog

`config/normalized-business-v1.json` supplies versioned, ticker-independent rules.
Only the reviewed issuer-name list supplies identity matching; the reader's group
label is not authority. Source identity and financial truth remain unverified.

| Family | Literal source evidence | Interpretation boundary |
| --- | --- | --- |
| Reported results | Issuer reports/posts/records revenue, earnings, margin or results | Forward reporting remains calendar context; no invented comparison or magnitude |
| Reported backlog | Issuer reports/discloses backlog, bookings or order book | Backlog is not recognized revenue; timing and conversion remain unknown |
| Shipment status | Issuer halts, delays, resumes, starts, increases or reduces shipments/deliveries | Shipment status is not end demand or realized financial impact |
| Product shipment | Issuer ships/delivers a hardware product in the supported asset classes | Planned shipment remains forward-looking; software/update/email delivery excluded |

Roles must be in one bounded source window with checked offsets. Financial/backlog
actions can contain their metric object (for example, “sees revenue double”).
Otherwise the action and object require a direct bounded bridge. A second clause
cannot donate an object. Negation, uncertainty or background can retain company
context but cannot become a push candidate. A broad future-results hold is
conservative: substantive forward guidance may be held until a dedicated contract
separates it from an earnings-calendar notice.

When this normalized issuer contract accepts a fact, it replaces the duplicate
legacy issuer route for that rule. Other legacy contracts remain in place.
Company/profile availability, enabled state, source freshness, withdrawal and
review clocks still apply. There is no fallback company alias in code.

## Measured scope and next work

The fixed exposed AI reference improves from 29.46 to 33.82 through three company
context decisions in one cluster. Priority is unchanged. Business contracts add
structured evidence to two already-selected source/company events; their synthetic
tests do not demonstrate new real-source recall. See the
[iteration report](../reports/context-business-2026-11-29.md).

Remaining work: full-body reader evaluation with unused diverse sources, sourced
issuer aliases, product-as-subject and product ownership, peer-results exposure,
explicit backlog assertions/periods, availability versus shipment versus licensing,
then writer fidelity and local draft-feed/correction. Do not repeatedly tune grammar
against this same 24-source reference or present it as a new blind test.
