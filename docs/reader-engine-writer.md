# Reader, deterministic engine and news writer

User decision:2026-11-29. This supersedes the experimental LLM graph-decision stage,
not the company-first product target or the requirement to preserve source evidence.

Current normalized assessment is V4. The [business/context contract](normalized-business-events.md)
separates company relevance from editorial push candidacy and disabled delivery
authorization, and carries literal results/backlog/shipment evidence into writer
packets. The source reader and fact schema are unchanged in this iteration.

For full articles exceeding a single reader envelope, use the
[full-body window and profile-evidence contract](fullbody-reader-and-profile-evidence.md).
Keep all windows, rejected assertions and parent-source citation maps. Source-section
and multi-party semantics are not solved by literal quote validation.

## Source role instructions — 2026-11-29

`source_reader.instructions(packet)` now sends the role guide and the exact per-packet
JSON schema in the model's system prompt as well as passing the schema to the decoder.
The original adapter supplied the schema only as an output grammar. The guide defines
actor/action/asset, passive agents, multiple events, group meanings, reported versus
planned/speculative events and negation, with fictional format examples. Source text
stays in the untrusted user packet; no company targets, graph or labels enter extraction.
`SOURCE_ROLE_GUIDE_V1` is a prompt version, not a new literal fact or verification contract.
Archived V2/V3/V4 outputs and their IDs remain verifiable without reinterpretation.

A predeclared four-source synthetic paired pilot corrected missing named actors and
event fields under the guided prompt. This is interface evidence, not a market benchmark
or proof of independently correct semantics. Keep actual calls, failures and the full
24-source development replay separate from production scores. The engine still owns
decisions; typed normalized-event consumption by a wider shared rule catalog remains work.

| Stage | Owner | Output | Authority boundary |
|---|---|---|---|
| Read/normalize | Local LLM | Literal actor/action/asset selections with occurrence, group, phase, negation | Source only; no graph, target list or labels |
| Assess | Database and engine | Company relevance, scoped paths, attention tier/rank, narrative links | Existing reviewed profile rules and shared algorithms |
| Write/cite | Local LLM | Vietnamese headline, summary and citation objects | Cannot change/add selected companies, relations or priority |
| Validate/preview | Code | Source-backed citations plus immutable engine decisions | Current source/profile/policy recheck; no actual sending |

The default `source_reader` V3 selects an exact source substring. Code resolves a unique
literal match directly; only repeated text needs a valid zero-based occurrence. A redundant
incorrect occurrence for a unique quote is retained in the raw draft and recorded separately
as `UNIQUE_LITERAL_SOURCE_POSITION`, never used to invent or change text. Repeated names
are distinguishable without asking the model to calculate token or character positions.
Code computes exact offsets and revision-bound fact IDs. An absent quote, ambiguous repeated
selection, changed source or withdrawn revision fails closed. V2 keeps its strict occurrence
semantics and separate IDs for historical verification; old failed outputs are not overwritten.
Literal alignment still does not prove semantic actor/action selection or phase correctness;
group and phase remain model interpretations. `source_normalization` retains the first token
selection contract and verifier for historical replay: the actual24-source trial showed
syntactically valid but semantically shifted ranges and two invalid-range source failures.
Do not silently reinterpret these old drafts under the new reader contract.

The workflow uses the V4 partial-compilation envelope around V3 selections. Each invalid
assertion is retained with its index, proposal and rejection reason; independently valid
assertions continue. Source withdrawal, revision/time failure and malformed/unbounded
envelopes still block the whole input. All-invalid outputs are held without an engine
fallback. Partial coverage is explicit in assessment, writer packet, preview and report;
it must not be called complete extraction. Reverification also authenticates rejected
assertions and the partial flag. Historical strict V1/V2/V3 contracts remain unchanged.

`normalized_assessment` passes the original fact passage through the existing shared
`company_discovery` and `company_assessment` engines. Issuer decisions require the exact
source actor position and an overlapping action contract; legacy event rules without
separate predicate captures use their bounded matched tail. Exposure requires an existing
reviewed factor/membership path and a match touching the selected action or asset. Existing
term/scope/relationship conditions remain in force; no LLM paraphrase supplies a new match.
This deliberately retains the engine's current coverage limits rather than inventing new
weights or claiming the normalization stage has solved relevance recall.

Only eligible source-reported/planned, non-negated assertions can retain engine attention.
Source age and profile review/relationship clocks apply. Unknown publication uses recorded
availability for this local diagnostic, not an invented original publication time. Narrative
projection uses current sourced paths and shared scope/activity rules after company discovery.
It reports conditional linkage/RELATED_INFORMATION, not confirmed support or contradiction
of a thesis, quantified financial impact or a price forecast. Company selection and priority
work with no narratives. Arbitrary user-thesis outcome scoring remains later product work.

`company_news_writer` receives engine-selected facts, conditions, unknowns and decisions.
The LLM writes prose and assembles citation objects; code checks exact quotes and fact IDs,
rejects extra/omitted companies, decision-field injection, unsupported numeric strings,
URLs and markup. It re-evaluates the current source/profile/engine decision before accepting
the preview. Exact source quotes and immutable decisions are retained with the writer proposal.
The writer sees only selected assertions. UNKNOWN means the engine has not quantified the
effect; it never proves that the publisher withheld or did not report financial information.
An initial real writer draft made that unsupported inference and used English despite the
Vietnamese instruction; preserve the failure and audit wording independently from citations.
These checks do not establish semantic faithfulness of every sentence: generated wording is
explicitly `UNVERIFIED_GENERATED_WORDING`. No automatic publication claim follows from JSON
validation. Priority candidates are recorded with `push_sent=0`, delivery disabled.

The local experiment is runnable:

```powershell
python -m engine.evaluation.reader_engine_writer prepare --output source-cache/NEW/experiment
python -m engine.evaluation.reader_engine_writer run --experiment source-cache/NEW/experiment --sha256 RECEIPT_SHA --output source-cache/NEW/run --model qwen3:4b
```

Use the existing local model server explicitly; there is no cloud fallback, automatic model
download or change to application LLM settings. The snapshot pins runtime, source/profile
files and target universe. Every reader/writer call and intermediate engine decision is saved
before validation; failed sources remain held, without hand repair. Predictions precede label
loading. A failed reader/engine stage leaves the full engine benchmark unavailable. A writer
failure holds the preview but does not silently erase an already-recorded engine prediction.
Empty engine selections require no writer call. The output includes `preview-feed.json`.

This is a local snapshot workflow, not a live feed/queue integration. Source corrections and
profile changes are revalidated when supplied to the finalization boundary; live registry
updates, cache invalidation, user watchlists/attention budgets and delivery adapters still
need integration and acceptance before actual sending. Keep the main service LLM mode none
and both notification flags false. No 100-cluster blind-readiness or quality gain is implied
by implementation tests. Measure reader, engine and writer separately on unchanged inputs.
