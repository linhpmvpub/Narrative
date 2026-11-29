# GPT-6 Luna replay of the company analyst experiment — 2026-11-29

The requested Luna configuration completed 48 responses on the same 24 articles / 120
company units per arm. **Gated company scores: generic Luna 16.29/100; Luna + graph
15.93/100; unchanged deterministic engine 10.64/100.** Luna handled the response/evidence
contract much better than the earlier Qwen configuration, but coverage remains poor and
the graph arm has not demonstrated an overall advantage. Nothing was promoted to production.

## Paired results on the frozen reference

| Configuration | Raw model score | After validators/policy | Relevant TP / FP / FN | Priority TP / FP / FN |
| --- | ---: | ---: | --- | --- |
| Current deterministic engine | — | 10.64 | 3 / 0 / 42 | 2 / 0 / 21 |
| Qwen3:4b, generic (prior run) | 28.41 | 0.00 | 0 / 0 / 45 | 0 / 0 / 23 |
| Qwen3:4b + graph (prior run) | 33.57 | 0.00 | 0 / 0 / 45 | 0 / 0 / 23 |
| GPT-6 Luna, generic | 16.29 | 16.29 | 5 / 0 / 40 | 3 / 0 / 20 |
| GPT-6 Luna + graph | 21.18 | 15.93 | 6 / 0 / 39 | 2 / 0 / 21 |

All rows use COMPANY_EFFECTIVENESS_V1, the same exposed AI reference and unchanged weights.
There are 24 unresolved relevance and 33 unresolved priority units; the reference ceiling
is 77/100. Scores are neither accuracy percentages nor percent product completion. Counts
in the table are **after** validation. Luna raw graph relevance is 8 TP / 0 FP / 37 FN,
and raw priority is 3 TP / 0 FP / 20 FN. Qwen's higher raw score included 20/22 relevance
false positives in generic/graph arms; a lower raw score here is not the whole quality story.

Luna generic selected six units (five reference positives, one unresolved); all passed
structural checks. Graph proposed ten relevant units; eight passed (six positives, two
unresolved), two were withheld. Generic/graph abstentions were five/six. No missing target,
JSON/schema failure, source-quote fault, inconsistent-attention fault or wrong-route fault
occurred in the 48 completed calls. Zero measured false positives across only five/six
resolved positive selections does **not** establish reliable production precision.

Graph relevance gains four reference positives over generic but loses three, for net +1.
Priority gains one and loses two. Consequently graph has higher relevance recall
(13.33% versus 11.11%) but a slightly lower combined score (-0.36). It improves over the
deterministic engine by 5.29 points; generic improves by 5.65. These are development-set
configuration differences, not demonstrated generalization or calibrated financial impact.

## What still limits quality

1. **Retrieval is restrictive.** Of 45 reference-positive units, 24 have no route in the
   supplied context; all 24 are missed. Of 21 with any offered company route, six are
   selected and 15 missed. The prior audit attributed ten missing-route positives to
   context budget and 14 to no lexical hit. An offered route may still address the wrong
   product, mechanism or market; its existence alone does not establish relevance.
2. **Context relevance and direct commercial evidence are conflated.** Inspection of the
   15 offered-route misses shows both irrelevant retrieved scopes and rejections requiring
   a named supplier/customer/project link for broader industry context. A conditional
   business exposure may be useful without proving an order. Conversely, an AI theme is
   insufficient. Refine this common distinction against sourced product/market paths;
   do not add per-company headline rules or relabel this reference to improve the score.
3. **Actor grounding still costs useful results.** One results quote excludes the named
   company while the proposed actor names it; one governance quote names an executive
   without satisfying the supplied issuer-name rule. They remain withheld. A source-only
   fact/actor reference layer is preferable to weakening literal evidence or fabricating aliases.
4. **Thin evidence and reference limits remain.** Inputs are RSS excerpts, not reviewed
   full articles. Existing labels are AI agreement, not human truth. Some contextual
   interpretation differences warrant a prospectively specified rubric and unused fuller
   sources, not an assumption that every disagreement proves the model is wrong.

Graph-arm relevance TP/FN by company: AMD 1/8, DELL 2/7, MU 1/8, NVDA 2/7, SNDK 0/9.
Capacity remains 2 TP / 13 FN; competition 0/4, financing 0/5, policy 1/9, technology 1/6.
Groups overlap and must not be summed. There is no positive input-price support in this set.

## Execution and validation

- Same 48 packet hashes as the Qwen run; same frozen sources, graph, prompt, decision schema,
  scoring and validators. No runtime/profile/source/label/weight changes.
- Actual `collaboration.spawn_agent` calls requested `gpt-6-luna`, each with a fresh
  `fork_turns=none` context. The model receives only its source/arm packet; no old predictions
  or labels are supplied. Details and limitations: [protocol](../docs/codex-model-replay.md).
- This is a **hosted Codex-agent replay, not local inference or a production API integration**.
  Agent/system instructions, artifact IO and instruction-based schema differ from Ollama's
  decoder-constrained API. Model weights alone cannot be credited for all differences.
  Provider digest, seed/temperature, token cost and inference-only latency are unavailable.
- Raw responses and predictions were frozen before scoring; no judgment repairs or fallback
  predictions. A separate repeat of the first graph packet changed rationale wording for all
  five companies, but no other decision fields or selected/priority outcomes. This is one
  stability probe, not whole-cohort repeatability.
- 39 focused tests passed with one existing Starlette deprecation warning. Both fixed
  benchmark replays have zero changed decisions: company 10.64, legacy 25.18.
  `quality_gate --all` passed. Revalidating old Qwen proposals reproduced all 240 old
  model-arm predictions exactly. Previous full CI remains historical; it was not rerun here.
- Private inputs/responses/labels/replays remain ignored in `source-cache/luna-shadow-2026-11-29`.
  Git receives only docs and aggregates. Production `LLM_MODE=none`, real notifications and
  synthetic live delivery remain off; no application hosting or feed activation.

## Next work

Keep Luna as a candidate analyst for further experiments, with this failed-coverage baseline.
Next implement source fact/actor IDs and distinguish direct issuer evidence from conditional
industry exposure; improve shared product/market/mechanism retrieval and context allocation.
Preserve unknown direction/magnitude/horizon and all source gates. Replay both fixed suites
after each runtime change, then lock a version and evaluate unused fuller-source event clusters.
Do not expand annotation volume or deploy the agent merely because JSON compliance improved.
