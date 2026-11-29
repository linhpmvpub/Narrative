# Source actor recovery contract

This optional local shadow step fills only an omitted actor using an explicit named
grammatical subject of the same source action. It does not identify affected companies,
borrow names from the relationship database or enable delivery. Company intelligence
remains the primary product; this is an extraction boundary, not an impact model.

`source_actor.annotate(packet, nlp, parser_identity)` exports the complete original
passage tokens with dependency heads, offsets and parser/model provenance. Use the
pinned local extraction environment and hash its model files. No case rewriting or
cross-sentence antecedent substitution occurs. The application does not acquire a
spaCy dependency or download a model automatically.

`source_facts.compile_facts(..., actor_annotations=annotations,
expected_annotations_sha256=digest(annotations))` checks source revision, complete
passage inventory, source/token coverage and the caller's expected annotation digest.
Source spans from the original model extraction must still validate. Missing annotations
or corrupt evidence fail closed when the option is requested. The digest binds an
artifact; it does not certify parser correctness or authenticate an untrusted producer.

The candidate must have one explicit named head, one supported action predicate and a
compatible object when the model supplies an asset. Passive subjects are patients; only
an explicit passive agent can supply the actor. Pronouns, generic noun heads, ownership
and apposition ambiguity, coordination, questions, conditional/negated or attributed
sentences remain unresolved. The current parser proposer also requires an explicit
object, so intransitive actions are a known recall limitation. Reject compound relationship
nouns and mixed company/person named-entity spans as well; otherwise a named executive or
a rival can accidentally promote an embedded issuer. Parser POS/NER errors still remain
possible even when these structural rules pass.

An accepted actor is marked `SOURCE_SYNTAX_PROPOSAL`, identity `UNVERIFIED`. Preserve
the original extraction, annotation evidence/hash, resolution policy and support spans;
generate a new fact ID. Citation verification recomputes the resolution and rejects old
IDs or changed source lifecycle. Existing model actors, phase, negation, numbers and
asset/action spans are never overwritten. A literal model actor can itself be wrong;
this recovery step does not fix that problem.

The fact-graph runner accepts `--actor-annotations` and
`--actor-annotations-sha256`. The JSON bundle maps each source packet's `source_key`
to its annotations; the supplied hash is the canonical `digest(bundle)`. Archive the
bundle with the immutable run. Missing entries prevent that source reaching graph
inference. This option remains outside the active feed and notification path.

Evaluate unchanged raw extractions before/after deterministic recovery, retaining every
failed source. Report source-validity, missing actors and recovered proposals separately
from actor correctness and company relevance. Exposed development data cannot become
blind evidence. The first real-source audit recovered **zero** omitted actors; see the
[audit report](../reports/source-actor-audit-2026-11-29.md). Do not promote this option
or freeze the 100-cluster study on the strength of synthetic tests.
