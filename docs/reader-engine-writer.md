# Reader, deterministic engine and news writer

User decision:2026-11-29. This supersedes the experimental LLM graph-decision stage,
not the company-first product target or the requirement to preserve source evidence.

| Stage | Owner | Output | Authority boundary |
|---|---|---|---|
| Read/normalize | Local LLM | Actor/action/asset token spans, group, phase, negation | Source only; no graph, target list or labels |
| Assess | Database and engine | Company relevance, scoped paths, attention tier/rank, narrative links | Existing reviewed profile rules and shared algorithms |
| Write/cite | Local LLM | Vietnamese headline, summary and citation objects | Cannot change/add selected companies, relations or priority |
| Validate/preview | Code | Source-backed citations plus immutable engine decisions | Current source/profile/policy recheck; no actual sending |

`source_normalization` numbers original source tokens per passage. The reader selects
inclusive start/end indices instead of copying/paraphrasing quotes or guessing character
offsets. Repeated names are distinguishable. Code reconstructs literal text and creates
revision-bound fact IDs. An invalid index, cross-passage span, changed source or withdrawn
revision fails closed. A valid token range still does not prove semantic actor/action
selection or phase correctness; group and phase remain model interpretations.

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
