"""Synthetic two-stage boundary tests; never represent these adapters as real models."""

import json
from copy import deepcopy

import pytest
from test_company_benchmark import benchmark as benchmark
from test_company_discovery import discovery as discovery
from test_company_profiles import dossier as dossier
from test_hybrid_shadow import setup
from test_source_facts import NOW, extracted, setup_graph, source

from engine import fact_reasoning as fr
from engine import source_facts as sf
from engine.company_profiles import load_bundle
from engine.evaluation import fact_graph
from engine.evaluation.benchmark import read
from engine.fact_retrieval import packed, retrieve_queries, tokens
from engine.ingestion.contracts import digest
from engine.shadow_analyst import catalog, model_routes


def test_pooled_evidence_is_lossless_and_retrieval_order_independent(discovery):
    root, _, at = discovery
    routes = catalog({"co": load_bundle(root)}, at)
    queries = [{"id": "fact", "text": "Fjord server memory expansion"}]
    got = retrieve_queries(queries, routes)
    assert got == retrieve_queries(queries, list(reversed(routes)))
    assert got["bytes"] <= 16000
    payload = packed(got["items"])
    assert len(payload["evidence"]) < sum(len(r["evidence"]) for r in model_routes(got["items"]))
    for full, compact in zip(model_routes(got["items"]), payload["routes"], strict=True):
        for field in ("nodes", "edges", "evidence"):
            assert full[field] == [payload[field][k] for k in compact[field + "_refs"]]


def test_whole_route_budget_and_no_signal(discovery):
    root, _, at = discovery
    routes = catalog({"co": load_bundle(root)}, at)
    assert not retrieve_queries([{"id": "f", "text": "Village festival"}], routes)["items"]
    got = retrieve_queries([{"id": "f", "text": "Fjord server memory"}], routes, max_bytes=1000)
    assert got["bytes"] <= 1000
    assert any(r["reason"] == "CONTEXT_BUDGET" for r in got["omissions"])
    assert tokens("data-centres servers") == tokens("datacenter server")


def test_direct_issuer_requires_source_actor_not_affected_company(discovery):
    root, _, at = discovery
    doc = sf.document("synthetic", "1", "Fjord reports results.", available_at=at)
    p = sf.packet(doc, at)
    f = sf.compile_facts(doc, {"facts": [dict(passage_id=p["passages"][0]["id"], actor="Fjord",
        action="reports", asset="results", group="results", phase="REPORTED", negated=False)]}, at)
    ctx, _ = fr.context(f, doc, [{"company_id": "co"}], catalog({"co": load_bundle(root)}, at), at)
    d = {"decisions": {"co": dict(company_id="co", selection="DIRECT_PRIORITY",
         fact_ids=[f["facts"][0]["id"]], route_id="example:issuer", rationale="synthetic")}}
    out = fr.assess(d, f, doc, ctx, at, expected_context_sha256=digest(ctx))[0]
    assert out["selected"] and out["priority"] and out["event_actor"]["text"] == "Fjord"
    d["decisions"]["co"]["selection"] = "EXPOSURE_PRIORITY"
    assert not fr.assess(d, f, doc, ctx, at, expected_context_sha256=digest(ctx))[0]["selected"]


def test_recovered_actor_reaches_graph_with_source_provenance(discovery):
    from test_source_actor import compile_case, fixture

    root, _, at = discovery
    doc, facts = compile_case(*fixture("Fjord"))
    # Source availability, not the profile fixture clock, bounds this synthetic context.
    ctx, _ = fr.context(facts, doc, [{"company_id": "co"}], catalog({"co": load_bundle(root)}, at), NOW)
    f = facts["facts"][0]
    raw = {"decisions": {"co": dict(company_id="co", selection="DIRECT_CONTEXT",
        fact_ids=[f["id"]], route_id="example:issuer", rationale="synthetic")}}
    result = fr.assess(raw, facts, doc, ctx, NOW, expected_context_sha256=digest(ctx))[0]
    assert result["selected"] and result["event_actor"]["text"] == "Fjord"
    assert facts["extraction"]["facts"][0]["actor"] == ""
    old = sf.compile_facts(doc, facts["extraction"], NOW)
    with pytest.raises(ValueError):
        fr.assess(raw, old, doc, ctx, NOW, expected_context_sha256=digest(ctx))


