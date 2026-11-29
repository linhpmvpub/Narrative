"""Source role selections -> shared event catalog -> already-reviewed profile scope.

No ticker rules, generated graph facts, numeric impact, or cross-event term pooling.
The profile owns market/product/edge scope; the engine owns event/mechanism policy.
"""

import json
import re
from pathlib import Path

from engine.activity_events import VENDOR, literal
from engine.editorial_priority import exclusion
from engine.event_reader import actor_bridge
from engine.ingestion.contracts import digest

POLICY = Path(__file__).resolve().parents[1] / "config/normalized-mechanisms-v1.json"
PLAYBOOK = POLICY.with_name("mechanism-playbook.json")


def catalog():
    policy = json.loads(POLICY.read_text(encoding="utf-8"))
    playbook = json.loads(PLAYBOOK.read_text(encoding="utf-8"))
    if (policy["version"] != "NORMALIZED_MECHANISMS_V1" or policy["delivery"] != "disabled"
            or playbook["schema"] != "mechanism-playbook-v1"
            or len({r["id"] for r in policy["rules"]}) != len(policy["rules"])):
        raise ValueError("Versioned unique disabled mechanism catalog required")
    for rule in policy["rules"]:
        if (rule["playbook_group"] not in playbook["groups"] or not rule["profile_events"]
                or rule.get("asset_class") and rule["asset_class"] not in policy["asset_classes"]
                or type(rule.get("attention", True)) is not bool
                or rule.get("phase") not in {None, "FORWARD_LOOKING", "EXPLORATORY_INTENT"}):
            raise ValueError("Declared event and existing playbook group required")
        re.compile(rule["action"])
    return policy, playbook, digest([policy, playbook])


def supported(binding):
    return bool(binding.activity_rule or binding.project_finance
                or binding.access_constraint and binding.access_constraint.relationship_id)


def local_fact(fact, text):
    """Translate source-document positions only; never concatenate/rewrite a new sentence."""
    start = fact["span"]["start"]
    if fact["span"]["end"] - start != len(text):
        raise ValueError("Normalized source window mismatch")
    result = {k: fact[k] for k in ("id", "group", "phase", "negated")}
    for role in ("actor", "action", "asset"):
        value = fact[role]
        if value is None:
            result[role] = None
            continue
        a, b = value["start"] - start, value["end"] - start
        if not 0 <= a < b <= len(text) or text[a:b] != value["text"]:
            raise ValueError("Normalized role is outside its source window")
        result[role] = {"start": a, "end": b, "text": value["text"]}
    if "actor_group" in fact:
        group = []
        for value in fact["actor_group"]:
            a, b = value["start"] - start, value["end"] - start
            if not 0 <= a < b <= len(text) or text[a:b] != value["text"]:
                raise ValueError("Joint actor outside source window")
            group.append({"start": a, "end": b, "text": value["text"]})
        result["actor_group"] = group
    return result


