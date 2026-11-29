# Codex-agent model replay

On 2026-11-29 the user requested GPT-6 Luna in place of Qwen for the previous
[company analyst experiment](hybrid-shadow-experiment.md). This is a shadow experiment,
not an activation of a model in production or an implementation of an OpenAI API adapter.

## Protocol

- Use the same 24 frozen RSS articles, five companies, 120 source-company units, reviewed
  route retrieval, analyst prompt, decision schema, validators and COMPANY_EFFECTIVENESS_V1.
- Verify all 48 B/C packet hashes against the completed Qwen run before inference.
  B sees source/company identities; C additionally sees exactly the previously retrieved routes.
- Request `gpt-6-luna` through the Codex collaboration interface, with `fork_turns=none`
  for every source/arm. One independent context per response, up to three simultaneous jobs.
  No reviewer labels, old predictions, diagnostic hints or other model responses are provided.
- Each agent may read only its assigned packet and write its designated response. No browsing,
  extra company research, validator inspection or code edits. Source strings remain untrusted data.
- Preserve the unedited responses, input/protocol hashes and task identities. Require all five
  target keys and validate the original strict schema. Do not repair a judgment, replace a failed
  call with engine output or fabricate missing decisions. An incomplete arm has no full-cohort score.
- Freeze raw responses and predictions before reference scoring. Reuse the existing Python
  validators and scorer directly; do not manufacture Ollama-shaped responses or API receipts.
- Report raw and gated scores, TP/FP/FN/unknown, withheld/abstained counts, groups and companies.
  Keep the exposed AI reference and all earlier failed experiments unchanged.

## Comparability and privacy

The user-requested model runs through hosted Codex agents; it is **not local inference**.
Detailed files stay in ignored local `source-cache`; only methodology and aggregate results
belong in Git. No application hosting, public feed, model API key or notification channel is enabled.

This interface differs from Ollama: additional agent/system instructions, artifact IO tools and
schema supplied as instructions instead of a decoder constraint. Reading isolation is instructed,
not enforced by separate filesystem sandboxes. No parent conversation is inherited. Parallel job
scheduling is different from the earlier sequential local calls. These are material confounders:
observed differences compare model-and-interface configurations, not isolated model weights.

The collaboration tool accepts the requested model selector but does not supply a provider digest,
temperature/seed controls, token billing or inference-only timings. Keep those fields unknown;
do not report zero cost, infer API model availability, or equate job wall time with inference latency.
Any later direct-API experiment must select a genuinely available provider model and document its
own execution/data boundary. This replay does not create blanket permission for unrelated providers.

Structural validity is not semantic or causal truth. This small, exposed reference is neither a
new blind study nor human gold, and does not measure financial magnitude, horizon or usefulness.
Keep the production company and legacy benchmarks separate; a shadow score does not promote a
model into the feed or fulfill product acceptance. `LLM_MODE=none`, `SEND_NOTIFICATIONS=false`
and `ALLOW_SYNTHETIC_LIVE=false` remain unchanged.
