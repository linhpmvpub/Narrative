"""Synthetic access-role contracts; no real-article labels or ticker exceptions."""

from copy import deepcopy
from datetime import timedelta

import pytest
from test_company_discovery import discovery as discovery
from test_company_profiles import dossier as dossier
from test_normalized_mechanisms import facts

from engine import company_news_writer as writer
from engine.company_profiles import ProfileBundle
from engine.ingestion.contracts import digest
from engine.normalized_assessment import assess


def profile(data, name="Fjord"):
    d = deepcopy(data)
    d["legal_name"] = d["nodes"][0]["label"] = name
    d["narratives"] = []
    d["company_discovery"] = [d["company_discovery"][1]]
    d["company_discovery"][0]["intents"] = ["DEMAND"]
    d["relationships"][1]["type"] = "AFFECTS_DEMAND"
    evidence = [{"source_id": "s", "quote": f"{name} supplies GPUs for compute infrastructure."}]
    d["relationships"][1]["evidence"] = evidence
    b = d["factor_bindings"][0]
    b.update(company_only=True, kind="SCOPED_ACTIVITY", topic_terms=["compute"], context_terms=["access"],
             change_terms=["restrictions"], evidence=evidence,
             access_constraint={"company_terms": [name], "relationship_id": "applies"})
    return d, ProfileBundle.model_validate(d)


@pytest.mark.parametrize("name", ["Fjord", "Cedar Devices"])
@pytest.mark.parametrize("template,action,asset,phase", [
    ("Agency restricts access to {n} GPUs.", "restricts", "access to {n} GPUs", "SOURCE_REPORTED_REQUIREMENT"),
    ("Agency will curb {n} compute access.", "curb", "{n} compute access", "FORWARD_LOOKING"),
    ("{n} GPU access is restricted by Agency.", "is restricted", "{n} GPU access", "SOURCE_REPORTED_REQUIREMENT"),
    ("Access to {n} AI chips is banned by Agency.", "banned", "Access to {n} AI chips", "SOURCE_REPORTED_REQUIREMENT"),
])
def test_literal_active_passive_roles_exact_exposure_and_writer(discovery, name, template, action, asset, phase):
    _, data, at = discovery
    _, bundle = profile(data, name)
    source, fs = facts(template.format(n=name), at, "Agency", action, asset.format(n=name), group="UNKNOWN")
    original = digest(fs)
    d = assess(fs, source, {"test": bundle}, at)
    row = d["decisions"][0]
    assert row["selected"] and row["priority"] and row["rank"] == 2
    event = row["facts"][0]["discoveries"][0]["normalized_mechanism"]
    assert event["event_type"] == "ACCESS_RESTRICTION" and event["phase"] == phase
    assert event["source_roles"]["actor"]["text"] == "Agency"
    assert event["affected_company_role"] == "CONDITIONAL_COMPUTE_ACCESS_EXPOSURE"
    assert not event["identity_verified"] and not event["legal_status_verified"] and not event["company_order_verified"]
    assert event["financial_impact"] == row["horizon"] == "UNKNOWN"
    assert original == digest(fs) and d["delivery"] == "disabled"
    packet = writer.packet(d)
    card = packet["cards"][0]
    assert card["facts"][0]["engine_mechanisms"][0]["legal_status_verified"] is False
    raw = {"cards": {card["id"]: {"headline": "Hạn chế truy cập", "summary": "Nguồn báo cáo hạn chế; tác động chưa xác định.",
        "citations": [{"fact_id": f["fact_id"], "quote": f["quote"]} for f in card["facts"]]}}}
    assert writer.finalize(raw, d, fs, source, {"test": bundle}, at, expected_decision_sha256=digest(d))["push_sent"] == 0


