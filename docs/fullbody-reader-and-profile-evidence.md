# Full-body reader and sourced company scope

Implemented 2026-11-29. Follow the [reader/engine/writer contract](reader-engine-writer.md)
and [source-pilot protocol](coverage-diagnosis-and-source-pilot.md). The reader sees
source content only; no target companies, profile graph, predictions or labels.

## Complete text coverage is not complete extraction

`engine.fullbody_reader.plan` uses the existing sentence boundaries to create
contiguous derived source windows. Defaults: at most eight passages and 5,000
characters per window, retaining the existing 2,500-character passage guard.
Oversized sentences fail explicitly rather than being clipped. The plan binds the
parent source hash, revision, lifecycle, time, policy and every window's range.
Windows retain original text, order and whitespace; parent offsets are reconstructed
and checked for every accepted fact. A derived window revision is not a publisher
correction or a new article. Keep the plan with its parent document and fact set.

When working from captured HTML, preserve the mapping from normalized paragraph text
to the original visible-text spans. The pilot includes both substantive blocks and
matching-suppressed appendices/qualifications, sorted into original order. Do not
call a substantive-only excerpt the complete article or discard financial conditions
because they appear near a forward-looking disclaimer.

Each window uses the existing quoted reader and partial compiler, with unchanged
prompt and fact schema. Save request, raw call, accepted/rejected assertions, parent
citations, engine decisions and status before continuing. Do not repair a model's
literal selections, fill an actor from the graph or silently retry until it passes.
An all-invalid or failed window leaves the article incomplete. For diagnostic
aggregation, combine accepted window decisions only when every window completed;
otherwise the article-level result is unavailable, not a negative label. Individual
accepted assertions remain available for inspection. Partial extraction remains
explicit even when every window has some valid assertions.

The helper does not provide cross-window coreference, a semantic truth checker,
automatic event deduplication, online scheduling or live feed promotion. Literal
alignment does not establish a correct actor, action or reported/planned state.
Source sentence boundaries can fragment quoted speech, abbreviations and legal
lists; body-section interpretation and multi-party event representation remain work.

## Database evidence and identity boundaries

Use immutable profile revisions with exact quotes from verified local SEC or official
product captures. A new review changes availability/knowledge time; it does not claim
a new publisher update or backdate the added knowledge. Keep the old registry for
historical replay. A current registry with a future version is not a substitute for
the old historical snapshot.

Issuer aliases require literal supporting evidence and the right entity meaning.
For example, a source's definition of a subsidiary name does not make that name an
exact alias of its parent. Store the subsidiary, sourced `OWNS` edge and scoped
`EntityReference` separately. Do not add a parent-issuer alias merely to recover a
known missed headline. Bare names still require event-specific disambiguation.

Product nodes and `SELLS` edges describe disclosed product families. They do not
establish revenue mix, demand, a new order or an exclusive supplier. Adding them
prepares the graph for shared product attribution; it does not automatically expand
all existing event bindings. Keep generic engine contracts and sourced profile
scope separate. Do not use the new evaluation articles as graph evidence before
claiming an independent evaluation of those same events.

## Evaluation contract

Replay fixed references after each runtime/profile update. A newly available profile
needs a later cutoff: compare old and new registries at that same cutoff as a clock
control, and retain the original-cutoff result separately. News aging out of a
freshness window is not a database regression or a reason to relax freshness.

The four full-source pilot articles remain unlabeled. Report source windows attempted,
completed/held, literal acceptance/rejection, semantic audit findings, engine holds,
latency and writer calls separately. No independent labels means no accuracy score.
Implementation-agent source review is diagnostic, not human gold or independent AI
review. Keep raw documents, profiles, outputs and decisions local; only code, synthetic
tests and aggregate reports go to GitHub. Delivery and main-service LLM remain off.
