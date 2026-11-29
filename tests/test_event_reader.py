from copy import deepcopy
from datetime import UTC, datetime, timedelta

import pytest
from test_company_discovery import discovery as discovery
from test_company_profiles import dossier as dossier
from test_normalized_mechanisms import scoped_bundle

from engine import company_news_writer as writer
from engine import event_reader as reader
from engine import source_facts as sf
from engine import source_structure as structure
from engine.company_news_writer import packet
from engine.company_profiles import ProfileBundle
from engine.ingestion.contracts import digest
from engine.normalized_assessment import assess

AT = datetime(2026, 11, 29, tzinfo=UTC)


def document(text, at=AT):
    return sf.document("synthetic:structured", "1", text, available_at=at, published_at=at)


def proposal(actors, action, asset, *, passage="p0", phase="REPORTED", others=()):
    def q(value):
        return {"text": value, "occurrence": None} if value else None
    return {"passage": passage, "participants": [{"name": q(a), "role": "ACTOR"} for a in actors]
            + [{"name": q(name), "role": role} for name, role in others],
            "action": q(action), "asset": q(asset), "group": "UNKNOWN", "phase": phase, "negated": False}


@pytest.mark.parametrize("text,count", [
    ('“Fjord opens a plant.” Cedar resumes shipments.', 2),
    ('Fjord Inc., based in Calif., reports revenue. Cedar reports bookings.', 2),
    ('Fjord reports on Feb. 25, 2026. Cedar reports tomorrow.', 2),
    ('Dr. Lake said “Fjord will expand.” Cedar disagrees.', 2),
    ('The contract covers supply; financing; and maintenance.', 1),
    ('Fjord reports 5.4% growth. Its U.S. facility opens.', 2),
    ('See https://example.org/a.b for the announcement. Cedar reports earnings.', 2),
])
def test_article_sentences_preserve_qualifiers_and_quote_closers(text, count):
    value = structure.structure(document(text), AT)
    assert len(value["passages"]) == count
    assert all(text[p["start"]:p["end"]] == p["text"] for p in value["passages"])
    assert not any(p["text"] in {'”', '"', ';'} for p in value["passages"])


def test_sections_retained_but_not_eligible_for_operating_assertions():
    text = "A New Chapter\n\nFjord opens a plant.\n\nAbout Fjord\n\nFjord makes processors.\n\nForward-Looking Statements\n\nPlans may change; deliveries depend on demand."
    source = document(text)
    plan = structure.structure(source, AT)
    assert [b["kind"] for b in plan["blocks"]] == ["HEADING", "BODY", "CONTEXT", "CONTEXT", "CONTEXT", "CONTEXT"]
    assert len(structure.packets(source, AT)[0]["passages"]) == 1
    fs = reader.compile_facts(source, {"facts": [proposal(["Fjord"], "makes", "processors", passage="p3")]}, AT)
    assert fs["partial"] and not fs["facts"]
    assert plan["blocks"][-1]["text"] in text


@pytest.mark.parametrize("tail,action,asset,expected,negated", [
    ("will ship processors", "ship", "processors", "PLAN", False),
    ("to invest in a factory", "to invest", "factory", "PLAN", False),
    ("plans a factory", "plans", "factory", "PLAN", False),
    ("announced plans to build a factory", "announced", "plans to build a factory", "PLAN", False),
    ("may open a factory", "open", "factory", "SPECULATION", False),
    ("might resume shipments", "resume", "shipments", "SPECULATION", False),
    ("completed a factory", "completed", "factory", "REPORTED", False),
    ("signed an agreement to build a factory", "signed", "agreement", "REPORTED", False),
    ("did not resume shipments", "resume", "shipments", "REPORTED", True),
    ("will not resume shipments", "resume", "shipments", "PLAN", True),
])
def test_source_cues_never_turn_intent_into_completed_outcome(tail, action, asset, expected, negated):
    source = document("Fjord " + tail + ".")
    fs = reader.compile_facts(source, {"facts": [proposal(["Fjord"], action, asset)]}, AT)
    fact = fs["facts"][0]
    assert fact["phase"] == expected and fact["negated"] == negated
    assert not fact["phase_review"]["completion_verified"]
    assert sf.verify(fs, source, AT)[fact["id"]] == fact


@pytest.mark.parametrize("phase", ["PLAN", "SPECULATION", "BACKGROUND", "UNKNOWN"])
def test_no_phase_upgrade_from_model_uncertainty(phase):
    fs = reader.compile_facts(document("Fjord opened a factory."), {"facts": [proposal(["Fjord"], "opened", "factory", phase=phase)]}, AT)
    assert fs["facts"][0]["phase"] == phase


def test_modal_in_a_company_name_is_not_a_future_cue():
    fs = reader.compile_facts(document("May Devices reports revenue."), {"facts": [proposal(["May Devices"], "reports", "revenue")]}, AT)
    assert fs["facts"][0]["phase"] == "REPORTED"


