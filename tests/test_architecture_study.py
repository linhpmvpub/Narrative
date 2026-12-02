"""Synthetic experiments verify measurement contracts, not investor usefulness."""

from copy import deepcopy
from datetime import UTC, datetime

import pytest

from engine.evaluation import architecture_study as study
from engine.evaluation.benchmark import pin, read, write
from engine.ingestion.contracts import digest


@pytest.fixture
def experiment(tmp_path, monkeypatch):
    monkeypatch.setattr(study, "runtime_fingerprint", lambda: {"synthetic": "v1"})
    provenance = tmp_path / "provenance.json"
    write(provenance, {"synthetic": True})
    docs = [{"id": str(i), "text": text, "url": f"https://example.test/{i}",
             "published_at": "2026-01-01T00:00:00+00:00", "available_at": "2026-01-02T00:00:00+00:00"}
            for i, text in enumerate(["Fjord makes servers.", "Fjord reports sales.",
                                      "Copper prices rise.", "Community festival opens."])]
    spec = {"name": "Synthetic workflow", "mode": "DEVELOPMENT", "as_of": "2026-01-03T00:00:00+00:00",
            "frontier_model": "synthetic-frontier", "frontier_route": "CODEX", "local_model": "synthetic-local",
            "model_configurations": {"frontier": {"context": 1000}, "local": {"context": 1000}},
            "push_budget_per_company": 1, "documents": docs, "background_ids": ["0"],
            "targets": [{"id": "fjord", "name": "Fjord"}, {"id": "other", "name": "Other"}],
            "cases": [{"id": str(i), "event_cluster": f"event-{i}", "stratum": "results" if i == 1 else "other",
                       "document_id": str(i), "exposure": "SYNTHETIC", "novelty_audit": []} for i in range(1, 4)],
            "knowledge": [{"id": "k1", "value": {"product": "servers"}, "source_ids": ["0"], "epistemic_status": "SOURCED", "available_at": "2026-01-02T00:00:00+00:00"}],
            "provenance": [pin(provenance)]}
    root = tmp_path / "study"
    return spec, root, tmp_path


def frozen(experiment):
    spec, root, _ = experiment
    receipt = study.freeze(spec, root)
    return receipt["sha256"]


def arm_payload(experiment, arm):
    spec, root, tmp = experiment
    model = spec["local_model"] if arm == "D" else spec["frontier_model"]
    config = spec["model_configurations"]["local" if arm == "D" else "frontier"]
    predictions = []
    for row in study.units(spec):
        positive = row["case_id"] == "1" and row["target_id"] == "fjord"
        predictions.append({"id": row["id"], "status": "OK", "selected": positive, "priority": positive,
            "rank": 80 if positive else 0, "explanation": "Synthetic test output.",
            "citations": [{"document_id": "1", "start": 0, "end": 19, "quote": "Fjord reports sales"}] if positive else []})
    return {"receipt": {"requested_model": model, "actual_model_revision": None, "route": "SYNTHETIC",
        "packet_sha256": digest(read(root / "packets.json")[arm]), "configuration_sha256": digest(config),
        "raw_artifacts": [pin(tmp / "provenance.json")],
        "reader_artifacts": [pin(tmp / "provenance.json")] if arm in {"C", "D"} else [],
        "wall_seconds": None, "inference_seconds": None, "cost_usd": None,
        "accounting_scope": "Synthetic test; no model execution or billing."}, "predictions": predictions}


def imported(experiment, sha, arm, payload=None):
    _, root, tmp = experiment
    path = tmp / f"raw-{arm}.json"
    write(path, payload or arm_payload(experiment, arm))
    return study.import_arm(root, sha, arm, path)


