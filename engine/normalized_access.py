"""Literal access-event roles on an exact reviewed compute exposure, not legal advice."""

import re

from engine.editorial_priority import exclusion


def source_event(fact, text, policy, names):
    from engine.normalized_mechanisms import local_fact

    roles = local_fact(fact, text)
    actor, action, asset = (roles[k] for k in ("actor", "action", "asset"))
    rule = policy["access_rule"]
    if (not all((actor, action, asset)) or len(text) > policy["max_window_chars"]
            or fact["negated"] or fact["phase"] not in {"REPORTED", "PLAN"}
            or re.search(policy["blocked_source"], text, re.I) or exclusion(text)
            or not re.fullmatch(rule["action"], action["text"], re.I)):
        return None
    # Active actor/action/object or passive object/action/by actor only. No
    # repeated-name, possessive, appositive or cross-sentence identity repair.
    active = (actor["end"] <= action["start"] and action["end"] <= asset["start"]
        and not re.match(r"(?:is|are|was|were|will be)\b", action["text"], re.I)
        and re.fullmatch(rule["actor_bridge"], text[actor["end"]:action["start"]], re.I)
        and re.fullmatch(r"\s+", text[action["end"]:asset["start"]]))
    passive = (asset["end"] <= action["start"] and action["end"] <= actor["start"]
        and re.fullmatch(rule["passive_action"], action["text"], re.I)
        and re.fullmatch(rule["passive_bridge"], text[asset["end"]:action["start"]], re.I)
        and re.fullmatch(r"\s+by\s+", text[action["end"]:actor["start"]], re.I))
    if not (active or passive):
        return None
    # Company scope must be part of the SAME literal object, not a commentator,
    # another clause, or a name supplied by the graph alone.
    company = "(?:" + "|".join(re.escape(n) for n in names) + ")"
    owned_resource = company + r"(?:['’]s)?\s+" + rule["resource"]
    patterns = [r"(?:remote\s+)?access\s+to\s+" + owned_resource,
                owned_resource + r"\s+(?:remote\s+)?access"]
    if not any(re.fullmatch(p, asset["text"], re.I) for p in patterns):
        return None
    phase = "FORWARD_LOOKING" if (fact["phase"] == "PLAN" or re.search(r"\bwill\b", text, re.I)) else "SOURCE_REPORTED_REQUIREMENT"
    return {"roles": roles, "phase": phase}


def matches(binding, rule, fact, text, bundle, policy, playbook, audit):
    config = policy["access_rule"]
    contract = binding.access_constraint
    edges = [next(e for e in bundle.relationships if e.id == rid) for rid in rule.relation_ids]
    if (contract.relationship_id not in rule.relation_ids
            or not set(rule.intents) & set(config["intents"])
            or any(e.type not in config["relation_types"] for e in edges)):
        return [], {**audit, "reason": "ACCESS_EXACT_EXPOSURE_REQUIRED"}
    if any(re.search(r"(?<!\w)" + re.escape(t) + r"(?!\w)", text, re.I) for t in binding.exclude_terms):
        return [], {**audit, "reason": "PROFILE_EXCLUDED_SOURCE"}
    event = source_event(fact, text, policy, contract.company_terms)
    if event is None:
        return [], {**audit, "reason": "ACCESS_SOURCE_ROLES_OR_PRODUCT_SCOPE_REQUIRED"}
    group = playbook["groups"][config["playbook_group"]]
    trace = {**audit, "allowed": True, "reason": "NORMALIZED_ACCESS_WITH_EXACT_REVIEWED_SCOPE",
        "mechanism_id": config["id"], "event_type": config["event_type"], "playbook_group": config["playbook_group"],
        "source_driver_channel": group["channel"], "conditions": group["conditions"],
        "required_parameters": {p: "UNKNOWN" for p in group["required_parameters"]},
        "market": "AI_COMPUTE", "phase": event["phase"], "source_roles": event["roles"],
        "company_terms": list(contract.company_terms), "relationship_id": contract.relationship_id,
        "reader_group_agrees": fact["group"] == "policy", "attention_eligible": True,
        "source_actor_role": "SOURCE_REPORTED_RESTRICTING_PARTICIPANT",
        "affected_company_role": "CONDITIONAL_COMPUTE_ACCESS_EXPOSURE",
        "company_order_verified": False, "identity_verified": False, "legal_status_verified": False,
        "financial_impact": "UNKNOWN", "horizon": "UNKNOWN",
        "source_window": {"field": "title", "start": 0, "end": len(text), "text": text}}
    spans = [{"field": "title", "group": "normalized_access_"+k, **event["roles"][k],
              "normalized_mechanism": trace, "relevance_role": "ACCESS_CONSTRAINT_CONTEXT",
              "activity_assertion": {"version": "normalized-access-v1", "event_type": config["event_type"],
                                     "phase": event["phase"], "relationship_id": contract.relationship_id}}
             for k in ("actor", "action", "asset")]
    return spans, trace


def attention(discovery, text, policy, sha):
    trace = discovery["normalized_mechanism"]
    fact = {**trace["source_roles"], "span": {"start": 0, "end": len(text)}}
    event = source_event(fact, text, policy, trace["company_terms"])
    route = discovery["routing_contract"]
    valid = bool(trace["catalog_sha256"] == sha and trace["allowed"] and event
        and event["phase"] == trace["phase"] and trace["source_window"]["text"] == text
        and route and route["allowed"] and route["role"] == "ACCESS_CONSTRAINT_CONTEXT"
        and any(e["id"] == trace["relationship_id"] for e in discovery["path"])
        and all(text[s["start"]:s["end"]] == s["text"] for s in discovery["matches"]))
    return {"eligible": valid, "reason": "NORMALIZED_SCOPED_ACCESS_RESTRICTION" if valid else "NORMALIZED_TRACE_MISMATCH",
            "rule_id": discovery["rule_id"], "event_type": trace["event_type"], "phase": trace["phase"],
            "source_window": trace["source_window"], "catalog_sha256": sha, "financial_impact": "UNKNOWN"}
