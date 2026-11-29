# Coverage diagnosis and full-source pilot

Current development order, accepted 2026-11-29. Read with
[product direction](../codex/PRODUCT_DIRECTION.md),
[workflow](../codex/DEVELOPMENT_WORKFLOW.md) and the
[reader/engine/writer contract](reader-engine-writer.md).

## Purpose and authority

The company product must surface useful direct and conditional information with a
source-backed explanation. A relevant article does not automatically deserve a push.
The LLM reads and normalizes source statements; reviewed database exposures and the
engine decide company scope and priority; the writer verbalizes immutable decisions.
Keep source assertions, graph hypotheses and measured financial effects separate.

Do not make repeated grammar patches on the exposed 24-source cohort the principal
development loop. Diagnose stage coverage, improve shared semantic event contracts,
and test new complete sources before claiming generalization. Existing lexical and
typed routes remain regression evidence; this document does not change runtime policy.

## Diagnose omissions before changing rules

Pin the input cohort, reference, profiles, reader facts and predictions. Join by exact
company-unit ID; derive misses from the unchanged reference and predictions, not a
handpicked failure list. Require one ledger row for every false negative, no extras.
Count economic clusters separately from company units and fact/binding rejections.

Each private row records source text/revision, fact IDs/spans, profile scopes and edges,
mechanism rejection traces, reference rationale, an exclusive triage category,
nonexclusive contributing hypotheses, and the next discriminating test. Categories:

| Primary triage category | What to inspect | What must not be inferred |
| --- | --- | --- |
| Context coverage | Policy/background/opinion/risk context versus operating events | Context is confirmed disruption or automatically a push |
| Event and role contract | Organization/product, action, object, status, measures, periods; engine family support | Every omission is an LLM error or missing edge |
| Profile scope | Reviewed product/market/relationship applicability and temporal membership | A broad AI theme establishes every company's exposure |
| Source/identity context | Full article availability and source-backed organization/business identity | Missing source roles can be filled silently from a graph |

These are priorities for investigation, not proven root causes. An engine hold is an
observed decision, not proof that the source or reader was wrong. A single unit may
have several blockers. Preserve explicit `UNKNOWN` and distinguish source omissions
from correct abstentions or disputed editorial boundaries. Do not relabel a benchmark
case simply because current policy rejects it. Only an isolated counterfactual with
all other inputs pinned can support a narrower causal claim; still test that change
on unused events. Compare production and shadow on identical units to retain losses.

## Acquire complete sources without contaminating the next evaluation

1. Declare topic strata and candidate selection before predictions. Include routine,
   background, conditional, negative and out-of-scope content, not only obvious wins.
   Record failed sources and resulting bias. Do not substitute RSS teasers for bodies.
2. Archive original HTTP bytes, visible text, URL, actual retrieval time and hashes.
   Respect failures such as HTTP403. Review complete substantive article boundaries,
   including qualifications, forward-looking statements and footnotes. Keep original
   bytes; distinguish boundary review by the implementation agent from independent labels.
3. Keep publication date precision explicit. A compatibility timestamp for a date-only
   source is not its actual publication time. Availability is actual capture time.
   A historical article evaluated with current profiles is not a point-in-time backtest.
4. Check canonical URL, title, body similarity, mirrors and economic-event identity
   against previous development/evaluation data **and raw HTML/text/SEC/profile sources**.
   A new URL can repeat a transaction already in an annual report. A known supplier
   identity alone need not exclude a genuinely new factory-opening event. Inspect
   both similarities and differences; neither URL inequality nor a low similarity
   score proves independence. Report the exact search scope and remaining uncertainty.
5. Lock the selected source manifest before predictions. Freeze a production baseline
   separately from the normalized-reader experiment; labels require a later, complete
   prediction freeze for the track being evaluated. A small source pilot is not the
   final 100-cluster study. New sources with no labels have no accuracy score.
6. If later exposure review finds overlap, preserve the old freeze and mark it
   superseded before labels. Create a new manifest/freeze; never edit sealed artifacts
   or quietly count the removed event. Keep raw sources, per-case traces and labels local.

## Next implementation gates

First separate the two company decisions: `relevant context` and `priority candidate`.
Use shared, sourced business scope for context; do not require a completed operating
event merely for relevance. Preserve uncertainty, provenance and opt-in graph contracts.
This is a development target, not a new permissive fallback in the current engine.

Then normalize shared event families: results/backlog; product availability/shipments;
licensing requests/approvals/restrictions; financing commitments versus risk commentary.
Carry organization/product roles, affected assets/markets, assertion type, phase,
attribution and source measures/periods. Do not invent numeric values or require them
merely to recognize relevance. Database edges decide direct/conditional company exposure;
the writer cannot upgrade forecasts to orders, commitments to delivery or context to push.

For each change, report source availability, extraction completeness, candidate coverage,
engine relevance, priority and writer fidelity separately. Compare context and priority
on unchanged references; keep unknown labels unresolved. Require renamed-entity and
cross-family negative tests, both frozen production benchmarks, shadow replay and the
quality gate. Proceed to the unused 100-cluster freeze only after full-source ingestion,
normalization and source citation fidelity are reproducible. Then obtain separate blind
AI reviews, explicitly not human gold; do not generate labels in the implementation context.

Current evidence and limitations: [coverage audit report](../reports/coverage-audit-2026-11-29.md).
Data remain local; live notifications and synthetic live delivery remain disabled.
