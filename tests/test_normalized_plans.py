"""Shared plan/capital scopes; fictional companies, not market-quality labels."""

import pytest
from test_company_discovery import discovery as discovery
from test_company_profiles import dossier as dossier
from test_normalized_mechanisms import facts, scoped_bundle

from engine.company_news_writer import packet
from engine.normalized_assessment import assess
from engine.normalized_mechanisms import attention


@pytest.mark.parametrize("actor", ["Larch Group", "Blue Harbor"])
@pytest.mark.parametrize("action,asset,event,phase,priority", [
    ("plans", "a data center", "DEPLOYMENT_PLAN", "FORWARD_LOOKING", True),
    ("proposed", "a data center", "DEPLOYMENT_PLAN", "FORWARD_LOOKING", True),
    ("intends to build", "a data center", "DEPLOYMENT_PLAN", "FORWARD_LOOKING", True),
    ("targets", "data centers", "DEPLOYMENT_INTENT", "EXPLORATORY_INTENT", False),
    ("considers", "a data center", "DEPLOYMENT_INTENT", "EXPLORATORY_INTENT", False),
    ("eyes", "a data center", "DEPLOYMENT_INTENT", "EXPLORATORY_INTENT", False),
    ("reduces", "its data center capex budget", "CAPITAL_SPENDING_CHANGE", "FORWARD_LOOKING", True),
    ("revises down", "data center capital spending expectations", "CAPITAL_SPENDING_CHANGE", "FORWARD_LOOKING", True),
    ("increased", "capital expenditure on data centers", "CAPITAL_SPENDING_CHANGE", "SOURCE_REPORTED_ACTIVITY", True),
])
def test_plans_capex_and_exploratory_intents_have_distinct_phase(discovery, actor, action, asset, event, phase, priority):
    _, data, at = discovery
    _, bundle = scoped_bundle(data)
    source, fs = facts(f"{actor} {action} {asset}.", at, actor, action, asset, group="UNKNOWN")
    result = assess(fs, source, {"test": bundle}, at)
    row = result["decisions"][0]
    assert row["selected"] and row["priority"] is priority
    assert row["rank"] == (2 if priority else 1)
    event_trace = row["facts"][0]["discoveries"][0]["normalized_mechanism"]
    assert event_trace["event_type"] == event and event_trace["phase"] == phase
    assert not event_trace["company_order_verified"] and row["financial_magnitude"] == "UNKNOWN"
    assert all(v == "UNKNOWN" for v in event_trace["required_parameters"].values())
    assert packet(result)["cards"][0]["facts"][0]["engine_mechanisms"][0]["phase"] == phase


@pytest.mark.parametrize("text,action,asset", [
    ("Larch cuts capex.", "cuts", "capex"),
    ("Larch cuts data center capex returns.", "cuts", "data center capex returns"),
    ("Larch raises data center investment returns.", "raises", "data center investment returns"),
    ("Larch reduces data center capex for software.", "reduces", "data center capex for software"),
    ("Larch raises data center stock prices.", "raises", "data center stock prices"),
    ("Larch plans data center profits.", "plans", "data center profits"),
    ("Larch targets data center customers.", "targets", "data center customers"),
    ("Larch targets data center customers.", "targets", "data center"),
    ("Larch considers software for data centers.", "considers", "software for data centers"),
    ("Larch reviews capex and Bay opens a data center.", "opens", "a data center"),
    ("Larch's customer plans a data center.", "plans", "a data center"),
    ("Larch could plan a data center.", "plan", "a data center"),
])
def test_market_keywords_cannot_supply_unstated_operating_scope(discovery, text, action, asset):
    _, data, at = discovery
    _, bundle = scoped_bundle(data)
    source, fs = facts(text, at, "Larch", action, asset)
    assert not assess(fs, source, {"test": bundle}, at)["decisions"][0]["selected"]


@pytest.mark.parametrize("events", [["PROJECT_FINANCING"], ["PRODUCT_INTEGRATION"]])
def test_capex_cannot_borrow_financing_or_integration_contract(discovery, events):
    _, data, at = discovery
    _, bundle = scoped_bundle(data, events=events, market="NAMED_PRODUCT" if events == ["PRODUCT_INTEGRATION"] else "DATA_CENTER")
    source, fs = facts("Larch reduces data center capex.", at, "Larch", "reduces", "data center capex")
    assert not assess(fs, source, {"test": bundle}, at)["decisions"][0]["selected"]


def test_exploratory_intent_cannot_promote_itself_with_trace_fields(discovery):
    _, data, at = discovery
    _, bundle = scoped_bundle(data)
    source, fs = facts("Larch targets data centers.", at, "Larch", "targets", "data centers")
    result = assess(fs, source, {"test": bundle}, at)
    d = result["decisions"][0]["facts"][0]["discoveries"][0]
    d["normalized_mechanism"]["attention_eligible"] = True
    assert not attention(d, source["text"])["eligible"]


@pytest.mark.parametrize("market,events,asset,action,event", [
    ("AI_COMPUTE", ["COMPUTE_DEPLOYMENT"], "GPUs", "plans", "DEPLOYMENT_PLAN"),
    ("NAMED_PRODUCT", ["COMPUTE_DEPLOYMENT"], "Aurora", "proposes", "DEPLOYMENT_PLAN"),
    ("AI_COMPUTE", ["COMPUTE_DEPLOYMENT"], "its AI compute capital budget", "raises", "CAPITAL_SPENDING_CHANGE"),
])
def test_company_product_scope_selects_plans_without_new_ticker_rules(discovery, market, events, asset, action, event):
    _, data, at = discovery
    _, bundle = scoped_bundle(data, market=market, events=events)
    source, fs = facts(f"Larch {action} {asset}.", at, "Larch", action, asset)
    row = assess(fs, source, {"test": bundle}, at)["decisions"][0]
    assert row["selected"] and row["priority"]
    assert row["facts"][0]["discoveries"][0]["normalized_mechanism"]["event_type"] == event


def test_budget_is_not_relabelled_when_catalog_rules_reordered(discovery, tmp_path, monkeypatch):
    import json

    from engine import normalized_mechanisms as mechanism

    _, data, at = discovery
    _, bundle = scoped_bundle(data)
    policy = json.loads(mechanism.POLICY.read_text(encoding="utf-8"))
    policy["rules"].reverse()
    p = tmp_path / "policy.json"
    p.write_text(json.dumps(policy), encoding="utf-8")
    monkeypatch.setattr(mechanism, "POLICY", p)
    source, fs = facts("Larch reduces data center capex.", at, "Larch", "reduces", "data center capex")
    row = assess(fs, source, {"test": bundle}, at)["decisions"][0]
    assert row["facts"][0]["discoveries"][0]["normalized_mechanism"]["event_type"] == "CAPITAL_SPENDING_CHANGE"
