"""Source-selected business assertions for reviewed issuer identities.

Relevance and editorial candidacy are separate. No graph-filled subjects, peer
propagation, inferred measures, product ownership or delivery authorization.
"""

import json
import re
from pathlib import Path

from engine.event_reader import actor_bridge
from engine.ingestion.contracts import digest
from engine.normalized_mechanisms import local_fact

POLICY = Path(__file__).resolve().parents[1] / "config/normalized-business-v1.json"


def catalog():
    value = json.loads(POLICY.read_text(encoding="utf-8"))
    if value["version"] != "NORMALIZED_BUSINESS_EVENTS_V1" or value["delivery"] != "disabled":
        raise ValueError("Disabled versioned business catalog required")
    if len({r["id"] for r in value["rules"]}) != len(value["rules"]):
        raise ValueError("Unique business event rules required")
    return value, digest(value)


def event(fact, text, names):
    policy, sha = catalog()
    roles = local_fact(fact, text)
    actor, action, asset = (roles[k] for k in ("actor", "action", "asset"))
    if (not actor or not action or not asset or len(text) > policy["max_window_chars"]
            or actor["text"].casefold() not in {n.casefold() for n in names}):
        return None
    joint_bridge = actor_bridge(roles, text)
    bridge = joint_bridge if joint_bridge is not None else text[actor["end"]:action["start"]]
    if actor["end"] > action["start"] or not re.fullmatch(policy["actor_bridge"], bridge, re.I):
        return None
    # A financial action can include its metric ("sees revenue double").
    # Disjoint roles must be directly linked; a second clause cannot donate an object.
    contained = action["start"] <= asset["start"] < asset["end"] <= action["end"]
    if not contained and (action["end"] > asset["start"] or not re.fullmatch(
            policy["object_bridge"], text[action["end"]:asset["start"]], re.I)):
        return None
    begin = roles["actor_group"][-1]["end"] if joint_bridge is not None else actor["start"]
    hull = text[begin:max(action["end"], asset["end"])]
    if re.search(r"[;!?]|\b(?:while|whereas|but|and)\b", hull, re.I):
        return None
    selected = next((r for r in policy["rules"] if re.search(r["action"], action["text"], re.I)
                     and re.search(r["object"], asset["text"], re.I)
                     and not re.search(r["exclude"], asset["text"], re.I)), None)
    if selected is None or contained and selected["event_type"] not in {"FINANCIAL_RESULTS", "ORDER_BACKLOG"}:
        return None
    uncertain = bool(fact["negated"] or fact["phase"] not in {"REPORTED", "PLAN"}
                     or re.search(policy["uncertain"], text, re.I))
    forward = bool(fact["phase"] == "PLAN" or re.search(policy["forward"], text, re.I))
    # A scheduled reporting date is relevant calendar context, not released results.
    calendar = selected["event_type"] == "FINANCIAL_RESULTS" and forward
    candidate = not uncertain and not calendar
    return {"version": policy["version"], "policy_sha256": sha,
            "mechanism_id": selected["id"], "event_type": selected["event_type"],
            "source_driver_channel": selected["channel"], "source_roles": roles,
            "phase": "UNCERTAIN_OR_BACKGROUND" if uncertain else "FORWARD_LOOKING" if forward else "SOURCE_REPORTED",
            "relevant": True, "push_candidate": candidate,
            "reason": "UNCERTAIN_BUSINESS_CONTEXT" if uncertain else "RESULTS_CALENDAR_CONTEXT" if calendar else "SOURCE_REPORTED_BUSINESS_DEVELOPMENT",
            "source_actor_role": "REVIEWED_ISSUER_NAME_SOURCE_ASSERTION",
            "affected_company_role": "DIRECT_ISSUER", "identity_verified": False,
            "required_parameters": {k: "UNKNOWN" for k in ("magnitude", "comparison_period", "realized_financial_effect")},
            "conditions": ["Source statement only; backlog is not recognized revenue; shipments are not end-customer demand."],
            "financial_impact": "UNKNOWN", "delivery": "disabled",
            "source_window": {"field": "title", "start": 0, "end": len(text), "text": text}}


def matches(rule, fact, article):
    text = article["title"]
    result = event(fact, text, rule.names)
    if result is None:
        return [], None
    roles = result["source_roles"]
    start = roles["actor"]["start"]
    end = max(roles["action"]["end"], roles["asset"]["end"])
    return [{"field": "title", "start": start, "end": end, "text": text[start:end],
             "issuer_event": {"actor": roles["actor"], "predicate": roles["action"],
                              "object": roles["asset"], "phase": result["phase"],
                              "source_window": result["source_window"]}}], result


def attention(discovery):
    trace = discovery["normalized_business"]
    text = discovery["source_unit"]["title"]
    roles = trace["source_roles"]
    fact = {**roles, "span": {"start": 0, "end": len(text)}}
    rebuilt = event(fact, text, [roles["actor"]["text"]])
    valid = rebuilt == trace and all(text[s["start"]:s["end"]] == s["text"] for s in discovery["matches"])
    return {"eligible": bool(valid and trace["push_candidate"]),
            "reason": trace["reason"] if valid else "BUSINESS_TRACE_MISMATCH",
            "event_type": trace["event_type"], "phase": trace["phase"],
            "rule_id": discovery["rule_id"], "source_window": trace["source_window"]}
