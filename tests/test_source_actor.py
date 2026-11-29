"""Synthetic syntax contracts, not labels of real source/model correctness."""

from copy import deepcopy

import pytest
from test_event_candidates import parsed
from test_source_facts import NOW, source

from engine import source_actor as sa
from engine import source_facts as sf
from engine.ingestion.contracts import digest


def fixture(name="Aster"):
    return parsed([name, "expanded", "wafer", "production"], [1, 1, 3, 1],
                  ["nsubj", "ROOT", "compound", "dobj"], ["PROPN", "VERB", "NOUN", "NOUN"])


def bundle(doc, tokens):
    p = sf.packet(doc, NOW)
    assert len(p["passages"]) == 1
    return {"version": sa.ANNOTATIONS, "source_key": p["source_key"],
            "parser": {k: "synthetic" for k in ("engine", "version", "model", "model_version", "model_files_sha256")},
            "passages": [{"passage_id": p["passages"][0]["id"], "text_sha256": digest(doc["text"]), "tokens": tokens}]}


def compile_case(text, tokens, **fields):
    doc = source(text)
    draft = dict(passage_id=sf.packet(doc, NOW)["passages"][0]["id"], actor="", action="expanded",
                 asset="production", group="capacity", phase="REPORTED", negated=False)
    draft.update(fields)
    annotations = bundle(doc, tokens)
    facts = sf.compile_facts(doc, {"facts": [draft]}, NOW, actor_annotations=annotations,
                            expected_annotations_sha256=digest(annotations))
    return doc, facts


@pytest.mark.parametrize("name", ["Aster", "Fjord", "Élan"])
def test_named_subject_recovery_is_generic_revision_bound_and_auditable(name):
    doc, fs = compile_case(*fixture(name))
    f = fs["facts"][0]
    assert f["actor"]["text"] == name
    assert f["actor_resolution"]["status"] == "SOURCE_SYNTAX_PROPOSAL"
    assert f["actor_resolution"]["identity"] == "UNVERIFIED"
    assert fs["extraction"]["facts"][0]["actor"] == ""
    old = sf.compile_facts(doc, fs["extraction"], NOW)
    assert old["facts"][0]["actor"] is None and old["facts"][0]["id"] != f["id"]
    assert sf.verify(fs, doc, NOW)[f["id"]] == f
    assert sf.citations([f["id"]], fs, doc, NOW)[0]["quote"] == doc["text"]
    with pytest.raises(ValueError):
        sf.citations([old["facts"][0]["id"]], fs, doc, NOW)


def test_passive_actor_is_agent_not_asset():
    text, tokens = parsed(["Factories", "were", "built", "by", "Aster"], [2, 2, 2, 2, 3],
        ["nsubjpass", "auxpass", "ROOT", "agent", "pobj"], ["NOUN", "AUX", "VERB", "ADP", "PROPN"])
    _, fs = compile_case(text, tokens, action="built", asset="Factories")
    assert fs["facts"][0]["actor"]["text"] == "Aster"
    assert fs["facts"][0]["actor_resolution"]["voice"] == "PASSIVE"


@pytest.mark.parametrize("word,pos", [("It", "PRON"), ("Revenue", "NOUN"), ("Company", "NOUN")])
def test_pronouns_metrics_and_generic_entities_remain_unknown(word, pos):
    text, tokens = fixture(word)
    tokens[0]["pos"] = pos
    _, fs = compile_case(text, tokens)
    assert fs["facts"][0]["actor"] is None


@pytest.mark.parametrize("word,dep,pos", [("may", "aux", "AUX"), ("not", "neg", "PART"),
                                         ("said", "ccomp", "VERB"), ("and", "conj", "CCONJ")])
def test_uncertain_or_attributed_sentence_is_not_promoted(word, dep, pos):
    text, tokens = parsed(["Aster", word, "expanded", "production"], [2, 2, 2, 2],
                          ["nsubj", dep, "ROOT", "dobj"], ["PROPN", pos, "VERB", "NOUN"])
    _, fs = compile_case(text, tokens)
    assert fs["facts"][0]["actor"] is None


def test_possessive_competitor_does_not_turn_named_owner_into_actor():
    text, tokens = parsed(["Aster", "'s", "rival", "Boreal", "expanded", "production"],
        [3, 0, 3, 4, 4, 4], ["poss", "case", "compound", "nsubj", "ROOT", "dobj"],
        ["PROPN", "PART", "NOUN", "PROPN", "VERB", "NOUN"])
    _, fs = compile_case(text, tokens)
    assert fs["facts"][0]["actor"] is None
    assert "COMPLEX_ACTOR_SCOPE" in fs["facts"][0]["actor_resolution"]["reasons"]


