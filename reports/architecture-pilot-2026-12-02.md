# Database/engine comparison: actual Codex pilot — 2026-12-02

The executed pilot **does not demonstrate added value from structured knowledge**
over a strong analyst supplied with the same original evidence. The current
reader → engine workflow loses substantial company coverage. This is a diagnostic
finding on four articles, not proof that databases are unnecessary or that frontier
models achieve perfect market accuracy. Production behavior remains unchanged.

## Scope and controls

- Four newly captured complete text articles, five companies, 20 article/company
  units per arm. Related product families had appeared in earlier work: mode
  **DEVELOPMENT**, not an untouched 100-economic-cluster confirmation.
- A receives articles and 64 original company-evidence excerpts (121,716 characters).
  B receives exactly that material plus structured company knowledge. The excerpts
  cover every existing reviewed quote with surrounding context, selected before
  predictions and independently of these articles. They are **not full filings**
  or a generic retrieval baseline. Selection from existing database evidence is a
  remaining design dependency; the database's evidence-curation value is not removed
  from A and is not measured by B−A.
- C receives source-only BODY passages via Codex, then the frozen native engine and
  profiles decide. D uses the current local Qwen3:4b reader and the same engine.
  All 40 logical requests and 230 BODY passages remain in the accounting. A/B see
  complete canonical text, including headings/context; C/D's extraction scope differs.
- User explicitly authorized selected evaluation packets through Codex. Actual
  hosted model revision, seed, temperature, token billing and inference-only timing
  are unavailable. These results characterize the available **Codex agent workflow**,
  not a reproducible, independently identified frontier API model.
- Predictions for all four arms, including unavailable units, were sealed before
  two new isolated AI reviewers received source/background evidence and a fixed
  rubric. Neither reviewer received predictions, structured graph or peer labels.
  They agreed on all 20 relevance/priority labels: 10 relevant, five priority.
  Both reviewers use the same available model family/interface as A/B; correlated
  judgment and rubric preferences remain possible. This is **not human gold**.

## Measured results

Scores use the predeclared COMPANY_EFFECTIVENESS_V1: 60% relevance F1 + 40%
priority F1, adjusted for unresolved labels. C/D scores are **operational scores
including failed articles**, not complete-cohort measures of model reasoning.

| Arm | Valid predictions | Relevance TP / FP / FN | Priority TP / FP / FN | Score / 100 | Useful priority items / 10 budget slots |
|---|---:|---:|---:|---:|---:|
| A: Codex + original evidence | 20/20 | 10 / 0 / 0 | 5 / 0 / 0 | 100.00 | 5/10 |
| B: Codex + same evidence + structured database | 20/20 | 10 / 0 / 0 | 5 / 0 / 0 | 100.00 | 5/10 |
| C: Codex reader → database/engine | 15/20 | 0 / 1 / 10 | 0 / 0 / 5 | 0.00 | 0/10 |
| D: local Qwen reader → database/engine | 0/20 | 0 / 0 / 10 | 0 / 0 / 5 | 0.00 | 0/10 |

A/B made identical relevance and binary priority decisions; 15 attention ranks
differed, without changing budgeted results. No literal citation-integrity failures
occurred in A/B. Literal matches do not establish claim entailment or economic truth.
D's unavailable negative units are not counted as correct negatives.

The paired cluster bootstrap gives useful-per-slot differences B−A = 0 (95%
resampling interval [0, 0]), C−B = −0.50 ([-1.00, 0.00]), C−D = 0 ([0, 0]).
These are four-cluster descriptive intervals, **not evidence of equivalence**.
Every priority-positive unit belongs to one article; five companies do not create
five independent priority events. The budget did not force meaningful competition
among priority articles. No confirmatory practical signal or promotion is claimed.

## Where the workflow loses information

1. **Article-wide failure propagation.** C completed 39/40 packets structurally,
   with 146 accepted assertions and one rejected assertion. The reader assigned a
   collaborator after the verb the same ACTOR role as the coordinated subject;
   the compiler rejected that joint-subject construction. The locked policy holds
   the entire article, making five company units unavailable. This article contains
   all five reference priority positives. Structural acceptance is not extraction
   accuracy; no independent assertion-by-assertion recall was measured.
2. **The hold is not the only bottleneck.** A separately labeled, posthoc diagnostic
   reused existing accepted facts and decisions while ignoring the article-wide
   hold. It recovered only two of ten relevant company units, retained one false
   match and found zero priority units (diagnostic score 18.46). It made no model
   calls, repairs, rule changes or replacement predictions. It is not a safe-release
   recommendation or a new primary arm.
3. **Company/product context does not reliably reach company discovery.** In the
   accepted facts, named product capabilities are often BACKGROUND with a null
   organization actor. That can be a valid source representation, but the current
   engine still needs a supported event/role/profile contract to discover the
   company. Two context articles account for five missed relevant units even when
   reading is structurally complete. Traces include legacy contracts, role/market
   requirements and unsupported action/object combinations. Trace frequencies are
   diagnostic observations, not separate causal attribution or missed-case counts.
