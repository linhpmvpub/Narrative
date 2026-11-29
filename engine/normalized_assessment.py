"""Database/engine authority between the LLM reader and LLM writer."""

import json
from datetime import timedelta
from types import SimpleNamespace

from engine import company_assessment as company
from engine.company_discovery import decisions
from engine.company_profiles import paths
from engine.core_activity import assess as narrative_assess
from engine.core_decisions import POLICY as NARRATIVE_POLICY
from engine.event_context import build as event_contexts
from engine.ingestion.contracts import digest
from engine.news_framework import eligible_route
from engine.normalized_mechanisms import catalog, supported
from engine.source_facts import aware, citations, verify

VERSION = "NORMALIZED_COMPANY_ASSESSMENT_V5"


def overlaps(a, b):
    return a is not None and b is not None and a["start"] < b["end"] and b["start"] < a["end"]


def scoped(discovery, fact, passage_start):
    """A different assertion in this sentence cannot supply this fact's company decision."""
    actor = fact["actor"]
    matched = []
    for span in discovery["matches"]:
        if discovery["kind"] == "ISSUER_EVENT":
            event = span.get("issuer_event")
            if not event or actor is None or event["actor"] is None:
                continue
            a = {**event["actor"], "start": event["actor"]["start"] + passage_start,
                 "end": event["actor"]["end"] + passage_start}
            # Legacy contracts have a bounded matched tail but no separate predicate capture.
            predicate = event["predicate"] or {"start": event["actor"]["end"], "end": span["end"]}
            action = {"start": predicate["start"] + passage_start, "end": predicate["end"] + passage_start}
            if a != actor or not overlaps(action, fact["action"]):
                continue
        else:
            bound = {"start": span["start"] + passage_start, "end": span["end"] + passage_start}
            if not any(overlaps(bound, fact[k]) for k in ("action", "asset")):
                continue
        matched.append(span)
    # Factor match sets contain complementary term groups. Never drop their constraints.
    if discovery["kind"] == "FACTOR_EXPOSURE":
        return discovery if matched else None
    return {**discovery, "matches": matched} if matched else None


def narratives(bundle, discovery, item, fact, at):
    if discovery["kind"] != "FACTOR_EXPOSURE":
        return []
    rule = next(r for r in bundle.company_discovery if r.id == discovery["rule_id"])
    binding = next(b for b in bundle.factor_bindings if b.id == rule.binding_id)
    if binding.company_only:
        return []
    policy = json.loads(NARRATIVE_POLICY.read_text(encoding="utf-8"))
    result = []
    for n in bundle.narratives:
        if n.available_at > at or binding.narrative_ids and n.id not in binding.narrative_ids:
            continue
        routes, truncated = paths(bundle, SimpleNamespace(anchors=[binding.factor_id]), n, effective_at=at)
        if binding.relevance_scope and binding.relevance_scope.relationship_id:
            routes = [r for r in routes if any(e.id == binding.relevance_scope.relationship_id for e in r)]
        qualified = eligible_route(bundle, n, routes, discovery["matches"])
        if qualified is None or truncated:
            continue
        route, contract = qualified
        activity = narrative_assess(item, [{"matches": [{**s, "routing_contract": contract}
            for s in discovery["matches"]], "entity_context": discovery.get("entity_context")}], policy)
        result.append({"id": n.id, "version": n.version, "title": n.title, "fact_id": fact["id"],
            "relation_ids": [r.id for r in route], "path": [r.model_dump(mode="json") for r in route],
            "scope_contract": contract, "assessment": activity, "stance": "RELATED_INFORMATION",
            "direction": "UNKNOWN", "financial_magnitude": "UNKNOWN", "horizon": "UNKNOWN",
            "meaning": "CONDITIONAL_PATH_NOT_CONFIRMED_THESIS_OUTCOME", "delivery": "disabled"})
    return result