def test_long_risk_list_retained_but_never_a_reader_fact():
    text = "Fjord ships processors.\n\nForward-Looking Statements\n\n" + "risk of delays; " * 200 + "other risks."
    source = document(text)
    plan = structure.structure(source, AT)
    assert any(len(p["text"]) > 2500 and p["kind"] == "CONTEXT" for p in plan["passages"])
    assert sum(len(p["passages"]) for p in structure.packets(source, AT)) == 1
    assert plan["blocks"][-1]["text"] == text.split("\n\n")[-1]


@pytest.mark.parametrize("text,actors", [
    ("Fjord and Cedar report revenue.", ["Fjord", "Cedar"]),
    ("Fjord, Cedar, and Elm report revenue.", ["Fjord", "Cedar", "Elm"]),
    ("Fjord (NASDAQ: FJD) and Cedar (NYSE: CDR) report revenue.", ["Fjord", "Cedar"]),
])
def test_joint_role_projections_share_one_assertion_and_citation(text, actors):
    source = document(text)
    fs = reader.compile_facts(source, {"facts": [proposal(actors, "report", "revenue")]}, AT)
    assert not fs["partial"] and len(fs["facts"]) == len(actors)
    assert len({f["assertion_id"] for f in fs["facts"]}) == 1
    assert len({f["id"] for f in fs["facts"]}) == len(actors)
    assert all(c["quote"] == text for c in sf.citations([f["id"] for f in fs["facts"]], fs, source, AT))


@pytest.mark.parametrize("text", [
    "Fjord ships processors to Cedar.",
    "Fjord with Cedar ships processors.",
    "Fjord and Cedar said Elm ships processors.",
])
def test_counterpart_or_quoted_party_not_silently_a_coactor(text):
    source = document(text)
    fs = reader.compile_facts(source, {"facts": [proposal(["Fjord"], "ships", "processors", others=[("Cedar", "RECIPIENT")])]}, AT)
    assert len(fs["facts"]) == 1
    assert fs["facts"][0]["actor"]["text"] == "Fjord"
    assert len(fs["facts"][0]["participants"]) == 2


@pytest.mark.parametrize("text", ["Fjord ships processors to Cedar.", "Fjord while Cedar ships processors."])
def test_disjoint_or_passive_parties_cannot_be_one_joint_subject(text):
    fs = reader.compile_facts(document(text), {"facts": [proposal(["Fjord", "Cedar"], "ships", "processors")]}, AT)
    assert fs["partial"] and not fs["facts"]


@pytest.mark.parametrize("field", ["participants", "phase_review", "actor_group", "source", "scope"])
def test_role_phase_revision_and_scope_tampering_rejected(field):
    source = document("Fjord and Cedar will report revenue.")
    fs = reader.compile_facts(source, {"facts": [proposal(["Fjord", "Cedar"], "report", "revenue")]}, AT)
    changed = deepcopy(fs)
    if field == "source":
        source["revision"] = "2"
    elif field == "scope":
        changed["passage_ids"] = []
    else:
        changed["facts"][0][field] = [] if field != "phase_review" else {"effective_phase": "REPORTED"}
    with pytest.raises(ValueError):
        sf.verify(changed, source, AT)


@pytest.mark.parametrize("status", ["WITHDRAWN", "SUPERSEDED", "HELD"])
def test_inactive_source_and_future_source_rejected(status):
    source = document("Fjord reports revenue.")
    source["status"] = status
    with pytest.raises(ValueError):
        reader.compile_facts(source, {"facts": []}, AT)
    source["status"] = "ACTIVE"
    with pytest.raises(ValueError):
        reader.compile_facts(source, {"facts": []}, AT - timedelta(seconds=1))


def test_joint_participant_routes_require_reviewed_company_scope_and_reach_writer(discovery):
    _, data, at = discovery
    bundle = ProfileBundle.model_validate(data)
    source = document("Fjord and Cedar report revenue.", at)
    fs = reader.compile_facts(source, {"facts": [proposal(["Fjord", "Cedar"], "report", "revenue")]}, at)
    decision = assess(fs, source, {"synthetic": bundle}, at)
    row = decision["decisions"][0]
    assert row["selected"] and row["priority"] and not row["delivery_authorized"]
    assert all(f["event_actor"]["text"] == "Fjord" for f in row["facts"])
    metadata = packet(decision)["cards"][0]["facts"][0]["normalization"]
    assert len(metadata["participants"]) == 2 and metadata["assertion_id"]
    assert not metadata["phase_review"]["completion_verified"]


def test_joint_operating_source_reuses_shared_exposure_graph(discovery):
    _, data, at = discovery
    _, bundle = scoped_bundle(data)
    source = document("Cedar and Elm open a new data center.", at)
    fs = reader.compile_facts(source, {"facts": [proposal(["Cedar", "Elm"], "open", "new data center")]}, at)
    decision = assess(fs, source, {"synthetic": bundle}, at)
    assert decision["decisions"][0]["selected"]
    assert decision["decisions"][0]["financial_magnitude"] == "UNKNOWN"