@pytest.mark.parametrize("phase,negated", [("SPECULATION", False), ("BACKGROUND", False), ("REPORTED", True)])
def test_graph_cannot_upgrade_source_phase_or_negation(discovery, phase, negated):
    doc, f, _, _, raw, at = setup_graph(discovery)
    draft = deepcopy(f["extraction"])
    draft["facts"][0].update(phase=phase, negated=negated)
    f = sf.compile_facts(doc, draft, at)
    root, _, _ = discovery
    ctx, _ = fr.context(f, doc, [{"company_id": "co"}], catalog({"co": load_bundle(root)}, at), at)
    raw["decisions"]["co"].update(selection="EXPOSURE_PRIORITY", fact_ids=[f["facts"][0]["id"]])
    out = fr.assess(raw, f, doc, ctx, at, expected_context_sha256=digest(ctx))[0]
    assert out["selected"] and not out["priority"]


def test_empty_extraction_and_unknown_actor_do_not_invent_companies():
    doc = source()
    f = sf.compile_facts(doc, {"facts": []}, NOW)
    assert sf.verify(f, doc, NOW) == {}
    assert extracted(doc, actor="")["facts"][0]["actor_id"] is None


class Synthetic:
    identity = {"model": "SYNTHETIC_CONTRACT_TEST_NOT_LLM"}
    def generate(self, packet, prompt, schema):
        if "passages" in packet:
            assert set(packet) == {"version", "source_key", "source_id", "revision", "passages"}
            assert "companies" not in packet and "graph" not in packet
            content = {"facts": []}
        else:
            assert set(packet) == {"facts", "companies", "graph", "as_of"}
            content = {"decisions": {c["company_id"]: dict(company_id=c["company_id"],
                selection="INSUFFICIENT_CONTEXT", fact_ids=[], route_id="", rationale="No synthetic facts")
                for c in packet["companies"]}}
        return {"model_stable": True, "identity": self.identity, "response": {"done": True,
            "done_reason": "stop", "model": self.identity["model"], "message": {"content": json.dumps(content)}}}


def test_complete_two_stage_boundary_and_immutable_run(benchmark, tmp_path):
    directory, sha = setup(benchmark, tmp_path)
    output = tmp_path / "fact-run"
    result = fact_graph.run(directory, sha, output, Synthetic())
    assert result["status"] == "COMPLETED" and result["predicted_units"] == 2
    assert len(list(output.glob("*-extraction-call.json"))) == 2
    assert len(list(output.glob("*-graph-call.json"))) == 2
    assert result["benchmark"]["score"] == 0 and result["model"]["model"].startswith("SYNTHETIC")
    with pytest.raises(ValueError, match="immutable"):
        fact_graph.run(directory, sha, output, Synthetic())


def test_source_stage_failure_cannot_be_replaced_with_graph_or_engine(benchmark, tmp_path):
    class Failed(Synthetic):
        def generate(self, packet, prompt, schema):
            result = super().generate(packet, prompt, schema)
            result["response"]["done_reason"] = "length"
            return result
    directory, sha = setup(benchmark, tmp_path)
    output = tmp_path / "failed"
    report = fact_graph.run(directory, sha, output, Failed())
    assert report["status"] == "INCOMPLETE" and report["benchmark"] is None
    assert not list(output.glob("*-graph-call.json"))
    assert len(list(output.glob("*-extraction-call.json"))) == 2
    assert read(output / "predictions.json") == []


def test_absent_model_is_unavailable_not_zero_quality(benchmark, tmp_path):
    directory, sha = setup(benchmark, tmp_path)
    result = fact_graph.run(directory, sha, tmp_path / "unavailable")
    assert result["status"] == "UNAVAILABLE" and result["benchmark"] is None