def reviews(experiment):
    spec, root, tmp = experiment
    paths = []
    for suffix in ("a", "b"):
        path = tmp / f"review-{suffix}.json"
        write(path, {"reviewer_id": suffix, "context_id": suffix, "kind": "AI",
            "completed_at": datetime.now(UTC).isoformat(),
            "review_packet_sha256": pin(root / "review-packet.json")["sha256"],
            "labels": [{"id": u["id"], "relevance": "RELEVANT" if u["case_id"] == "1" and u["target_id"] == "fjord" else "NOT_RELEVANT",
                "priority": "PRIORITY" if u["case_id"] == "1" and u["target_id"] == "fjord" else "NONE",
                "rationale": "Synthetic fixture, not actual independent AI labels."} for u in study.units(spec)]})
        paths.append(path)
    return paths


def replace(path, value):
    import json
    path.write_text(json.dumps(value), encoding="utf-8")


def test_four_arms_share_sources_but_only_database_arms_get_structure(experiment):
    sha = frozen(experiment)
    spec, root, _ = experiment
    study.verify(root, sha)
    packets = read(root / "packets.json")
    assert {k: v for k, v in packets["B"][0].items() if k != "structured_knowledge"} == packets["A"][0]
    assert packets["C"] == packets["D"]
    assert packets["C"]["source_reader"] == spec["documents"][1:]
    assert "targets" not in packets["C"]["source_reader"][0]
    assert len(study.units(spec)) == 6


@pytest.mark.parametrize("change", ["unknown_source", "future", "future_knowledge", "naive", "duplicate_cluster", "duplicate_body", "fresh_exposed", "fresh_no_audit", "confirmatory_small", "configs"])
def test_freeze_rejects_unfair_or_misrepresented_cohort(experiment, change):
    spec, root, _ = experiment
    if change == "unknown_source":
        spec["knowledge"][0]["source_ids"] = ["missing"]
    elif change == "future":
        spec["documents"][0]["available_at"] = "2099-01-01T00:00:00+00:00"
    elif change == "future_knowledge":
        spec["knowledge"][0]["available_at"] = "2099-01-01T00:00:00+00:00"
    elif change == "naive":
        spec["as_of"] = "2026-01-01"
    elif change == "duplicate_cluster":
        spec["cases"][1]["event_cluster"] = spec["cases"][0]["event_cluster"]
    elif change == "duplicate_body":
        spec["documents"][2]["text"] = spec["documents"][1]["text"]
    elif change == "configs":
        spec["model_configurations"] = {}
    else:
        spec["mode"] = "CONFIRMATORY" if change == "confirmatory_small" else "FRESH_PILOT"
        for case in spec["cases"]:
            case["exposure"] = "EXPOSED" if change == "fresh_exposed" else "SCREENED_UNUSED"
            case["novelty_audit"] = [] if change == "fresh_no_audit" else spec["provenance"]
    with pytest.raises(ValueError):
        study.freeze(spec, root)
    assert not root.exists()


@pytest.mark.parametrize("change", ["missing", "duplicate", "wrong_model", "wrong_packet", "wrong_config", "no_reader", "failed_negative", "priority_only", "no_citation", "nan_cost", "unexpected"])
def test_import_rejects_incomplete_or_unregistered_execution(experiment, change):
    sha = frozen(experiment)
    _, root, _ = experiment
    payload = arm_payload(experiment, "C")
    p = payload["predictions"][0]
    if change == "missing":
        payload["predictions"].pop()
    elif change == "duplicate":
        payload["predictions"][-1] = p
    elif change == "wrong_model":
        payload["receipt"]["requested_model"] = "different"
    elif change == "wrong_packet":
        payload["receipt"]["packet_sha256"] = "different"
    elif change == "wrong_config":
        payload["receipt"]["configuration_sha256"] = "different"
    elif change == "no_reader":
        payload["receipt"]["reader_artifacts"] = []
    elif change == "failed_negative":
        p["status"] = "FAILED"
    elif change == "priority_only":
        p["selected"] = False
    elif change == "no_citation":
        p["citations"] = []
    elif change == "nan_cost":
        payload["receipt"]["cost_usd"] = float("nan")
    else:
        payload["labels"] = []
    with pytest.raises(ValueError):
        imported(experiment, sha, "C", payload)
    assert not (root / "arm-C.json").exists()