def assess(fact_set, source, bundles, at):
    at = aware(at)
    facts = verify(fact_set, source, at)
    contexts, context_trace, context_sha = event_contexts(facts, source)
    policy = json.loads(company.POLICY.read_text(encoding="utf-8"))
    identities = [b.company_id for b in bundles.values()]
    if not identities or len(identities) != len(set(identities)) or len(identities) > 20:
        raise ValueError("Unique bounded company universe required")
    result = []
    mechanism_trace: list[dict] = []
    pub = aware(source["published_at"] or source["available_at"])
    for key, bundle in sorted(bundles.items()):
        bindings = {b.id: b for b in bundle.factor_bindings}
        typed_rules = {r.id for r in bundle.company_discovery if r.kind == "FACTOR_EXPOSURE"
                       and supported(bindings[r.binding_id])}
        rows = []
        for fact in facts.values():
            quote = source["text"][fact["span"]["start"]:fact["span"]["end"]]
            article = {"title": quote, "summary": ""}
            item = {"headline": quote, "excerpt": ""}
            raw = [d for d in decisions(bundle, article, at) if d["rule_id"] not in typed_rules]
            trace: list[dict] = []
            normalized = decisions(bundle, article, at, normalized_fact=fact, mechanism_trace=trace)
            business_rules = {d["rule_id"] for d in normalized if d.get("normalized_business")}
            raw = [d for d in raw if d["rule_id"] not in business_rules] + normalized
            found = [s for d in raw if pub >= at - timedelta(days=d["max_news_age_days"])
                     if (s := scoped(d, fact, fact["span"]["start"])) is not None]
            accepted = {d["rule_id"] for d in found}
            context = contexts.get(fact["id"])
            if context:
                from engine.event_context import eligible as context_eligible

                for d in found:
                    if d.get("normalized_mechanism"):
                        candidate = {**d, "event_context": context}
                        if context_eligible(candidate, quote):
                            d["event_context"] = context
            mechanism_trace.extend({**t, "company_id": bundle.company_id,
                "discovery_accepted": t["rule_id"] in accepted,
                "acceptance_meaning": "CURRENT_SOURCE_PROFILE_AND_FACT_SCOPE_NOT_FINANCIAL_VERIFICATION"} for t in trace)
            assessment = company.assess(item, found)
            if fact["negated"] or fact["phase"] not in {"REPORTED", "PLAN"}:
                assessment.update(priority=False, push_candidate=False, tier="RELATED_BACKGROUND", rank=policy["tiers"]["RELATED_BACKGROUND"])
                assessment["decisions"].append({"eligible": False, "reason": "NORMALIZED_PHASE_OR_NEGATION_HOLD"})
            if found:
                used_context = next((d["event_context"] for d in found if d.get("event_context")), None)
                rows.append({"fact_id": fact["id"], "event_actor": fact["actor"], "discoveries": found,
                    **({"event_context": used_context, "supporting_facts": [used_context["detail"]]} if used_context else {}),
                    "normalization": {k: fact[k] for k in ("group", "phase", "negated", "action", "asset",
                        "participants", "assertion_id", "phase_review") if k in fact},
                    "assessment": assessment, "narratives": [n for d in found for n in narratives(bundle, d, item, fact, at)]})
        # Company relevance/priority is calculated before any narrative projection is consumed.
        row = {"company_id": bundle.company_id, "profile_id": key, "ticker": bundle.ticker,
            "selected": bool(rows), "priority": any(r["assessment"]["priority"] for r in rows),
            "relevant": bool(rows), "push_candidate": any(r["assessment"]["push_candidate"] for r in rows),
            "delivery_authorized": False,
            "rank": max((r["assessment"]["rank"] for r in rows), default=0),
            "facts": rows, "profile_sha256": digest(bundle.model_dump(mode="json")),
            "direction": "UNKNOWN", "financial_magnitude": "UNKNOWN", "horizon": "UNKNOWN",
            "delivery": "disabled", "decision_owner": "DATABASE_AND_ENGINE"}
        row["id"] = "d:" + digest([VERSION, fact_set, at.isoformat(), row])
        result.append(row)
    from engine.normalized_business import catalog as business_catalog

    return {"version": VERSION, "as_of": at.isoformat(), "source_key": fact_set["source_key"],
            "business_catalog_sha256": business_catalog()[1],
            "normalization_partial": fact_set.get("partial", False),
            "rejected_assertion_count": len(fact_set.get("rejected_assertions", [])),
            "fact_set_sha256": digest(fact_set), "company_policy_sha256": digest(policy),
            "mechanism_catalog_sha256": catalog()[2], "mechanism_trace": mechanism_trace,
            "event_context_policy_sha256": context_sha, "event_context_trace": context_trace,
            "decisions": result, "citations": citations(list(facts), fact_set, source, at),
            "delivery": "disabled"}
