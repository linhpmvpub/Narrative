# Database and engine value study — 2026-12-02

This is an isolated architectural comparison authorized by the user. It does not
promote a frontier model, change production decisions, or enable delivery. Company
relevance and investor attention are primary; narrative and price prediction are
not required targets. Preserve the current reader → database/engine → writer default
until evidence supports a separate decision.

## Arms and what each difference means

| Arm | Information and decision maker |
|---|---|
| A | Frontier model, full article and original background documents; no proprietary structured graph or engine suggestions. |
| B | Same model, full article, same original documents, plus structured company knowledge with source IDs and explicit unverified priors. Model decides. |
| C | Same frontier model used as a source-only reader; frozen database and current engine decide. Retain reader failures and engine holds. |
| D | Current local reader, same database and engine. Baseline; no faster experimental reader promoted. |

A and B use the exact same task, target universe, primary evidence and output
contract. No graph-derived candidate shortlist may hide companies from A. Every
article is evaluated against every frozen company. B adds structured knowledge,
including any explicitly disclosed priors: B−A measures that package's value, not
just JSON formatting. A receives the original documents behind those records;
provenance IDs are checked, but semantic completeness still requires source audit.

C−B compares decision workflows, **not isolated engine weights**: C has an extraction
bottleneck that B's direct reading does not. C−D compares reader configurations
through the same engine. Diagnose extraction coverage before attributing a loss to
the relationship database. A/B are not forced through current lexical/actor matching
gates. All arms use common literal-citation and output validation; this checks source
integrity, not whether a claim is entailed or an economic relationship is true.

## Two tracks, never combine their scores

1. **Matched evidence**, implemented first: provide all frozen background documents
   to A/B. This is a controlled evidence ceiling, not a test of ordinary retrieval.
   Freeze sources, database, policies, models, budgets and code before predictions.
   Preflight actual context capacity; do not silently truncate A's longer documents.
2. **Operating-budget retrieval**, subsequent experiment: same searchable source
   universe, freshness and money/time cap; generic document retrieval for A versus
   database retrieval for B/C. Freeze query/search/index policies before calls.
   Account for indexing, updates, failures and full end-to-end cost. The first track
   must not claim to measure this track or total market crawler coverage.

## Cohort and sequence

- Target 100 unused economic-event clusters, five current companies. One canonical
  complete article per cluster and all company pairs, not only predicted matches.
- Stratify selection before predictions: results/backlog; supply/capacity/shipment;
  customer demand/financing; policy/access restrictions; input prices; competition/
  software/product announcements; routine or unrelated hard negatives. Report the
  achieved counts, failed captures and selection bias. Do not manufacture positives
  or novelty to fill a quota. Start with a small fresh pilot to verify execution;
  pilot labels are then exposed and excluded from the confirmatory cohort.
- Screen URL, body, title and economic overlap with all prior evaluations and raw
  SEC/profile evidence. Store the review evidence. A hash or a new URL alone does
  not prove unseen economic content. Historical sources with current profiles are
  retrospective current-knowledge tests, not point-in-time forecasting backtests.
- Share the evaluation clock and freshness task with A/B. Historical articles held
  by engine news-age rules cannot be scored against an unrestricted timeless LLM
  task and interpreted as failed economic reasoning. Diagnose that hold separately;
  do not secretly relax production cutoffs or backdate current profiles.
- Lock model route and actual context/output allowances before calls. Store full
  prompts, raw responses, identity, failures and timings. Unknown provider billing,
  model revisions or inference time remain null; agent job wall time is different.
- Seal all four arms, including failures, before releasing blind packets. Two
  independent AI contexts see only source/background documents, target identities
  and the fixed rubric; no structured graph, weights, predictions or peer labels.
  Context isolation is not a separate filesystem sandbox. Label agreement is an AI
  reference, not human gold; disagreements remain unresolved. Human audit is needed
  before a product/investment decision is presented as independently validated.

## Measurements and decisions

Keep COMPANY_EFFECTIVENESS_V1 (60% relevance F1, 40% priority F1, each weighted by
resolved reference fraction) as the readable score. Report it on this cohort only;
it is not comparable with the old 120-unit score as an improvement. Report
TP/FP/FN/unknown and availability separately. Unavailable/abstained predictions
remain in the denominator as missed positives for operational recall; do not count
them as successful negative classifications. Also show conditional accuracy and
prediction coverage. An incomplete arm cannot become a full-cohort model result.

Primary comparison: unique useful priority items at the same fixed per-company
push budget; show false and unresolved items within that budget, including slots
left empty. Rank must be supplied before labels; stable ID breaks equal ranks.
Bootstrap **whole clusters**, paired across arms, with a fixed seed. Include
company/stratum counts and differences; few clusters or unresolved truth means
inconclusive. No tuning on labels and no significance claim from repeated company
pairs as independent samples. Report citation-integrity failures separately from
semantic unsupported-claim rates; the latter needs blinded claim review and is
not inferred from literal quote matches.

Record cost and latency per accepted useful item only when the complete measured
scope is available. Do not call missing costs zero. Keep database maintenance time,
retrieval cost, writer faithfulness, real-user usefulness, causal magnitude and
horizon explicitly unmeasured until measured in their own tracks.

Predeclared practical signal: at least 5 percentage points more useful items per
budget slot, paired 95% interval above zero, without more false priority items or
lower operational recall. This is an experiment decision aid, not a release gate
or a power calculation. A small pilot cannot satisfy the confirmatory decision.
If B improves A but C does not improve B, consider retaining the database and
simplifying the engine. If neither adds reliable value, do not broaden the graph
as a default response. If evidence is uncertain, report uncertainty rather than
declaring the proprietary approach superior.

## Local execution contract

`python -m engine.evaluation.architecture_study --help` exposes freeze, import-arm,
seal, reference and score. Inputs and all packets belong under ignored
`source-cache`; only code, synthetic tests and aggregate reports may be committed.
The harness does not call a model, upload documents, run notification delivery or
implement the operating-budget retrieval track. Import receipts must pin raw model
outputs and execution metadata. Failed runs are explicit; replacement outputs need
a new experiment, never an overwrite. A sealed study re-verifies its files before
labels or scoring. The source audit and actual runner are separate responsibilities,
not claims implied by a successful import.