def event_candidates(fact, text, policy):
    roles = local_fact(fact, text)
    action, asset, actor = (roles[k] for k in ("action", "asset", "actor"))
    context = bool(asset and re.search(policy["asset_classes"]["MARKET_CONTEXT"], asset["text"], re.I))
    if (not action or not asset or len(text) > policy["max_window_chars"]
            or fact["negated"] or fact["phase"] not in ({"REPORTED", "PLAN", "BACKGROUND"} if context else {"REPORTED", "PLAN"})
            or re.search(policy["blocked_source"], text, re.I) or exclusion(text)):
        return [], "SOURCE_EVENT_OR_PHASE_REQUIRED"
    if not context and re.search(policy["excluded_objects"], asset["text"], re.I):
        return [], "NONOPERATING_OBJECT"
    if re.search(policy["scaling_action"], action["text"], re.I):
        if (not re.search(policy["capacity_asset"], asset["text"], re.I)
                or re.search(policy["financial_asset"], asset["text"], re.I)
                or re.match(r"\s*" + policy["financial_asset"], text[asset["end"]:], re.I)):
            return [], "CAPACITY_MEASURE_REQUIRED"
    if action["end"] <= asset["start"]:
        if not re.fullmatch(policy["action_asset_bridge"], text[action["end"]:asset["start"]], re.I):
            return [], "ACTION_ASSET_LINK_UNRESOLVED"
    elif asset["end"] <= action["start"]:
        if not re.fullmatch(r"\s*(?:(?:is|are|was|were|has been|have been|will be)\s+)?", text[asset["end"]:action["start"]], re.I):
            return [], "PASSIVE_ASSET_LINK_UNRESOLVED"
    else:
        return [], "ACTION_ASSET_OVERLAP"
    spans = [s for s in (actor, action, asset) if s]
    joint_bridge = actor_bridge(roles, text)
    hull_start = roles["actor_group"][-1]["end"] if joint_bridge is not None else min(s["start"] for s in spans)
    hull = text[hull_start:max(s["end"] for s in spans)]
    if re.search(policy["clause_boundary"], hull, re.I):
        return [], "CROSS_CLAUSE_ROLES"
    if actor:
        if actor["end"] <= action["start"]:
            bridge = joint_bridge if joint_bridge is not None else text[actor["end"]:action["start"]]
            if not re.fullmatch(r"\s*,?\s*(?:(?:has|have|had|is|are|was|were|will|now|recently|also|jointly|already|today|yesterday|plans? to|intends? to)\s+)*", bridge, re.I):
                return [], "ACTOR_ACTION_ROLE_UNRESOLVED"
        elif action["end"] <= actor["start"]:
            if not re.search(r"\bby\s*$", text[action["end"]:actor["start"]], re.I):
                return [], "PASSIVE_AGENT_REQUIRED"
        else:
            return [], "ACTOR_ACTION_OVERLAP"
    result = []
    asset_classes = {k for k, pattern in policy["asset_classes"].items() if re.search(pattern, asset["text"], re.I)}
    for rule in policy["rules"]:
        predicate = re.search(rule["action"], action["text"], re.I)
        if not predicate or rule["actor_required"] and actor is None:
            continue
        if rule.get("asset_class") and rule["asset_class"] not in asset_classes:
            continue
        if rule.get("asset_excluded") and (re.search(rule["asset_excluded"], asset["text"], re.I)
                or re.match(r"\s*" + rule["asset_excluded"], text[asset["end"]:], re.I)):
            continue
        # Do not relabel an investment budget as completed facility capacity or
        # financing just because its action also matches a broader rule.
        if asset_classes and rule.get("asset_class") not in asset_classes:
            continue
        if rule["finance_required"] and not any(re.search(policy["finance_marker"], s["text"], re.I) for s in (action, asset)):
            continue
        result.append({"rule": rule, "roles": roles, "predicate": {
            "start": action["start"] + predicate.start(), "end": action["start"] + predicate.end(),
            "text": predicate.group()}})
    return result, "CATALOG_EVENT" if result else "NO_SUPPORTED_ACTION_OBJECT"