def test_optional_annotation_bundle_cannot_silently_fall_back(benchmark, tmp_path):
    directory, sha = setup(benchmark, tmp_path)
    output = tmp_path / "missing-annotations"
    with pytest.raises(ValueError, match="Pinned"):
        fact_graph.run(directory, sha, output, Synthetic(), actor_annotations={}, expected_annotations_sha256="wrong")
    assert not output.exists()
    result = fact_graph.run(directory, sha, output, Synthetic(), actor_annotations={}, expected_annotations_sha256=digest({}))
    assert result["status"] == "INCOMPLETE" and result["benchmark"] is None
    assert not list(output.glob("*-graph-call.json"))


def test_positive_end_to_end_model_contract_builds_citation_from_fact_id(benchmark, tmp_path):
    class Positive(Synthetic):
        def generate(self, packet, prompt, schema):
            result = super().generate(packet, prompt, schema)
            if "passages" in packet and packet["passages"][0]["text"].startswith("Fjord"):
                content = {"facts": [dict(passage_id=packet["passages"][0]["id"], actor="Fjord",
                    action="reports", asset="financial results", group="results", phase="REPORTED", negated=False)]}
            elif packet.get("facts"):
                company = packet["companies"][0]["company_id"]
                route = next(r for r in packet["graph"]["routes"] if r["kind"] == "ISSUER_EVENT")
                content = {"decisions": {company: dict(company_id=company, selection="DIRECT_PRIORITY",
                    fact_ids=[packet["facts"][0]["id"]], route_id=route["id"], rationale="Synthetic only")}}
            else:
                return result
            result["response"]["message"]["content"] = json.dumps(content)
            return result
    directory, sha = setup(benchmark, tmp_path)
    output = tmp_path / "positive"
    report = fact_graph.run(directory, sha, output, Positive())
    assert report["status"] == "COMPLETED"
    chosen = [d for d in read(output / "predictions.json") if d["selected"]]
    assert len(chosen) == 1 and chosen[0]["priority"]
    assert chosen[0]["citations"][0]["quote"] == "Fjord reports financial results"
    assert chosen[0]["event_actor"]["text"] == "Fjord"
    assert chosen[0]["financial_magnitude"] == "UNKNOWN" and chosen[0]["delivery"] == "disabled"


def test_multi_event_cannot_borrow_route_trigger_from_different_primary_fact(discovery):
    root, _, at = discovery
    doc = sf.document("synthetic", "1", "Builder plans server memory expansion. Village opens festival.", available_at=at)
    p = sf.packet(doc, at)
    rows = [dict(passage_id=p["passages"][0]["id"], actor="Builder", action="plans", asset="server memory",
        group="capacity", phase="PLAN", negated=False),
        dict(passage_id=p["passages"][1]["id"], actor="Village", action="opens", asset="festival",
        group="other", phase="REPORTED", negated=False)]
    f = sf.compile_facts(doc, {"facts": rows}, at)
    ctx, _ = fr.context(f, doc, [{"company_id": "co"}], catalog({"co": load_bundle(root)}, at), at)
    raw = {"decisions": {"co": dict(company_id="co", selection="EXPOSURE_CONTEXT",
        fact_ids=[f["facts"][1]["id"]], route_id="example:input", rationale="Invalid cross-event route")}}
    out = fr.assess(raw, f, doc, ctx, at, expected_context_sha256=digest(ctx))[0]
    assert not out["selected"] and "ROUTE_NOT_RETRIEVED_FOR_PRIMARY_FACT" in out["validation_faults"]


def test_decoder_ids_are_source_and_company_specific(discovery):
    doc, f, ctx, packet, _, at = setup_graph(discovery)
    source_packet = sf.packet(doc, at)
    schema = sf.response_schema(source_packet)
    assert schema["$defs"]["FactDraft"]["properties"]["passage_id"]["enum"] == [p["id"] for p in source_packet["passages"]]
    schema = fr.response_schema(ctx["companies"], facts=f["facts"], routes=packet["graph"]["routes"])
    props = schema["properties"]["decisions"]["properties"]["co"]["properties"]
    assert props["fact_ids"]["items"]["enum"] == [v["id"] for v in f["facts"]]
    assert props["route_id"]["enum"] == ["", "example:input"]
    empty = fr.response_schema([{"company_id": "missing"}])
    props = empty["properties"]["decisions"]["properties"]["missing"]["properties"]
    assert props["fact_ids"]["maxItems"] == 0 and props["route_id"]["enum"] == [""]