@pytest.mark.parametrize("text,actor,action,asset", [
    ("Agency restricts access to Birch GPUs.", "Agency", "restricts", "access to Birch GPUs"),
    ("Fjord discusses restrictions on access to GPUs.", "Fjord", "discusses", "access to GPUs"),
    ("Agency restricts access to Fjord buildings.", "Agency", "restricts", "access to Fjord buildings"),
    ("Agency restricts access to GPUs.", "Agency", "restricts", "access to GPUs"),
    ("Agency restricts access to Fjord GPUs.", "Agency", "restricts", "GPUs"),
    ("Agency restricts access to Fjord GPUs.", None, "restricts", "access to Fjord GPUs"),
    ("Agency says Bay restricts access to Fjord GPUs.", "Agency", "restricts", "access to Fjord GPUs"),
    ("Agency restricts schools and Bay discusses access to Fjord GPUs.", "Agency", "restricts", "access to Fjord GPUs"),
    ("Agency's adviser restricts access to Fjord GPUs.", "Agency", "restricts", "access to Fjord GPUs"),
    ("Agency could restrict access to Fjord GPUs.", "Agency", "restrict", "access to Fjord GPUs"),
    ("Agency approves access to Fjord GPUs.", "Agency", "approves", "access to Fjord GPUs"),
    ("Agency restricts shipments of Fjord GPUs.", "Agency", "restricts", "shipments of Fjord GPUs"),
    ("Agency restricts access to Fjord GPU software.", "Agency", "restricts", "access to Fjord GPU software"),
    ("Access to Fjord GPUs is restricted near Agency.", "Agency", "restricted", "Access to Fjord GPUs"),
    ("Agency is restricted access to Fjord GPUs.", "Agency", "is restricted", "access to Fjord GPUs"),
    ("Access to Fjord GPUs restricts by Agency.", "Agency", "restricts", "Access to Fjord GPUs"),
])
def test_scope_cannot_be_borrowed_or_license_or_shipments_relabelled(discovery, text, actor, action, asset):
    _, data, at = discovery
    _, bundle = profile(data)
    source, fs = facts(text, at, actor, action, asset)
    d = assess(fs, source, {"test": bundle}, at)
    assert not d["decisions"][0]["selected"]
    assert any(t["reason"] == "ACCESS_SOURCE_ROLES_OR_PRODUCT_SCOPE_REQUIRED" for t in d["mechanism_trace"])


@pytest.mark.parametrize("fault", ["negated", "background", "withdrawn", "revision", "stale", "revoked", "review_expired", "wrong_intent"])
def test_normalized_access_lifecycle_and_phase_guards(discovery, fault):
    _, data, at = discovery
    raw, bundle = profile(data)
    source, fs = facts("Agency restricts Fjord GPU access.", at, "Agency", "restricts", "Fjord GPU access",
                       negated=fault == "negated", phase="BACKGROUND" if fault == "background" else "REPORTED")
    if fault in {"withdrawn", "revision"}:
        source["status" if fault == "withdrawn" else "revision"] = "WITHDRAWN" if fault == "withdrawn" else "2"
        with pytest.raises(ValueError):
            assess(fs, source, {"test": bundle}, at)
        return
    if fault == "revoked":
        raw["relationships"][1]["status"] = "REVOKED"
    if fault == "wrong_intent":
        raw["company_discovery"][0]["intents"] = ["SUPPLY"]
    if fault == "review_expired":
        at += timedelta(days=11)
    if fault == "stale":
        raw["factor_bindings"][0]["max_news_age_days"] = 1
        at += timedelta(days=2)
    bundle = ProfileBundle.model_validate(raw)
    assert not assess(fs, source, {"test": bundle}, at)["decisions"][0]["selected"]


def test_catalog_change_invalidates_pending_access_draft(discovery, monkeypatch, tmp_path):
    import json

    from engine import normalized_mechanisms as catalog

    _, data, at = discovery
    _, bundle = profile(data)
    source, fs = facts("Agency restricts Fjord GPU access.", at, "Agency", "restricts", "Fjord GPU access")
    d = assess(fs, source, {"test": bundle}, at)
    p = catalog.catalog()[0]
    p["access_rule"]["action"] = "impossible"
    path = tmp_path/"policy.json"
    path.write_text(json.dumps(p), encoding="utf-8")
    monkeypatch.setattr(catalog, "POLICY", path)
    with pytest.raises(ValueError, match="decision or current"):
        writer.finalize({}, d, fs, source, {"test": bundle}, at, expected_decision_sha256=digest(d))


def test_optional_narrative_preserves_company_priority_and_conditional_outcome(discovery):
    _, data, at = discovery
    raw, bundle = profile(data)
    source, fs = facts("Agency restricts Fjord GPU access.", at, "Agency", "restricts", "Fjord GPU access")
    before = assess(fs, source, {"test": bundle}, at)["decisions"][0]
    raw["narratives"] = data["narratives"]
    raw["relationships"].append({**deepcopy(data["relationships"][1]), "id": "factor-membership"})
    raw["routing_policies"] = [{"narrative_id": "n", "intents": ["DEMAND"], "scope_note": "Synthetic optional scope"}]
    raw["factor_bindings"][0].update(company_only=False, narrative_ids=["n"])
    bundle = ProfileBundle.model_validate(raw)
    after = assess(fs, source, {"test": bundle}, at)["decisions"][0]
    assert after["selected"] == before["selected"] and after["priority"] == before["priority"]
    assert after["facts"][0]["narratives"]
    for n in after["facts"][0]["narratives"]:
        assert n["stance"] == "RELATED_INFORMATION" and n["financial_magnitude"] == "UNKNOWN"
