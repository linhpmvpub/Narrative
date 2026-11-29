"""Synthetic provenance and actor/exposure contracts; not model accuracy labels."""

from copy import deepcopy
from datetime import UTC, datetime, timedelta

import pytest
from test_company_discovery import discovery as discovery
from test_company_profiles import dossier as dossier

from engine import fact_reasoning as fr
from engine import source_facts as sf
from engine.company_profiles import load_bundle
from engine.ingestion.contracts import digest
from engine.shadow_analyst import catalog

NOW = datetime(2026, 11, 29, tzinfo=UTC)


def source(text="Builder plans server memory expansion.", revision="1"):
    return sf.document("synthetic-source", revision, text, available_at=NOW, published_at=NOW)


def extracted(doc, *, actor="Builder", action="plans", asset="server memory", **fields):
    p = sf.packet(doc, NOW)
    draft = dict(passage_id=p["passages"][0]["id"], actor=actor, action=action, asset=asset,
                 group="capacity", phase="PLAN", negated=False)
    draft.update(fields)
    return sf.compile_facts(doc, {"facts": [draft]}, NOW)


def test_ids_and_citations_are_revision_bound_and_source_only():
    doc = source()
    facts = extracted(doc)
    assert sf.citations([facts["facts"][0]["id"]], facts, doc, NOW)[0]["quote"] == doc["text"]
    assert facts == extracted(doc)
    changed = source(revision="2")
    assert extracted(changed)["facts"][0]["id"] != facts["facts"][0]["id"]
    with pytest.raises(ValueError):
        sf.verify(facts, changed, NOW)
    assert set(sf.packet(doc, NOW)) == {"version", "source_key", "source_id", "revision", "passages"}


@pytest.mark.parametrize("field,value", [("actor", "Fjord"), ("action", "invented revenue"),
                                         ("asset", "Database evidence never in news")])
def test_fabricated_or_graph_copied_spans_cannot_be_facts(field, value):
    with pytest.raises(ValueError, match="span"):
        extracted(source(), **{field: value})


@pytest.mark.parametrize("status", ["SUPERSEDED", "WITHDRAWN", "HELD"])
def test_current_lifecycle_invalidates_old_facts(status):
    doc = source()
    facts = extracted(doc)
    doc["status"] = status
    with pytest.raises(ValueError, match="Source unavailable"):
        sf.citations([facts["facts"][0]["id"]], facts, doc, NOW)


@pytest.mark.parametrize("field", ["available_at", "published_at"])
def test_future_source_unavailable(field):
    doc = source()
    doc[field] = (NOW + timedelta(seconds=1)).isoformat()
    with pytest.raises(ValueError, match="future"):
        sf.packet(doc, NOW)


def test_unknown_actor_is_not_guessed_from_title_or_database():
    doc = source("Builder reports results. Revenue increased 5%.")
    p = sf.packet(doc, NOW)
    draft = dict(passage_id=p["passages"][1]["id"], actor="", action="increased", asset="Revenue",
                 group="results", phase="REPORTED", negated=False)
    f = sf.compile_facts(doc, {"facts": [draft]}, NOW)
    assert f["facts"][0]["actor"] is None
    draft["actor"] = "Builder"
    with pytest.raises(ValueError, match="span"):
        sf.compile_facts(doc, {"facts": [draft]}, NOW)


def test_duplicate_text_uses_explicit_locations_and_unicode_offsets():
    doc = source("Élan plans expansion. Élan plans expansion.")
    p = sf.packet(doc, NOW)
    rows = [dict(passage_id=s["id"], actor="Élan", action="plans", asset="expansion",
                 group="capacity", phase="PLAN", negated=False) for s in p["passages"]]
    f = sf.compile_facts(doc, {"facts": [*rows, rows[0]]}, NOW)
    assert len(f["facts"]) == 2
    cites = sf.citations([v["id"] for v in f["facts"]], f, doc, NOW)
    assert len({c["start"] for c in cites}) == 2
    assert {c["quote"] for c in cites} == {"Élan plans expansion."}


@pytest.mark.parametrize("change", ["actor", "phase", "id", "source"])
def test_tampered_fact_sets_rejected(change):
    doc = source()
    facts = extracted(doc)
    if change == "source":
        doc["text"] += " Additional text."
    else:
        facts["facts"][0][change] = "forged"
    with pytest.raises(ValueError):
        sf.verify(facts, doc, NOW)


def setup_graph(discovery):
    root, _, at = discovery
    doc = sf.document("synthetic", "1", "Builder plans server memory expansion.", available_at=at)
    p = sf.packet(doc, at)
    facts = sf.compile_facts(doc, {"facts": [dict(passage_id=p["passages"][0]["id"], actor="Builder",
        action="plans", asset="server memory", group="capacity", phase="PLAN", negated=False)]}, at)
    ctx, packet = fr.context(facts, doc, [{"company_id": "co"}], catalog({"co": load_bundle(root)}, at), at)
    route = next(r["route"] for r in ctx["retrieved"] if r["route"]["kind"] == "FACTOR_EXPOSURE")
    raw = {"decisions": {"co": dict(company_id="co", selection="EXPOSURE_CONTEXT",
            fact_ids=[facts["facts"][0]["id"]], route_id=route["id"], rationale="Synthetic conditional exposure")}}
    return doc, facts, ctx, packet, raw, at


def test_event_actor_and_affected_company_are_distinct(discovery):
    doc, facts, ctx, packet, raw, at = setup_graph(discovery)
    out = fr.assess(raw, facts, doc, ctx, at, expected_context_sha256=digest(ctx))[0]
    assert out["selected"] and not out["priority"]
    assert out["event_actor"]["text"] == "Builder" and out["affected_company_id"] == "co"
    assert out["relation_role"] == "CONDITIONAL_EXPOSURE" and out["direction"] == "UNKNOWN"
    assert out["citations"][0]["quote"] == doc["text"]
    assert "rationale" not in out["explanation"]
    assert len(packet["facts"]) == 1


@pytest.mark.parametrize("fault", ["foreign_fact", "wrong_route", "role", "quote", "actor", "inconsistent"])
def test_graph_stage_cannot_write_news_or_bypass_fact_references(discovery, fault):
    doc, facts, ctx, _, raw, at = setup_graph(discovery)
    d = raw["decisions"]["co"]
    if fault == "foreign_fact":
        d["fact_ids"] = ["f:invented"]
    elif fault == "wrong_route":
        d["route_id"] = "absent"
    elif fault == "role":
        d["selection"] = "DIRECT_CONTEXT"
    elif fault == "inconsistent":
        d["selection"] = "NOT_RELEVANT"
    else:
        d[fault] = "invented news"
    if fault in {"quote", "actor", "inconsistent"}:
        with pytest.raises(ValueError):
            fr.assess(raw, facts, doc, ctx, at, expected_context_sha256=digest(ctx))
    else:
        out = fr.assess(raw, facts, doc, ctx, at, expected_context_sha256=digest(ctx))[0]
        assert not out["selected"] and out["validation_faults"] and not out["citations"]


def test_modified_context_is_rejected(discovery):
    doc, facts, ctx, _, raw, at = setup_graph(discovery)
    expected = digest(ctx)
    ctx = deepcopy(ctx)
    ctx["retrieved"][0]["route"]["scope"] = "fabricated"
    with pytest.raises(ValueError, match="Changed graph"):
        fr.assess(raw, facts, doc, ctx, at, expected_context_sha256=expected)