4. **A broad exposure rule still overmatches.** The sole operational C selection
   maps a general architecture/access/governance statement to an infrastructure
   company. Both independent reviewers mark that company pair unrelated. A shared
   exposure must require a source-specific business connection; sector vocabulary
   alone is insufficient. Do not solve this with a ticker exception.
5. **Small local-reader reliability is presently inadequate for this contract.**
   D produced nine completed call receipts: seven PARTIAL, two COMPLETED. All four
   articles had already failed the locked full-article criterion. Remaining 31
   requests were recorded as SKIPPED_AFTER_ARTICLE_FAILURE. One in-flight request
   was interrupted only after an earlier packet had already failed that article.
   This posthoc execution short-circuit preserves article availability outcomes,
   but prevents claims about full-source extraction quality or reading latency.

All five profiles were available at the frozen clock; no binding/discovery expiry
or disabled binding explained these results. Native runtime/profile fingerprints
were verified unchanged. News aging is not the observed cause here. The evidence
does not isolate engine weights, database scope, source granularity and reader
semantics into independent effects; C−B measures their combined workflow.

## Timing, cost and what is not measured

Recorded controller/job wall time: A 302.93 seconds, B 420.27 seconds, C reader jobs
390.06 seconds plus a separately timed 57.12-second engine wrapper. D's recorded
controller span was 1,295.65 seconds, including pauses and the interrupted request;
nine completed local calls totalled 1,005.31 seconds. Hosted jobs overlap and include
queue/tool work. These figures **must not be used as a controlled inference-speed
ranking** or product latency estimate. Hosted prediction work comprised two analyst
jobs and four reader jobs, followed by two review jobs; 40 logical reader requests
do not imply 40 provider API calls. Dollar costs remain unknown.

Still unmeasured: retrieval under a common operating budget, database maintenance
cost, repeated-run stability, human usefulness, semantic claim validity, writer
fidelity, quantified financial impact and time horizon. Source strata are narrow:
one collaboration/product article, one transportation-fuel negative and two vendor
context articles. Results/backlog, financing, policy/access and input-price shocks
are not covered adequately. No 100-cluster evaluation has been completed.

## Decision and next work

Keep the database as versioned, sourced company knowledge and keep the strong
direct-analysis baseline. **Do not expand graph breadth or tune weights simply
because the current engine missed these articles.** The measured first priority
is to make the source-to-company interface preserve useful evidence.

1. Develop a shared evidence contract for organization, product and business context;
   distinguish company relevance from priority-worthy events. Product ownership
   comes from reviewed database relationships, never an invented article actor.
2. Evaluate claim-level failure isolation while preserving article completeness
   metadata and abstaining from unsupported priority. Compare accepted-only and
   complete-source policies explicitly; never silently reinterpret partial as complete.
3. Test generic role/market-scope gating and priority evidence on this now-exposed
   development set, retain every false-positive loss/gain and the direct baseline.
   Predeclare an intervention matrix so reader, interface and database changes can
   be distinguished; no ticker/headline-specific patches.
4. Then assemble the unused, stratified 100-cluster cohort with economic-overlap
   screening; lock configurations/predictions before two blind reviews. Add a human
   audit before declaring independent product superiority. Run the separate common-
   budget retrieval/cost track before deciding whether proprietary curation is a moat.

No production model, matching rules, profiles or weights changed in this evaluation.
The study is a reason to test and simplify interfaces, not a decision to replace the
product architecture after four articles. V1 remains unfinished.

## Validation and local artifacts

- Harness: 46 new synthetic tests; 158 focused tests passed. Full CI on runtime
  `703e105c29e887b656ab0d518f31c9bd086505e7`: **2,552 SQLite + 2,552 PostgreSQL**,
  Ruff, mypy (203 files), eight JS syntax checks, migrations/seed/replay/downgrade,
  two dependency audits and 8+8 extraction/actor smoke checks passed. One existing
  Starlette warning per backend. [CI run](https://github.com/linhpmvpub/Narrative/actions/runs/46891823649).
- Fixed exposed regression replay remains production company 10.64, cached shadow
  30.99, legacy 25.18; zero changed decisions at the same historical clock. These
  scores are a different cohort from this pilot. Final quality gate is current.
- Ignored local root: `source-cache/architecture-pilot-2026-12-02`. Original sources,
  response packets, raw failures, sealed predictions, independent labels, diagnostics
  and execution receipts stay there. GitHub receives code/docs/aggregate results only.
- Freeze `84770f55d739480f25c87e8056f5785fefce2ca1bd2651b3dd386facfe9d66d3`;
  prediction seal `43221e94e8509651228013437348170beb2c8ae1bd9ff68619aa319c32f7ea1e`.
  The earlier readiness report/JSON is a pre-authorization historical snapshot,
  superseded by this executed pilot, not a statement that model calls remain pending.
- Owned local model server and verified runtime child stopped; port 11435 has no
  listener. Notifications remain disabled; no writer calls, cloud publication or
  production delivery. Codex processing of selected packets was expressly authorized.