@pytest.mark.parametrize("fault", [None, "participants", "phase", "withdrawn"])
def test_structured_writer_revalidates_source_roles_and_phase(discovery, fault):
    from test_reader_engine_writer import copy_for

    _, data, at = discovery
    bundles = {"synthetic": ProfileBundle.model_validate(data)}
    source = document("Fjord and Cedar will report revenue.", at)
    fs = reader.compile_facts(source, {"facts": [proposal(["Fjord", "Cedar"], "report", "revenue")]}, at)
    decision = assess(fs, source, bundles, at)
    assert decision["decisions"][0]["selected"] and not decision["decisions"][0]["priority"]
    raw = copy_for(decision)
    if fault == "participants":
        fs["facts"][0]["participants"] = []
    elif fault == "phase":
        fs["facts"][0]["phase"] = "REPORTED"
    elif fault == "withdrawn":
        source["status"] = "WITHDRAWN"
    if fault:
        with pytest.raises(ValueError):
            writer.finalize(raw, decision, fs, source, bundles, at, expected_decision_sha256=digest(decision))
    else:
        result = writer.finalize(raw, decision, fs, source, bundles, at, expected_decision_sha256=digest(decision))
        assert result["push_sent"] == 0 and result["delivery"] == "disabled"
        assert result["cards"][0]["engine_decision"] == decision["decisions"][0]


@pytest.mark.parametrize("text", [
    "Fjord and Cedar said Elm reports revenue.",
    "Fjord and Cedar deny that Elm reports revenue.",
])
def test_joint_subject_cannot_borrow_another_partys_action(discovery, text):
    _, data, at = discovery
    source = document(text, at)
    fs = reader.compile_facts(source, {"facts": [proposal(["Fjord", "Cedar"], "reports", "revenue")]}, at)
    result = assess(fs, source, {"synthetic": ProfileBundle.model_validate(data)}, at)
    assert not result["decisions"][0]["selected"]


@pytest.mark.parametrize("actor,action", [
    ("Fjord", "Fjord reports"),
    ("Fjord reports", "reports"),
    ("Fjord reports", "reports revenue"),
    ("Fjord reports revenue", "Fjord reports revenue"),
])
def test_actor_and_action_are_distinct_source_roles(actor, action):
    source = document("Fjord reports revenue.")
    raw = {"facts": [proposal([actor], action, "revenue")]}
    fs = reader.compile_facts(source, raw, AT)
    assert fs["version"] == "SOURCE_EVENT_FACTS_V3"
    assert not fs["facts"] and fs["partial"]
    assert fs["rejected_assertions"][0]["reason"] == "Actor and action spans must be disjoint"
    assert fs["extraction"] == raw


def test_historical_v1_structured_facts_keep_their_original_contract():
    source = document("Fjord reports revenue.")
    raw = {"facts": [proposal(["Fjord"], "Fjord reports", "revenue")]}
    old = reader.compile_facts(source, raw, AT, version="SOURCE_EVENT_FACTS_V1")
    assert old["facts"] and sf.verify(old, source, AT)
    new = reader.compile_facts(source, raw, AT)
    assert not new["facts"] and sf.verify(new, source, AT) == {}
    valid = {"facts": [proposal(["Fjord"], "reports", "revenue")]}
    old = reader.compile_facts(source, valid, AT, version="SOURCE_EVENT_FACTS_V1")
    new = reader.compile_facts(source, valid, AT)
    assert old["facts"][0]["id"] != new["facts"][0]["id"]


def test_unknown_event_contract_version_is_not_silently_interpreted():
    with pytest.raises(ValueError, match="version"):
        reader.compile_facts(document("Fjord reports revenue."), {"facts": []}, AT, version="future")


@pytest.mark.parametrize("date", ["May 6, 2025", "May 28, 2025", "May 2026"])
def test_calendar_month_in_action_is_not_a_speculative_modal(date):
    action = "will report revenue on " + date
    source = document("Fjord " + action + ".")
    raw = {"facts": [proposal(["Fjord"], action, "revenue", phase="PLAN")]}
    current = reader.compile_facts(source, raw, AT)
    assert current["facts"][0]["phase"] == "PLAN"
    assert current["facts"][0]["phase_review"]["literal_cue"] is None
    for version in ["SOURCE_EVENT_FACTS_V1", "SOURCE_EVENT_FACTS_V2"]:
        historical = reader.compile_facts(source, raw, AT, version=version)
        assert historical["facts"][0]["phase"] == "SPECULATION"
        assert sf.verify(historical, source, AT)


@pytest.mark.parametrize("modal", ["may", "might", "could"])
def test_calendar_guard_preserves_actual_uncertainty(modal):
    action = modal + " report revenue"
    source = document("Fjord " + action + ".")
    facts = reader.compile_facts(source, {"facts": [proposal(["Fjord"], action, "revenue")]}, AT)
    assert facts["facts"][0]["phase"] == "SPECULATION"
    assert facts["facts"][0]["phase_review"]["literal_cue"] == modal


def test_reported_action_with_month_stays_reported():
    action = "reported revenue on May 6"
    facts = reader.compile_facts(document("Fjord " + action + "."), {"facts": [proposal(["Fjord"], action, "revenue")]}, AT)
    assert facts["facts"][0]["phase"] == "REPORTED"
