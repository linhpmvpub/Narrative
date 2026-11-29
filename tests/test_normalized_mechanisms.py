"""Synthetic shared-mechanism scope tests; no labels for real market news."""

from copy import deepcopy
from datetime import timedelta

import pytest
from test_company_discovery import discovery as discovery
from test_company_profiles import dossier as dossier

from engine import source_facts, source_reader
from engine.company_discovery import decisions
from engine.company_profiles import ProfileBundle
from engine.normalized_assessment import assess
from engine.normalized_mechanisms import attention, catalog


def scoped_bundle(data, *, market="DATA_CENTER", events=None, vendor_names=None):
    data = deepcopy(data)
    data["narratives"] = []
    binding = data["factor_bindings"][0]
    binding.update(company_only=True, kind="STRUCTURED_ACTIVITY", change_terms=[],
        activity_rule={"market": market, "event_types": events or ["FACILITY_PROJECT", "PROJECT_FINANCING"],
                       "vendor_names": vendor_names or [],
                       "product_terms": ["Aurora"] if market == "NAMED_PRODUCT" else []})
    if market == "NAMED_PRODUCT":
        binding["evidence"] = [{"source_id": "s", "quote": "Fjord supplies processors for Aurora systems."}]
    data["relationships"][1]["type"] = "AFFECTS_DEMAND"
    data["company_discovery"][1]["intents"] = ["DEPLOYMENT"]
    return data, ProfileBundle.model_validate(data)


def facts(text, at, actor, action, asset, *, group="capacity", phase="REPORTED", negated=False):
    source = source_facts.document("synthetic:catalog", "1", text, available_at=at, published_at=at)
    raw = {"facts": [{"passage": "p0", "actor": {"text": actor, "occurrence": 0} if actor else None,
        "action": {"text": action, "occurrence": 0}, "asset": {"text": asset, "occurrence": 0},
        "group": group, "phase": phase, "negated": negated}]}
    return source, source_reader.compile_partial(source, raw, at)


@pytest.mark.parametrize("actor", ["Blue Harbor", "Tern Industries"])
@pytest.mark.parametrize("group", ["financing", "UNKNOWN", "policy"])
def test_financing_consumes_source_roles_not_old_phrase_or_model_label(discovery, actor, group):
    _, data, at = discovery
    _, bundle = scoped_bundle(data)
    text = f"{actor} obtains financing for a new data center."
    assert not decisions(bundle, {"title": text}, at)  # Old phrase vocabulary misses this event.
    source, fs = facts(text, at, actor, "obtains financing", "new data center", group=group)
    result = assess(fs, source, {"test": bundle}, at)
    row = result["decisions"][0]
    assert row["selected"] and row["priority"] and row["rank"] == 2
    discovery = row["facts"][0]["discoveries"][0]
    event = discovery["normalized_mechanism"]
    assert event["event_type"] == "PROJECT_FINANCING" and event["playbook_group"] == "financing"
    assert event["source_roles"]["actor"]["text"] == actor
    assert event["reader_group_agrees"] == (group == "financing")
    assert event["affected_company_role"] == "CONDITIONAL_DEMAND_EXPOSURE"
    assert not event["company_order_verified"] and not event["identity_verified"]
    assert all(v == "UNKNOWN" for v in event["required_parameters"].values())
    assert discovery["path"][0]["id"] == "applies" and discovery["membership_path"][0]["id"] == "owns"
    assert not row["facts"][0]["narratives"] and result["delivery"] == "disabled"
    assert row["financial_magnitude"] == row["horizon"] == "UNKNOWN"


