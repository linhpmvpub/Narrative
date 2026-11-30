# Compact local reader experiment

COMPACT_SOURCE_EVENTS_V1 is a wire-format alternative to the verbose event reader.
It expands into the unchanged SOURCE_EVENT_FACTS_V3 contract before engine decisions.
Follow [product direction](../codex/PRODUCT_DIRECTION.md),
[structured events](structured-event-reader.md) and [reader/engine/writer authority](reader-engine-writer.md).
This is an explicitly invoked local experiment, not a default production rollout.

## Encoding and source preservation

Each fact has p (passage ID), s (participants), v (action), o (object/null), g (group),
t (phase), n (negation). Each participant has n (name selection), r (role).
Roles A/R/C/S/O expand to actor/recipient/customer/supplier/other; phases R/P/S/B/U
expand to reported/plan/speculation/background/unknown. No field delegates company,
graph, financial magnitude or priority decisions to the model.

A unique literal selection is a string. Repeated strings require an object containing
q (exact text) and i (zero-based occurrence). The model does not calculate character
or token offsets. Code locates the literal spans and supplies source-bound fact IDs.
Ambiguous strings remain rejected; no first-occurrence fallback or graph-supplied actor.

The packet preserves the exact BODY text and passage IDs from ARTICLE_STRUCTURE_V1;
original blocks, headings, context and offsets remain in the full source plan. Removing
redundant offsets/block metadata from model input does not delete source evidence.
Schema stays in the constrained decoder; field semantics are in the prompt, without
duplicating the full schema there. Shared actor projections/phase guards remain V3.

Both compact-schema and V3-source failures retain original proposal indices and raw
proposals. Complete verification reconstructs expansion, failure history and facts.
The same expanded assertion retains its V3 fact/citation identity, but its wire envelope
has a different hash, so decision seals differ. Semantic decisions must still match
when expanded facts match. Legacy reader versions and verification are unchanged.

## Budget and evaluation

LocalAnalyst retains existing defaults and loopback-only restrictions. request_budget
exposes the existing conservative UTF-8 upper bound plus output allowance and1024
template allowance. An oversized request fails before inference; no silent source
truncation. Actual raw responses, done_reason and timing/token counters are retained;
length-terminated output is held even if its partial JSON looks usable.

The first comparison predeclares the same4exposed source documents/80BODYpassages/
15packets, same model digest, seed, source/profile cutoff and V3 compiler. Fresh arms
use compact schema with16K/2048 and8K/2048 context/output. Historical verbose32K/4096
results are a separate comparator: prompt, wire format, context, output and run time
changed, so the historical comparison cannot isolate a schema-only causal effect.

Keep wall/decode/prompt/load time, tokens, GPU offload, truncation, rejections and
complete/partial articles separate. Twenty-four predeclared source assertion probes
check selected action/phase/actor coverage; they are implementing-agent diagnostics,
not independent labels, exhaustive recall or a market-accuracy benchmark. Review all
probe gains/losses and remaining role errors. Faster or shorter output does not imply
better semantics. Article age still applies to downstream issuer priority.

Replay both fixed production references plus cached normalized facts after runtime
changes. No new semantic gold means no new reader accuracy score. Keep all failed
attempts and raw data local; notifications off and main LLM_MODE=none. No automatic
promotion based only on speed or probe counts.

An additional context-only control was declared after the first compact arm exposed
literal/role losses, before any control outputs. It reuses all15 archived verbose
request packets, prompts and schemas exactly, with context16K/output4096. This tests
a narrower change against the historical32K run; it is still one ordered run per
configuration, not a repeated hardware benchmark. Do not merge it into the original
two-arm protocol or remove the unsuccessful compact results.