@pytest.mark.parametrize("fields", [{"action": "production"}, {"asset": "Aster"}])
def test_different_predicate_or_mismatched_asset_does_not_borrow_subject(fields):
    _, fs = compile_case(*fixture(), **fields)
    assert fs["facts"][0]["actor"] is None


def test_explicit_model_actor_and_semantic_fields_are_not_overwritten():
    _, fs = compile_case(*fixture(), actor="wafer", phase="SPECULATION", negated=True)
    f = fs["facts"][0]
    assert f["actor"]["text"] == "wafer" and "actor_resolution" not in f
    assert f["phase"] == "SPECULATION" and f["negated"]
    # Literal source validation is not a correctness claim about the model actor.


@pytest.mark.parametrize("field", ["actor", "action", "asset"])
def test_syntax_cannot_salvage_invalid_model_source_spans(field):
    with pytest.raises(ValueError, match="span"):
        compile_case(*fixture(), **{field: "invented outside source"})


@pytest.mark.parametrize("change", ["digest", "source", "text", "duplicate", "missing", "token", "parser"])
def test_foreign_incomplete_or_corrupt_annotations_fail_closed(change):
    text, tokens = fixture()
    doc = source(text)
    a = bundle(doc, tokens)
    pin = digest(a)
    if change == "source":
        a["source_key"] = "foreign"
    elif change == "text":
        a["passages"][0]["text_sha256"] = "foreign"
    elif change == "duplicate":
        a["passages"].append(deepcopy(a["passages"][0]))
    elif change == "missing":
        a["passages"] = []
    elif change == "token":
        a["passages"][0]["tokens"][0]["start"] += 1
    elif change == "parser":
        a["parser"] = {}
    if change != "digest":
        pin = digest(a)
    else:
        pin = "wrong"
    with pytest.raises(ValueError):
        sf.compile_facts(doc, {"facts": []}, NOW, actor_annotations=a, expected_annotations_sha256=pin)


@pytest.mark.parametrize("change", ["actor", "resolution", "annotations", "revision", "withdrawn"])
def test_citation_revalidation_rejects_tampering_and_source_lifecycle(change):
    doc, fs = compile_case(*fixture())
    f = fs["facts"][0]
    if change == "actor":
        f["actor"]["text"] = "Boreal"
    elif change == "resolution":
        f["actor_resolution"]["status"] = "VERIFIED"
    elif change == "annotations":
        fs["actor_annotations"]["parser"]["model"] = "another-model"
    elif change == "revision":
        doc["revision"] = "changed"
    else:
        doc["status"] = "WITHDRAWN"
    with pytest.raises(ValueError):
        sf.citations([f["id"]], fs, doc, NOW)


def test_annotation_pin_without_evidence_is_rejected():
    with pytest.raises(ValueError, match="Missing"):
        sf.compile_facts(source(), {"facts": []}, NOW, expected_annotations_sha256="missing")


def test_omitted_tokens_cannot_hide_source_qualifiers():
    text, tokens = parsed(["If", "Aster", "expanded", "production"], [2, 2, 2, 2],
        ["mark", "nsubj", "ROOT", "dobj"], ["SCONJ", "PROPN", "VERB", "NOUN"])
    tokens = tokens[1:]
    for t in tokens:
        t["head"] -= 1
    with pytest.raises(ValueError, match="omitted source"):
        compile_case(text, tokens)


def test_questions_do_not_supply_automatic_actor_recovery():
    text, tokens = parsed(["Aster", "expanded", "production", "?"], [1, 1, 1, 1],
        ["nsubj", "ROOT", "dobj", "punct"], ["PROPN", "VERB", "NOUN", "PUNCT"])
    _, fs = compile_case(text, tokens)
    assert fs["facts"][0]["actor"] is None


@pytest.mark.parametrize("role", ["rival", "subsidiary", "customer"])
def test_compound_relationship_phrase_does_not_promote_an_embedded_issuer(role):
    text, tokens = parsed(["Fjord", role, "Aster", "expanded", "production"], [2, 2, 3, 3, 3],
        ["compound", "compound", "nsubj", "ROOT", "dobj"], ["PROPN", "NOUN", "PROPN", "VERB", "NOUN"])
    _, fs = compile_case(text, tokens)
    assert fs["facts"][0]["actor"] is None


def test_company_and_named_executive_are_not_one_company_actor():
    text, tokens = parsed(["Fjord", "CEO", "Aster", "expanded", "production"], [2, 2, 3, 3, 3],
        ["compound", "compound", "nsubj", "ROOT", "dobj"], ["PROPN", "PROPN", "PROPN", "VERB", "NOUN"])
    for token, entity in zip(tokens, ["ORG", "", "PERSON", "", ""], strict=True):
        token["entity"] = entity
    _, fs = compile_case(text, tokens)
    assert fs["facts"][0]["actor"] is None