@pytest.mark.parametrize("market,events,text,actor,action,asset,event_type,phase", [
    ("DATA_CENTER", ["FACILITY_PROJECT"], "Larch Devices recently expanded a data center.", "Larch Devices", "expanded", "a data center", "FACILITY_PROJECT", "REPORTED"),
    ("AI_COMPUTE", ["COMPUTE_DEPLOYMENT"], "Tern Labs will commission GPUs.", "Tern Labs", "commission", "GPUs", "COMPUTE_DEPLOYMENT", "PLAN"),
    ("NAMED_PRODUCT", ["PRODUCT_INTEGRATION"], "Bay Systems incorporates Aurora.", "Bay Systems", "incorporates", "Aurora", "PRODUCT_INTEGRATION", "REPORTED"),
    ("DATA_CENTER", ["PROJECT_FINANCING"], "A data center is financed by Maple Capital.", "Maple Capital", "is financed", "A data center", "PROJECT_FINANCING", "REPORTED"),
])
def test_catalog_families_and_passive_agent(discovery, market, events, text, actor, action, asset, event_type, phase):
    _, data, at = discovery
    _, bundle = scoped_bundle(data, market=market, events=events)
    source, fs = facts(text, at, actor, action, asset, phase=phase)
    row = assess(fs, source, {"test": bundle}, at)["decisions"][0]
    assert row["selected"] and row["priority"]
    event = row["facts"][0]["discoveries"][0]["normalized_mechanism"]
    assert event["event_type"] == event_type
    assert event["phase"] == ("FORWARD_LOOKING" if phase == "PLAN" else "SOURCE_REPORTED_ACTIVITY")


@pytest.mark.parametrize("text,actor,action,asset,phase,negated", [
    ("Larch publishes a data center strategy for the capital city.", "Larch", "publishes", "a data center strategy", "REPORTED", False),
    ("Larch reviews credit yields for data centers.", "Larch", "reviews", "credit yields for data centers", "REPORTED", False),
    ("Larch obtains financing for software; Bay opens a data center.", "Larch", "obtains financing", "software", "REPORTED", False),
    ("Larch plans a school while Bay opens a data center.", "Larch", "opens", "a data center", "PLAN", False),
    ("Larch's customer Bay opens a data center.", "Larch", "opens", "a data center", "REPORTED", False),
    ("Larch did not open a data center.", "Larch", "open", "a data center", "REPORTED", True),
    ("Larch could open a data center.", "Larch", "open", "a data center", "REPORTED", False),
    ("Larch opens a data center.", "Larch", "opens", "a data center", "BACKGROUND", False),
    ("Larch commits to a data center.", "Larch", "commits", "a data center", "PLAN", False),
    ("Larch obtains financing and Bay builds a data center.", "Larch", "obtains financing", "a data center", "REPORTED", False),
    ("Larch deploys software for a data center.", "Larch", "deploys", "a data center", "REPORTED", False),
    ("Larch develops data center cooling systems.", "Larch", "develops", "data center", "REPORTED", False),
    ("Larch obtains financing for data center storage.", "Larch", "obtains financing", "data center storage", "REPORTED", False),
    ("A data center near Larch opens a school.", None, "opens", "A data center", "REPORTED", False),
])
def test_labels_keywords_and_other_roles_cannot_donate_mechanism(discovery, text, actor, action, asset, phase, negated):
    _, data, at = discovery
    _, bundle = scoped_bundle(data)
    source, fs = facts(text, at, actor, action, asset, group="financing", phase=phase, negated=negated)
    result = assess(fs, source, {"test": bundle}, at)
    assert not result["decisions"][0]["selected"]
    assert any(not t["allowed"] for t in result["mechanism_trace"])