@pytest.mark.parametrize("bad", ["fabricated", "wrong_document", "background_only", "out_of_bounds", "another_article"])
def test_common_citation_gate_preserves_raw_and_marks_failed(experiment, bad):
    sha = frozen(experiment)
    _, root, _ = experiment
    payload = arm_payload(experiment, "A")
    cite = payload["predictions"][0]["citations"][0]
    if bad == "fabricated":
        cite["quote"] = "fabricated words"
    elif bad == "wrong_document":
        cite["document_id"] = "missing"
    elif bad == "background_only":
        cite.update(document_id="0", start=0, end=5, quote="Fjord")
    elif bad == "another_article":
        cite.update(document_id="2", start=0, end=6, quote="Copper")
    else:
        cite["end"] = 999
    imported(experiment, sha, "A", payload)
    record = read(root / "arm-A.json")
    assert record["raw_predictions"][0]["selected"] is True
    assert record["predictions"][0]["selected"] is None
    assert record["predictions"][0]["status"] == "FAILED"
    assert len(record["citation_failures"]) == 1


def test_predictions_must_be_complete_before_blind_packet_and_never_overwritten(experiment):
    sha = frozen(experiment)
    _, root, tmp = experiment
    imported(experiment, sha, "A")
    with pytest.raises(FileNotFoundError):
        study.seal(root, sha)
    assert not (root / "review-packet.json").exists()
    with pytest.raises(FileExistsError):
        study.import_arm(root, sha, "A", tmp / "raw-A.json")
    for arm in ("B", "C", "D"):
        imported(experiment, sha, arm)
    study.seal(root, sha)
    review = read(root / "review-packet.json")
    assert "structured_knowledge" not in str(review)
    assert "predictions" not in review
    with pytest.raises(ValueError, match="sealed"):
        study.import_arm(root, sha, "A", tmp / "raw-A.json")


def test_end_to_end_synthetic_and_unknown_costs(experiment):
    sha = frozen(experiment)
    _, root, tmp = experiment
    for arm in study.ARMS:
        imported(experiment, sha, arm)
    study.seal(root, sha)
    ref = study.reference(root, sha, reviews(experiment))
    report = study.evaluate(root, sha, ref["sha256"], tmp / "report.json")
    assert report["clusters"] == 3 and report["units"] == 6
    assert report["arms"]["A"]["score"] == 100
    assert report["arms"]["A"]["push_budget"]["useful"] == 1
    assert report["arms"]["A"]["accounting"]["cost_per_useful_budget_item"] is None
    assert report["comparisons"]["B-A"]["paired_cluster_bootstrap_95"] == [0, 0]
    assert report["comparisons"]["C-B"]["decision"] == "PILOT_OR_DIAGNOSTIC_ONLY"


@pytest.mark.parametrize("changed", ["review", "prediction", "raw", "reference", "source"])
def test_changed_sealed_artifacts_fail_scoring(experiment, changed):
    sha = frozen(experiment)
    _, root, tmp = experiment
    for arm in study.ARMS:
        imported(experiment, sha, arm)
    study.seal(root, sha)
    ref = study.reference(root, sha, reviews(experiment))
    path = {"review": tmp / "review-a.json", "prediction": root / "arm-A.json", "raw": tmp / "raw-A.json",
            "reference": root / "reference.json", "source": tmp / "provenance.json"}[changed]
    path.write_bytes(path.read_bytes() + b" ")
    with pytest.raises(ValueError):
        study.evaluate(root, sha, ref["sha256"], tmp / "report.json")


