"""Shared synthetic event families; no company-specific market labels."""

from copy import deepcopy
from datetime import timedelta

import pytest
from test_company_discovery import discovery as discovery
from test_company_profiles import dossier as dossier
from test_normalized_mechanisms import facts, scoped_bundle

from engine.company_news_writer import finalize, packet
from engine.company_profiles import ProfileBundle
from engine.ingestion.contracts import digest
from engine.normalized_assessment import assess
from engine.normalized_business import attention, event


@pytest.mark.parametrize("tail,action,asset,family,priority", [
    ("reports quarterly financial results", "reports", "quarterly financial results", "FINANCIAL_RESULTS", True),
    ("sees sales more than double", "sees sales more than double", "sales", "FINANCIAL_RESULTS", True),
    ("posts revenue", "posts", "revenue", "FINANCIAL_RESULTS", True),
    ("discloses its order backlog", "discloses", "order backlog", "ORDER_BACKLOG", True),
    ("reports backlog", "reports", "backlog", "ORDER_BACKLOG", True),
    ("halts server shipments", "halts", "server shipments", "SHIPMENT_STATUS", True),
    ("resumes GPU deliveries", "resumes", "GPU deliveries", "SHIPMENT_STATUS", True),
    ("delays shipments", "delays", "shipments", "SHIPMENT_STATUS", True),
    ("ships memory", "ships", "memory", "PRODUCT_SHIPMENT", True),
    ("will ship processors", "ship", "processors", "PRODUCT_SHIPMENT", True),
    ("will report financial results", "report", "financial results", "FINANCIAL_RESULTS", False),
])
def test_business_families_are_source_bound_and_company_first(discovery, tail, action, asset, family, priority):
    _, data, at = discovery
    data["narratives"] = []
    bundle = ProfileBundle.model_validate(data)
    source, fs = facts("Fjord " + tail + ".", at, "Fjord", action, asset, group="UNKNOWN")
    decision = assess(fs, source, {"synthetic": bundle}, at)
    row = decision["decisions"][0]
    assert row["selected"] == row["relevant"] is True
    assert row["priority"] == row["push_candidate"] == priority
    assert not row["delivery_authorized"] and row["delivery"] == "disabled"
    routes = row["facts"][0]["discoveries"]
    assert len([d for d in routes if d["kind"] == "ISSUER_EVENT"]) == 1
    trace = next(d["normalized_business"] for d in routes if d.get("normalized_business"))
    assert trace["event_type"] == family
    assert all(v == "UNKNOWN" for v in trace["required_parameters"].values())
    card = packet(decision)["cards"][0]
    assert card["push_candidate"] == priority and card["relevant"]
    assert card["facts"][0]["business_events"][0]["event_type"] == family
    assert not row["facts"][0]["narratives"]


@pytest.mark.parametrize("actor", ["Cedar Devices", "Blue Harbor"])
def test_names_come_from_profile_not_tickers(discovery, actor):
    _, _, at = discovery
    source, fs = facts(f"{actor} reports backlog.", at, actor, "reports", "backlog")
    assert event(fs["facts"][0], source["text"], [actor])["event_type"] == "ORDER_BACKLOG"
    assert event(fs["facts"][0], source["text"], ["Other Issuer"]) is None


@pytest.mark.parametrize("text,actor,action,asset", [
    ("Fjord's customer Bay reports revenue.", "Fjord", "reports", "revenue"),
    ("Fjord reviews software while Bay halts shipments.", "Fjord", "halts", "shipments"),
    ("Fjord posts a photo of revenue.", "Fjord", "posts", "revenue"),
    ("Fjord reports software bug backlog.", "Fjord", "reports", "software bug backlog"),
    ("Fjord ships software updates.", "Fjord", "ships", "software updates"),
    ("Fjord halts dividend deliveries.", "Fjord", "halts", "dividend deliveries"),
    ("Fjord posts share price gains.", "Fjord", "posts", "share price gains"),
    ("Fjord reports revenue while Bay delays shipments.", "Fjord", "reports", "shipments"),
])
def test_roles_and_unrelated_objects_do_not_make_business_event(discovery, text, actor, action, asset):
    _, _, at = discovery
    source, fs = facts(text, at, actor, action, asset)
    assert event(fs["facts"][0], source["text"], ["Fjord"]) is None


@pytest.mark.parametrize("phase,negated", [("BACKGROUND", False), ("SPECULATION", False), ("REPORTED", True)])
def test_context_is_retained_without_priority(discovery, phase, negated):
    _, data, at = discovery
    source, fs = facts("Fjord reports backlog.", at, "Fjord", "reports", "backlog", phase=phase, negated=negated)
    row = assess(fs, source, {"test": ProfileBundle.model_validate(data)}, at)["decisions"][0]
    assert row["relevant"] and not row["priority"] and not row["push_candidate"]


@pytest.mark.parametrize("actor,action,asset", [
    ("Region North", "publishes", "a data center strategy"),
    ("Industry Council", "updates", "AI infrastructure guidance"),
    ("Research Bureau", "discusses", "a data center outlook"),
])
def test_market_context_uses_reviewed_scope_without_operating_event(discovery, actor, action, asset):
    _, data, at = discovery
    _, bundle = scoped_bundle(data)
    if "AI infrastructure" in asset:
        _, bundle = scoped_bundle(data, market="AI_COMPUTE", events=["COMPUTE_DEPLOYMENT"])
    source, fs = facts(f"{actor} {action} {asset}.", at, actor, action, asset, group="policy", phase="BACKGROUND")
    row = assess(fs, source, {"test": bundle}, at)["decisions"][0]
    assert row["selected"] and not row["push_candidate"]
    trace = row["facts"][0]["discoveries"][0]["normalized_mechanism"]
    assert trace["event_type"] == "MARKET_CONTEXT" and trace["phase"] == "SOURCE_CONTEXT"
    assert trace["source_actor_role"] == "DOCUMENT_OR_COMMENTARY_AUTHOR"
    assert row["facts"][0]["assessment"]["tier"] == "RELATED_BACKGROUND"


