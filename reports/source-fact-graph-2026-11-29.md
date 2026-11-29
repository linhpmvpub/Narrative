# Source facts, graph inference and shared retrieval — 2026-11-29

**Production company benchmark: 10.64/100, unchanged; legacy benchmark: 25.18/100,
unchanged.** This iteration implements the source/graph boundary requested after the Luna
comparison. It does not claim a new model-quality score or production improvement from a
shadow feature. Runtime commit: `9836f11ec49ebdf7dc48eced4cd79de65e078770`.

## Implemented

- Source-only extraction receives exact source passages and revision identifiers, without
  company profiles, graph, old predictions or reviewer labels. Checked spans compile into
  deterministic fact/actor IDs. Duplicate assertions collapse; different source locations
  remain distinct. Changed, superseded, withdrawn, held and future sources invalidate use.
- The graph stage returns only selection, company, fact IDs, route ID and an untrusted
  rationale. It cannot write source quotations, actor names, numeric facts or event phase.
  Code reconstructs citations from current source offsets. Source actor and affected company
  are separate fields; issuer versus conditional exposure roles are checked independently.
- One selection field couples relevance/attention. Source phase/negation/group constrain
  priority. Context exposure does not assert an order, supplier revenue or financial effect.
  Unknown financial direction, magnitude and horizon remain unknown. Rationale is not published.
- Shared fact-level retrieval uses sourced terms, typed non-company labels, supplied names
  and market scope; exact issuer matching, general spelling/plural normalization and IDF ranking.
  Company turns allocate bounded whole routes. Evidence/nodes/edges are pooled losslessly with
  compact context-local references. Omission reasons and matched fact IDs remain auditable.
- A local CLI executes source extraction once per article and graph analysis once for all
  companies. Each stage saves raw responses before validation. Invalid source extraction cannot
  fall through to graph inference. Incomplete/unavailable runs have no fabricated quality score.
  Exact source/profile/runtime hashes protect immutable runs. No feed/canonical/push writes.

Contract and commands: [source-fact-graph](../docs/source-fact-graph.md).

## Retrieval diagnostic on the same 24 sources

This comparison searches unchanged source passages, **not model-extracted facts**. It isolates
candidate retrieval/packing and cannot measure extraction recall, semantic correctness or final
company effectiveness. Its denominator is 45 resolved positive source-company reference units;
the reference is exposed AI agreement, not human gold.

| Retrieval configuration | Positive units with any offered company route | Gains / losses vs old | Total route offers |
| --- | ---: | --- | ---: |
| Existing V1 | 21/45 | — | 66 |
| Initial pooled/scoped implementation | 21/45 | +3 / -3 | 61 |
| Compact pooled references | **26/45** | **+7 / -2** | **74** |

The final maximum graph payload is 15,877 bytes within the unchanged 16,000-byte budget.
Long hash references initially consumed much of the pooling benefit; compact IDs retain exact
content under a whole-context digest. This is a shared serialization fix, not a ticker/headline
rule or changed benchmark target. Both intermediate and final audits are preserved.

The final audit records 1,314 route/article candidates without a source signal, 190 excluded by
budget and 78 by the per-company cap. These are candidate counts, not counts of missed relevant
news. Nineteen reference-positive units still have no offered route; two previous units lose
coverage. An offered route may concern the wrong mechanism. More routes are not automatically
better, and the result does not justify production promotion or a claim of 26 correct matches.

## Tests and real local model smoke

- **75 focused tests passed**, one existing Starlette warning. Positive synthetic end-to-end
  coverage includes a source assertion → fact ID → issuer route → code-rendered citation,
  alongside lifecycle, tampering, cross-event route, role, empty extraction and failure cases.
- All four development-stage fixed replays preserve company10.64/legacy25.18 with zero changed
  decisions; the final combined pointer and `quality_gate --all` are current. Profiles, source
  labels, benchmark weights and old Qwen/Luna outputs remain unchanged.
- Exact-code [CI 46229287267](https://github.com/linhpmvpub/Narrative/actions/runs/46229287267)
  succeeded: **2,089 SQLite tests and 2,089 PostgreSQL tests**, one existing warning each;
  Ruff, mypy188files, JavaScript syntax, migrations/seed/replay/downgrade, two dependency audits
  and eight existing spaCy synthetic smoke cases passed.
- The intermediate local full-suite was stopped after prolonged execution and partial errors.
  A targeted reproduction identified Windows sandbox denial of `os.link`; the related16tests
  passed outside that sandbox. No archive/source-integrity code was weakened to bypass it.
  The successful full-suite counts above are CI results, not that interrupted local run.
- An **actual local Qwen3:4b** smoke used fictional news. The initial valid JSON contained a
  mistyped passage hash and was rejected before graph inference. Dynamic decoder enums now
  constrain passage/fact IDs and per-company route IDs; validation still runs afterwards.
  The corrected smoke completed both calls and compiled two assertions. It still omitted the
  source actor, and the proposed direct-issuer item was withheld (`SOURCE_ACTOR_NOT_ISSUER`),
  producing zero selections. This tests transport/boundary behavior, not market accuracy or
  satisfactory extraction. No response was manually repaired.
- Initial sandbox loopback/server-start failures and the rejected passage-ID output remain
  recorded. The temporary local model server/runner were stopped and the port verified closed.
  A development snapshot of24sources/120units/69routes was prepared; running without a model
  correctly reports UNAVAILABLE with no score. No new actual-news model benchmark was run.

## Review, limits and next work

The source/graph authority boundary is implemented and tested. The main product still misses
42 of45 reference-positive company units; the shadow workflow has not been integrated into its
feed. Literal spans/IDs establish provenance, not source truth, correct grammar, complete event
coverage, semantic path applicability or calibrated impact. Unknown actors must remain unknown;
graph company identity cannot fill that gap. Cross-sentence resolution, extraction completeness,
multi-event assessment/ranking, real correction/withdrawal queue/cache integration and human
usefulness remain open. Retrieval is lexical and limited by source/profile scope and budget.

Next validate real source-only extractions and actor/action/asset/phase completeness against
original fuller sources; diagnose extraction versus retrieval versus path interpretation with
the preserved traces. Improve shared scope/search as evidence warrants, preserving the two
retrieval losses and avoiding per-ticker patches. Only then deliberately lock a version, curate
100 unused economic-event clusters, freeze predictions and obtain independent AI labels with
disagreements retained. The100-cluster study is **not locked or completed** by this iteration.

Data, sources, model outputs and labels remain ignored/local; Git receives code, synthetic tests,
documentation and aggregates only. Main `LLM_MODE=none`, `SEND_NOTIFICATIONS=false` and
`ALLOW_SYNTHETIC_LIVE=false` remain enforced. No hosted model, cloud application or real delivery
was enabled during this work.