@pytest.mark.parametrize("bad", ["same_reviewer", "same_context", "wrong_packet", "preseal", "future", "missing", "inconsistent"])
def test_blind_reference_requires_distinct_contexts_and_valid_labels(experiment, bad):
    sha = frozen(experiment)
    _, root, _ = experiment
    for arm in study.ARMS:
        imported(experiment, sha, arm)
    study.seal(root, sha)
    paths = reviews(experiment)
    value = read(paths[1])
    if bad == "same_reviewer":
        value["reviewer_id"] = "a"
    elif bad == "same_context":
        value["context_id"] = "a"
    elif bad == "wrong_packet":
        value["review_packet_sha256"] = "wrong"
    elif bad == "preseal":
        value["completed_at"] = "2020-01-01T00:00:00+00:00"
    elif bad == "future":
        value["completed_at"] = "2099-01-01T00:00:00+00:00"
    elif bad == "missing":
        value["labels"].pop()
    else:
        value["labels"][0]["relevance"] = "NOT_RELEVANT"
    replace(paths[1], value)
    with pytest.raises(ValueError):
        study.reference(root, sha, paths)


def test_disagreement_is_unknown_not_majority_or_engine_truth(experiment):
    sha = frozen(experiment)
    _, root, _ = experiment
    for arm in study.ARMS:
        imported(experiment, sha, arm)
    study.seal(root, sha)
    paths = reviews(experiment)
    value = read(paths[1])
    value["labels"][0].update(relevance="NOT_RELEVANT", priority="NONE")
    replace(paths[1], value)
    study.reference(root, sha, paths)
    result = read(root / "reference.json")
    assert len(result["disagreements"]) == 1
    assert result["labels"][0]["relevance"] == "INSUFFICIENT_CONTEXT"
    assert result["labels"][0]["priority"] == "INSUFFICIENT_CONTEXT"


def test_unavailable_is_not_successful_negative_and_unknown_not_negative():
    rows = [{"id": str(i), "target_id": "x"} for i in range(3)]
    preds = [{"status": "FAILED", "selected": None, "priority": None, "rank": 0} for _ in rows]
    labels = [{"relevance": rel, "priority": pri} for rel, pri in
              [("RELEVANT", "PRIORITY"), ("NOT_RELEVANT", "NONE"), ("INSUFFICIENT_CONTEXT", "INSUFFICIENT_CONTEXT")]]
    report = study.metrics(rows, preds, labels, 1)
    assert report["score"] == 0
    dim = report["dimensions"]["relevance"]
    assert dim["fn"] == 1 and dim["tn"] == 0 and dim["unavailable_negative"] == 1
    assert dim["unresolved"] == 1 and dim["conditional_accuracy"] is None


def test_budget_ranking_is_locked_and_unknown_push_is_visible():
    rows = [{"id": str(i), "target_id": "x"} for i in range(3)]
    predictions = [{"status": "OK", "selected": True, "priority": True, "rank": rank} for rank in [1, 90, 80]]
    labels = [{"relevance": "RELEVANT", "priority": priority} for priority in ["PRIORITY", "CONTEXT", "INSUFFICIENT_CONTEXT"]]
    result = study.metrics(rows, predictions, labels, 2)
    assert result["push_budget"]["useful"] == 0
    assert result["push_budget"]["false"] == 1 and result["push_budget"]["unresolved"] == 1


def test_runtime_cannot_change_between_freeze_and_import(experiment, monkeypatch):
    sha = frozen(experiment)
    monkeypatch.setattr(study, "runtime_fingerprint", lambda: {"synthetic": "v2"})
    with pytest.raises(ValueError, match="Runtime changed"):
        imported(experiment, sha, "A")


def test_pydantic_does_not_coerce_model_booleans(experiment):
    frozen(experiment)
    p = deepcopy(arm_payload(experiment, "A")["predictions"][0])
    p["selected"] = "true"
    with pytest.raises(ValueError):
        study.Prediction.model_validate(p)