@pytest.mark.parametrize("fault", ["edge", "review", "disabled", "old", "withdrawn"])
def test_context_keeps_lifecycle_and_graph_gates(discovery, fault):
    _, data, at = discovery
    data, _ = scoped_bundle(data)
    source, fs = facts("Council publishes a data center strategy.", at - timedelta(days=20) if fault == "old" else at,
                       "Council", "publishes", "a data center strategy")
    if fault == "edge":
        data["relationships"][1]["status"] = "REVOKED"
    elif fault == "review":
        data["company_discovery"][1]["review_until"] = (at - timedelta(seconds=1)).isoformat()
    elif fault == "disabled":
        data["factor_bindings"][0]["enabled"] = False
    elif fault == "withdrawn":
        source["status"] = "WITHDRAWN"
        with pytest.raises(ValueError):
            assess(fs, source, {"test": ProfileBundle.model_validate(data)}, at)
        return
    assert not assess(fs, source, {"test": ProfileBundle.model_validate(data)}, at)["decisions"][0]["relevant"]


def test_business_trace_cannot_promote_calendar(discovery):
    _, data, at = discovery
    source, fs = facts("Fjord will report financial results.", at, "Fjord", "report", "financial results")
    row = assess(fs, source, {"test": ProfileBundle.model_validate(data)}, at)["decisions"][0]
    route = deepcopy(row["facts"][0]["discoveries"][0])
    route["normalized_business"]["push_candidate"] = True
    assert attention(route)["reason"] == "BUSINESS_TRACE_MISMATCH"


@pytest.mark.parametrize("asset", ["software data center strategy", "a school strategy", "a GPU share price outlook"])
def test_context_does_not_bypass_product_market_scope(discovery, asset):
    _, data, at = discovery
    _, bundle = scoped_bundle(data)
    source, fs = facts(f"Council publishes {asset}.", at, "Council", "publishes", asset, group="policy")
    assert not assess(fs, source, {"test": bundle}, at)["decisions"][0]["relevant"]


@pytest.mark.parametrize("fault", ["expired", "disabled", "future", "old", "withdrawn"])
def test_business_issuer_review_and_source_gates(discovery, fault):
    _, data, at = discovery
    data["company_discovery"][0]["max_news_age_days"] = 7
    source, fs = facts("Fjord reports backlog.", at - timedelta(days=20) if fault == "old" else at,
                       "Fjord", "reports", "backlog")
    if fault == "expired":
        data["company_discovery"][0]["review_until"] = (at - timedelta(seconds=1)).isoformat()
    elif fault == "disabled":
        data["company_discovery"][0]["enabled"] = False
    elif fault == "future":
        data["company_discovery"][0]["reviewed_at"] = (at + timedelta(seconds=1)).isoformat()
        with pytest.raises(ValueError):
            ProfileBundle.model_validate(data)
        return
    elif fault == "withdrawn":
        source["status"] = "WITHDRAWN"
        with pytest.raises(ValueError):
            assess(fs, source, {"test": ProfileBundle.model_validate(data)}, at)
        return
    assert not assess(fs, source, {"test": ProfileBundle.model_validate(data)}, at)["decisions"][0]["relevant"]


def test_writer_context_card_is_not_push_and_revalidates_source(discovery):
    _, data, at = discovery
    bundles = {"test": ProfileBundle.model_validate(data)}
    source, fs = facts("Fjord will report financial results.", at, "Fjord", "report", "financial results")
    decision = assess(fs, source, bundles, at)
    card = packet(decision)["cards"][0]
    raw = {"cards": {card["id"]: {"headline": "Lịch công bố kết quả", "summary": "Doanh nghiệp dự kiến công bố kết quả.",
           "citations": [{"fact_id": f["fact_id"], "quote": f["quote"]} for f in card["facts"]]}}}
    result = finalize(raw, decision, fs, source, bundles, at, expected_decision_sha256=digest(decision))
    assert len(result["cards"]) == 1 and result["push_candidates"] == [] and result["push_sent"] == 0
    changed = {**source, "revision": "changed"}
    with pytest.raises(ValueError):
        finalize(raw, decision, fs, changed, bundles, at, expected_decision_sha256=digest(decision))


@pytest.mark.parametrize("actor", ["Council of Coast, North Region", "Agency for Parks, Eastern District"])
def test_literal_actor_punctuation_is_not_an_extra_participant(discovery, actor):
    _, data, at = discovery
    _, bundle = scoped_bundle(data)
    source, fs = facts(f"{actor}, publishes a data center strategy.", at, actor, "publishes", "a data center strategy")
    row = assess(fs, source, {"test": bundle}, at)["decisions"][0]
    assert row["relevant"] and not row["push_candidate"]


@pytest.mark.parametrize("bridge", [", Bay ", ", under pressure from Bay, "])
def test_comma_bridge_cannot_hide_unselected_subject_or_modifier(discovery, bridge):
    _, data, at = discovery
    _, bundle = scoped_bundle(data)
    source, fs = facts(f"Council{bridge}publishes a data center strategy.", at, "Council", "publishes", "a data center strategy")
    assert not assess(fs, source, {"test": bundle}, at)["decisions"][0]["relevant"]
