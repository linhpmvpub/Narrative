"""Shared scoped lexical retrieval with whole-path budgeting and pooled evidence.

Candidate scores are search ranks, never financial weights or relevance probabilities.
"""

import json
import math
import re
from collections import Counter, defaultdict

from engine.ingestion.contracts import digest
from engine.shadow_analyst import model_routes, words
from engine.source_facts import citations, verify

VERSION = "FACT_RETRIEVAL_V1"
STOP = {"will", "would", "could", "may", "its", "our", "their", "this", "which", "into",
        "only", "other", "such", "than", "not", "any", "all", "inc", "corp", "limited"}


def tokens(text):
    # Orthographic variants, not new economic relationships or invented issuer aliases.
    text = re.sub(r"\bdata[ -]?cent(?:er|re)s?\b", "datacenter", text, flags=re.I)
    return {w[:-1] if len(w) > 4 and w.endswith("s") and not w.endswith(("ss", "is", "us")) else w
            for w in words(text) - STOP}


def packed(items):
    """Shared dictionaries retain complete text, exact edges and per-route references."""
    result: dict = {"routes": [], "evidence": {}, "nodes": {}, "edges": {}}
    references: dict = {"evidence": {}, "nodes": {}, "edges": {}}
    for item, route in zip(items, model_routes(items), strict=True):
        route["sha256"] = item["route"]["sha256"]
        for field in ("evidence", "nodes", "edges"):
            values = route.pop(field)
            keys = []
            for value in values:
                fingerprint = digest(value)
                # Packet-local compact references; the context digest authenticates all
                # content. Repeating 64-character hashes costs more than small node objects.
                key = references[field].setdefault(fingerprint, str(len(references[field])))
                result[field][key] = value
                keys.append(key)
            route[field + "_refs"] = list(dict.fromkeys(keys))
        route["matched_fact_ids"] = item["matched_fact_ids"]
        result["routes"].append(route)
    return result


def retrieve_queries(queries, routes, *, per_company=2, max_bytes=16000):
    """Queries must be source-only spans. This also supports source-retrieval audits."""
    if not 1 <= per_company <= 5 or not 1000 <= max_bytes <= 20000:
        raise ValueError("Bounded retrieval limits required")
    if len({r["id"] for r in routes}) != len(routes):
        raise ValueError("Unique catalog route IDs required")
    issuer_words: dict = defaultdict(set)
    for r in routes:
        if r["kind"] == "ISSUER_EVENT":
            issuer_words[r["company_id"]].update(tokens(" ".join(r["names"])))
    indexes = {}
    for r in routes:
        labels = [n["label"] for n in r["nodes"] if n["kind"] != "company"]
        entity = r.get("entity_scope") or {}
        names = [n for n in entity.get("names", []) if isinstance(n, str)]
        # Only database terms/typed labels and explicit market scope; not long proof prose.
        market = r.get("market_scope")
        terms = [*r["terms"], *labels, *names, market if isinstance(market, str) else ""]
        indexes[r["id"]] = tokens(" ".join(terms)) - (
            issuer_words[r["company_id"]] if r["kind"] != "ISSUER_EVENT" else set())
    frequencies = Counter(t for values in indexes.values() for t in values)
    queues: dict = defaultdict(list)
    omissions = []
    for route in routes:
        index = indexes[route["id"]]
        hits = []
        for query in queries:
            overlap = tokens(query["text"]) & index
            if route["kind"] == "ISSUER_EVENT":
                overlap = overlap if any(re.search(r"(?<!\w)" + re.escape(n) + r"(?!\w)",
                    query["text"], re.I) for n in route["names"]) else set()
            if overlap:
                score = sum(1 + math.log((len(routes) + 1) / (frequencies[t] + 1)) for t in overlap)
                score /= math.sqrt(max(1, len(index)))
                hits.append((score, query["id"], sorted(overlap)))
        if not hits:
            omissions.append({"route_id": route["id"], "reason": "NO_SOURCE_SIGNAL"})
            continue
        queues[route["company_id"]].append({"route": route, "matched_fact_ids": sorted({h[1] for h in hits}),
            "retrieval_score": max(h[0] for h in hits), "retrieval_overlap": sorted({t for h in hits for t in h[2]})})
    for queue in queues.values():
        queue.sort(key=lambda v: (v["route"]["kind"] != "ISSUER_EVENT", -v["retrieval_score"], v["route"]["id"]))
    selected: list = []
    counts: dict = defaultdict(int)
    while any(queues.values()):
        for company in sorted(queues):
            if not queues[company]:
                continue
            item = queues[company].pop(0)
            kind = item["route"]["kind"]
            key = (company, kind)
            reason = None
            if counts[key] >= (1 if kind == "ISSUER_EVENT" else per_company):
                reason = "PER_COMPANY_LIMIT"
            elif len(json.dumps(packed([*selected, item]), ensure_ascii=False).encode("utf-8")) > max_bytes:
                reason = "CONTEXT_BUDGET"
            if reason:
                omissions.append({"route_id": item["route"]["id"], "reason": reason})
            else:
                selected.append(item)
                counts[key] += 1
    payload = packed(selected)
    return {"version": VERSION, "items": selected, "payload": payload, "omissions": omissions,
            "bytes": len(json.dumps(payload, ensure_ascii=False).encode("utf-8")), "budget": max_bytes}


def retrieve(fact_set, source, routes, as_of, **limits):
    verify(fact_set, source, as_of)
    quoted = citations([f["id"] for f in fact_set["facts"]], fact_set, source, as_of)
    return retrieve_queries([{"id": c["fact_id"], "text": c["quote"]} for c in quoted], routes, **limits)
