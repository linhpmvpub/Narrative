# Source facts before graph inference

Implemented 2026-11-29 in the isolated company analyst workflow. Company intelligence is
the primary product; narrative is optional downstream. This follows the decision to fix the
workflow/database boundary before another model comparison or the 100-cluster blind study.

`current source revision → source-only extraction → checked fact IDs → scoped retrieval`
`→ ID-only company proposal → deterministic citations/actor/route checks → shadow assessment`

## Authority and evidence

`engine/source_facts.py` gives the extractor only revision-bound source passages. It receives
no company universe, graph, profile, reviewer label or old prediction. The shared sentence
splitter preserves literal offsets; punctuation remains in the passage. Offsets are Python
Unicode character offsets, not UTF-8 byte positions. Long passages/counts fail explicitly,
not silently truncated.

The extractor selects a passage and literal actor/action/asset substrings, event group,
reported/plan/speculation/background phase and negation. Every nonempty substring must occur
exactly once within that passage. Unknown actor/asset remains empty. Subject inheritance from
a title or another sentence is not guessed. A title assertion and a body metric can be separate
facts; this does not establish that the metric belongs to the title's company.

Decoder schemas enumerate the supplied passage/fact IDs and per-company route IDs. This prevents
invented or mistyped identifiers at decoding time; independent validation still follows. A real
local Qwen smoke first mistyped a passage hash and was blocked; that failed output is retained.
Empty facts permit only empty fact references, not invented evidence. Correct IDs do not establish
correct actor/group interpretation.

Code compiles source-bound fact/actor IDs and offsets. Duplicate assertions collapse; repeated
text at different locations retains distinct IDs. IDs include source identity, revision,
availability/publication time and text, as well as the interpreted assertion fields. Changing
source content/revision or lifecycle invalidates the old set. Rendering requires the current
source record and verifies the fact set against its stored extraction. Withdrawn, superseded,
held or future sources fail closed. Unknown publication remains unknown.

These are **source assertions, not independently verified facts**. Literal validation does not
prove actor grammar, truth, completeness, event group, phase or negation. Those interpretations
remain evaluation targets. Exact source quotations preserve numbers; this stage does not infer
currency, periods, financial direction, magnitude or horizon.

## ID-only graph decisions

`engine/fact_reasoning.py` receives the compiled facts and sourced routes, with quotations
constructed by code. Its response schema accepts company ID, selection, fact IDs, route ID
and an untrusted rationale. It cannot write quotations, actors, source values or event phase.

Selections are DIRECT_CONTEXT, DIRECT_PRIORITY, EXPOSURE_CONTEXT, EXPOSURE_PRIORITY,
NOT_RELEVANT or INSUFFICIENT_CONTEXT. One combined field avoids contradictory relevance and
attention states. Positive selections require unique fact IDs and one offered company route;
negative/unknown selections cannot cite facts/routes. All target companies remain mandatory.

The first fact identifies the primary event; additional facts provide separate source citations.
An issuer route requires a source actor matching the route's sourced issuer names. An exposure
route can connect a different event actor to the affected company, or an input-price fact with
no legal entity actor. The result retains `event_actor`/`actor_id` separately from
`affected_company_id`. Missing or wrong roles do not become invented aliases or contracts.
The primary fact must have triggered that route's retrieval; another event in the article cannot
supply its missing search signal. This is a structural check, not proof of semantic applicability.

Conditional industry exposure may be useful without a named order/project participation. A
theme alone is insufficient: the supplied product/market/mechanism path must apply, with its
conditions and unknowns retained. A graph path is not proof of realized demand, revenue or impact.

Code constructs citations from fact IDs against the current source and pins the graph context.
Source phase/group/negation constrain priority; the graph stage cannot rewrite them. Presentation
contains source citations plus conditional database scope, not the model rationale. Direction,
financial magnitude and horizon stay UNKNOWN, semantic correctness UNMEASURED and delivery disabled.

## Common retrieval

`engine/fact_retrieval.py` searches each source fact independently against the reviewed catalog
from `shadow_analyst.catalog`. That catalog retains exact edge/member paths, evidence and source,
review and effective times; it does not depend on the old news matcher's acceptance.

The index uses binding terms, typed non-company node labels, supplied entity names and explicit
market scope. Company-only tokens are removed from exposure search; issuer routes require an
exact sourced name match. General plural/data-center spelling normalization introduces no issuer
aliases or financial relationships. IDF-based lexical ranking is a search heuristic, not a learned
impact weight, semantic embedding, calibrated probability or truth label.

Selection takes turns between companies, prioritizing a matched issuer route and limiting each
company to one issuer/two exposure routes. Complete paths must fit the 16,000-byte JSON budget.
No evidence quote is cut. Evidence, nodes and edges are pooled losslessly, with compact references
local to the context and a digest protecting the complete context. Exact route IDs/hashes remain.
Record NO_SOURCE_SIGNAL, PER_COMPANY_LIMIT and CONTEXT_BUDGET omissions. This improves inspectability
and packing; it does not guarantee that the right route fits or that a candidate is useful.

## Execution and immutable evaluation

`engine/evaluation/fact_graph.py` executes extraction once per source, then one graph call for
all companies. It stores each raw call before validation, followed by facts, context, proposals
as raw call content, predictions and receipts. It reuses the loopback-only local adapter and
its model identity, context-size, timeout, completion and redirect/proxy/cloud protections.
Actual call prompt/schema hashes are recorded separately from the adapter defaults.

```powershell
$env:SEND_NOTIFICATIONS='false'
$env:ALLOW_SYNTHETIC_LIVE='false'
$env:LLM_MODE='none'
.venv/Scripts/python.exe -m engine.evaluation.fact_graph prepare --output source-cache/NEW-experiment
.venv/Scripts/python.exe -m engine.evaluation.fact_graph run --experiment source-cache/NEW-experiment --sha256 <returned-sha> --output source-cache/NEW-run --model qwen3:4b
```

The model must be separately started on loopback with cloud disabled; this CLI never starts,
downloads or uploads a model. Omitting `--model` records UNAVAILABLE, never a fabricated zero
score. A failed source stage never falls through to graph inference or engine substitution.
Incomplete target coverage makes the full-cohort score unavailable. Predictions precede reading
the exposed reference. New directories are mandatory; old Qwen/Luna experiments stay untouched.

Frozen snapshots use their cutoff as an availability upper bound, not an invented fetch timestamp.
This is not yet a live source-registry/cache integration: a live consumer must supply the current
revision/lifecycle, cancel superseded work and recheck profile state. Cache/queue/retry operations,
cross-sentence actor resolution, explanation quality and a sufficiently diverse unused full-body
evaluation are still open. No new blind/model-quality score follows from synthetic contract tests
or a source-span retrieval audit. Do not freeze/promote a 100-cluster study until these interfaces
have been tested on real source extractions and the next version is deliberately locked.
