# Source-role interface: measured improvement, engine coverage still limited

Date:2026-11-29. Runtime `a1eb5fba21c8ec7e156ab6ad3dc99afc796a26d8`.
Followed direction/workflow/principles; company-first, local data, no live notifications.

## What changed

The reader now receives field semantics, fictional examples and the exact dynamic JSON
schema in its system prompt. Previously the schema was only an output-decoder grammar;
that constrains syntax without showing the model how to populate actor/action/asset fields.
The new guide distinguishes active subjects, passive agents, unnamed price events,
multiple events, groups, reported/planned/speculative assertions and negation. Original
source text remains untrusted data in the separate user packet. No graph/target list/labels.

`SOURCE_ROLE_GUIDE_V1` changes instructions only. Literal quote compilation, partial
assertion isolation, source lifecycle validation, company engine, profiles, weights,
writer and notification settings remain unchanged. Old fact IDs/receipts still verify.
The workflow records the instruction version and actual prompt/schema hashes.

## Experiments and benchmark

A predeclared four-source synthetic pilot made8actual local calls: old versus guided prompt
on active/multiple events, a passive agent, commodity prices and negation. Guided output
identified the four named actors, preserved the unnamed commodity event and supplied the
appropriate actions, groups, phases and negation. Old output omitted those named actors
and misclassified fields. These are developer-authored examples, not independent labels;
no claim separates the effects of examples, field definitions and schema text.

The chosen interface was then frozen before running **all24exposed real RSS sources**,
120company units, using the same local Qwen3:4b weights/settings.24actual reader calls and
2actual writer calls; no hand repair, new labels, company-specific rules or fallback model.

| Measure | Previous archived reader run | New guided reader run |
|---|---:|---:|
| Company effectiveness, experimental branch |0.00/100|8.73/100|
| Valid literal assertions |67|51|
| Unknown actor fields |62|15|
| Rejected assertions |3|0|
| Partial sources |3|0|
| Completed engine evaluations |120|120|
| Selected company/source units |0|2|
| Preview cards |0|1|

Different fact counts mean unknown-actor reduction is not a count of corrected semantic
errors. Every source produced at least one assertion, but extraction completeness and
actor correctness still lack independent gold. This comparison uses already-exposed AI
reference labels, not fresh blind data or a current-prompt full old-model rerun.

New company relevance:2TP/0FP/43FN/24unresolved. Attention:2TP/0FP/21FN/33unresolved.
Only2raw source-passage discoveries were available; both now bind to a source actor and
action. The large remaining coverage gap is not fixed by more prompt wording alone.

The fixed production benchmark remains **10.64/100**, legacy **25.18/100**, no decision
changes. Production has3relevanceTP and1unresolved selection, versus2TP/0unresolved selected
in the experimental branch. Two dropped financing routes combined terms across title and
summary; developer inspection found an ambiguous place/finance word and broad investment
commentary. Do not restore questionable paths just to recover a scalar score. One lost unit
is reference-positive for company relevance; its appropriate mechanism still needs coverage.
No labels were changed. Company relevance labels alone do not certify route correctness.
The archived baseline uses V2 reader outputs compiled under V4; the new cohort uses
the current V3 schema plus the guide. This is not a pure prompt-only cohort A/B comparison.
The four-case paired pilot used the same current decoder schema in both arms.

## Writer review and limits

One source-backed Vietnamese preview was produced; it remains UNVERIFIED, not publication
approval. The other writer output translated an ordinal word into a digit and lost explicit
fiscal-period wording, triggering the existing numeric-string guard; its headline remained
English. The digit conversion is not by itself a fabricated fact: the guard does not yet
understand equivalent numerical/period representations. Preserve the held output.

A separate two-call writer probe held all reader/engine decisions fixed and added explicit
Vietnamese, fiscal-period, number-format and causal wording instructions plus schema text.
It still produced1held/1structurally valid preview, with causal strengthening and added
country context in prose. This candidate is **not promoted** to runtime. Exact citations do
not certify those claims; no preview was sent or independently approved.

Total36actual local calls:8synthetic +24real reader +2original writer +2writer probe.
All detailed calls/sources/profiles remain local at `source-cache/role-reader-2026-11-29`.

## Verification and next work

134focused tests pass,1existing Starlette warning; Ruff passes and mypy checks194files.
CI46245413996 SUCCESS for exact runtime:2187SQLite +2187PostgreSQL tests,1existing warning each; lint/mypy194,JS,migrations/seed/replay/downgrade,2dependency audits and8syntax+8actor smoke pass.
Both frozen suites and quality_gate are current.854previous private file pins and2previous
aggregate pins verified unchanged. Task-owned model server stopped; port11435closed.
Main LLM_MODE=none, SEND_NOTIFICATIONS=false, ALLOW_SYNTHETIC_LIVE=false; zero push.

Next: connect normalized event roles/types to a shared database-backed event/mechanism
catalog, with explicit company ownership, role and business-variable scope. Current engine
still reruns lexical passage matching; there is no new typed-event catalog in this change.
Distinguish financing from geographic/political language and preserve valid cross-sentence
context through source references rather than merging unrelated keywords. Then address
writer numerical/period equivalence and semantic fidelity before private draft-feed integration.
Keep100unusedclusterfreeze and independent labels pending real end-to-end quality readiness.

See [contract](../docs/reader-engine-writer.md), [aggregate](role-reader-2026-11-29.json)
and latest checkpoint/self-review. No user decision is currently needed.
