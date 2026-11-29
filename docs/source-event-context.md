# Source event context for editorial attention

`NORMALIZED_COMPANY_ASSESSMENT_V3` extends the experimental reader → engine → writer
workflow. It links existing source facts before company assessment; it does not change
the reader's assertions, source IDs, graph, company universe or relevance selection.

The first `SOURCE_EVENT_CONTEXT_V1` rule is deliberately bounded:

1. Both facts were verified against the same active source version and exact passage.
2. They select the same actor at the same source position. Equal names at different
   positions, aliases, pronouns and graph identities do not establish this link.
3. A generic data-center intent is immediately followed by a coordinated project
   detail, using comma/and without another subject, contrast, alternative or sentence.
4. The second literal asset includes a positive physical power specification and a
   project/facility object. Currency, percentages, profits, software, solar projects,
   unrelated clauses and ambiguous multiple details cannot supply this context.
5. The original company discovery must independently pass its reviewed profile path,
   membership, market/vendor, source age and lifecycle checks. The link cannot select
   an otherwise unrelated company or repair a rejected graph scope.

For example, fictional “Larch targets data centers, eyes a 24MW project in Arbor”
can be more specific investor context than the first assertion alone. The additional
specification is quoted exactly; no capacity conversion, financial estimate, project
identity, customer, supplier, order or capital commitment is inferred.

This rule treats a specific **reported project intent** as editorially noteworthy.
It preserves `EXPLORATORY_INTENT`; priority does not mean approved investment or
completed construction. The criterion is specificity, not a calibrated materiality
threshold or a prediction of price/profit. Generic intent without linked detail
remains context-only. Amounts are never obtained from the relationship database.

The source-only linker records both fact IDs, exact quantity span, connector policy
version and an explicit conditional meaning. It is evaluated once per article input;
only accepted discoveries can consume its result. Attention rechecks the link and
policy. Ambiguous candidates are withheld; linked context has no transitive chaining.

The writer receives the original anchor and supporting facts separately. Both require
exact citations, even when they quote the same passage. Supporting facts are marked
as context, not a second company discovery. Before accepting a local preview, the
engine recomputes source, graph, link and priority. Withdrawn/revised sources, revoked
edges, changed context policy and omitted support citations invalidate pending output.
Generated prose still needs semantic review; this is not automatic delivery approval.

Limits: this is a small source-role grammar, not full event coreference or proven
project identity. It currently excludes cross-sentence context, repeated-name actors,
many locations/unit formats and vague references. A numeral alone is not materiality;
the scoped project relationship and bounded syntax are also required. New source
evaluation is needed before broadening grammar or promoting the workflow.
