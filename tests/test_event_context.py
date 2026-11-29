"""Source-only coordinated project context, not new graph facts or labels."""

from copy import deepcopy

import pytest
from test_company_discovery import discovery as discovery
from test_company_profiles import dossier as dossier
from test_normalized_mechanisms import scoped_bundle

from engine import company_news_writer as writer
from engine import source_facts, source_reader
from engine.ingestion.contracts import digest
from engine.normalized_assessment import assess


def inputs(discovery, *, actor="Larch", detail_actor=None, connector=", ", detail="24MW project", tail=" in Arbor.",
           phase="REPORTED", negated=False, extra=False):
    _, data, at = discovery
    _, bundle = scoped_bundle(data)
    second_actor = actor if detail_actor is None else detail_actor
    text = f"{actor} targets data centers{connector}eyes {detail}{tail}"
    source = source_facts.document("synthetic:context", "1", text, available_at=at, published_at=at)
    def fact(action, asset, who):
        p = next(p for p in source_reader.packet(source, at)["passages"] if action in p["text"] and asset in p["text"])
        return {"passage": p["id"], "actor": {"text": who, "occurrence": 0} if who and who in p["text"] else None,
            "action": {"text": action, "occurrence": 0}, "asset": {"text": asset, "occurrence": 0},
            "group": "UNKNOWN", "phase": phase, "negated": negated}
    drafts = [fact("targets", "data centers", actor), fact("eyes", detail, second_actor)]
    if extra:
        drafts.append({**drafts[1], "group": "capacity"})
    fs = source_reader.compile_partial(source, {"facts": drafts}, at)
    assert not fs["partial"]
    return source, fs, {"test": bundle}, at


@pytest.mark.parametrize("actor", ["Larch", "Cedar Group"])
@pytest.mark.parametrize("detail,connector", [("24MW project", ", "), ("1.5 GW facility", " and "), ("a 90-megawatt data center", ", and ")])
def test_linked_specificity_raises_attention_without_changing_relevance_or_phase(discovery, actor, detail, connector):
    source, fs, bundles, at = inputs(discovery, actor=actor, detail=detail, connector=connector)
    original_sha = digest(fs)
    before = deepcopy(fs["extraction"])
    before["facts"] = [x for x in before["facts"] if x["action"]["text"] == "targets"]
    baseline = assess(source_reader.compile_partial(source, before, at), source, bundles, at)
    assert baseline["decisions"][0]["selected"] and not baseline["decisions"][0]["priority"]
    d = assess(fs, source, bundles, at)
    row = d["decisions"][0]
    assert row["selected"] and row["priority"] and row["rank"] == 2
    assert len(row["facts"]) == 1  # Supporting detail is not a second company discovery.
    item = row["facts"][0]
    assert item["discoveries"][0]["normalized_mechanism"]["phase"] == "EXPLORATORY_INTENT"
    context = item["event_context"]
    q = context["quantity"]
    assert source["text"][q["start"]:q["end"]] == q["text"]
    assert context["capital_committed"] == context["operating_capacity"] == row["financial_magnitude"] == "UNKNOWN"
    assert d["fact_set_sha256"] == original_sha == digest(fs)
    assert d["delivery"] == "disabled" and len(writer.packet(d)["cards"][0]["facts"]) == 2


@pytest.mark.parametrize("change", [
    {"connector": "; "}, {"connector": " but "}, {"connector": " or "},
    {"connector": ", Bay "}, {"detail": "24MW solar project"}, {"detail": "$24 million project"},
    {"detail": "24% project"}, {"detail": "0MW project"}, {"tail": " for a wind farm."},
    {"tail": " in Arbor and a solar project."}, {"extra": True},
    {"connector": ". Larch "}, {"connector": "\n\nLarch "},
    {"connector": ", Bay ", "detail_actor": "Bay"}, {"detail_actor": ""},
])
def test_other_clause_asset_money_or_ambiguous_detail_cannot_promote(discovery, change):
    source, fs, bundles, at = inputs(discovery, **change)
    d = assess(fs, source, bundles, at)
    assert not d["decisions"][0]["priority"]
    assert not any(f.get("event_context") for f in d["decisions"][0]["facts"])


@pytest.mark.parametrize("phase,negated", [("BACKGROUND", False), ("SPECULATION", False), ("REPORTED", True)])
def test_context_cannot_override_phase_or_negation(discovery, phase, negated):
    source, fs, bundles, at = inputs(discovery, phase=phase, negated=negated)
    assert not assess(fs, source, bundles, at)["decisions"][0]["priority"]


def test_writer_requires_support_fact_and_rechecks_context_version(discovery, monkeypatch, tmp_path):
    import json

    from engine import event_context

    source, fs, bundles, at = inputs(discovery)
    d = assess(fs, source, bundles, at)
    c = writer.packet(d)["cards"][0]
    raw = {"cards": {c["id"]: {"headline": "Ý định dự án", "summary": "Đây vẫn là ý định triển khai.",
        "citations": [{"fact_id": f["fact_id"], "quote": f["quote"]} for f in c["facts"]]}}}
    assert writer.finalize(raw, d, fs, source, bundles, at, expected_decision_sha256=digest(d))["push_sent"] == 0
    missing = deepcopy(raw)
    missing["cards"][c["id"]]["citations"].pop()
    with pytest.raises(ValueError, match="exactly"):
        writer.finalize(missing, d, fs, source, bundles, at, expected_decision_sha256=digest(d))
    p = event_context.policy()
    p["connector"] = r";"
    path = tmp_path / "context.json"
    path.write_text(json.dumps(p), encoding="utf-8")
    monkeypatch.setattr(event_context, "POLICY", path)
    with pytest.raises(ValueError, match="decision or current"):
        writer.finalize(raw, d, fs, source, bundles, at, expected_decision_sha256=digest(d))


@pytest.mark.parametrize("fault", ["withdrawn", "revision", "source_text", "profile_edge"])
def test_linked_priority_cannot_bypass_source_or_graph_lifecycle(discovery, fault):
    from engine.company_profiles import ProfileBundle

    source, fs, bundles, at = inputs(discovery)
    assert assess(fs, source, bundles, at)["decisions"][0]["priority"]
    if fault == "profile_edge":
        b = bundles["test"].model_dump(mode="json")
        b["relationships"][1]["status"] = "REVOKED"
        d = assess(fs, source, {"test": ProfileBundle.model_validate(b)}, at)
        assert not d["decisions"][0]["selected"] and not d["decisions"][0]["priority"]
        return
    source[{"withdrawn": "status", "revision": "revision", "source_text": "text"}[fault]] = {
        "withdrawn": "WITHDRAWN", "revision": "2", "source_text": source["text"].replace("24MW", "60MW")}[fault]
    with pytest.raises(ValueError):
        assess(fs, source, bundles, at)


def test_same_name_at_another_position_does_not_prove_shared_actor(discovery):
    source, fs, bundles, at = inputs(discovery, connector=", Larch ")
    raw = deepcopy(fs["extraction"])
    raw["facts"][1]["actor"]["occurrence"] = 1
    fs = source_reader.compile_partial(source, raw, at)
    assert not fs["partial"]
    d = assess(fs, source, bundles, at)
    assert not d["decisions"][0]["priority"]
