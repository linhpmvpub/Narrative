# Real-source extraction and actor audit — 2026-11-29

The production company benchmark remains **10.64/100**, legacy **25.18/100**.
Both final replays preserve every decision, label, profile and weight. The optional
syntax recovery experiment does **not** establish a quality improvement or readiness
to freeze 100 unused clusters.

| Source cohort | Model calls | Source-valid outputs | Held | Accepted assertions | Missing actors before → after | Recovered |
|---|---:|---:|---:|---:|---:|---:|
| Existing exposed real RSS excerpts | 24 | 22 | 2 | 44 | 21 → 21 | 0 |
| Existing exposed full-body-derived passages | 8 | 2 | 6 | 3 | 2 → 2 | 0 |

Local Qwen3:4b, digest `359d7dd4bcdab3d86b87d73ac27966f4dbb9f5efdfcc75d34a8764a09474fae7`,
Ollama0.40.19, context32768/output3072, temperature0/seed42/thinkingfalse. All32 calls
received only the source packet and extraction schema, never profiles, targets, graph
or reference labels. Preserve raw calls and failed outputs. A failed assertion holds
its entire source; there is no manual repair or fallback. No graph model calls or
new end-to-end relevance score were produced in this audit.

The 24 RSS inputs are the unchanged prior development set. The additional eight are
the first eligible 150–1800-character block from each stored reviewed document, ordered
by selection hash and capped at eight; the selection was written before inference.
These are passages from full articles, **not eight complete-article evaluations**.
Both cohorts were already exposed during development. There are no new independent
actor labels, human gold or historical as-of performance claims.

The paired comparison recompiles identical raw proposals with optional source-only
spaCy3.8.11/en_core_web_sm3.8.0 annotations. Model files, source revision, token spans,
policy and annotation hashes are retained. The original extraction is unchanged.
See the [recovery contract](../docs/source-actor-resolution.md). It is a bounded shadow
mechanism and remains outside the active feed.

The RSS failures contain three absent action spans across two held sources. The longer
passages contain three ambiguous actor spans, one absent actor span, three absent and
one ambiguous action spans, and four absent asset spans across six held sources.
These are field-failure counts, not independent events or false-positive labels.
The current string-only contract cannot locate repeated valid names unambiguously;
paraphrased or incorrectly copied action/asset text also fails source verification.

Of the 21 unresolved RSS actors, syntax reports19without an explicit eligible role,
one non-name head and one coordinated sentence. Both body-passage omissions have no
eligible role. Developer inspection found clear named-subject headline omissions as
well as metrics, generic actors and genuinely unresolvable references; the count21is
therefore **not an actor false-negative count**. Title capitalization/POS errors and
the explicit-object requirement limit the parser. Do not lower source gates or guess
an issuer from article URL, another sentence or relationship data to improve this count.

The frozen company replay still has relevance3TP/0FP/42FN/24unresolved and
priority2TP/0FP/21FN/33unresolved. A zero false-positive count on these few accepted
positives is not production precision. This remains an exposed AI regression suite.

Validation before CI:75final focused source/graph tests pass;26existing syntax/export
tests passed in the earlier93-test run outside the Windows sandbox. The initial sandbox
run had89passes/4setup errors because existing capture fixtures require hardlinks.
All lint and mypy189files pass; pinned parser smoke8syntax+8actor cases pass.
The smoke initially exposed a fake name parsed as a common noun; retain the proper-name
gate and use separate explicit-name fixtures, without a production name exception.
Both benchmark stages remain unchanged and final quality_gate --all is current.

Final review added rejection of compound relationship nouns and mixed company/person
entity spans, with synthetic rival/subsidiary/customer/executive contrasts. The third
benchmark replay and paired real extraction replay still show no changed production
decisions and zero actor recovery. All187baseline artifact pins and all32actual-call
prompt/schema/model identities were rechecked. Source-only inference took363.37seconds
for the24RSScalls (median13.15seconds) and116.71seconds for the8body calls (median13.72).
These timings exclude graph inference, collection and end-to-end product latency.

Final runtime **4a37f06d6b1f0f3f07e9bd39849abb6df2569ba6** passed
[CI46232591198](https://github.com/linhpmvpub/Narrative/actions/runs/46232591198):
**2,128SQLite and2,128PostgreSQL tests**, one existing warning each, lint/mypy189files,
JavaScript syntax, migrations/seed/replay/downgrade, two dependency audits and the
8syntax+8actor parser smoke checks. The initial runtime0bd564b also passed its full
2,124/2,124CI; it is historical, not a substitute for final-code verification.
The task-owned local model service is stopped and port11435closed. Notification flags
remain false and application LLM mode remains none; only code, synthetic tests and
aggregate documentation were pushed to GitHub.

Next: add a source-position/span-selection contract to handle repeated names without
rewriting source text; validate source-only actor/action binding on common headline
and finite-clause forms. Then re-evaluate the same retained failures plus prospectively
selected fuller sources, inspect route coverage separately, and only then lock the
version and predictions for the unused100-cluster blind study. No ticker-specific rules,
new labeling claims, live notifications, cloud data or feed promotion in this step.
