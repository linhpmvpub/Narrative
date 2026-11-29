"""Run explicitly in isolated pinned NLP environment; synthetic cases, not market gold."""

import json
from datetime import UTC, datetime

import spacy

from engine.event_candidates import run_model
from engine.ingestion.contracts import digest
from engine.source_actor import annotate
from engine.source_facts import compile_facts, document, packet, verify


def main():
    assert spacy.__version__ == "3.8.11"
    nlp = spacy.load("en_core_web_sm")
    assert nlp.meta["version"] == "3.8.0"
    cases = [
        ("Alpha built factories.", "ACTIVE", None),
        ("Alpha will build factories.", "ACTIVE", None),
        ("Factories were built by Alpha.", "PASSIVE", None),
        ("Alpha did not build factories.", "ACTIVE", "NEGATION_IN_SENTENCE"),
        ("Alpha might build factories.", "ACTIVE", "CONDITIONAL_OR_MODAL"),
        ("They built factories.", "ACTIVE", "UNRESOLVED_ACTOR_REFERENCE"),
        ("Beta said Alpha built factories.", "ACTIVE", "EMBEDDED_OR_ATTRIBUTED_CLAIM"),
        ("If Alpha built factories, demand would increase.", "ACTIVE", "CONDITIONAL_OR_MODAL"),
    ]
    input_packet = {"schema": "reviewed-extraction-input-v1", "documents": [
        {"selection_sha256": "synthetic", "packet_sha256": "synthetic",
         "blocks": [{"text": text, "source_spans": []} for text, _, _ in cases]}
    ]}
    result = run_model(input_packet, nlp)
    for (text, voice, flag), row in zip(cases, result["rows"], strict=True):
        events = [e for e in row["candidates"] if e["predicate_lemma"] == "build"]
        assert len(events) == 1, (text, row)
        event = events[0]
        assert event["voice"] == voice, (text, event)
        expected_actor = "they" if text.startswith("They ") else "alpha"
        assert event["actor"]["text"].casefold() == expected_actor, (text, event)
        assert event["object"]["text"].casefold() == "factories", (text, event)
        if flag:
            assert flag in event["review_flags"], (text, event)
        for field in ["actor", "object", "predicate", "sentence"]:
            s = event[field]
            assert text[s["start"]:s["end"]] == s["text"]
        assert event["delivery"] == "disabled" and event["mechanism"] == "UNKNOWN"
    assert result["rows"][1]["candidates"][0]["phase"] == "PROPOSED"
    at = datetime(2026, 11, 29, tzinfo=UTC)
    for text, _, flag in cases:
        text = text.replace("Alpha", "Contoso")
        doc = document("synthetic", "1", text, available_at=at)
        p = packet(doc, at)
        annotations = annotate(p, nlp, {"engine": "spacy", "version": spacy.__version__,
            "model": "en_core_web_sm", "model_version": nlp.meta["version"],
            "model_files_sha256": "synthetic-smoke-model-installed-from-pinned-requirements"})
        action = "built" if "built" in text else "build"
        draft = {"facts": [dict(passage_id=p["passages"][0]["id"], actor="", action=action,
            asset="Factories" if text.startswith("Factories") else "factories",
            group="capacity", phase="UNKNOWN", negated=False)]}
        facts = compile_facts(doc, draft, at, actor_annotations=annotations,
                              expected_annotations_sha256=digest(annotations))
        actor = facts["facts"][0]["actor"]
        assert (actor is None) == bool(flag), (text, facts)
        if actor:
            assert actor["text"] == "Contoso"
        verify(facts, doc, at)
    print(json.dumps({"synthetic_model_cases_passed": len(cases),
                      "actor_resolution_cases_passed": len(cases), "human_gold": False}))


if __name__ == "__main__":
    main()