@pytest.mark.parametrize("fault", ["edge", "membership", "review", "binding", "future", "intent", "relationship", "market", "event", "withdrawn", "old_news"])
def test_existing_profile_source_and_scope_gates_still_apply(discovery, fault):
    _, data, at = discovery
    data, _ = scoped_bundle(data)
    source, fs = facts("Blue Harbor obtains financing for a new data center.", at, "Blue Harbor", "obtains financing", "new data center", group="financing")
    if fault == "edge":
        data["relationships"][1]["status"] = "REVOKED"
    elif fault == "membership":
        data["relationships"][0]["status"] = "DISPUTED"
    elif fault == "review":
        data["company_discovery"][1]["review_until"] = (at - timedelta(seconds=1)).isoformat()
    elif fault == "binding":
        data["factor_bindings"][0]["enabled"] = False
    elif fault == "future":
        data["relationships"][1]["known_at"] = (at + timedelta(seconds=1)).isoformat()
    elif fault == "intent":
        data["company_discovery"][1]["intents"] = ["COMPETITION"]
    elif fault == "relationship":
        data["relationships"][1]["type"] = "AFFECTS_COST"
    elif fault == "market":
        data["factor_bindings"][0]["activity_rule"] = {"market": "AI_COMPUTE", "event_types": ["PROJECT_FINANCING"]}
    elif fault == "event":
        data["factor_bindings"][0]["activity_rule"]["event_types"] = ["FACILITY_PROJECT"]
    elif fault == "old_news":
        source, fs = facts("Blue Harbor obtains financing for a new data center.", at - timedelta(days=20), "Blue Harbor", "obtains financing", "new data center")
    else:
        source["status"] = "WITHDRAWN"
        with pytest.raises(ValueError):
            assess(fs, source, {"test": ProfileBundle.model_validate(data)}, at)
        return
    if fault in {"future", "relationship"}:
        with pytest.raises(ValueError):
            ProfileBundle.model_validate(data)
        return
    assert not assess(fs, source, {"test": ProfileBundle.model_validate(data)}, at)["decisions"][0]["selected"]


def test_operator_does_not_imply_technology_vendor(discovery):
    _, data, at = discovery
    _, bundle = scoped_bundle(data, market="AI_COMPUTE", events=["COMPUTE_DEPLOYMENT"], vendor_names=["Fjord"])
    source, fs = facts("Bay deploys GPUs built with Rival technology.", at, "Bay", "deploys", "GPUs")
    result = assess(fs, source, {"test": bundle}, at)
    assert not result["decisions"][0]["selected"]
    assert any(t["reason"] == "OTHER_EXPLICIT_TECHNOLOGY_VENDOR" for t in result["mechanism_trace"])


def test_catalog_trace_tampering_cannot_set_priority(discovery):
    _, data, at = discovery
    _, bundle = scoped_bundle(data)
    source, fs = facts("Larch expands a data center.", at, "Larch", "expands", "a data center")
    result = assess(fs, source, {"test": bundle}, at)
    d = result["decisions"][0]["facts"][0]["discoveries"][0]
    assert attention(d, source["text"])["eligible"]
    d["normalized_mechanism"]["catalog_sha256"] = "0" * 64
    assert not attention(d, source["text"])["eligible"]
    assert catalog()[0]["delivery"] == "disabled"


@pytest.mark.parametrize("actor", ["Larch", "Tern Industries"])
@pytest.mark.parametrize("action,asset,phase", [
    ("to double", "a data center footprint", "FORWARD_LOOKING"),
    ("tripled", "its data center capacity", "SOURCE_REPORTED_ACTIVITY"),
    ("to halve", "its data center capacity", "FORWARD_LOOKING"),
])
def test_capacity_scaling_preserves_plans_without_inventing_quantities(discovery, actor, action, asset, phase):
    _, data, at = discovery
    _, bundle = scoped_bundle(data)
    source, fs = facts(f"{actor} {action} {asset}.", at, actor, action, asset)
    row = assess(fs, source, {"test": bundle}, at)["decisions"][0]
    assert row["selected"] and row["priority"]
    mechanism = row["facts"][0]["discoveries"][0]["normalized_mechanism"]
    assert mechanism["phase"] == phase and mechanism["event_type"] == "FACILITY_PROJECT"
    assert row["direction"] == row["financial_magnitude"] == row["horizon"] == "UNKNOWN"
    assert all(v == "UNKNOWN" for v in mechanism["required_parameters"].values())


@pytest.mark.parametrize("asset", ["data center profits", "data center revenue", "data center prices", "data center capacity revenue"])
def test_financial_metric_scaling_is_not_facility_capacity(discovery, asset):
    _, data, at = discovery
    _, bundle = scoped_bundle(data)
    source, fs = facts(f"Larch doubled {asset}.", at, "Larch", "doubled", asset)
    assert not assess(fs, source, {"test": bundle}, at)["decisions"][0]["selected"]


