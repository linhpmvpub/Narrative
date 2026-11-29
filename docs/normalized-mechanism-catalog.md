# Normalized source events and reviewed company mechanisms

The local reader workflow now uses `NORMALIZED_COMPANY_ASSESSMENT_V3` and
`config/normalized-mechanisms-v1.json`. The reader supplies literal actor/action/asset
spans. The engine interprets supported events against existing profile contracts;
the reader's event-group label is diagnostic, not authority to select a company.

V3 adds [source event context](source-event-context.md) for priority only: a bounded,
same-actor coordinated project detail may make an exploratory intent noteworthy while
preserving its exploratory phase. It cannot select new companies or manufacture graph
facts. Supporting source fact IDs become mandatory writer citations. Generic intent
without qualifying linked detail retains the V2 context-only behavior below.

## Bounded v1 coverage

| Source event | Required existing profile scope | Playbook |
| --- | --- | --- |
| Facility construction, opening, expansion or contraction, including explicit footprint/capacity scaling | Data-center facility/infrastructure activity and demand exposure | capacity |
| Compute deployment or installation | AI-compute or explicitly sourced named product | demand |
| Financing committed/obtained for a deployment asset | Declared financing activity or exact project-finance relationship | financing |
| Product integration | Explicitly sourced named product and integration activity | technology |
| Deployment plan or proposal | Declared facility/infrastructure/compute-deployment scope, literal named actor and operating asset | capacity |
| Exploratory deployment intent | Declared facility/infrastructure scope; remains context, not attention | capacity |
| Capital spending change | Operating asset explicitly scoped to data centers/AI compute, with a capital-spending measure and reviewed deployment exposure | capacity |
| Compute access restriction | Opt-in access contract with exact sourced relationship, literal restricting participant and company/resource object | policy |

The JSON policy contains reusable verbs, market terms, role-link constraints and
supported event mappings. It contains no tickers, real headlines, company names,
reference labels or learned financial coefficients. Company/product applicability
remains data in the reviewed profile. Adding a company does not add code branches.
The existing mechanism playbook supplies channel descriptions, conditions and
required parameters; missing parameter values remain UNKNOWN.

Plan/intent/capital extension (2026-11-29): `DEPLOYMENT_PLAN` stays FORWARD_LOOKING;
`DEPLOYMENT_INTENT` stays EXPLORATORY_INTENT and cannot set priority through its trace.
The current policy is re-read for attention. Named actors and scoped assets are required;
neither an unnamed corporate budget nor a market keyword in another clause supplies scope.
Capital budgets/expectations remain forward-looking. Capital spending is an exclusive
asset class, so a broad capacity or financing verb cannot relabel the same budget as an
operating facility or capital raised. Investment returns, profits, customer targeting,
software and components do not establish a deployment event. This is a shared linguistic
policy, not a calibrated economic effect or proof that a proposal will be executed.

## Processing and authority

1. Verify source version, hash, availability/status and literal fact positions.
2. Translate role offsets within the original passage; do not create a rewritten
   sentence or borrow words from a title, different assertion or unrelated clause.
3. Check action–asset linkage, phase/negation, operating asset versus software or
   component, actor versus possessive/customer context and passive agent roles.
4. Match a declared event/market/product scope. Reuse profile review clocks, exact
   exposure and membership paths, source-backed edge status, entity reference,
   vendor/infrastructure constraints and the common routing contract.
5. Produce a company discovery and shared ordinal attention assessment. The source
   actor is distinct from the company with conditional demand exposure. An operator
   is not automatically a customer or technology supplier. No verified orders,
   financial magnitude, price prediction, sign or horizon are created.
6. Project optional narratives after the company decision. The writer packet separates
   reader interpretation from engine mechanisms and includes conditions/unknowns.
   Finalization recomputes current decisions; a changed catalog invalidates a pending
   draft. Exact citations alone do not verify generated prose.

Typed activity/project-finance bindings in this workflow cannot fall back to the
old lexical matcher after a catalog rejection. Additional unsupported scope contracts
are held explicitly. Other bindings and direct-issuer contracts retain their current
paths; price thresholds and actor-free commodity handling are unchanged.

Access bindings with an explicit relationship ID now also use normalized roles, with
no lexical fallback after rejection. See [normalized access](normalized-access.md).
Legacy access profiles lacking the exact relationship opt-in retain their existing
path. The source must report a restriction, not merely a license application, permit,
approval or shipment change; these remain distinct mechanisms.

Trace records distinguish a mechanism's scope check (`allowed`) from final discovery
acceptance after freshness/fact binding (`discovery_accepted`). Trace counts repeat per
profile/rule/fact and must not be reported as counts of unique source errors. The current
catalog hash participates in engine decisions and writer revalidation.

## Evidence and limitations

Synthetic rename/metamorphic, negative-scope and lifecycle tests establish contract
behavior, not market usefulness. Initial catalog replay on 24 sources/51 reader facts
recovered no additional real matches (8.73/100). Adding the shared capacity-scaling
family recovered three company contexts from one source cluster (19.96/100). An
infinitive headline remains a plan even if the reader called it REPORTED; footprint
scaling is not revenue/profit/price scaling. No number or financial coefficient is
calculated from words such as double/triple/halve. The gain is exposed development
evidence from one cluster, not a new independent quality study.
Production company score remains 10.64 and legacy regression score 25.18. These are
exposed AI references, not fresh blind/human evidence or product completion percentages.

The subsequent plan/capital extension scores 24.85 on the same pinned facts, adding
three context-only company units from one additional source cluster. Priority metrics
remain unchanged. The added real cases exercise exploratory intent, not capital spending;
capex/firm-plan coverage is currently supported by synthetic contract tests. See the
[follow-up report](../reports/operating-plans-2026-11-29.md).

This is a bounded source-role consumer, not a complete semantic event parser. It
still uses shared linguistic rules, rejects ambiguous role links and does not resolve
cross-sentence references. It cannot recover assertions omitted/misclassified by the
reader, create missing profile scopes, or validate generated Vietnamese wording.
Expand common event families and sourced scopes using stage-level evidence; do not
weaken the source/graph boundaries to fit individual missed headlines.

The workflow remains local preview only. No feed/queue promotion, real notifications,
new model/provider calls or cloud data upload is introduced by this catalog.