def matches(binding, rule, fact, article, bundle, at):
    policy, playbook, sha = catalog()
    text = article["title"]
    audit = {"rule_id": rule.id, "fact_id": fact["id"], "catalog_sha256": sha,
             "allowed": False, "delivery": "disabled"}
    if not supported(binding):
        return [], {**audit, "reason": "LEGACY_PROFILE_CONTRACT"}
    if binding.access_constraint:
        from engine.normalized_access import matches as access_matches

        return access_matches(binding, rule, fact, text, bundle, policy, playbook, audit)
    # Never bypass an additional scope contract by interpreting a simpler event type.
    if any((binding.assertion_scope, binding.access_constraint, binding.readiness_context,
            binding.relevance_scope, binding.market_scope, binding.routing_guards, binding.issuer_supply_scope)):
        return [], {**audit, "reason": "ADDITIONAL_PROFILE_CONTRACT_REQUIRED"}
    edges = [next(e for e in bundle.relationships if e.id == rid) for rid in rule.relation_ids]
    if (not set(rule.intents) & set(policy["intents"])
            or any(e.type not in policy["relation_types"] for e in edges)
            or binding.project_finance and binding.project_finance.relationship_id not in rule.relation_ids):
        return [], {**audit, "reason": "MECHANISM_PATH_OUTSIDE_CATALOG"}
    if any(literal(t, text) for t in binding.exclude_terms):
        return [], {**audit, "reason": "PROFILE_EXCLUDED_SOURCE"}
    candidates, reason = event_candidates(fact, text, policy)
    activity = binding.activity_rule
    market = activity.market if activity else "DATA_CENTER"
    declared = set(activity.event_types) if activity else {"PROJECT_FINANCING"}
    for candidate in candidates:
        event, roles = candidate["rule"], candidate["roles"]
        if market not in event["markets"] or not declared & set(event["profile_events"]):
            reason = "PROFILE_EVENT_TYPE_MISMATCH"
            continue
        asset = roles["asset"]
        market_hit = (next((m for term in activity.product_terms if (m := literal(term, asset["text"]))), None)
                      if market == "NAMED_PRODUCT" else re.search(policy["markets"][market], asset["text"], re.I))
        if market_hit is None:
            reason = "NORMALIZED_ASSET_MARKET_REQUIRED"
            continue
        if market == "DATA_CENTER" and re.search(policy["facility_components"], text[asset["start"] + market_hit.end():], re.I):
            reason = "COMPONENT_NOT_FACILITY_PROJECT"
            continue
        if activity and activity.vendor_names and any(
                not any(literal(n, vendor["name"]) for n in activity.vendor_names) for vendor in VENDOR.finditer(text)):
            reason = "OTHER_EXPLICIT_TECHNOLOGY_VENDOR"
            continue
        if binding.entity_reference_id:
            ref = next(r for r in bundle.entity_references if r.id == binding.entity_reference_id)
            if roles["actor"] is None or roles["actor"]["text"].casefold() not in {n.casefold() for n in ref.names}:
                reason = "SOURCE_ACTOR_REFERENCE_REQUIRED"
                continue
        market_span = {"start": asset["start"] + market_hit.start(), "end": asset["start"] + market_hit.end(), "text": market_hit.group()}
        infrastructure = None
        if binding.infrastructure_scope:
            from engine.infrastructure_scope import assess

            infrastructure = assess(binding.infrastructure_scope, {"text": text, "object_span": market_span,
                "action_span": candidate["predicate"]}, bundle, at)
            if not infrastructure["allowed"]:
                reason = infrastructure["reason"]
                continue
        group = playbook["groups"][event["playbook_group"]]
        forward = (fact["phase"] == "PLAN" or re.search(r"\b(?:will|plans? to|intends? to)\b", text, re.I)
                   or re.search(policy["forward_action"], roles["action"]["text"], re.I)
                   or event.get("planned_asset") and re.search(event["planned_asset"], asset["text"], re.I))
        phase = "SOURCE_CONTEXT" if event.get("context_only") else event.get("phase") or ("FORWARD_LOOKING" if forward else "SOURCE_REPORTED_ACTIVITY")
        trace = {**audit, "allowed": True, "reason": "NORMALIZED_EVENT_WITH_REVIEWED_PROFILE_SCOPE",
            "mechanism_id": event["id"], "event_type": event["event_type"], "playbook_group": event["playbook_group"],
            "source_driver_channel": group["channel"], "conditions": group["conditions"],
            "required_parameters": {p: "UNKNOWN" for p in group["required_parameters"]},
            "market": market, "phase": phase, "source_roles": roles,
            "attention_eligible": event.get("attention", True),
            "reader_group_agrees": fact["group"] in event["reader_groups"],
            "source_actor_role": "DOCUMENT_OR_COMMENTARY_AUTHOR" if event.get("context_only") else
                "FINANCING_PARTICIPANT" if event["finance_required"] else "OPERATING_PARTICIPANT",
            "affected_company_role": "CONDITIONAL_DEMAND_EXPOSURE", "company_order_verified": False,
            "identity_verified": False, "financial_impact": "UNKNOWN", "horizon": "UNKNOWN",
            "source_window": {"field": "title", "start": 0, "end": len(text), "text": text},
            **({"infrastructure_scope": infrastructure} if infrastructure else {})}
        spans = [{"field": "title", "group": name, **span, "normalized_mechanism": trace}
                 for name, span in (("normalized_action", candidate["predicate"]), ("normalized_asset", market_span))]
        return spans, trace
    return [], {**audit, "reason": reason}


def attention(discovery, text):
    """Only current internally compiled catalog signals can enter the shared ordinal tiers."""
    trace = discovery["normalized_mechanism"]
    policy, _, sha = catalog()
    if trace["mechanism_id"] == policy["access_rule"]["id"]:
        from engine.normalized_access import attention as access_attention

        return access_attention(discovery, text, policy, sha)
    window = trace["source_window"]
    roles = trace["source_roles"]
    fact = {**roles, "span": {"start": 0, "end": len(text)}}
    candidates, _ = event_candidates(fact, text, policy)
    selected = next((c["rule"] for c in candidates if c["rule"]["id"] == trace["mechanism_id"]), None)
    valid = (trace["catalog_sha256"] == sha and trace["allowed"] and window["text"] == text
             and discovery["routing_contract"] and discovery["routing_contract"]["allowed"]
             and selected is not None
             and all(text[s["start"]:s["end"]] == s["text"] for s in discovery["matches"]))
    from engine.event_context import eligible as context_eligible

    linked = bool(valid and context_eligible(discovery, text))
    eligible = valid and selected is not None and (selected.get("attention", True) or linked)
    return {"eligible": bool(eligible), "reason": "NORMALIZED_TRACE_MISMATCH" if not valid else
            "SCOPED_PROJECT_INTENT_WITH_LINKED_DETAIL" if linked else
            "SCOPED_MARKET_CONTEXT_NOT_PUSH" if valid and selected and selected.get("context_only") else
            "NORMALIZED_SCOPED_DEVELOPMENT" if eligible else "EXPLORATORY_INTENT_CONTEXT_ONLY",
            **({"event_context_id": discovery["event_context"]["id"],
                "supporting_fact_ids": discovery["event_context"]["fact_ids"]} if linked else {}),
            "rule_id": discovery["rule_id"], "event_type": trace["event_type"], "phase": trace["phase"],
            "source_window": window, "catalog_sha256": sha, "financial_impact": "UNKNOWN"}
