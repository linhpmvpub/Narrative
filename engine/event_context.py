"""Bounded source-only links between verified assertions, never new graph facts."""

import json
import re
from decimal import Decimal
from pathlib import Path

from engine.ingestion.contracts import digest

POLICY = Path(__file__).resolve().parents[1] / "config/event-context-v1.json"


def policy():
    p = json.loads(POLICY.read_text(encoding="utf-8"))
    if p["version"] != "SOURCE_EVENT_CONTEXT_V1" or p["delivery"] != "disabled":
        raise ValueError("Disabled versioned event-context policy required")
    return p


def pair(anchor, detail, text, p):
    """Same actor *position*, adjacent coordinated clauses, exact project detail."""
    if (anchor["id"] == detail["id"] or anchor["source_key"] != detail["source_key"]
            or anchor["span"] != detail["span"] or anchor["actor"] is None
            or anchor["actor"] != detail["actor"] or len(text) > p["max_window_chars"]
            or any(f["negated"] or f["phase"] not in {"REPORTED", "PLAN"} for f in (anchor, detail))):
        return None
    base = anchor["span"]["start"]
    if anchor["span"]["end"] - base != len(text):
        return None
    for f in (anchor, detail):
        for k in ("actor", "action", "asset"):
            s = f[k]
            if not s or not 0 <= s["start"]-base < s["end"]-base <= len(text) or text[s["start"]-base:s["end"]-base] != s["text"]:
                return None
    a, b = anchor["asset"], detail["asset"]
    aa, ba = anchor["action"], detail["action"]
    if not (anchor["actor"]["end"] <= aa["start"] < aa["end"] <= a["start"] < a["end"] <= ba["start"] < ba["end"] <= b["start"]):
        return None
    if (not re.fullmatch(p["anchor_asset"], a["text"], re.I)
            or not all(re.fullmatch(p["actions"], s["text"], re.I) for s in (aa, ba))
            or not re.fullmatch(p["connector"], text[a["end"]-base:ba["start"]-base], re.I)
            or not re.fullmatch(p["detail_bridge"], text[ba["end"]-base:b["start"]-base], re.I)
            or not re.fullmatch(p["tail"], text[b["end"]-base:])):
        return None
    project = re.fullmatch(p["project_asset"], b["text"], re.I)
    if project is None or Decimal(project["value"]) <= 0:
        return None
    start = b["start"] + project.start("quantity")
    return {"field": "source_text", "start": start, "end": b["start"] + project.end("quantity"),
            "text": project["quantity"], "meaning": "QUOTED_PROJECT_SPECIFICATION_NOT_REALIZED_CAPACITY"}


def build(facts, source):
    """Caller must verify the complete source/fact envelope before linking."""
    p = policy()
    links, traces = {}, []
    for anchor in facts.values():
        text = source["text"][anchor["span"]["start"]:anchor["span"]["end"]]
        candidates = [(d, q) for d in facts.values() if (q := pair(anchor, d, text, p)) is not None]
        if not candidates:
            continue
        if len(candidates) != 1:
            traces.append({"anchor_fact_id": anchor["id"], "reason": "AMBIGUOUS_PROJECT_CONTEXT", "allowed": False})
            continue
        detail, quantity = candidates[0]
        link = {"version": p["version"], "policy_sha256": digest(p), "source_key": anchor["source_key"],
                "anchor": anchor, "detail": detail, "fact_ids": [anchor["id"], detail["id"]],
                "quantity": quantity, "meaning": p["meaning"], "priority_basis": p["priority_basis"],
                "financial_impact": "UNKNOWN", "capital_committed": "UNKNOWN", "operating_capacity": "UNKNOWN",
                "delivery": "disabled"}
        link["id"] = "ec:" + digest(link)
        links[anchor["id"]] = link
        traces.append({"anchor_fact_id": anchor["id"], "detail_fact_id": detail["id"],
                       "link_id": link["id"], "reason": p["meaning"], "allowed": True})
    return links, traces, digest(p)


def eligible(discovery, text):
    link = discovery.get("event_context")
    if not link:
        return False
    p = policy()
    trace = discovery["normalized_mechanism"]
    if (trace["event_type"] != p["anchor_event"] or trace["market"] != p["market"]
            or link["policy_sha256"] != digest(p) or link["anchor"]["id"] != trace["fact_id"]
            or link["id"] != "ec:" + digest({k: v for k, v in link.items() if k != "id"})):
        return False
    # Recheck the original quoted roles and linkage, not a claimed eligible flag.
    base = link["anchor"]["span"]["start"]
    for k in ("actor", "action", "asset"):
        a, b = link["anchor"][k], trace["source_roles"][k]
        if not a or not b or a != {**b, "start": b["start"]+base, "end": b["end"]+base}:
            return False
    quantity = pair(link["anchor"], link["detail"], text, p)
    return quantity is not None and quantity == link["quantity"]