def test_catalog_revision_invalidates_pending_writer(discovery, tmp_path, monkeypatch):
    import json

    from engine import company_news_writer as writer
    from engine import normalized_mechanisms as mechanism
    from engine.ingestion.contracts import digest

    _, data, at = discovery
    _, bundle = scoped_bundle(data)
    source, fs = facts("Larch expands a data center.", at, "Larch", "expands", "a data center")
    bundles = {"test": bundle}
    result = assess(fs, source, bundles, at)
    wp = writer.packet(result)
    event = wp["cards"][0]["facts"][0]["engine_mechanisms"][0]
    assert event["event_type"] == "FACILITY_PROJECT"
    assert wp["cards"][0]["facts"][0]["normalization_status"] == "READER_INTERPRETATION_NOT_ENGINE_DECISION"
    policy = json.loads(mechanism.POLICY.read_text(encoding="utf-8"))
    policy["rules"][0]["action"] = r"\bconstructs\b"
    path = tmp_path / "catalog.json"
    path.write_text(json.dumps(policy), encoding="utf-8")
    monkeypatch.setattr(mechanism, "POLICY", path)
    with pytest.raises(ValueError, match="decision or current"):
        writer.finalize({"cards": {}}, result, fs, source, bundles, at, expected_decision_sha256=digest(result))


def test_typed_company_assessment_does_not_require_narrative(discovery):
    _, data, at = discovery
    typed, bare = scoped_bundle(data)
    typed["narratives"] = data["narratives"]
    source, fs = facts("Larch expands a data center.", at, "Larch", "expands", "a data center")
    a = assess(fs, source, {"test": bare}, at)["decisions"][0]
    b = assess(fs, source, {"test": ProfileBundle.model_validate(typed)}, at)["decisions"][0]
    assert {k: a[k] for k in ("selected", "priority", "rank", "facts")} == {k: b[k] for k in ("selected", "priority", "rank", "facts")}


@pytest.mark.parametrize("vendor,expected", [("Fjord", True), ("UnknownTech", False)])
def test_typed_events_retain_infrastructure_vendor_scope(discovery, vendor, expected):
    _, data, at = discovery
    typed, _ = scoped_bundle(data)
    typed["factor_bindings"][0]["activity_rule"].update(version="activity-assertions-v2", event_types=["INFRASTRUCTURE_DEVELOPMENT"])
    typed["factor_bindings"][0]["infrastructure_scope"] = {"own_names": ["Fjord", "Fjord Computing"], "competitors": []}
    typed["factor_bindings"][0]["evidence"] = [{"source_id": "s", "quote": "Fjord Computing, also called Fjord, supplies data center infrastructure."}]
    bundle = ProfileBundle.model_validate(typed)
    source, fs = facts(f"Larch opens a data center powered by {vendor} GPUs.", at, "Larch", "opens", "a data center")
    result = assess(fs, source, {"test": bundle}, at)
    assert result["decisions"][0]["selected"] is expected


def test_dedicated_finance_contract_keeps_exact_edge(discovery):
    _, data, at = discovery
    typed, _ = scoped_bundle(data)
    binding = typed["factor_bindings"][0]
    binding.update(kind="SCOPED_ACTIVITY", activity_rule=None, change_terms=["funding"], project_finance={"relationship_id": "applies"})
    binding["evidence"] = [{"source_id": "s", "quote": "Capital financing supports data center deployment."}]
    typed["relationships"][1]["evidence"] = binding["evidence"]
    bundle = ProfileBundle.model_validate(typed)
    source, fs = facts("Larch obtains financing for a data center.", at, "Larch", "obtains financing", "a data center")
    result = assess(fs, source, {"test": bundle}, at)
    d = result["decisions"][0]["facts"][0]["discoveries"][0]
    assert d["path"][0]["id"] == "applies"
    assert d["normalized_mechanism"]["event_type"] == "PROJECT_FINANCING"
    invalid = bundle.factor_bindings[0].project_finance.model_copy(update={"relationship_id": "owns"})
    broken = bundle.model_copy(update={"factor_bindings": [bundle.factor_bindings[0].model_copy(update={"project_finance": invalid})]})
    assert not assess(fs, source, {"test": broken}, at)["decisions"][0]["selected"]
