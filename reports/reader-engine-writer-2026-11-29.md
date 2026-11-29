# Reader → engine → writer: implementation and real-source results

Date:2026-11-29. Runtime: `ad7f12e2e008dfeea988ced89f6adada365e3aa9`.

## Product result

Implemented the requested division of authority as an executable local workflow:
LLM reads source assertions; database/shared engine decides company relevance, exact
relationship scope, attention rank and optional narrative links; LLM writes the headline,
summary and fact-ID citations; code authenticates the final preview against current
source, profile and policy. Company decisions work without narratives. No per-ticker
branches, profile/weight/reference changes, hosted inference or live notifications.
This is a local snapshot workflow, **not an enabled production feed or push service**.

The reader receives source passages only. Exact quote selections become revision-bound
fact/actor IDs. Unique quote positions are resolved from source; repeated quotes require
explicit occurrence. Invalid assertions are retained and isolated in a partial extraction;
withdrawn/changed/future sources and invalid envelopes still block the whole input.
The engine distinguishes article actor from affected company and preserves conditional
exposure paths. Narrative linkage is RELATED_INFORMATION, not verified thesis support,
financial magnitude or a stock-price forecast. Writer output cannot alter engine decisions;
exact citations and numeric strings are checked, but prose semantics remain unverified.

## Measured results

The fixed production company benchmark remains **10.64/100**; legacy mixed benchmark
**25.18/100**, unchanged through the valid runtime replays. Company relevance:
3TP/0FP/42FN/24unresolved; priority:2TP/0FP/21FN/33unresolved. These are exposed AI
references, not fresh blind labels or human usefulness. Tests do not establish market quality.

Separate experiments use the same24RSSsources/120company units. Preserve all attempts:

| Attempt | Reader evidence | Engine units completed | Preview cards | Full company score |
|---|---|---:|---:|---:|
| Token selections |24actual local reader calls|110/120|1, developer rejected for publication|Unavailable:2held sources|
| Strict quoted selections V2 |24actual local reader calls|55/120|0|Unavailable:13held sources|
| Unique-position V3 |Replay the same24V2outputs|105/120|0|Unavailable:3held sources|
| Partial assertion V4 |Replay the same24V2outputs|120/120|0|0.00/100|

The final paired run retained67literal assertions,62without actors;3sources were partial
with3rejected assertions.26redundant occurrence fields were resolved to unique source
positions with provenance retained. No quotations were paraphrased/repaired. Only2raw
issuer discoveries survived the existing passage matcher; both lacked the source actor
required for direct attribution. Thus0selected companies/0writer calls in the final paired
run. Completing all120engine units means execution completeness, **not complete extraction**.

One additional actual call exercised the current reader prompt/schema on the fixed exposed
source009. It returned2literal assertions but2unknown actors, including a company name
misclassified as an action.0selections/0cards. This is a targeted development diagnostic,
not an independent accuracy sample or a current-prompt24source comparison.

The token attempt made1actual writer call. Its preview contained an unsupported claim
about missing financial disclosure and used English. It was marked unverified and rejected
for publication in developer review; no human/independent semantic certification is claimed.
The writer prompt/packet now distinguishes unknown engine effect from absent publisher
information, but no later real selected card has demonstrated that this change fixes prose
quality. Do not advertise this as a successful real-news-to-push example.

61actual local calls were saved in total:11from an interrupted profile-loader attempt,
24token readers +1writer,24quoted readers,1current reader probe. Paired replay receipts
are not additional model calls. Initial loader, duplicate historical profile, invalid ranges,
failed concurrent-runtime replay and writer defects remain available locally.

## Verification and limits

133focused tests pass, including partial extraction, source lifecycle, actor/action binding,
company-only invariance, writer decision immutability and positive synthetic end-to-end cases.
Ruff passes; mypy checks194engine files. One existing Starlette deprecation warning remains.
CI46237085937 SUCCESS for the exact runtime:2186SQLite +2186PostgreSQL tests,1existing warning each; lint/mypy194,JS,migrations/seed/replay/downgrade,2dependency audits and8syntax+8actor smoke pass.
Both frozen benchmark replays and `quality_gate --all` are current for the final runtime.
The earlier369handoff file hashes were verified unchanged. The task-owned model server was
stopped and port11435has no listener. Main `LLM_MODE=none`, `SEND_NOTIFICATIONS=false`,
`ALLOW_SYNTHETIC_LIVE=false`; zero push sent. Detailed articles, model outputs, labels and
profiles remain ignored locally under `source-cache/reader-engine-writer-2026-11-29`.

## Next product work

1. Repair source role extraction generically: named actor versus action/asset, headline and
   finite-clause structure, plans/negation and multi-event completeness. Measure against
   fixed source-only inputs; keep unknowns and avoid borrowing actor names from graph.
2. Make normalized typed events useful to the shared company engine. Current integration
   still reruns lexical discovery on the original passage; it does not yet consume event
   types as a general rule-catalog input. Separate extraction losses, candidate retrieval
   losses and scoped decision losses before expanding database or adjusting weights.
3. Verify Vietnamese explanation fidelity, then connect validated snapshots to the private
   draft feed and correction/withdrawal cancellation. Keep automated delivery disabled.
4. Only after an end-to-end real-source quality check, freeze predictions on100unused
   economic-event clusters before independent AI labeling. Current24sources are exposed;
   narrative outcome scoring and quantified financial impact remain future work.

No user decision blocks this implementation. Technical quality prevents production promotion.
See [contract](../docs/reader-engine-writer.md) and latest checkpoint/self-review.
