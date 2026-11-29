# Structured article events and source participants

ARTICLE_STRUCTURE_V1 → SOURCE_EVENT_FACTS_V3 → NORMALIZED_COMPANY_ASSESSMENT_V5.
This is an explicit local experimental reader contract, not a production feed rollout.
Follow the [product direction](../codex/PRODUCT_DIRECTION.md) and
[reader/engine/writer separation](reader-engine-writer.md). No ticker exceptions,
profile changes, benchmark relabeling, cloud inference or notification delivery.

## Source structure

Keep original paragraph and sentence offsets, punctuation and text. Corporate/title/
month abbreviations, decimals, URLs and closing quotes have bounded protection;
semicolon lists stay together. Blocks and passages retain BODY/HEADING/CONTEXT roles.
About/forward-looking/contact headings conservatively begin a context section through
the end of the article. All context stays in the source plan. The reader receives only
BODY passages, six per packet by default (maximum eight); no truncation. Long BODY
passages fail explicitly. Long context lists remain stored but cannot become facts.

This is a deterministic English boundary heuristic, not a universal document parser.
Short unpunctuated paragraphs can be classified as headings, and body text after an
About section can be conservatively excluded. Boilerplate detection does not prove
that every qualification has been understood. Report these exclusions separately;
do not call BODY-only model input a complete semantic reading of all source text.
Legacy source sentence and fact versions retain their original verification behavior.

## Participants and assertion identity

The source-only model proposes literal named participants with ACTOR/RECIPIENT/
CUSTOMER/SUPPLIER/OTHER roles. It sees no target companies, graph or benchmark labels.
An ACTOR performs this action; a recipient or mentioned organization does not become
another actor. All spans are selected in the same passage, with explicit occurrence
selection for repeated strings. Generic actors/pronouns are not resolved from graph.

Coordinated named subjects use a bounded connector contract (`and`, `&`, commas,
optional exchange listings). Each actor gets a source-bound fact projection; all
projections share one assertion_id. Two projections are not two events or independent
confirmations. Disjoint subjects, object recipients and post-action names cannot be
joined into a coordinated subject. Engine action/object/clause checks still apply:
literal validity alone does not prove that the model assigned the correct roles.

V2 also requires actor and action spans to be disjoint: copying an entire utterance
into both roles is not a valid event contract. V1 verification is retained explicitly
for the locked initial pilot. The V2 guard was tested on the same raw V1 model outputs;
that replay is not a new model run or independent semantic evaluation.

Source participant labels never create database relationships. The engine still needs
reviewed issuer names or an eligible sourced exposure path. Parent/subsidiary identity
stays separate. Narrative projection follows the company assessment, not vice versa.

## Phase and authority

Preserve the model phase and record a separate effective phase with its literal cue.
Bounded local cues such as `will`, `plans`, `to invest`, `may` and `might` can downgrade
REPORTED to PLAN/SPECULATION. Never upgrade uncertainty to reported completion.
Negation stays explicit. The phase guard is conservative and incomplete; it is not a
general temporal inference system. Distinct actions should be separate assertions:
signing an agreement does not mean its investment or factory has been delivered.

V3 excludes `May` followed by a numeric day/year from the modal cue, including when
the model selects an entire dated action. Actual `may/might/could` remain uncertain.
V1/V2 verification preserves the earlier behavior for audit; a later source-role
replay must not overwrite those locked facts. This bounded date guard does not solve
arbitrary temporal or quoted-speech interpretation.

REPORTED means source-asserted activity, not independent truth or realized financial
effect. completion_verified remains false. Writer packets carry participants,
assertion_id and phase review; instructions prohibit counting projections as separate
events or presenting plans as completed projects. Writer wording remains semantically
unverified even when citations and immutable engine decisions pass validation.

## Verification and evaluation

Verification reconstructs the complete structured fact set, including packet scope,
partial/rejection history, roles and phase. Source revision, lifecycle, availability,
publication time or changed metadata invalidate reuse. Citations refer to the original
full source offsets, not concatenated or model-authored quotes.

Keep raw requests/responses before parsing and retain failures. Distinguish assertions,
actor projections and company units. A failed or partially rejected packet makes its
article-level completeness unavailable, not a negative relevance label. Completed
transport/validation still does not prove extraction recall or semantic accuracy.

Replay both fixed production benchmark series plus the cached normalized track at
the same profile/source cutoff. Old facts do not acquire new structure or roles by
replay. An unlabeled real-source diagnostic is not a new benchmark gain; changed input
scope prevents comparing accepted-fact counts directly with the old full-text reader.
Before independent evaluation, expand unused source strata and lock predictions.
